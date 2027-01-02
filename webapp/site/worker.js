// Python (Pyodide) runs here, away from the page, so the page never freezes.
import { loadPyodide } from "./pyodide/pyodide.mjs";

let bridge, py;
const say = (stage) => postMessage({ stage });

// Browsers refuse WebAssembly sent with another type, and some web servers do
// not know the extension: put the right type on it here.
const plainFetch = self.fetch.bind(self);
self.fetch = async (...args) => {
  const r = await plainFetch(...args);
  const known = r.headers.get("content-type") === "application/wasm";
  if (known || !r.ok || !new URL(r.url).pathname.endsWith(".wasm")) return r;
  return new Response(r.body, { status: r.status, headers: { "content-type": "application/wasm" } });
};

async function start(language) {
  say("python");
  py = await loadPyodide({ indexURL: new URL("./pyodide/", import.meta.url).href });
  say("packages");
  await py.loadPackage(["numpy", "matplotlib"], { messageCallback: () => {} });
  say("openstereo");
  const get = async (name) => {
    const r = await fetch(new URL(name, import.meta.url));
    if (!r.ok) throw new Error(`${name}: HTTP ${r.status}`);
    return r.arrayBuffer();
  };
  const [code, glue] = await Promise.all([get("./openstereo.zip"), get("./bridge.py")]);
  py.unpackArchive(code, "zip", { extractDir: "/app" });
  py.FS.writeFile("/app/bridge.py", new Uint8Array(glue));
  py.runPython("import sys; sys.path.insert(0, '/app')");
  bridge = py.pyimport("bridge");
  return JSON.parse(bridge.start(language));
}

function call(name, args) {
  if (["open_table", "open_project", "open_os2", "os2_file"].includes(name)) {
    // (an OpenStereo 2 project keeps its name, which its report mentions)
    const path = name === "open_project" ? "/tmp/project.osproj" : name === "open_os2" ? `/tmp/${args.pop().replaceAll("/", "_")}` : "/tmp/input";
    py.FS.writeFile(path, new Uint8Array(args[0]));
    try { return JSON.parse(bridge[name](path, ...args.slice(1))); } finally { py.FS.unlink(path); }
  }
  if (name === "save_project") {
    const path = "/tmp/saved.osproj";
    bridge.save_project(path);
    try { return py.FS.readFile(path); } finally { py.FS.unlink(path); }
  }
  const out = bridge[name](...args);
  if (name !== "draw" && name !== "drag_to") return JSON.parse(out);
  const bytes = out.toJs();
  out.destroy();
  return bytes;
}

// the last line of a Python traceback, without the exception's type
const reason = (e) => String(e.message || e).trim().split("\n").pop().replace(/^[\w.]+(Error|Exception): /, "");

onmessage = async ({ data: { id, name, args } }) => {
  try {
    const result = name === "start" ? await start(...args) : call(name, args);
    postMessage({ id, result }, name === "drag_to" ? [result.buffer] : []); // (moved, not copied)
  } catch (e) {
    console.error(e);
    postMessage({ id, error: reason(e) });
  }
};
