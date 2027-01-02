# OpenStereo Web

OpenStereo in the browser: <https://www.spamlab.iag.usp.br/openstereo/>

Python (Pyodide) and the program's own code run on the user's computer or phone.
The server only delivers static files and **no data are sent to it**.

## Run it here

```bash
cd webapp
python fetch_pyodide.py   # once: Pyodide, numpy and matplotlib (about 27 MB)
python build.py           # after each change in the program
python -m http.server 8765 --bind 127.0.0.1 -d site
```

and open <http://127.0.0.1:8765> (opening `index.html` from the disk does not work).

## Files

* `build.py` packs `src/openstereo` (without `gui/`, and with the plugins in `PLUGINS`) into
  `site/openstereo.zip` and copies the sample data.
* `fetch_pyodide.py` downloads Pyodide and the packages into `site/pyodide/`; the
  packages are checked against their sha256. Change `VERSION` there to update.
* `publish.py` makes `dist/`, the copy for the web server.
* `site/`: `index.html`, `style.css`, `app.js` (the page), `worker.js` (Python in the
  background) and `bridge.py` (what the page calls; no science is written there).

## What it does

* Opens, pastes or drops tables (text, `.xlsx`), choosing the data type and the columns.
* Stereonet, rose and fabric diagrams, with the layers of the base program and their
  styles (the form is made from the same metadata as the Properties panel). The net can
  be rotated with the mouse or the fingers, by the program's `BlitDrag`.
* Paleostress diagrams: Mohr diagram with the ANG and RUP histograms, or the
  right-dihedra diagnostics.
* Selection on the net, by lasso, cone or click, as in the desktop program; the selected
  measurements can become a new dataset.
* 3-D view, with its options and cameras; drag to turn, wheel or two fingers to zoom.
* Kinematic analysis of slopes (plugin), added to a dataset of planes.
* Opens OpenStereo 2 projects (plugin); the data files they point to are chosen by the
  user or dropped together with the project.
* Undo and redo (also Ctrl+Z, Ctrl+Shift+Z and Ctrl+Y), with the states of the desktop
  program (`openstereo/history.py`).
* Statistics report; SVG, PDF, PNG (300 dpi) and HTML files; English and Portuguese
  (`?lang=pt_BR`).
* Opens and saves `.osproj` projects. What belongs to plugins is kept in the file but not
  shown.
* Paleostress bootstrap up to 1000 replicates, or 50 with Mostafa (2005), which is slow in
  the browser (`MAX_BOOT` in `bridge.py`).

Not yet: the seismology and paleomagnetism plugins.

## Publish

```bash
python build.py
python publish.py
```

and copy `dist/` to a folder of a web site with HTTPS. Addresses carry a version, so a
browser never mixes new files with old ones from its cache. Compression is worth having.
