// The page. All the science runs in worker.js; text from files is only ever
// put in the page as text (textContent), and figures are shown through <img>,
// where an SVG cannot run scripts.
const TEXT = {
  en: { data: "Data", open: "Open data…", paste: "Paste data…", drop: "Text or Excel (.xlsx). You can also drop a table or a project here.", view: "Projection", projection: "Projection", area: "Equal-area (Schmidt)", angle: "Equal-angle (Wulff)", hemisphere: "Hemisphere", lower: "Lower", upper: "Upper", font: "Font size (pt)", circle: "Circle width (pt)", grid: "Net grid", legend: "Legend", source: "OpenStereo on GitHub: full program and source code", home: "Back to the SPAMLab-USP home page", select: "Select", selectfrom: "Select from", selecttool: "Tool", selectmode: "Effect", lasso: "Lasso", cone: "Cone", replaces: "New selection", adds: "Add (Shift)", removes: "Remove (Ctrl)", selected: "{n} of {total} selected", noselectable: "No visible dataset to select from", subset: "New dataset", inverse: "Invert", none: "Clear", angle: "Cone half-angle {a}°", howselect: "Draw around the points, or click one. Planes and faults are selected by their poles.", howcone: "Drag from the centre of the cone to its edge, or click a point. Planes and faults are selected by their poles.", addslope: "+ Kinematic analysis (slope)", removelayer: "Remove this analysis", os2: "OpenStereo 2 project", os2missing: "This project points to data files that are not inside it. Choose them, or import without them.", os2choose: "Choose the files…", choose: "Choose…", usedby: "{n} (used by {items})", os2into: "Datasets", os2replace: "Replace the current ones", os2add: "Add to the current ones", os2report: "Import report", imported: "Imported: {n}", undo: "Undo", redo: "Redo", paleostress: "Paleostress", inversion: "Dataset / layer", noinversion: "In a fault dataset, tick \"Paleostress\" or \"Right dihedra\" to see its diagrams here.", privacy: "Your data stays on this computer: everything is computed in the browser and nothing is sent to a server.", net: "Stereonet", rose: "Rose diagram", fabric: "Fabric", sphere: "3-D", camera: "Camera…", oblique: "Oblique", top: "From above", south: "From the south", east: "From the east", options3d: "3-D options", how3d: "Drag to turn the sphere. Mouse wheel, or two fingers, to zoom.", empty: "Open a table, paste some measurements or choose an example.", cancel: "Cancel", next: "Next", import: "Import", name: "Name", type: "Data type", sample: "Example data…", export: "Export", remove: "Remove", fold: "Collapse all", unfold: "Expand all", layers: "Layers of {n}", close: "Close", project: "Project (.osproj)", openproject: "Open…", save: "Save…", savenow: "Save", saveproject: "Save the project", filename: "File name", savehint: "The file goes to the browser's downloads folder. To choose the folder each time, turn on \"Always ask you where to save files\" in the browser's settings.", report: "Statistics", unrotate: "Undo rotation", rotate: "Rotate", howto: "Drag to rotate. Shift+drag, or two fingers, spins about the centre.", savedas: "Saved: {n}", replace: "Opening a project replaces the current data. Continue?", notshown: "Kept in the project but not shown here: {n}", rows: "{n} rows", pasted: "pasted data", left: "Left out: {n} faults whose slickenline is too far from the plane", python: "Starting Python…", packages: "Loading numpy and matplotlib…", openstereo: "Loading OpenStereo…", working: "Drawing…", slow: "Still computing… a bootstrap can take a minute or so", ready: "Ready", failed: "Could not start: {e}" },
  pt_BR: { data: "Dados", open: "Abrir dados…", paste: "Colar dados…", drop: "Texto ou Excel (.xlsx). Também dá para arrastar uma tabela ou um projeto até aqui.", view: "Projeção", projection: "Projeção", area: "Igual-área (Schmidt)", angle: "Igual-ângulo (Wulff)", hemisphere: "Hemisfério", lower: "Inferior", upper: "Superior", font: "Tamanho da fonte (pt)", circle: "Espessura do círculo (pt)", grid: "Grade da rede", legend: "Legenda", source: "OpenStereo no GitHub: programa completo e código-fonte", home: "Voltar à página inicial do SPAMLab-USP", select: "Selecionar", selectfrom: "Selecionar em", selecttool: "Ferramenta", selectmode: "Efeito", lasso: "Laço", cone: "Cone", replaces: "Nova seleção", adds: "Somar (Shift)", removes: "Retirar (Ctrl)", selected: "{n} de {total} selecionadas", noselectable: "Nenhum conjunto de dados visível para selecionar", subset: "Novo conjunto", inverse: "Inverter", none: "Limpar", angle: "Semiângulo do cone {a}°", howselect: "Desenhe em volta dos pontos ou clique em um. Planos e falhas são selecionados pelos polos.", howcone: "Arraste do centro do cone até a borda ou clique em um ponto. Planos e falhas são selecionados pelos polos.", addslope: "+ Análise cinemática (talude)", removelayer: "Remover esta análise", os2: "Projeto do OpenStereo 2", os2missing: "Este projeto aponta para arquivos de dados que não estão dentro dele. Escolha os arquivos ou importe sem eles.", os2choose: "Escolher os arquivos…", choose: "Escolher…", usedby: "{n} (usado por {items})", os2into: "Conjuntos de dados", os2replace: "Substituir os atuais", os2add: "Somar aos atuais", os2report: "Relatório da importação", imported: "Importados: {n}", undo: "Desfazer", redo: "Refazer", paleostress: "Paleotensão", inversion: "Dados / camada", noinversion: "Num conjunto de falhas, marque \"Paleotensão\" ou \"Diedros retos\" para ver os diagramas aqui.", privacy: "Seus dados ficam neste computador: tudo é calculado no navegador e nada é enviado a um servidor.", net: "Estereograma", rose: "Roseta", fabric: "Fábrica", sphere: "3-D", camera: "Câmera…", oblique: "Oblíqua", top: "De cima", south: "Do sul", east: "Do leste", options3d: "Opções 3-D", how3d: "Arraste para girar a esfera. Roda do mouse, ou dois dedos, para aproximar.", empty: "Abra uma tabela, cole algumas medidas ou escolha um exemplo.", cancel: "Cancelar", next: "Avançar", import: "Importar", name: "Nome", type: "Tipo de dado", sample: "Dados de exemplo…", export: "Exportar", remove: "Remover", fold: "Recolher tudo", unfold: "Expandir tudo", layers: "Camadas de {n}", close: "Fechar", project: "Projeto (.osproj)", openproject: "Abrir…", save: "Salvar…", savenow: "Salvar", saveproject: "Salvar o projeto", filename: "Nome do arquivo", savehint: "O arquivo vai para a pasta de downloads do navegador. Para escolher a pasta a cada vez, ligue \"Sempre perguntar onde salvar arquivos\" nas configurações do navegador.", report: "Estatística", unrotate: "Desfazer rotação", rotate: "Girar", howto: "Arraste para girar. Shift+arrastar, ou dois dedos, gira em torno do centro.", savedas: "Salvo: {n}", replace: "Abrir um projeto substitui os dados atuais. Continuar?", notshown: "Guardado no projeto, mas não mostrado aqui: {n}", rows: "{n} linhas", pasted: "dados colados", left: "Ficaram de fora {n} falhas com a estria longe demais do plano", python: "Iniciando o Python…", packages: "Carregando numpy e matplotlib…", openstereo: "Carregando o OpenStereo…", working: "Desenhando…", slow: "Ainda calculando… um bootstrap pode levar cerca de um minuto", ready: "Pronto", failed: "Não foi possível iniciar: {e}" },
};
const SAMPLES = ["tocher.txt", "qplot_rhr.txt", "angelier_1979.txt", "lineaments_length.txt", "small.txt"];
const $ = (id) => document.getElementById(id);
const all = (q) => [...document.querySelectorAll(q)];
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };

