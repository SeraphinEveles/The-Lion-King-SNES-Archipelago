"""Packs the apworld, the options template and the PopTracker pack into dist/."""
import hashlib
import json
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


def pack(name: str, source: str, prefix: str) -> None:
    folder = ROOT / source
    with zipfile.ZipFile(DIST / name, "w", zipfile.ZIP_DEFLATED) as out:
        for path in sorted(folder.rglob("*")):
            parts = path.relative_to(folder).parts
            if path.is_dir() or "__pycache__" in parts or "test" in parts:
                continue
            info = zipfile.ZipInfo(prefix + "/".join(parts), (2027, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            data = path.read_bytes()
            if path.name == "archipelago.json":  # only belongs in the packed file
                data = json.dumps(json.loads(data) | {"version": 7, "compatible_version": 7}, indent=4).encode()
            out.writestr(info, data)
    print(name, hashlib.sha256((DIST / name).read_bytes()).hexdigest())


DIST.mkdir(exist_ok=True)
pack("lion_king.apworld", "worlds/lion_king", "lion_king/")
pack("lion-king-poptracker.zip", "poptracker", "")
shutil.copy(ROOT / "The Lion King.yaml", DIST)
