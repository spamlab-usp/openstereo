"""What the page calls, run by Pyodide in a web worker. It uses OpenStereo's
own modules as they are (nothing scientific is written here) and exchanges
JSON text with worker.js. Errors are raised: the page shows them."""
import importlib
import io
import json
import time
from dataclasses import fields, replace
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib.backends.backend_agg import FigureCanvasAgg  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.path import Path as MplPath  # noqa: E402
from matplotlib.transforms import Bbox  # noqa: E402

from openstereo import __version__, i18n, registry  # noqa: E402
from openstereo.core.geometry import project_polylines, small_circle_points  # noqa: E402
from openstereo.core.io import read_table  # noqa: E402
from openstereo.core.orientation import angle_between_axes, normalize  # noqa: E402
from openstereo.core.paleostress import bootstrap_or_error  # noqa: E402
from openstereo.core.projection import rotation_between, rotation_matrix  # noqa: E402
from openstereo.history import MERGE_SECONDS, UNDO_LIMIT, ProjectState, describe, mergeable  # noqa: E402
from openstereo.i18n import _  # noqa: E402
from openstereo.importers import FAULT_KINDS, IMPORT_TYPES, ImportSpec, build_dataset, guess_spec  # noqa: E402
from openstereo.importers import rejected_faults  # noqa: E402
from openstereo.plugin_loader import load_plugins  # noqa: E402
from openstereo.plotting.blit import BlitDrag  # noqa: E402
from openstereo.plotting.fabric import FabricRenderer  # noqa: E402
from openstereo.plotting.paleostress_plot import PaleostressRenderer, paleostress_targets  # noqa: E402
from openstereo.plotting.rose import RoseRenderer  # noqa: E402
from openstereo.plotting.stereonet import StereonetRenderer, view_from_settings  # noqa: E402
from openstereo.plotting.view3d import Sphere3DRenderer  # noqa: E402
from openstereo.project import Layer, Project, ViewSettings  # noqa: E402
from openstereo.report import project_report  # noqa: E402

PLOTS = {"stereonet": StereonetRenderer, "rose": RoseRenderer, "fabric": FabricRenderer,
         "paleostress": PaleostressRenderer, "3d": Sphere3DRenderer}
# Every figure has the same size, and the net the same place in it, whatever the
# legend says: the legend is wrapped, and then shrunk, to fit the column beside it.
SIZE = (10.5, 7.0)  # inches
NET = (0.35, 0.35, 6.3, 6.3)  # left, bottom, width, height (inches); the margin holds the SHmax arrows
LEGEND_GAP, LEGEND_MARGIN = 0.35, 0.1  # inches, from the plot and from the edge of the figure
LEGEND_MIN_PT = 4.0
# On a narrow screen (a phone) the figure is upright, with the legend below the plot.
NARROW_SIZE = (4.4, 6.6)
NARROW_NET = (0.35, 2.55, 3.7, 3.7)
NET_LIMIT = 1.08  # the net (radius 1) in its axes, as StereonetRenderer.setup_axes makes them
NARROW_BAR = (0.3, 0.3, 0.13, 1.8)
NARROW_ROSE = (0.55, 2.85, 3.3, 3.3)
NARROW_QUADRANT = (2.85, 1.0, 1.2, 1.2)
NARROW_FABRIC = ((0.3, 3.45, 3.8, 2.9), (0.75, 0.5, 2.5, 2.5))
NARROW_PALEO_SIZE = (4.4, 6.9)
NARROW_PALEO = (1.9, 1.2, 1.2)  # heights: Mohr (or the counting deviation) and the plots below it
NARROW_PALEO_PT = 9.5  # the largest at which the table of the right dihedra fits
SPHERE = (0.0, 0.0, 7.0, 7.0)  # the 3-D view, with the legend beside it
NARROW_SPHERE = (0.0, 2.2, 4.4, 4.4)
ZOOM = (0.3, 5.0)  # the limits of Sphere3DRenderer.set_wheel_zoom
CAMERAS = {"top": (90.0, -90.0), "oblique": (28.0, -60.0), "south": (0.0, -90.0), "east": (0.0, 0.0)}
VIEW = ("projection", "hemisphere", "grid", "legend", "font_size", "primitive_width")
PREVIEW_ROWS = 8
# The desktop program computes the paleostress bootstrap in another process; here
# it is part of the drawing and cannot be stopped, so its size is limited.
# Measured in WebAssembly with 38 faults: 1.4 s a replicate for Mostafa, 2-31 ms for the others.
MAX_BOOT = 1000
MAX_BOOT_SLOW = {"mostafa": 50}
SLOW = {"en": "slow in the browser", "pt_BR": "lento no navegador"}
SCREEN_DPI = 200  # of the 3-D view, shown as pixels: a density on the sphere has thousands of pieces
VIEW3D = {"en": "3-D view", "pt_BR": "Vista 3-D"}
TOO_MANY = {"en": "more than {n} replicates with this method: use the desktop program",
            "pt_BR": "mais de {n} réplicas com este método: use o programa no computador"}

