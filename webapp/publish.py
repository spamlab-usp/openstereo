"""Make the copy of site/ that goes to the web server, in dist/. Run build.py first.

    python publish.py

It differs from site/ in two ways:
* addresses carry a version (a digest of the contents), so that after an update a
  browser never mixes new files with old ones from its cache;
* the .mjs files of Pyodide become .js: some servers do not know .mjs, and a
  browser refuses a module sent with the wrong type.
"""
import hashlib
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE, DIST = HERE / "site", HERE / "dist"
OWN = ["index.html", "style.css", "app.js", "worker.js", "bridge.py", "openstereo.zip", "favicon.svg"]


def change(name, *pairs):
    path = DIST / name
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if text.count(old) != 1:
            raise SystemExit(f"{name}: {old!r} found {text.count(old)} times, expected 1")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


version = hashlib.sha256(b"".join((SITE / f).read_bytes() for f in OWN)).hexdigest()[:10]
found = re.search(r'^VERSION = "([\d.]+)"', (HERE / "fetch_pyodide.py").read_text(), re.M)
if found is None:
    raise SystemExit("no Pyodide version in fetch_pyodide.py")
pyodide = f"pyodide-{found[1]}"
if DIST.exists():
    shutil.rmtree(DIST)
DIST.mkdir()
for name in OWN:
    shutil.copy(SITE / name, DIST / name)
shutil.copytree(SITE / "samples", DIST / "samples")
shutil.copytree(SITE / "pyodide", DIST / pyodide)
for f in sorted((DIST / pyodide).glob("*.mjs")):
    f.rename(f.with_suffix(".js"))
change(f"{pyodide}/pyodide.js", ("pyodide.asm.mjs", "pyodide.asm.js"))
change("index.html", ('href="style.css"', f'href="style.css?v={version}"'), ('src="app.js"', f'src="app.js?v={version}"'))
change("app.js", ('"worker.js"', f'"worker.js?v={version}"'))
change("worker.js", ("./pyodide/pyodide.mjs", f"./{pyodide}/pyodide.js"), ('"./pyodide/"', f'"./{pyodide}/"'),
       ('"./openstereo.zip"', f'"./openstereo.zip?v={version}"'), ('"./bridge.py"', f'"./bridge.py?v={version}"'))
size = sum(f.stat().st_size for f in DIST.rglob("*") if f.is_file())
print(f"dist/: version {version}, {pyodide}, {size / 1e6:.1f} MB")