const params = new URLSearchParams(location.search);
const lang = TEXT[params.get("lang")] ? params.get("lang") : navigator.language.startsWith("pt") ? "pt_BR" : "en";
const t = (key, vars = {}) => TEXT[lang][key].replace(/\{(\w+)\}/g, (_m, k) => vars[k]);

// ------------------------------------------------------------------ worker
const worker = new Worker("worker.js", { type: "module" });
const waiting = new Map();
let nextId = 1;
worker.onmessage = ({ data }) => {
  if (data.stage) return status(t(data.stage));
  const { resolve, reject } = waiting.get(data.id);
  waiting.delete(data.id);
  data.error === undefined ? resolve(data.result) : reject(new Error(data.error));
};
worker.onerror = (e) => status(t("failed", { e: e.message || "worker" }), true);
const python = (name, ...args) => new Promise((resolve, reject) => {
  waiting.set(nextId, { resolve, reject });
  worker.postMessage({ id: nextId++, name, args });
});

function status(text, error = false) { $("status").textContent = text; $("status").classList.toggle("error", error); }

// ------------------------------------------------------------------ state
let state = { items: [], view: {} }, plot = "stereonet", url = null, drawing = false, again = false, types = [];

// The tree is rebuilt only when its content changes (not for a tick), and the
// style form only when another layer is chosen: a control being used is never
// replaced under the user.
const folded = new Set(); // uids of the collapsed datasets
let unsaved = false; // changed since the last save, for the warning on leaving the page
const VIEW3D = 0; // in the place of a dataset's uid: the options of the 3-D view
let styled = null, treeKey = ""; // the layer whose style is shown, {uid, index}
let chosen = null; // the inversion of the Paleostress tab, {uid, index}
const isChosen = (x) => chosen && x.uid === chosen.uid && x.index === chosen.index;
const isStyled = (it, l) => styled && styled.uid === it.uid && styled.index === l.index;