project = Project()
camera = {"angles": CAMERAS["oblique"], "zoom": 1.0}  # of the 3-D view: elevation and azimuth; not part of the project
drag = {}  # the rotation in progress
selection = {}  # {uid: rows}, of one dataset at a time
os2 = {}  # the OpenStereo 2 project being imported: {"project": LegacyProject, "files", "missing"}
pending = {}  # the table being imported: {"table": Table, "name": str}


class History:
    """Undo and redo, by states of the project, as in the desktop program."""

    def __init__(self):
        self.now = ProjectState(project)
        self.done, self.undone = [], []  # steps: {before, after, parts, when}

    def record(self):
        """Keep what changed since the last state, if anything, as a step."""
        if ProjectState.key_of(project) == self.now.key:
            return
        new, when = ProjectState(project), time.monotonic()
        parts = new.changed_parts(self.now)
        last = self.done[-1] if self.done and not self.undone else None
        if last and when - last["when"] <= MERGE_SECONDS and mergeable(last["parts"], parts):
            last.update(after=new, when=when)
        else:
            self.done.append({"before": self.now, "after": new, "parts": parts, "when": when})
            del self.done[:-UNDO_LIMIT]
        self.undone.clear()
        self.now = new

    def move(self, back):
        source, target, side = (self.done, self.undone, "before") if back else (self.undone, self.done, "after")
        if source:
            step = source.pop()
            target.append(step)
            self.now = step[side]
            self.now.apply(project)
            step["when"] = -np.inf  # a later edit is a step of its own

    def texts(self):
        """What the next undo and redo would change (None: nothing)."""
        return {name: describe(steps[-1]["before"], steps[-1]["after"]) if steps else None
                for name, steps in (("undo", self.done), ("redo", self.undone))}


history = History()


def undo():
    history.move(back=True)
    return json.dumps(_state())


def redo():
    history.move(back=False)
    return json.dumps(_state())


def start(language):
    load_plugins()  # those packed by build.py
    i18n.install(language)
    return json.dumps({"version": __version__, **_state()})


def _changed():
    """The state after an edit, which becomes a step of the history."""
    history.record()
    return _state()


def _selectable():
    """The datasets that can be selected from: those seen on the net."""
    return [it for it in project.items if it.visible and it.selection_vectors() is not None
            and any(lyr.visible and lyr.target == "stereonet" for lyr in it.layers)]


def _selected():
    """(item, rows) of the selection, or None. What is no longer on the net is
    forgotten: a subset of what cannot be seen would be a surprise."""
    for it in _selectable():
        if it.uid in selection:
            return it, selection[it.uid]
    selection.clear()
    return None


def _select(item, rows):
    selection.clear()
    if len(rows):
        selection[item.uid] = np.asarray(rows, int)
    return json.dumps(_state())


def _state():
    found = _selected()
    return {
        "selectable": [{"uid": it.uid, "name": it.name, "total": len(it.data)} for it in _selectable()],
        "selection": found and {"uid": found[0].uid, "n": len(found[1]), "total": len(found[0].data)},
        **history.texts(),
        "items": [{"uid": it.uid, "name": it.name, "kind": it.kind, "n": len(it.data), "visible": it.visible,
                   "layers": [{"index": i, "kind": lyr.kind, "label": lyr.display_label, "visible": lyr.visible}
                              for i, lyr in enumerate(it.layers) if lyr.target in PLOTS]}
                  for it in project.items],
        "inversions": [{"uid": it.uid, "index": next(i for i, x in enumerate(it.layers) if x is lyr),
                        "label": f"{it.name} — {lyr.display_label}"} for it, lyr in paleostress_targets(project)],
        "view": {k: getattr(project.view, k) for k in VIEW},
        "rotated": project.view.rotation != ViewSettings().rotation,
    }


def open_table(path, name):
    """Read a table and guess what it holds; nothing enters the project yet."""
    table = read_table(path)
    spec = guess_spec(table)
    pending.update(table=replace(table, source=name), name=name)
    return json.dumps({
        "columns": table.column_names(), "rows": table.rows[:PREVIEW_ROWS], "total": len(table.rows),
        "types": [{"key": t.key, "label": _(t.label), "fields": [_(f) for f in t.fields]}
                  for t in IMPORT_TYPES.values()],
        "guess": spec.to_dict(),
    })


