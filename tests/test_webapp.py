"""webapp/site/bridge.py, the part of OpenStereo Web that runs in Python."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "webapp" / "site"))
import bridge  # noqa: E402

from openstereo.plotting.stereonet import view_from_settings  # noqa: E402
from openstereo.project import Project  # noqa: E402

DATA = Path(__file__).resolve().parents[1] / "src" / "openstereo" / "resources" / "sample_data"


@pytest.fixture
def project(monkeypatch):
    monkeypatch.setattr(bridge, "project", Project())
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


def test_hidden_inversions_are_not_offered(project):
    assert json.loads(bridge.set_item(project.items[0].uid, True))["inversions"] == []


@pytest.mark.parametrize("plot", ["stereonet", "rose", "fabric"])
def test_files(project, plot):
    assert b"<svg" in bridge.draw(plot, "svg")
    assert bridge.draw(plot, "pdf").startswith(b"%PDF")
    assert bridge.draw(plot, "png").startswith(b"\x89PNG")