function show(next) {
  state = next;
  if (styled && styled.uid !== VIEW3D && !state.items.some((it) => it.uid === styled.uid && it.layers.some((l) => l.index === styled.index))) closeStyle();
  const key = JSON.stringify(state.items.map((it) => [it.uid, it.name, it.layers.map((l) => l.label)]));
  if (key !== treeKey) { treeKey = key; $("items").replaceChildren(...state.items.map(branch)); }
  const ticks = state.items.flatMap((it) => [it.visible, ...it.layers.map((l) => l.visible)]);
  all("#items input").forEach((c, i) => { c.checked = ticks[i]; });
  const pressed = state.items.flatMap((it) => it.layers.map((l) => String(!!isStyled(it, l))));
  all("#items .row .name").forEach((b, i) => { b.ariaPressed = pressed[i]; });
  foldButton();
  inversions();
  selectBar();
  $("unrotate").disabled = !state.rotated;
  $("save-project").disabled = !state.items.length;
  for (const k of ["undo", "redo"]) { $(k).disabled = !state[k]; $(k).ariaLabel = $(k).title = state[k] ? `${t(k)}: ${state[k]}` : t(k); }
  for (const c of all("[data-view]")) { const v = state.view[c.dataset.view]; c.type === "checkbox" ? (c.checked = v) : (c.value = v); }
}

function inversions() { // the list of the Paleostress tab: the visible inversions
  const list = state.inversions ?? [];
  if (!list.some(isChosen)) chosen = list[0] ?? null;
  $("inversion").replaceChildren(...list.map((x, i) => el("option", { value: i, textContent: x.label })));
  $("inversion").value = list.findIndex(isChosen);
  $("inversion").hidden = plot !== "paleostress" || list.length < 2;
}
$("inversion").onchange = () => { chosen = state.inversions[$("inversion").value]; redraw(); };

function branch(it) {
  const tick = (label, change) => { const c = el("input", { type: "checkbox", ariaLabel: label }); c.onchange = () => edit(...change(c.checked)); return c; };
  const remove = el("button", { textContent: "×", title: t("remove"), ariaLabel: `${t("remove")} ${it.name}` });
  remove.onclick = () => edit("remove_item", it.uid);
  const layers = el("div", { className: "layers", hidden: folded.has(it.uid) }, ...it.layers.map((l) => {
    const name = el("button", { type: "button", className: "name", textContent: l.label });
    name.onclick = () => (isStyled(it, l) ? closeStyle() : openStyle(it.uid, l.index));
    return el("div", { className: "row" }, tick(l.label, (on) => ["set_layer", it.uid, l.index, on]), name, ...(l.kind === "slope" ? [dropSlope(it, l)] : []));
  }));
  if (it.kind === "planes") layers.append(el("button", { type: "button", className: "add", textContent: t("addslope"), onclick: () => addSlope(it.uid) }));
  const fold = el("button", { type: "button", className: "fold", textContent: "▸", ariaLabel: t("layers", { n: it.name }), ariaExpanded: String(!layers.hidden) });
  fold.onclick = () => { folded.has(it.uid) ? folded.delete(it.uid) : folded.add(it.uid); foldTree(); };
  return el("li", {}, el("div", { className: "head" }, fold, tick(it.name, (on) => ["set_item", it.uid, on]), el("b", { textContent: `${it.name} (${it.n})` }), remove), layers);
}

const dropSlope = (it, l) => el("button", { type: "button", className: "drop", textContent: "×", title: t("removelayer"), ariaLabel: `${t("removelayer")}: ${it.name}`,
  onclick: () => { if (styled?.uid === it.uid) closeStyle(); edit("remove_slope", it.uid, l.index); } });
async function addSlope(uid) { // with the usual values, to be changed in its form
  if (plot !== "stereonet") document.querySelector("[data-plot=stereonet]").click();
  if (await edit("add_slope", uid)) openStyle(uid, state.items.find((it) => it.uid === uid).layers.at(-1).index);
}

function foldTree() {
  state.items.forEach((it, i) => {
    const li = $("items").children[i];
    li.querySelector(".layers").hidden = folded.has(it.uid);
    li.querySelector(".fold").ariaExpanded = String(!folded.has(it.uid));
  });
  foldButton();
}
const allFolded = () => state.items.every((it) => folded.has(it.uid));
function foldButton() { $("fold").hidden = state.items.length < 2; $("fold").textContent = t(allFolded() ? "unfold" : "fold"); }
$("fold").onclick = () => { allFolded() ? folded.clear() : state.items.forEach((it) => folded.add(it.uid)); foldTree(); };

// ------------------------------------------------------------------ layer style
const inRange = (c) => c.value !== "" && !c.validity.badInput && !c.validity.rangeUnderflow && !c.validity.rangeOverflow;

function closeStyle() { styled = null; $("style").hidden = true; $("style-form").replaceChildren(); all("#items .row .name").forEach((b) => { b.ariaPressed = "false"; }); }
$("style-close").onclick = closeStyle;

async function openStyle(uid, index) {
  try {
    const form = await python("get_style", uid, index);
    styled = { uid, index };
    const inversion = state.inversions.find((x) => x.uid === uid && x.index === index);
    const other = inversion && !isChosen(inversion);
    if (inversion) chosen = inversion;
    $("style-title").textContent = [form.label, form.item].filter(Boolean).join(" — ");
    $("style-form").replaceChildren(...form.options.map((o) => control(uid, index, o)));
    $("style").hidden = false;
    $("style").scrollTop = 0;
    show(state);
    if (other && plot === "paleostress") await redraw();
  } catch (e) { status(e.message, true); }
}