def import_table(kind, columns_json, name):
    table, guess = pending["table"], guess_spec(pending["table"])
    spec = ImportSpec(kind, json.loads(columns_json),
                      guess.max_misfit if kind in FAULT_KINDS and guess.kind in FAULT_KINDS else None)
    data = build_dataset(table, spec)
    left_out = len(rejected_faults(table, spec)) if kind in FAULT_KINDS else 0
    project.add(name or pending["name"], data, source={"path": pending["name"], "spec": spec.to_dict()})
    pending.clear()
    return json.dumps({"left_out": left_out, **_changed()})


def set_layer(uid, index, visible):
    project.find(uid).layers[index].visible = bool(visible)
    return json.dumps(_changed())


def _options(layer):
    """The editable fields of a layer's style, from the metadata the desktop
    program builds its Properties panel from."""
    return [f for f in fields(layer.style)
            if f.metadata.get("widget")]


class _View3D:
    """The settings of the 3-D view, in the place of a layer: uid 0."""
    kind, name = "view3d", ""

    def __init__(self):
        self.style, self.display_label = project.view3d, VIEW3D[i18n.current_language()]


def _styled(uid, index):
    """The dataset and layer whose style is asked for."""
    if uid == 0:
        return _View3D(), _View3D()
    item = project.find(uid)
    return item, item.layers[index]


def get_style(uid, index):
    """The form of a layer's style. A choice is given as its place in the list."""
    item, layer = _styled(uid, index)
    out = []
    for f in _options(layer):
        m, value = f.metadata, getattr(layer.style, f.name)
        rec = {"name": f.name, "label": _(m["label"]), "widget": m["widget"], "value": value}
        if "choices" in m:
            rec.update(widget="choice", value=list(m["choices"]).index(value),
                       choices=[_(str(c)) for c in m["choices"].values()])
        if layer.kind == "paleostress" and f.name == "method":
            note = SLOW[i18n.current_language()]
            rec["choices"] = [f"{c} ({note})" if k in MAX_BOOT_SLOW else c for k, c in zip(m["choices"], rec["choices"])]
        rec.update({k: m[k] for k in ("min", "max", "step") if k in m})
        if f.name == "n_boot":
            rec["max"] = MAX_BOOT
        out.append(rec)
    return json.dumps({"uid": uid, "index": index, "item": item.name, "label": layer.display_label, "options": out})


def set_style(uid, index, name, value):
    _item, layer = _styled(uid, index)
    m = {f.name: f.metadata for f in _options(layer)}[name]
    if "choices" in m:
        value = list(m["choices"])[int(value)]
    elif m["widget"] in ("float", "int"):
        value = {"float": float, "int": int}[m["widget"]](value)
        if not m.get("min", value) <= value <= m.get("max", value):
            raise ValueError(f"{_(m['label'])}: {m.get('min')} – {m.get('max')}")
    else:
        value = {"bool": bool, "color": str, "text": str}[m["widget"]](value)
    setattr(layer.style, name, value)
    return json.dumps(_changed())


def add_slope(uid):
    """Add a kinematic analysis (plugin) to a dataset of planes, as the last layer."""
    item = project.find(uid)
    if item.kind != "planes":
        raise ValueError(item.kind)
    item.layers.append(Layer("slope", registry.LAYER_TYPES["slope"].style()))
    return json.dumps(_changed())


def remove_slope(uid, index):
    layers = project.find(uid).layers
    if layers[index].kind != "slope":
        raise ValueError(layers[index].kind)
    del layers[index]
    return json.dumps(_changed())


def set_item(uid, visible):
    project.find(uid).visible = bool(visible)
    return json.dumps(_changed())


def remove_item(uid):
    project.remove(project.find(uid))
    return json.dumps(_changed())


def set_view(key, value):
    if key not in VIEW:
        raise KeyError(key)
    setattr(project.view, key, type(getattr(project.view, key))(value))
    return json.dumps(_changed())


def reset_rotation():
    project.view.rotation = ViewSettings().rotation
    return json.dumps(_changed())


def report():
    return json.dumps(project_report(project))


def save_project(path):
    project.save(path)


def open_project(path):
    """Replace the project by the one in an .osproj file (if it can be read).
    What belongs to plugins is kept and saved again, as the desktop program
    does; ``not_shown`` names it."""
    global project, history
    new = Project.load(path)
    kinds = [str(d.get("name", "?")) for d in new.unavailable]
    kinds += sorted({str(x.get("kind")) for it in new.items for x in it.unavailable_layers})
    kinds += sorted(new.unavailable_extras)
    project = new
    history = History()
    return json.dumps({"not_shown": kinds, **_state()})


