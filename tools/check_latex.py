"""Build and check the LaTeX examples of preprint-style v0.1.2.

    python tools/check_latex.py

1. latexmk builds latex/example/main.tex and supplement.tex: no errors, no undefined references or citations, no
   overfull box wider than 1 pt.
2. pdffonts: every font is embedded and is a TeX Gyre, newtx or Arial/Liberation font (the last from the figures).
3. tools/check_bbox.py: every word of both PDFs lies inside the 177.8 mm text block.
4. main.tex builds with each of letterpaper, lineno, si and letterpaper+si; all but lineno pass the same box check.
5. main.tex with the option noplaceholders, which has one \\ph{}, fails with the placeholder error.

Needs latexmk and pdflatex (LaTeX 2023-11-01 or newer: TeX Live 2024, or TeX Live 2023 updated) and pdftotext and
pdffonts (poppler) on PATH.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_bbox import outside  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "latex" / "example"
FONT_OK = re.compile(r"TeXGyre|NewTX|txsys|txmia|txexs|txex|ntx|Arial|LiberationSans")
VARIANTS = ["letterpaper", "lineno", "si", "letterpaper,si"]


def latexmk(folder: Path, name: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", f"{name}.tex"],
        cwd=folder, capture_output=True, text=True, check=False,
    )


def log_problems(log: str) -> list[str]:
    problems = [line for line in log.splitlines() if line.startswith("!")]
    problems += re.findall(r"(?:Reference|Citation) `[^']+' on page \d+ undefined", log)
    problems += [f"Overfull {m}pt" for m in re.findall(r"Overfull \\[hv]box \(([\d.]+)pt too", log) if float(m) > 1]
    if "There were undefined references" in log:
        problems.append("undefined references")
    return problems


def fonts(pdf: Path) -> list[str]:
    out = subprocess.run(["pdffonts", str(pdf)], capture_output=True, text=True, check=True).stdout.splitlines()[2:]
    bad = []
    for line in out:
        name, emb = line.split()[0], line.split()[-5]
        if emb != "yes" or not FONT_OK.search(name):
            bad.append(f"{name} (embedded: {emb})")
    return bad


def main() -> int:
    failures: list[str] = []
    for name in ("main", "supplement"):
        result = latexmk(EXAMPLE, name)
        log = (EXAMPLE / f"{name}.log").read_text(errors="replace")
        problems = log_problems(log) if result.returncode == 0 else [f"latexmk exit {result.returncode}", *log_problems(log)[:5]]
        if (EXAMPLE / f"{name}.pdf").exists():
            problems += fonts(EXAMPLE / f"{name}.pdf") + outside(EXAMPLE / f"{name}.pdf")
        print(f"{name}.tex: {'ok' if not problems else '; '.join(problems)}")
        failures += [f"{name}: {p}" for p in problems]

    source = (EXAMPLE / "main.tex").read_text()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copytree(EXAMPLE, work / "example", ignore=shutil.ignore_patterns("*.pdf", "*.aux", "*.log", "*.fls",
                                                                                   "*.fdb_latexmk", "*.bbl", "*.blg"))
        shutil.copy(ROOT / "latex" / "preprintstyle.cls", work / "preprintstyle.cls")
        folder = work / "example"
        for options in [*VARIANTS, "noplaceholders"]:
            stem = "v_" + options.replace(",", "_")
            text = source.replace(r"\documentclass{preprintstyle}", rf"\documentclass[{options}]{{preprintstyle}}")
            if text == source:
                sys.exit("main.tex: \\documentclass line not found")
            (folder / f"{stem}.tex").write_text(text)
            result = latexmk(folder, stem)
            log = (folder / f"{stem}.log").read_text(errors="replace")
            if options == "noplaceholders":
                ok = result.returncode != 0 and "Placeholder left with the option noplaceholders" in log
                print(f"option noplaceholders: {'fails as intended' if ok else 'DID NOT FAIL'}")
                if not ok:
                    failures.append("noplaceholders did not fail on \\ph{}")
                continue
            problems = log_problems(log) if result.returncode == 0 else [f"latexmk exit {result.returncode}", *log_problems(log)[:5]]
            if result.returncode == 0 and options != "lineno":
                problems += outside(folder / f"{stem}.pdf")
            print(f"option {options}: {'ok' if not problems else '; '.join(problems)}")
            failures += [f"{options}: {p}" for p in problems]

    for f in failures:
        print(f"FAILED: {f}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