function control(uid, index, o) {
  let c, read = () => c.value, last = o.value;
  if (o.widget === "choice") { c = el("select", {}, ...o.choices.map((x, i) => el("option", { value: i, textContent: x }))); c.title = o.choices[o.value]; read = () => Number(c.value); }
  else if (o.widget === "bool") { c = el("input", { type: "checkbox" }); read = () => c.checked; }
  else if (o.widget === "color") c = el("input", { type: "color" });
  else if (o.widget === "text") c = el("input", { type: "text" });
  else { c = el("input", { type: "number", min: o.min, max: o.max, step: o.step ?? 1 }); read = () => Number(c.value); }
  const put = (v) => { o.widget === "bool" ? (c.checked = v) : (c.value = typeof v === "number" ? Number(v.toPrecision(6)) : v); };
  put(o.value);
  c[o.widget === "color" ? "oninput" : "onchange"] = async () => {
    if (c.type === "number" && !inRange(c)) return put(last);
    const value = read(), before = last;
    last = value;
    if (o.widget === "choice") c.title = o.choices[value];
    if (!(await edit("set_style", uid, index, o.name, value))) put(last = before);
  };
  const text = el("span", { textContent: o.label });
  return o.widget === "bool" ? el("label", { className: "tick" }, c, text) : el("label", {}, text, c);
}

async function edit(name, ...args) {
  try { show(await python(name, ...args)); unsaved = true; } catch (e) { status(e.message, true); return false; }
  await redraw();
  return true;
}

// ------------------------------------------------------------------ undo
async function travel(name) { // "undo" or "redo"
  if (turning || picking || $(name).disabled) return;
  if (!(await edit(name)) || !styled) return;
  const top = $("style").scrollTop;
  await openStyle(styled.uid, styled.index); // the form shows the values put back
  $("style").scrollTop = top;
}
for (const k of ["undo", "redo"]) $(k).onclick = () => travel(k);
addEventListener("keydown", (e) => {
  const key = e.key.toLowerCase();
  if (!(e.ctrlKey || e.metaKey) || e.altKey || (key !== "z" && key !== "y") || document.querySelector("dialog[open]")) return;
  e.preventDefault();
  const field = document.activeElement;
  if (field?.matches("input")) { field.blur(); field.focus(); } // what was being typed becomes an edit, then undone
  travel(key === "y" || e.shiftKey ? "redo" : "undo");
});

// one drawing at a time; changes made meanwhile are drawn once, at the end
const page = (body) => `<!DOCTYPE html><html lang="${document.documentElement.lang}"><meta charset="utf-8"><title>OpenStereo</title><body>${body}</body></html>`;
const inversion = () => (plot === "paleostress" && chosen ? [chosen.uid, chosen.index] : []);
const narrow = matchMedia("(max-width: 760px)"); // as in style.css
$("view").open = !narrow.matches; // on a phone the plot is below: leave it closer
narrow.onchange = () => redraw();
async function redraw() {
  if (drawing) { again = true; return; }
  drawing = true;
  $("paper").classList.add("busy");
  const slow = setInterval(() => status(t("slow")), 4000);
  try {
    do {
      again = false;
      const empty = !state.items.length || (plot === "paleostress" && !chosen);
      const text = plot === "report";
      $("empty").textContent = t(state.items.length ? "noinversion" : "empty");
      $("empty").hidden = !empty; $("figure").hidden = empty || text; $("report").hidden = empty || !text;
      for (const b of all("[data-save]")) { b.disabled = empty; b.hidden = (b.dataset.save === "html") !== text; }
      if (empty) { status(t("ready")); continue; }
      status(t("working"));
      const t0 = performance.now();
      if (text) {
        $("report").srcdoc = page(await python("report")); // sandboxed: no scripts
        status(t("ready"));
        continue;
      }
      const kind = plot === "3d" ? "png" : "svg"; // (as an SVG, a density on the sphere is slow to show)
      const image = await python("draw", plot, kind, true, narrow.matches, ...inversion());
      const old = url;
      $("figure").src = url = URL.createObjectURL(new Blob([image], { type: kind === "png" ? "image/png" : "image/svg+xml" }));
      await $("figure").decode().catch(() => {}); // (an image replaced meanwhile)
      if (old) URL.revokeObjectURL(old);
      status(`${t("ready")} (${((performance.now() - t0) / 1000).toFixed(1)} s)`);
    } while (again);
  } catch (e) { status(e.message, true); } finally { clearInterval(slow); drawing = false; $("paper").classList.remove("busy"); }
}