def _os2_plugin(part=""):
    return importlib.import_module("openstereo_plugins.openstereo2_import" + part)


def _os2_missing():
    items, name = os2["project"].items, _os2_plugin(".legacy").stored_name
    return json.dumps({"missing": [{"path": path, "name": name(path), "items": [items[i].display_name for i in used]}
                                   for path, used in os2["missing"].items()]})


def open_os2(path):
    """Read an OpenStereo 2 project; nothing enters the project yet. Returns
    the data files it points to and does not contain."""
    old = _os2_plugin(".legacy").read_project(path)
    files, missing = _os2_plugin().locate_files(old, Path(path), ())
    os2.clear()
    os2.update(project=old, files=files, missing=missing)
    return _os2_missing()


def os2_file(path, name, stored=None):
    """A data file of that project, given by the user: for the source
    ``stored``, or for those with this file name."""
    stored_name = _os2_plugin(".legacy").stored_name
    for key in [k for k in os2["missing"] if (k == stored if stored else stored_name(k).lower() == name.lower())]:
        for i in os2["missing"].pop(key):
            os2["files"][i] = (Path(path).read_bytes(), name)
    return _os2_missing()


def import_os2(add):
    """Replace the project by the OpenStereo 2 one, or add its datasets to it."""
    global project, history
    new, result = _os2_plugin(".convert").convert(os2["project"], os2["files"])
    os2.clear()
    if new.items and add:
        project.items.extend(new.items)
        result.note(_("Project"), _("added to the current project: its view settings (projection, hemisphere, "
                                    "grid, rotation) were not applied"))
        history.record()
    elif new.items:
        project = new
        history = History()
    text = result.text() if result.notes or result.skipped or not new.items else ""
    return json.dumps({"imported": len(new.items), "report": text, **_state()})


def _compute_bootstraps(pending):
    """Compute what the renderer left pending; whether anything was computed."""
    done = False
    for item, layer in pending:
        st = layer.style
        key, args, kwargs = item.data.bootstrap_job(st.method, **st.bootstrap_kwargs())
        limit = MAX_BOOT_SLOW.get(st.method, MAX_BOOT)
        if st.n_boot > limit:  # written on the figure, as any failed bootstrap
            result = ValueError(TOO_MANY[i18n.current_language()].format(n=limit))
        else:
            result = bootstrap_or_error(args, kwargs)
        item.data.store_bootstrap(key, result)
        done = True
    return done


def _wrap(text, width, size_of):
    """Break the lines of ``text`` wider than ``width``, between words or, in a
    longer word, between characters; the pieces keep the indent of their line.
    ``size_of``: width of a string."""
    out = []
    for line in text.split("\n"):
        if size_of(line) <= width:  # as it is: spaces may align columns
            out.append(line)
            continue
        words = line.lstrip(" ")
        now = indent = " " * (len(line) - len(words))
        for word in words.split(" "):
            if now != indent and size_of(f"{now} {word}") <= width:
                now = f"{now} {word}"
                continue
            if now != indent:
                out.append(now)
            while size_of(indent + word) > width and len(word) > 1:
                k = next((k for k in range(len(word) - 1, 1, -1) if size_of(indent + word[:k]) <= width), 1)
                out.append(indent + word[:k])
                word = word[k:]
            now = indent + word
        out.append(now)
    return "\n".join(out)


def _wrap_artist(t, width, renderer):
    """Wrap the text object ``t`` to ``width`` (pixels)."""
    t.set_text(_wrap(t.get_text(), width, lambda s: renderer.get_text_width_height_descent(
        s, t.get_fontproperties(), False)[0]))


def _fit_legend(fig, ax, x0, x1, top, bottom, legend=None):
    """Keep the legend inside a box given in pixels."""
    legend = legend or ax.get_legend()
    if legend is None:
        return
    renderer = fig.canvas.get_renderer()
    # relative to the plot, so that it holds at any resolution and when the figure is trimmed
    legend.set_bbox_to_anchor(ax.transAxes.inverted().transform((x0, top)), transform=ax.transAxes)
    texts = legend.get_texts()
    labels = [t.get_text() for t in texts]
    size = texts[0].get_fontsize() - 1.0
    while True:
        for t, label in zip(texts, labels):
            t.set_fontsize(size)
            t.set_text(label)
        full = legend.get_window_extent(renderer)
        taken = full.width - max(t.get_window_extent(renderer).width for t in texts)  # the symbols
        for t in texts:
            _wrap_artist(t, x1 - x0 - taken, renderer)
        if legend.get_window_extent(renderer).height <= top - bottom or size <= LEGEND_MIN_PT:
            return
        size -= 0.5


