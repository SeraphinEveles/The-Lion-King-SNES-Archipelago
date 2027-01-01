"""
Assemble main.asm and write worlds/lion_king/data/base.json, the list of changed bytes the apworld applies.

    python tools/rom_patch/build_patch.py "Lion King, The (USA).sfc" path/to/asar

Needs asar (https://github.com/RPGHacker/asar). The ROM is only read.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "worlds" / "lion_king" / "data" / "base.json"
HEADER = range(0xFFB0, 0xFFE0)  # written whole, so any header variant of the dump gives the same result


def main(rom_path: str, asar: str, patched_copy: str = "") -> None:
    old = Path(rom_path).read_bytes()
    old = old[len(old) % 0x8000:]  # copier header
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / "patched.sfc"
        target.write_bytes(old)
        subprocess.run([asar, "--no-title-check", str(HERE / "main.asm"), str(target)], check=True)
        new = bytearray(target.read_bytes())
    new[0xFFDC:0xFFE0] = b"\xFF\xFF\x00\x00"  # the apworld fills in the checksum
    assert len(new) == 0x400000
    old += bytes(len(new) - len(old))  # the apworld adds the fourth megabyte as zeros

    tokens: list[list] = []
    start = None
    for i in range(len(old) + 1):
        changed = i < len(old) and (old[i] != new[i] or i in HEADER)
        if changed and start is None:
            start = i
        elif not changed and start is not None:
            tokens.append([start, new[start:i].hex()])
            start = None
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(tokens, separators=(",", ":")))
    print(f"{OUT}: {len(tokens)} changes, {sum(len(data) // 2 for _, data in tokens)} bytes")
    if patched_copy:
        Path(patched_copy).write_bytes(new)


if __name__ == "__main__":
    main(*sys.argv[1:4])
