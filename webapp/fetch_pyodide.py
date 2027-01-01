"""Download the Pyodide runtime and the wheels OpenStereo needs (numpy,
matplotlib and their dependencies) into site/pyodide/, so the site depends on
no other server. Wheels are checked against the sha256 in pyodide-lock.json.

    python fetch_pyodide.py
"""
import hashlib
import json
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

VERSION = "314.0.8"
BASE = f"https://cdn.jsdelivr.net/pyodide/v{VERSION}/full/"
OUT = Path(__file__).parent / "site" / "pyodide"
CORE = ["pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"]
WANTED = ["numpy", "matplotlib"]


def get(name: str) -> bytes:
    with urllib.request.urlopen(BASE + name, timeout=100) as r:
        return r.read()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    lock = json.loads(get("pyodide-lock.json"))
    packages, todo, chosen = lock["packages"], list(WANTED), {}
    while todo:
        name = todo.pop().lower()
        if name not in chosen:
            chosen[name] = packages[name]
            todo += packages[name]["depends"]

    def wheel(p):
        path = OUT / p["file_name"]
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != p["sha256"]:
            data = get(p["file_name"])
            if hashlib.sha256(data).hexdigest() != p["sha256"]:
                raise SystemExit(f"{p['file_name']}: sha256 does not match pyodide-lock.json")
            path.write_bytes(data)
        return path

    def core(name):
        (OUT / name).write_bytes(get(name))
        return OUT / name

    with ThreadPoolExecutor(6) as pool:
        files = list(pool.map(wheel, chosen.values())) + list(pool.map(core, CORE))
    for f in sorted(files):
        print(f"{f.stat().st_size / 1e6:7.2f} MB  {f.name}")
    print(f"{sum(f.stat().st_size for f in files) / 1e6:7.2f} MB  total; Python {lock['info']['python']}")


if __name__ == "__main__":
    main()