def _place(ax, fig, rect):
    """Put an axes at (left, bottom, width, height) in inches."""
    w, h = fig.get_size_inches()
    ax.set_axes_locator(None)
    ax.set_position([rect[0] / w, rect[1] / h, rect[2] / w, rect[3] / h])
    ax.apply_aspect()


def _layout(plot, fig, r, narrow=False):
    """Fixed place for the plot; the texts beside it (below it, if ``narrow``) adapt."""
    dpi, margin = fig.dpi, LEGEND_MARGIN * fig.dpi
    renderer = fig.canvas.get_renderer()
    right, height = fig.bbox.x1 - margin, fig.bbox.height
    if plot == "stereonet":
        _place(r.ax, fig, NARROW_NET if narrow else NET)
        if r.cax is not None:
            if narrow:
                _place(r.cax, fig, NARROW_BAR)
            # the title of the colour bar, along it
            _wrap_artist(r.cax.yaxis.label, r.cax.get_window_extent(renderer).height, renderer)
        for t in r.ax.texts:  # the messages under the net
            if t.get_text() and t.get_text() == "\n".join(r.errors):
                _wrap_artist(t, right - t.get_window_extent(renderer).x0, renderer)
    if plot == "rose":
        others = [a for a in fig.axes if a is not r.ax]  # the dip quadrant
        if narrow:
            _place(r.ax, fig, NARROW_ROSE)
            for a in others:
                _place(a, fig, NARROW_QUADRANT)
        for t in fig.texts:
            if narrow:
                t.set_position((LEGEND_MARGIN / fig.get_figwidth(), LEGEND_MARGIN / fig.get_figheight()))
            _wrap_artist(t, right - t.get_window_extent(renderer).x0, renderer)
    if plot in ("stereonet", "rose"):
        box = r.ax.get_window_extent(renderer)
        beside = [a for a in fig.axes + r.ax.child_axes if a is not r.ax]
        boxes = [b for b in (a.get_tightbbox(renderer) for a in beside + fig.texts) if b is not None]
        if narrow:  # below the plot, beside the colour bar or dip quadrant, above the notes
            x0, top = margin, box.y0 - (LEGEND_GAP if plot == "stereonet" else 0.5) * dpi
            bottom = max([t.get_window_extent(renderer).y1 + margin for t in fig.texts], default=margin)
            if plot == "stereonet":
                bottom = -np.inf  # the page scrolls: draw() makes the figure longer
            if plot == "stereonet" and r.cax is not None:
                x0 = r.cax.get_tightbbox(renderer).x1 + margin
            if plot == "rose" and beside:
                right = min(a.get_tightbbox(renderer).x0 for a in beside) - margin
        else:  # beside the plot, above what is drawn there
            x0, top = box.x1 + LEGEND_GAP * dpi, box.y1
            bottom = max([b.y1 + margin for b in boxes if b.x1 > x0], default=margin)
        _fit_legend(fig, r.ax, x0, right, top, bottom)
    if plot == "fabric":
        if narrow:
            for ax, rect in zip(fig.axes, NARROW_FABRIC):
                _place(ax, fig, rect)
        for ax in fig.axes:  # names of points near the edge go to their left
            for a in ax.texts:
                if hasattr(a, "xyann") and a.get_window_extent(renderer).x1 > fig.bbox.x1:
                    a.set_ha("right")
                    a.xyann = (-a.xyann[0], a.xyann[1])


