"""webapp/site/bridge.py, the part of OpenStereo Web that runs in Python."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from mpl_toolkits.mplot3d import proj3d

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "webapp" / "site"))
import bridge  # noqa: E402

from openstereo.core.orientation import angle_between_axes  # noqa: E402
from openstereo.core.projection import rotation_matrix  # noqa: E402
from openstereo.plotting.stereonet import view_from_settings  # noqa: E402
from openstereo.project import Project  # noqa: E402

OS2 = Path(__file__).resolve().parent / "data" / "os2_import"
DATA = Path(__file__).resolve().parents[1] / "src" / "openstereo" / "resources" / "sample_data"


@pytest.fixture
def project(monkeypatch):
    monkeypatch.setattr(bridge, "project", Project())
    monkeypatch.setattr(bridge, "selection", {})
    bridge.load_plugins()
    monkeypatch.setattr(bridge, "camera", dict(bridge.camera))
    monkeypatch.setattr(bridge, "history", bridge.History())
    for name in ("angelier_1979", "tocher"):
        guess = json.loads(bridge.open_table(str(DATA / f"{name}.txt"), name))["guess"]
        bridge.import_table(guess["kind"], json.dumps(guess["columns"]), name)
    yield bridge.project
    bridge.drag.clear()


@pytest.mark.parametrize("narrow", [False, True])
def test_net_keeps_its_place_and_legend_fits(project, narrow):
    """The net must not change size when layers are switched on and off, and a
    long legend must stay inside the figure."""
    places = set()
    layers = [lyr for it in project.items for lyr in it.layers if lyr.target == "stereonet"]
    for lyr in layers:
        lyr.visible = True
        fig, r = bridge._figure("stereonet", narrow, 100)
        places.add(tuple(np.round(r.primitive.get_window_extent().extents, 6)))
        box = r.ax.get_legend().get_window_extent(fig.canvas.get_renderer())
        assert box.x1 <= fig.bbox.x1 and (narrow or box.y0 >= 0)  # (a phone page scrolls)
    assert len(places) == 1


@pytest.mark.parametrize("hemisphere", ["lower", "upper"])
@pytest.mark.parametrize("projection", ["equal-area", "equal-angle"])
def test_rotation_follows_the_pointer(project, hemisphere, projection):
    project.view.hemisphere, project.view.projection = hemisphere, projection
    size = json.loads(bridge.drag_start(False, 600))
    ax, box = bridge.drag["ax"], bridge.drag["fig"].bbox

    def place(x, y):
        px, py = ax.transData.transform((x, y))
        return px / box.width, (box.height - py) / box.width

    def moved(kind, start, *ends):
        v = view_from_settings(project.view).unproject(*start)
        pixels = bridge.drag_to(kind, True, *ends)
        assert len(pixels) == 4 * size["width"] * size["height"]
        return view_from_settings(project.view).project_axes(v)

    a, b = (0.2, -0.3), (-0.1, 0.4)
    assert np.allclose(moved("move", a, *place(*a), *place(*b)), b, atol=1e-9)
    quarter = (-a[1], a[0])  # counterclockwise
    assert np.allclose(moved("spin", a, *place(0.5, 0.0), *place(0.0, 0.5)), quarter, atol=1e-9)
    assert np.allclose(moved("twist", a, 0.3, 0.0, 0.0, -0.3), quarter, atol=1e-9)
    assert json.loads(bridge.drag_end())["rotated"]


def _inversions(project, method="shan", **style):
    for lyr in project.items[0].layers:
        if lyr.kind in ("paleostress", "dihedra"):
            lyr.visible = True
        if lyr.kind == "dihedra":
            lyr.style.method = "delvaux"
        if lyr.kind == "paleostress":
            lyr.style.method = method
            for k, v in style.items():
                setattr(lyr.style, k, v)
    return [(x["uid"], x["index"]) for x in json.loads(bridge.set_item(project.items[0].uid, True))["inversions"]]


@pytest.mark.parametrize("narrow", [False, True])
@pytest.mark.parametrize("font_size", [9.0, 14.0])
def test_paleostress_diagrams_stay_inside(project, narrow, font_size):
    project.view.font_size = font_size
    targets = _inversions(project, "angelier", bootstrap=True, n_boot=20)
    assert len(targets) == 2
    for target in targets:
        fig, r = bridge._figure("paleostress", narrow, 100, target)
        assert not r.errors
        renderer = fig.canvas.get_renderer()
        boxes = [t.get_window_extent(renderer) for t in fig.texts]
        assert all(b.x0 >= 0 and b.x1 <= fig.bbox.x1 and b.y1 <= fig.bbox.y1 for b in boxes)
        assert not any(a.overlaps(b) for i, a in enumerate(boxes) for b in boxes[:i])
        for ax in fig.axes:
            box = ax.get_tightbbox(renderer)
            assert box.x0 >= 0 and box.x1 <= fig.bbox.x1 and not any(box.overlaps(b) for b in boxes)
        for fmt in ("svg", "pdf", "png"):
            assert bridge.draw("paleostress", fmt, False, False, *target)


def test_undo_and_redo(project, monkeypatch):
    monkeypatch.setattr(bridge, "MERGE_SECONDS", -1.0)
    item = project.items[1]
    uid, data = item.uid, item.data
    size = item.layers[0].style.size
    assert json.loads(bridge.set_style(uid, 0, "size", size + 1))["undo"] == "change of tocher"
    bridge.set_view("grid", True)
    state = json.loads(bridge.remove_item(uid))
    assert state["undo"] == "remove dataset" and state["redo"] is None and len(state["items"]) == 1
    state = json.loads(bridge.undo())
    assert [it["uid"] for it in state["items"]][1] == uid and state["redo"] == "remove dataset"
    assert project.find(uid).data is data
    bridge.undo()
    assert not project.view.grid and project.find(uid).layers[0].style.size == size + 1
    bridge.undo()
    assert project.find(uid).layers[0].style.size == size
    bridge.redo()
    assert project.find(uid).layers[0].style.size == size + 1
    assert json.loads(bridge.set_item(uid, False))["redo"] is None  # a new edit drops the redo steps
    for _step in range(4):
        state = json.loads(bridge.undo())
    assert state["items"] == [] and state["undo"] is None
    assert json.loads(bridge.undo())["items"] == []  # nothing left: no change


def test_quick_changes_of_a_layer_are_one_step(project, monkeypatch):
    monkeypatch.setattr(bridge, "MERGE_SECONDS", 1e9)
    uid = project.items[1].uid
    size = project.items[1].layers[0].style.size
    for k in (1, 2, 3):
        bridge.set_style(uid, 0, "size", size + k)
    bridge.undo()
    assert project.find(uid).layers[0].style.size == size
    bridge.redo()
    assert project.find(uid).layers[0].style.size == size + 3
    bridge.set_style(uid, 0, "size", size + 4)  # after a redo: a step of its own
    bridge.undo()
    assert project.find(uid).layers[0].style.size == size + 3


def test_opening_a_project_forgets_the_history(project, tmp_path):
    bridge.save_project(str(tmp_path / "p.osproj"))
    state = json.loads(bridge.open_project(str(tmp_path / "p.osproj")))
    assert len(state["items"]) == 2 and state["undo"] is None and state["redo"] is None


@pytest.mark.parametrize("narrow", [False, True])
@pytest.mark.parametrize("hemisphere", ["lower", "upper"])
@pytest.mark.parametrize("projection", ["equal-area", "equal-angle"])
def test_selection_on_the_figure(project, narrow, hemisphere, projection):
    """Points given on the figure, where it draws the measurements."""
    project.view.hemisphere, project.view.projection = hemisphere, projection
    project.view.rotation = rotation_matrix(np.array([1.0, 0.0, 0.0]), 0.7).tolist()
    item = project.items[1]
    fig, r = bridge._figure("stereonet", narrow, 100)
    X, Y = item.plot_xy(r.view)

    def place(x, y):
        px, py = r.ax.transData.transform((x, y))
        return [px / fig.bbox.width, (fig.bbox.height - py) / fig.bbox.width]

    def select(tool, points, mode="replace"):
        state = json.loads(bridge.select(item.uid, tool, json.dumps([place(*p) for p in points]), mode, narrow))
        rows = bridge.selection.get(item.uid, np.array([], int))
        assert (state["selection"] or {"n": 0})["n"] == len(rows)
        return rows

    west = np.flatnonzero(X < -0.1)
    assert np.array_equal(select("lasso", [(-2, -2), (-0.1, -2), (-0.1, 2), (-2, 2)]), west)
    i = int(np.argmax(X))
    near = np.flatnonzero(np.hypot(X - X[i], Y - Y[i]) < 1e-9)
    added = select("point", [(X[i] + 0.001, Y[i])], "add")
    assert len(added) == len(west) + 1 and set(added) - set(west) <= set(near)
    assert np.array_equal(select("point", [(X[i] + 0.001, Y[i])], "remove"), west)
    assert np.array_equal(select("point", [(1.07, 1.07)]), west)  # a click away from everything
    centre, edge = (0.1, 0.2), (0.4, 0.5)
    axis, other = r.view.unproject(*centre), r.view.unproject(*edge)
    angles = angle_between_axes(item.selection_vectors(), axis[None, :])
    assert np.array_equal(select("cone", [centre, edge]), np.flatnonzero(angles <= angle_between_axes(axis, other)))
    cone = json.loads(bridge.cone_outline(*place(*centre), *place(*edge), narrow))
    points = np.array([p for line in cone["lines"] for p in line])
    assert np.hypot(*(points - place(*edge)).T).min() < 0.01


def test_selection_to_a_new_dataset(project):
    item = project.items[1]
    rows = np.arange(5)
    bridge.selection[item.uid] = rows
    assert json.loads(bridge.select_inverse())["selection"]["n"] == len(item.data) - 5
    bridge.select_inverse()
    assert bridge.draw("stereonet", "svg") != (bridge.select_none() and bridge.draw("stereonet", "svg"))
    bridge.selection[item.uid] = rows
    state = json.loads(bridge.select_to_dataset())
    new = project.items[-1]
    assert state["selection"] is None and len(new.data) == 5 and new.source["parent"] == "tocher"
    assert np.allclose(new.data.dipdir, item.data.dipdir[:5])
    bridge.selection[new.uid] = rows
    assert json.loads(bridge.undo())["selection"] is None and len(project.items) == 2


def test_what_is_hidden_is_not_selected(project):
    item = project.items[1]
    bridge.selection[item.uid] = np.arange(5)
    state = json.loads(bridge.set_item(item.uid, False))
    assert state["selection"] is None and [x["name"] for x in state["selectable"]] == ["angelier_1979"]


@pytest.mark.parametrize("narrow", [False, True])
@pytest.mark.parametrize("hemisphere", ["lower", "upper", "both"])
def test_3d_view_and_legend_apart(project, narrow, hemisphere):
    project.view3d.hemisphere = hemisphere
    for it in project.items:
        for lyr in it.layers:
            lyr.visible = True
    fig, r = bridge._figure("3d", narrow, 100)
    assert not r.errors
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    legend = fig.legends[0].get_window_extent(renderer)
    assert legend.x0 >= 0 and legend.x1 <= fig.bbox.x1 and legend.y1 <= fig.bbox.y1 and (narrow or legend.y0 >= 0)
    for t in r.ax.texts:  # N, E, S, W...: inside the figure and clear of the legend
        x, y, _z = proj3d.proj_transform(*t.get_position_3d(), r.ax.get_proj())
        x, y = r.ax.transData.transform((x, y))
        assert 8 <= x <= fig.bbox.x1 - 8 and y <= fig.bbox.y1 - 8 and not legend.contains(x, y)
    project.view.legend = False
    assert not bridge._figure("3d", narrow, 100)[0].legends


@pytest.mark.parametrize("narrow", [False, True])
def test_turning_the_3d_view(project, narrow):
    size = json.loads(bridge.drag_start(narrow, 400, "3d"))
    (elev, azim), side = bridge.camera["angles"], 1.0 if narrow else 7.0 / 10.5
    pixels = bridge.drag_to("move", True, 0.3, 0.3, 0.3 + side / 6, 0.3 + side / 9)
    assert len(pixels) == 4 * size["width"] * size["height"]
    assert np.allclose(bridge.camera["angles"], (elev + 20, azim - 30))
    bridge.drag_to("move", False, 0.3, 0.3, 0.3, 0.3 - side / 2)  # from below: stacked again
    assert bridge.camera["angles"][0] == pytest.approx(elev - 90) and bridge.drag["r"].camera[0] < 0
    bridge.drag_to("twist", True, 0.1, 0.0, 0.2, 0.0)
    assert bridge.camera["zoom"] == pytest.approx(2.0) and bridge.drag["r"].zoom == pytest.approx(2.0)
    assert json.loads(bridge.drag_end())["undo"] == "add dataset"  # the camera is not an edit
    bridge.zoom_camera(1e9)
    assert bridge.camera["zoom"] == 5.0
    bridge.set_camera("top")
    assert bridge._figure("3d", narrow, 100)[1].ax.elev == 90 and bridge.camera["zoom"] == 1.0


def test_3d_options(project):
    options = {o["name"]: o for o in json.loads(bridge.get_style(0, 0))["options"]}
    assert options["hemisphere"]["choices"][2] == "Whole sphere"
    state = json.loads(bridge.set_style(0, 0, "hemisphere", 2))
    assert project.view3d.hemisphere == "both" and state["undo"] == "view settings"
    bridge.undo()
    assert project.view3d.hemisphere == "lower"


@pytest.mark.parametrize("narrow", [False, True])
def test_kinematic_analysis(project, narrow):
    planes = project.items[1]
    n = len(planes.layers)
    state = json.loads(bridge.add_slope(planes.uid))
    layer = state["items"][1]["layers"][-1]
    assert layer["kind"] == "slope" and layer["index"] == n
    names = [o["name"] for o in json.loads(bridge.get_style(planes.uid, n))["options"]]
    assert names[:4] == ["face_dipdir", "face_dip", "friction", "lateral_limit"]
    bridge.set_style(planes.uid, n, "face_dip", 75)
    fig, r = bridge._figure("stereonet", narrow, 100)
    assert not r.errors
    box = r.ax.get_legend().get_window_extent(fig.canvas.get_renderer())
    assert box.x1 <= fig.bbox.x1 and (narrow or box.y0 >= 0)
    assert "180.0/75.0" in json.loads(bridge.report())
    assert len(json.loads(bridge.remove_slope(planes.uid, n))["items"][1]["layers"]) == n
    bridge.undo()
    assert project.items[1].layers[-1].style.face_dip == 75
    with pytest.raises(ValueError):
        bridge.add_slope(project.items[0].uid)  # faults
    with pytest.raises(ValueError):
        bridge.remove_slope(planes.uid, 0)


def _open_os2(tmp_path, name):
    path = tmp_path / f"{name}.openstereo"  # away from its data files, as in the browser
    path.write_bytes((OS2 / "projs" / path.name).read_bytes())
    missing = json.loads(bridge.open_os2(str(path)))["missing"]
    path.unlink()
    return missing


def test_packed_os2_project_is_added(project, tmp_path):
    assert _open_os2(tmp_path, "every_type_packed") == []
    state = json.loads(bridge.import_os2(True))
    assert state["imported"] == 14 and len(state["items"]) == 16 and state["undo"] == "add dataset"
    assert "added to the current project" in state["report"]
    assert any(lyr["kind"] == "slope" for it in state["items"] for lyr in it["layers"])
    for plot in ("stereonet", "rose", "3d"):
        assert bridge.draw(plot, "png", True)
    assert len(json.loads(bridge.undo())["items"]) == 2


def test_linked_os2_project_takes_the_files_chosen(project, tmp_path):
    missing = _open_os2(tmp_path, "every_type_linked")
    assert missing and all(m["items"] for m in missing)
    first, *rest = missing
    left = json.loads(bridge.os2_file(str(OS2 / "data" / first["name"]), "renamed.txt", first["path"]))["missing"]
    assert [m["path"] for m in left] == [m["path"] for m in rest]
    for m in rest:
        left = json.loads(bridge.os2_file(str(OS2 / "data" / m["name"]), m["name"].upper()))["missing"]
    assert left == []
    state = json.loads(bridge.import_os2(False))
    assert state["imported"] == len(state["items"]) == 14 and state["undo"] is None


def test_os2_project_without_its_files(project, tmp_path):
    assert _open_os2(tmp_path, "every_type_linked")
    state = json.loads(bridge.import_os2(False))
    assert 0 < state["imported"] < 14 and "data file not found" in state["report"]
    with pytest.raises(ValueError, match="not a zip"):
        _open_os2(tmp_path, "broken_not_a_zip")


def test_wrapped_lines_keep_their_indent():
    assert bridge._wrap("  one two three\na  b", 9, len) == "  one two\n  three\na  b"
    assert bridge._wrap("  abcdefgh i", 6, len) == "  abcd\n  efgh\n  i"


def test_hidden_inversions_are_not_offered(project):
    assert json.loads(bridge.set_item(project.items[0].uid, True))["inversions"] == []


@pytest.mark.parametrize("plot", ["stereonet", "rose", "fabric", "3d"])
def test_files(project, plot):
    assert b"<svg" in bridge.draw(plot, "svg")
    assert bridge.draw(plot, "pdf").startswith(b"%PDF")
    assert bridge.draw(plot, "png").startswith(b"\x89PNG")