// ------------------------------------------------------------------ rotation
// While a pointer is down Python redraws only what moves, as pixels, on a canvas
// laid over the figure; on release the figure itself is drawn again.
const figure = $("figure"), moving = $("moving"), fingers = new Map();
let turning = null; // {ready, kind, first, from, to, done}
const turns = () => plot === "3d" || ($("rotate").ariaPressed === "true" && plot === "stereonet");
function tools() {
  $("rotate").hidden = plot !== "stereonet";
  inversions();
  $("unrotate").hidden = plot !== "stereonet";
  for (const k of ["camera", "options3d"]) $(k).hidden = plot !== "3d";
  if (styled?.uid === VIEW3D && plot !== "3d") closeStyle();
  figure.classList.toggle("turns", turns());
  $("select").hidden = plot !== "stereonet";
  figure.classList.toggle("picks", picks());
  selectBar();
}
function press(name) { // Select and Rotate: one at a time, or none
  for (const k of ["select", "rotate"]) $(k).ariaPressed = String(k === name && $(k).ariaPressed !== "true");
  tools();
  status(turns() ? t("howto") : picks() ? howSelect() : t("ready"));
}
$("options3d").onclick = () => (styled?.uid === VIEW3D ? closeStyle() : openStyle(VIEW3D, 0));
$("camera").onchange = () => { choose("set_camera", $("camera").value); $("camera").value = ""; };
let zoom = 1;
figure.addEventListener("wheel", (e) => {
  if (plot !== "3d" || e.ctrlKey) return; // (Ctrl+wheel zooms the page)
  e.preventDefault();
  const waiting = zoom !== 1;
  zoom *= e.deltaY < 0 ? 1.1 : 1 / 1.1;
  if (!waiting) setTimeout(() => { const factor = zoom; zoom = 1; if (!turning) choose("zoom_camera", factor); }, 80);
}, { passive: false });
$("rotate").onclick = () => press("rotate");
$("select").onclick = () => press("select");
function shown() { // where the figure is inside its element (object-fit: contain)
  const pad = parseFloat(getComputedStyle(figure).paddingLeft), w = figure.clientWidth - 2 * pad, h = figure.clientHeight - 2 * pad;
  const k = Math.min(w / figure.naturalWidth, h / figure.naturalHeight);
  return { left: figure.offsetLeft + pad + (w - k * figure.naturalWidth) / 2, top: figure.offsetTop + pad + (h - k * figure.naturalHeight) / 2, width: k * figure.naturalWidth };
}
function hold(shift) { // a new movement begins: another number of fingers, or the first
  const p = [...fingers.values()];
  turning.kind = p.length > 1 ? "twist" : shift ? "spin" : "move";
  turning.first = true;
  turning.from = turning.to = point(p);
}
function point(p) { // in widths of the figure, from its upper left corner; for two fingers, from one to the other
  const box = $("paper").getBoundingClientRect(), { left, top, width } = turning.place;
  return p.length > 1 ? [(p[1].x - p[0].x) / width, (p[1].y - p[0].y) / width]
    : [(p[0].x - box.left - $("paper").clientLeft - left) / width, (p[0].y - box.top - $("paper").clientTop - top) / width];
}
figure.onpointerdown = (e) => {
  if (picks()) return pick(e);
  if (!turns() || e.button || fingers.size > 1 || (!turning && drawing) || turning?.done) return;
  e.preventDefault();
  figure.setPointerCapture(e.pointerId);
  fingers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  const start = !turning;
  if (start) turning = { place: shown() };
  hold(e.shiftKey);
  if (start) turn(turning);
};
figure.onpointermove = (e) => {
  if (!fingers.has(e.pointerId) || !turning) return;
  fingers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  turning.to = point([...fingers.values()]);
  turning.wake?.();
};
figure.onpointerup = figure.onpointercancel = (e) => {
  if (!fingers.delete(e.pointerId) || !turning) return;
  if (fingers.size) { hold(false); } else { turning.done = true; turning.wake?.(); }
};
figure.oncontextmenu = (e) => { if ((turns() || picks()) && e.pointerType !== "mouse") e.preventDefault(); };
async function turn(now) {
  let size = null, drawn = null, turned = false;
  try {
    for (;;) {
      const { kind, first, from, to } = now;
      if (to === drawn || (first && Math.hypot(to[0] - from[0], to[1] - from[1]) < 0.004)) { // nothing new, or only a click
        if (now.done) break;
        await new Promise((go) => { now.wake = go; });
        continue;
      }
      if (!size) {
        const scale = Math.min(devicePixelRatio, 900 / now.place.width);
        size = await python("drag_start", narrow.matches, Math.round(now.place.width * scale), plot);
        Object.assign(moving, size);
        Object.assign(moving.style, { left: `${now.place.left}px`, top: `${now.place.top}px`, width: `${now.place.width}px` });
      }
      drawn = to;
      if (now.first && now.from === from) now.first = false;
      const pixels = await python("drag_to", kind, first, ...from, ...to);
      moving.getContext("2d").putImageData(new ImageData(new Uint8ClampedArray(pixels.buffer), size.width, size.height), 0, 0);
      moving.hidden = false;
      turned = true;
    }
    if (size) { show(await python("drag_end")); if (plot !== "3d") unsaved = true; } // (the camera is not in the project)
    if (turned) await redraw();
  } catch (e) { status(e.message, true); } finally { turning = null; fingers.clear(); moving.hidden = true; }
}