def _layout_paleostress(fig, r, narrow):
    """The program's own layout, with the texts kept inside the figure; for a
    phone, everything in one column, the texts going on below the figure."""
    renderer, margin = fig.canvas.get_renderer(), LEGEND_MARGIN * fig.dpi
    title, texts = fig._suptitle, [t for t in fig.texts if t is not fig._suptitle]
    if not fig.axes:  # only an error message
        for t in texts:
            _wrap_artist(t, fig.bbox.width - 2 * margin, renderer)
        return
    title.set_text(title.get_text().replace("n = ", "n\u00a0=\u00a0"))  # kept in one line
    _wrap_artist(title, fig.bbox.width - 2 * margin, renderer)
    if narrow:
        y = title.get_window_extent(renderer).y0 - margin
        for ax, height in zip(fig.axes, NARROW_PALEO):
            _wrap_artist(ax.yaxis.label, height * fig.dpi, renderer)
            for _round in range(3):  # the ticks, and so the room they take, change with the size
                ax.apply_aspect()
                box = ax.get_window_extent(renderer)
                # the room for what is beside the axes: ticks and label on the left, the colour bar on the right
                outer = [b for b in [ax.yaxis.get_tightbbox(renderer)] if b is not None]
                left = max([box.x0 - b.x0 for b in outer], default=0.0) + margin
                right = max([c.get_tightbbox(renderer).x1 - box.x1 for c in ax.child_axes], default=margin) + margin
                width, middle = fig.bbox.width - left - right, (fig.bbox.width + left - right) / 2
                for t in (ax.title, ax.xaxis.label):  # centred on the axes
                    _wrap_artist(t, 2 * (min(middle, fig.bbox.width - middle) - margin), renderer)
                top = y - (ax.get_tightbbox(renderer).y1 - box.y1)
                _place(ax, fig, [left / fig.dpi, top / fig.dpi - height, width / fig.dpi, height])
            y = ax.get_tightbbox(renderer).y0 - 1.5 * margin
        for t in texts:
            t.set_fontsize(min(t.get_fontsize(), NARROW_PALEO_PT))
            _wrap_artist(t, 0.95 * fig.bbox.width - 2 * margin, renderer)  # (widths vary a little with the resolution)
            t.set_verticalalignment("top")
            t.set_position((margin / fig.bbox.width, y / fig.bbox.height))
            y = t.get_window_extent(renderer).y0 - margin
        return
    for t in texts:
        _wrap_artist(t, 0.95 * fig.bbox.width / len(texts) - 3 * margin, renderer)
    if len(texts) == 2:
        texts[1].set_x(0.5)  # where it goes if the first leaves room (it was wider before wrapping)
    r._fit(fig.axes[0], fig.axes[1:], texts, project.view.font_size)


def _layout_3d(fig, r, narrow):
    """The sphere in a square, the legend beside it (below it, if ``narrow``)."""
    renderer, margin = fig.canvas.get_renderer(), LEGEND_MARGIN * fig.dpi
    left, bottom, side, _side = NARROW_SPHERE if narrow else SPHERE
    w, h = fig.get_size_inches()
    box = r.ax.get_position(original=True)  # the renderer shifts a hemisphere a little, to centre it
    r.ax.set_position([left / w, (bottom + box.y0 * side) / h, side / w, box.height * side / h])
    for t in fig.texts:  # errors
        _wrap_artist(t, fig.bbox.width - 2 * margin, renderer)
    for legend in list(fig.legends):
        if not project.view.legend:
            legend.remove()
        elif narrow:
            _fit_legend(fig, r.ax, margin, fig.bbox.width - margin, bottom * fig.dpi, -np.inf, legend)
        else:
            _fit_legend(fig, r.ax, side * fig.dpi, fig.bbox.width - margin, fig.bbox.height - 2 * margin, margin, legend)


def _inversion(uid, index):
    return next(((it, lyr) for it, lyr in paleostress_targets(project)
                 if it.uid == uid and lyr is it.layers[index]), None)


def _figure(plot, narrow, dpi, target=()):
    """``target``: for "paleostress", the dataset's uid and the layer's index."""
    size = (NARROW_PALEO_SIZE if plot == "paleostress" else NARROW_SIZE) if narrow else SIZE
    fig = Figure(figsize=size, dpi=dpi, facecolor="white")
    FigureCanvasAgg(fig)  # measures the texts
    r = PLOTS[plot](fig)
    _selected()  # forgets a selection that is no longer seen
    args = {"paleostress": lambda: (project, _inversion(*target)),
            "stereonet": lambda: (project, selection), "3d": lambda: (project, selection)}.get(plot, lambda: (project,))()
    if plot == "3d":
        r.camera, r.zoom = (*camera["angles"], 0.0), camera["zoom"]
    r.draw(*args)
    if _compute_bootstraps(getattr(r, "pending_bootstrap", ())):
        r.draw(*args)
    if plot == "paleostress":
        _layout_paleostress(fig, r, narrow)
    elif plot == "3d":
        _layout_3d(fig, r, narrow)
    else:
        _layout(plot, fig, r, narrow)
    return fig, r


def drag_start(narrow, width, plot="stereonet"):
    """Begin rotating the net: a figure ``width`` pixels wide, redrawn by the
    fast method of the desktop program (plotting/blit.py); or the sphere, if
    the ``plot`` is "3d"."""
    if plot == "3d":
        fig, r = _figure("3d", narrow, width / (NARROW_SIZE if narrow else SIZE)[0])
        drag.update(fig=fig, r=r, narrow=narrow, start=None)
        w, h = fig.canvas.get_width_height()
        return json.dumps({"width": w, "height": h})
    fig, r = _figure("stereonet", narrow, width / (NARROW_SIZE if narrow else SIZE)[0])
    drag.update(fig=fig, ax=r.ax, blit=BlitDrag(r, fig.canvas), start=None)
    w, h = fig.canvas.get_width_height()
    return json.dumps({"width": w, "height": h})


