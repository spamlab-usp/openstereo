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


@pytest.mark.parametrize("plot", ["stereonet", "rose", "fabric"])
def test_files(project, plot):
    assert b"<svg" in bridge.draw(plot, "svg")
    assert bridge.draw(plot, "pdf").startswith(b"%PDF")
    assert bridge.draw(plot, "png").startswith(b"\x89PNG")
