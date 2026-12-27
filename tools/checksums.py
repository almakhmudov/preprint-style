"""SHA-256 checksums of the files that projects copy (preprint-style v0.1.0).

    python tools/checksums.py                 write SHA256SUMS for this version
    python tools/checksums.py --verify        check the files of this repository against SHA256SUMS
    python tools/checksums.py --verify FILE…  check copies in a project (matched by file name) against SHA256SUMS

SHA256SUMS has the format of `shasum -a 256`, so `shasum -a 256 -c SHA256SUMS` works in a clone as well.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUMS = ROOT / "SHA256SUMS"
DISTRIBUTED = [
    "latex/preprintstyle.cls",
    "word/preprint-style.dotx",
    "word/preprint-style-si.dotx",
    "word/preprint-style-letter.dotx",
    "word/preprint-style-si-letter.dotx",
    "word/preprint-style-acs.csl",
]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_sums() -> dict[str, str]:
    sums = {}
    for line in SUMS.read_text().splitlines():
        if line.strip():
            value, name = line.split(maxsplit=1)
            sums[Path(name.lstrip("*")).name] = value
    return sums


def main(argv: list[str]) -> int:
    if not argv:
        SUMS.write_text("".join(f"{digest(ROOT / f)}  {f}\n" for f in DISTRIBUTED))
        print(f"wrote {SUMS.name} for {len(DISTRIBUTED)} files")
        return 0
    if argv[0] != "--verify":
        sys.exit(__doc__)
    files = [Path(a) for a in argv[1:]] or [ROOT / f for f in DISTRIBUTED]
    sums = read_sums()
    bad = 0
    for f in files:
        expected = sums.get(f.name)
        if expected is None:
            print(f"{f}: not a file of this version")
            bad += 1
        elif digest(f) == expected:
            print(f"{f}: OK")
        else:
            print(f"{f}: CHANGED (differs from {f.name} of this version)")
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