// ------------------------------------------------------------------ selection
// The path is drawn here while the pointer is down; Python finds what is inside.
const picks = () => $("select").ariaPressed === "true" && plot === "stereonet";
const howSelect = () => t($("select-tool").value === "cone" ? "howcone" : "howselect");
$("select-from").onchange = () => (state.selection ? choose("select_none") : selectBar()); // one dataset at a time
$("select-tool").onchange = () => status(howSelect());
function selectBar() {
  $("selecting").hidden = !picks();
  const from = state.selectable ?? [], now = state.selection, list = $("select-from");
  const keep = now?.uid ?? Number(list.value);
  list.replaceChildren(...from.map((x) => el("option", { value: x.uid, textContent: x.name })));
  if (from.length) list.value = (from.find((x) => x.uid === keep) ?? from[0]).uid;
  list.hidden = $("select-tool").hidden = $("select-mode").hidden = !from.length;
  $("selected").textContent = !from.length ? t("noselectable") : t("selected", now ?? { n: 0, total: from.find((x) => x.uid === Number(list.value)).total });
  for (const k of ["select-new", "select-inverse", "select-none"]) $(k).disabled = !now; // (not hidden: the bar, and so the plot, keeps its size)
}
async function choose(name, ...args) { // (the selection is not part of the project: nothing to save)
  try { show(await python(name, ...args)); } catch (e) { return status(e.message, true); }
  await redraw();
}
$("select-none").onclick = () => choose("select_none");
$("select-inverse").onclick = () => choose("select_inverse");
$("select-new").onclick = () => edit("select_to_dataset");

let picking = false;
function pick(e) {
  if (e.button || picking || drawing || !state.selectable.length) return;
  e.preventDefault();
  figure.setPointerCapture(e.pointerId);
  picking = true;
  const place = shown(), box = $("paper").getBoundingClientRect(), id = e.pointerId, small = narrow.matches;
  const at = (ev) => [(ev.clientX - box.left - $("paper").clientLeft - place.left) / place.width, (ev.clientY - box.top - $("paper").clientTop - place.top) / place.width];
  const uid = Number($("select-from").value), tool = $("select-tool").value, points = [at(e)];
  const size = place.width * devicePixelRatio, pen = moving.getContext("2d");
  Object.assign(moving, { width: size, height: size * figure.naturalHeight / figure.naturalWidth });
  Object.assign(moving.style, { left: `${place.left}px`, top: `${place.top}px`, width: `${place.width}px` });
  moving.hidden = false;
  const draw = (lines, close) => {
    pen.clearRect(0, 0, moving.width, moving.height);
    pen.strokeStyle = "#e6550d";
    pen.lineWidth = 1.5 * devicePixelRatio;
    pen.fillStyle = "#e6550d22";
    for (const line of lines) {
      pen.beginPath();
      for (const [x, y] of line) pen.lineTo(x * size, y * size);
      if (close) pen.fill();
      pen.stroke();
    }
  };
  const moved = () => points.some(([x, y]) => Math.hypot(x - points[0][0], y - points[0][1]) > 0.004);
  let asking = false;
  const outline = async () => { // one question at a time, always about the last point
    if (asking) return;
    asking = true;
    try {
      for (let asked = null; picking && asked !== points.at(-1);) {
        asked = points.at(-1);
        const cone = await python("cone_outline", ...points[0], ...asked, small);
        if (!picking) break;
        draw(cone.lines, false);
        status(t("angle", { a: cone.angle.toFixed(1) }));
      }
    } catch (error) { status(error.message, true); } finally { asking = false; }
  };
  const end = () => { picking = false; moving.hidden = true; stop.abort(); };
  const stop = new AbortController(), on = (type, f) => figure.addEventListener(type, (ev) => { if (ev.pointerId === id) f(ev); }, { signal: stop.signal });
  on("pointermove", (ev) => {
    points.push(at(ev));
    if (!moved()) return;
    tool === "cone" ? outline() : draw([points], true);
  });
  on("pointercancel", end);
  on("pointerup", (ev) => {
    const mode = ev.shiftKey ? "add" : ev.ctrlKey || ev.metaKey ? "remove" : $("select-mode").value;
    const drawn = moved();
    if (drawn && tool === "cone") points.push(at(ev));
    end();
    if (drawn && tool === "lasso" && points.length < 3) return;
    choose("select", uid, drawn ? tool : "point", JSON.stringify(drawn ? points : points.slice(0, 1)), mode, small, ev.pointerType === "mouse" ? 0.03 : 0.07);
  });
}