def drag_to(kind, first, x0, y0, x1, y1):
    """Rotate from point 0 to point 1 and return the pixels (RGBA). Points are
    counted from the upper left corner, in widths of the figure. "move" takes one point of the sphere to the other and
    "spin" turns about the view axis; "twist" does this by the change of
    direction of a line (two fingers). ``first``: a new movement begins."""
    if "r" in drag:
        return _drag_3d(kind, first, x0, y0, x1, y1)
    if first:
        drag["start"] = np.asarray(project.view.rotation, float)
    view, ax, width = view_from_settings(project.view), drag["ax"], drag["fig"].bbox.width
    sign = -1.0 if view.hemisphere == "upper" else 1.0

    def plot(x, y):
        return sign * ax.transData.inverted().transform((x * width, drag["fig"].bbox.height - y * width))

    if kind == "move":
        ends = []
        for p in (plot(x0, y0), plot(x1, y1)):
            p = p / max(1.0, np.hypot(*p))  # outside the net: the nearest point of its edge
            ends.append(normalize(view.proj.inverse(*p)))
        turn = rotation_between(*ends)
    elif kind in ("spin", "twist"):
        a, b = (plot(x0, y0), plot(x1, y1)) if kind == "spin" else ((x0, -y0), (x1, -y1))
        turn = rotation_matrix(np.array([0.0, 0.0, 1.0]), np.arctan2(b[1], b[0]) - np.arctan2(a[1], a[0]))
    else:
        raise ValueError(kind)
    project.view.rotation = (turn @ drag["start"]).tolist()
    drag["blit"].frame(project.view)
    return bytes(drag["fig"].canvas.buffer_rgba())


def _drag_3d(kind, first, x0, y0, x1, y1):
    """As matplotlib turns its 3-D axes: 180 degrees for the side of the view.
    With two fingers ("twist": the line between them), zoom."""
    if first:
        drag["start"] = dict(camera)
    (elev, azim), zoom = drag["start"]["angles"], drag["start"]["zoom"]
    (w, _h), side = (NARROW_SIZE, NARROW_SPHERE[2]) if drag["narrow"] else (SIZE, SPHERE[2])
    if kind == "twist":
        camera["zoom"] = float(np.clip(zoom * np.hypot(x1, y1) / max(np.hypot(x0, y0), 1e-6), *ZOOM))
    else:
        turn = 180.0 * w / side
        camera["angles"] = (float(np.clip(elev + (y1 - y0) * turn, -90.0, 90.0)),
                            (azim - (x1 - x0) * turn + 180.0) % 360.0 - 180.0)
    fig, r = drag["fig"], drag["r"]
    if (camera["angles"][0] >= 0) != (r.camera[0] >= 0):  # the other side of the plane: stacked again
        drag["fig"], drag["r"] = fig, r = _figure("3d", drag["narrow"], fig.dpi)
    r.set_wheel_zoom(camera["zoom"])
    r.ax.view_init(*camera["angles"])
    fig.canvas.draw()
    return bytes(fig.canvas.buffer_rgba())


def set_camera(name):
    camera.update(angles=CAMERAS[name], zoom=1.0)
    return json.dumps(_state())


def zoom_camera(factor):
    camera["zoom"] = float(np.clip(camera["zoom"] * factor, *ZOOM))
    return json.dumps(_state())


def _on_net(x, y, narrow):
    """The point of the net (radius 1) at a point of the figure counted from
    its upper left corner, in widths of the figure."""
    (w, h), (left, bottom, side, _side) = (NARROW_SIZE, NARROW_NET) if narrow else (SIZE, NET)
    return (2 * ((np.asarray(x) * w - left) / side) - 1) * NET_LIMIT, \
        (2 * ((h - np.asarray(y) * w - bottom) / side) - 1) * NET_LIMIT


def _cone(view, x0, y0, x1, y1, narrow):
    """Axis and half-angle of the cone from its centre to a point of its edge."""
    ends = []
    for x, y in (_on_net(x0, y0, narrow), _on_net(x1, y1, narrow)):
        r = max(1.0, np.hypot(x, y))  # outside the net: the nearest point of its edge
        ends.append(view.unproject(x / r, y / r))
    return ends[0], float(angle_between_axes(*ends))


