"""Pack OpenStereo's Python code (no interface, and only some plugins) and the example
files of the repository into site/. Run it again after changing the program.

    python build.py [path of the openstereo repository]
"""
import shutil
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent
SKIP = {"gui", "resources", "__pycache__"}
PLUGINS = {"kinematics", "openstereo2_import"}
SAMPLES = ["tocher.txt", "qplot_rhr.txt", "angelier_1979.txt", "lineaments_length.txt", "small.txt"]

package = REPO / "src" / "openstereo"
out = HERE / "site" / "openstereo.zip"
files = [f for f in sorted(package.rglob("*")) if f.suffix in (".py", ".po", ".json")
         and not SKIP & set((rel := f.relative_to(package)).parts)
         and (rel.parts[0] != "plugins" or rel.parts[1] in PLUGINS)]
if not files:
    raise SystemExit(f"no OpenStereo code in {package}")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        rel = f.relative_to(package).as_posix()
        text = f.read_text(encoding="utf-8")
        # a fixed date: the same code always makes the same file, and the same version
        z.writestr(zipfile.ZipInfo(f"openstereo/{rel}", (2026, 1, 1, 0, 0, 0)), text, zipfile.ZIP_DEFLATED)
(HERE / "site" / "samples").mkdir(exist_ok=True)
for name in SAMPLES:
    shutil.copy(package / "resources" / "sample_data" / name, HERE / "site" / "samples" / name)
print(f"{len(files)} files, {out.stat().st_size / 1e6:.2f} MB")