// ------------------------------------------------------------------ import
async function offer(buffer, name) {
  try {
    const info = await python("open_table", buffer, name);
    types = info.types;
    $("name").value = name.replace(/\.[^.]+$/, "");
    $("type").replaceChildren(...types.map((x) => el("option", { value: x.key, textContent: x.label })));
    $("type").value = info.guess.kind;
    const fields = (chosen) => $("fields").replaceChildren(...types.find((x) => x.key === $("type").value).fields.map((f, i) => {
      const s = el("select", {}, ...info.columns.map((c, j) => el("option", { value: j, textContent: c })));
      s.value = Math.min(chosen[i] ?? i, info.columns.length - 1);
      return el("label", {}, el("span", { textContent: f }), s);
    }));
    fields(info.guess.columns);
    $("type").onchange = () => fields([]);
    $("preview").replaceChildren(el("tr", {}, ...info.columns.map((c) => el("th", { textContent: c }))),
      ...info.rows.map((r) => el("tr", {}, ...r.map((c) => el("td", { textContent: c })))));
    $("total").textContent = t("rows", { n: info.total });
    $("import-error").textContent = "";
    $("import-dialog").showModal();
  } catch (e) { status(`${name}: ${e.message}`, true); }
}
$("import").onclick = async () => {
  const columns = [...$("fields").querySelectorAll("select")].map((s) => Number(s.value));
  try {
    const next = await python("import_table", $("type").value, JSON.stringify(columns), $("name").value.trim());
    $("import-dialog").close();
    unsaved = true;
    show(next);
    await redraw();
    if (next.left_out) status(t("left", { n: next.left_out }));
  } catch (e) { $("import-error").textContent = e.message; }
};
let projectName = "openstereo";
async function openProject(f) {
  if (state.items.length && !confirm(t("replace"))) return;
  try {
    const next = await python("open_project", await f.arrayBuffer());
    projectName = f.name.replace(/\.osproj$/i, "");
    unsaved = false;
    folded.clear();
    closeStyle();
    treeKey = "";
    show(next);
    await redraw();
    if (next.not_shown.length) status(t("notshown", { n: next.not_shown.join(", ") }));
  } catch (e) { status(`${f.name}: ${e.message.replace(/^project\.osproj:? /, "")}`, true); }
}
const openFile = async (f) => f && (/\.osproj$/i.test(f.name) ? openProject(f) : isOs2(f) ? openOs2(f) : offer(await f.arrayBuffer(), f.name));

// Projects of OpenStereo 2. Most only point to their data files, which a page
// cannot look for: the user chooses them, or drops them with the project.
const isOs2 = (f) => /\.openstereo$/i.test(f.name);
let os2Name = "", os2Source = null; // the source a file is being chosen for (null: by file name)
async function openOs2(f, others = []) {
  try {
    let found = await python("open_os2", await f.arrayBuffer(), f.name);
    for (const x of others) found = await python("os2_file", await x.arrayBuffer(), x.name);
    os2Name = f.name.replace(/\.openstereo$/i, "");
    $("os2-into").hidden = !state.items.length;
    $("os2-mode").value = "replace";
    os2List(found.missing);
    found.missing.length || state.items.length ? $("os2-dialog").showModal() : await importOs2();
  } catch (e) { status(`${f.name}: ${e.message}`, true); }
}
function os2List(missing) {
  $("os2-files").hidden = !missing.length;
  $("os2-missing").replaceChildren(...missing.map((m) => el("li", {}, el("span", { textContent: t("usedby", { n: m.name, items: m.items.join(", ") }), title: m.path }),
    el("button", { type: "button", textContent: t("choose"), onclick: () => { os2Source = m.path; $("os2-file").multiple = false; $("os2-file").click(); } }))));
}
$("os2-choose").onclick = () => { os2Source = null; $("os2-file").multiple = true; $("os2-file").click(); };
$("os2-file").onchange = async () => {
  const files = [...$("os2-file").files], source = os2Source;
  $("os2-file").value = "";
  for (const x of files) os2List((await python("os2_file", await x.arrayBuffer(), x.name, ...(source ? [source] : []))).missing);
};
$("os2-import").onclick = () => { $("os2-dialog").close(); importOs2(); };
async function importOs2() {
  const add = state.items.length > 0 && $("os2-mode").value === "add";
  try {
    const next = await python("import_os2", add);
    if (next.imported) {
      if (!add) { projectName = os2Name; folded.clear(); closeStyle(); treeKey = ""; }
      unsaved = true;
      show(next);
      await redraw();
      status(t("imported", { n: next.imported }));
    }
    if (next.report) { $("report-text").textContent = next.report; $("report-dialog").showModal(); }
  } catch (e) { status(e.message, true); }
}
// Save a file under a name the user chooses. Chrome and Edge let a page open the
// system's save dialog; elsewhere the page asks for the name and the browser
// saves the file as a download. ``make`` gives the content, once the name is
// known. Returns the name without its extension, or null if cancelled.
async function saveAs(title, name, ext, type, make) {
  const bare = (x) => x.trim().replace(new RegExp(`\\.${ext}$`, "i"), "");
  if (window.showSaveFilePicker) {
    let file;
    try {
      file = await showSaveFilePicker({ suggestedName: `${name}.${ext}`, types: [{ description: ext.toUpperCase(), accept: { [type]: [`.${ext}`] } }] });
    } catch (e) { if (e.name === "AbortError") return null; throw e; } // AbortError: cancelled
    const data = await make();
    const out = await file.createWritable();
    await out.write(data);
    await out.close();
    return bare(file.name);
  }
  const dialog = $("save-dialog"), field = $("save-name");
  $("save-title").textContent = title;
  field.value = `${name}.${ext}`;
  dialog.returnValue = "";
  dialog.showModal();
  field.setSelectionRange(0, name.length);
  await new Promise((done) => { dialog.onclose = done; });
  const chosen = bare(field.value);
  if (dialog.returnValue !== "ok" || !chosen) return null;
  download(await make(), type, `${chosen}.${ext}`);
  return chosen;
}
$("save-cancel").onclick = () => $("save-dialog").close();