def cone_outline(x0, y0, x1, y1, narrow):
    """The cone being drawn: its half-angle and its outline on the figure, as
    lines of points in widths of the figure."""
    view = view_from_settings(project.view)
    axis, angle = _cone(view, x0, y0, x1, y1, narrow)
    X, Y = project_polylines(small_circle_points(axis, angle), view, axial=True)
    (w, h), (left, bottom, side, _side) = (NARROW_SIZE, NARROW_NET) if narrow else (SIZE, NET)
    px = ((X / NET_LIMIT + 1) / 2 * side + left) / w
    py = (h - (Y / NET_LIMIT + 1) / 2 * side - bottom) / w
    gaps = np.flatnonzero(~np.isfinite(px))
    lines = [line[np.isfinite(line[:, 0])] for line in np.split(np.column_stack((px, py)), gaps)]
    return json.dumps({"angle": angle, "lines": [line.tolist() for line in lines if len(line) > 1]})


def select(uid, tool, points_json, mode, narrow, reach=0.03):
    """Select rows of a dataset: inside a path ("lasso"), within a cone from
    its centre to its edge ("cone"), or the nearest to a point, up to ``reach``
    radii of the net away ("point"). ``mode``: "replace", "add" or "remove".
    A click away from everything changes nothing."""
    item = next(it for it in _selectable() if it.uid == uid)
    view, points = view_from_settings(project.view), json.loads(points_json)
    if tool == "cone":
        axis, angle = _cone(view, *points[0], *points[-1], narrow)
        mask = angle_between_axes(item.selection_vectors(), axis[None, :]) <= angle
    elif tool in ("lasso", "point"):
        X, Y = item.plot_xy(view)
        x, y = _on_net(*np.array(points, float).T, narrow)
        if tool == "lasso":
            mask = MplPath(np.column_stack((x, y))).contains_points(np.column_stack((X, Y)))
        else:
            away = np.hypot(X - x[0], Y - y[0])
            if away.min() > reach:
                return json.dumps(_state())
            mask = np.arange(len(away)) == np.argmin(away)
    else:
        raise ValueError(tool)
    rows, old = np.flatnonzero(mask), selection.get(uid, np.array([], int))
    return _select(item, {"replace": lambda: rows, "add": lambda: np.union1d(old, rows),
                          "remove": lambda: np.setdiff1d(old, rows)}[mode]())


def select_none():
    selection.clear()
    return json.dumps(_state())


def select_inverse():
    item, rows = _selected()
    return _select(item, np.setdiff1d(np.arange(len(item.data)), rows))


def select_to_dataset():
    """A new dataset with the selected rows."""
    project.add(*project.subset_of(*_selected()))
    selection.clear()
    return json.dumps(_changed())


def drag_end():
    drag.clear()
    return json.dumps(_changed())


def draw(plot, fmt, screen=False, narrow=False, *target):
    """The figure as the bytes of an SVG, PDF or PNG (300 dpi) file. ``screen``:
    for the page, always of the same size; files are trimmed to what is drawn.
    ``narrow``: upright, for a phone. ``target``: see _figure."""
    fig, r = _figure(plot, narrow, 100, target)
    box = None if screen else "tight"
    if narrow and plot == "paleostress":
        low = min(t.get_window_extent(fig.canvas.get_renderer()).y0 for t in fig.texts) / fig.dpi - LEGEND_MARGIN
        box = Bbox([[0.0, low if fig.axes else 0.0], list(NARROW_PALEO_SIZE)])
    elif narrow and plot == "3d":
        low = min([x.get_window_extent(fig.canvas.get_renderer()).y0 for x in fig.legends], default=np.inf)
        box = Bbox([[0.0, min(NARROW_SPHERE[1] - 0.2, low / fig.dpi - LEGEND_MARGIN)], list(NARROW_SIZE)])
    elif narrow and plot != "fabric" and r.ax.get_legend() is not None:  # longer, if the legend needs it
        low = r.ax.get_legend().get_window_extent(fig.canvas.get_renderer()).y0 / fig.dpi - LEGEND_MARGIN
        box = Bbox([[0.0, min(0.0, low)], list(NARROW_SIZE)])
    out = io.BytesIO()
    # in files text stays text (Inkscape); on the screen it is drawn as shapes,
    # since the browser may not have the font the texts were measured with
    with matplotlib.rc_context({"svg.fonttype": "path" if screen else "none"}):
        fig.savefig(out, format=fmt, dpi=(SCREEN_DPI if screen else 300) if fmt == "png" else 72, bbox_inches=box)
    return out.getvalue()