$("save-project").onclick = async () => {
  try {
    const name = await saveAs(t("saveproject"), projectName, "osproj", "application/json", () => python("save_project"));
    if (name === null) return;
    projectName = name;
    unsaved = false;
    status(t("savedas", { n: `${name}.osproj` }));
  } catch (e) { status(e.message, true); }
};
$("open-project").onclick = () => $("project-file").click();
$("project-file").onchange = async () => { const f = $("project-file").files[0]; if (f) await openFile(f); $("project-file").value = ""; };
$("unrotate").ariaLabel = $("unrotate").title = t("unrotate");
$("unrotate").onclick = () => edit("reset_rotation");
addEventListener("beforeunload", (e) => { if (unsaved && state.items.length) e.preventDefault(); });
function download(data, type, name) {
  const href = URL.createObjectURL(new Blob([data], { type }));
  el("a", { href, download: name }).click();
  setTimeout(() => URL.revokeObjectURL(href), 10000);
}
$("open").onclick = () => $("file").click();
$("file").onchange = async () => { await openFile($("file").files[0]); $("file").value = ""; };
$("drop").ondragover = (e) => { e.preventDefault(); $("drop").classList.add("over"); };
$("drop").ondragleave = () => $("drop").classList.remove("over");
$("drop").ondrop = (e) => { e.preventDefault(); $("drop").classList.remove("over"); if ($("open").disabled) return; const files = [...e.dataTransfer.files], old = files.find(isOs2); old ? openOs2(old, files.filter((f) => f !== old)) : openFile(files[0]); };
$("paste").onclick = () => { $("text").value = ""; $("paste-dialog").returnValue = ""; $("paste-dialog").showModal(); };
$("paste-dialog").onclose = () => { if ($("paste-dialog").returnValue === "ok") offer(new TextEncoder().encode($("text").value).buffer, t("pasted")); };
$("sample").onchange = async () => {
  const name = $("sample").value;
  $("sample").value = "";
  try {
    const r = await fetch(`samples/${name}`);
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    await offer(await r.arrayBuffer(), name);
  } catch (e) { status(`${name}: ${e.message}`, true); }
};

// ------------------------------------------------------------------ controls
for (const c of all("[data-view]")) c.onchange = () => {
  if (c.type === "number" && !inRange(c)) { c.value = state.view[c.dataset.view]; return; }
  edit("set_view", c.dataset.view, c.type === "checkbox" ? c.checked : c.type === "number" ? Number(c.value) : c.value);
};
for (const b of all("[data-plot]")) b.onclick = () => { plot = b.dataset.plot; for (const x of all("[data-plot]")) x.ariaPressed = String(x === b); tools(); redraw().then(() => { if (plot === "3d" && state.items.length) status(t("how3d")); }); };
const figureNames = {}; // the last name given to each plot
for (const b of all("[data-save]")) b.onclick = async () => {
  const kind = b.dataset.save, type = { svg: "image/svg+xml", pdf: "application/pdf", png: "image/png", html: "text/html" }[kind];
  const what = plot, target = inversion(); // (they may change while the file is made)
  try {
    const name = await saveAs(`${t("export")} ${kind.toUpperCase()}`, figureNames[what] ?? `${projectName}-${what}`, kind, type, async () => {
      status(t("working"));
      return kind === "html" ? page(await python("report")) : python("draw", what, kind, false, false, ...target);
    });
    if (name === null) return;
    figureNames[what] = name;
    status(t("savedas", { n: `${name}.${kind}` }));
  } catch (e) { status(e.message, true); }
};
$("language").value = lang;
for (const [id, key] of [["select-from", "selectfrom"], ["select-tool", "selecttool"], ["select-mode", "selectmode"]]) $(id).ariaLabel = $(id).title = t(key);
$("style-close").ariaLabel = $("style-close").title = t("close");
$("language").onchange = () => { if (!state.items.length || !unsaved || confirm(lang === "en" ? "Reload in the other language? Data not saved in a project will be lost." : "Recarregar no outro idioma? O que não foi salvo em projeto será perdido.")) { unsaved = false; location.search = `?lang=${$("language").value}`; } else $("language").value = lang; };
document.documentElement.lang = lang.replace("_", "-");
for (const e of all("[data-t]")) e.textContent = t(e.dataset.t);
$("sample").replaceChildren(el("option", { value: "", textContent: t("sample") }), ...SAMPLES.map((s) => el("option", { value: s, textContent: s })));

const needPython = () => all("aside button, aside select, aside input, nav button");
for (const c of needPython()) c.disabled = true;
try {
  const t0 = performance.now();
  const first = await python("start", lang);
  for (const c of needPython()) c.disabled = false;
  document.title = `OpenStereo Web ${first.version}`;
  $("report").title = t("report");
  $("inversion").ariaLabel = $("inversion").title = t("inversion");
  show(first);
  await redraw();
  status(`${t("ready")} — OpenStereo ${first.version} (${((performance.now() - t0) / 1000).toFixed(1)} s)`);
  document.body.dataset.ready = "1";
} catch (e) { status(t("failed", { e: e.message }), true); }
