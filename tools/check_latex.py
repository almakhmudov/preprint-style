"""Build and check the LaTeX examples of preprint-style v0.1.0.

    python tools/check_latex.py

1. latexmk builds latex/example/main.tex and supplement.tex: no errors, no undefined references or citations, no
   overfull box wider than 1 pt.
2. pdffonts: every font is embedded and is a TeX Gyre, newtx or Arial/Liberation font (the last from the figures).
3. main.tex builds with each of onecolumn, letterpaper, lineno, si and letterpaper+onecolumn.
4. main.tex with the option final, which has one \\ph{}, fails with the placeholder error.

Needs latexmk and pdflatex (TeX Live 2024 or newer) and pdffonts (poppler) on PATH.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "latex" / "example"
FONT_OK = re.compile(r"TeXGyre|NewTX|txsys|txmia|txexs|txex|ntx|Arial|LiberationSans")
VARIANTS = ["onecolumn", "letterpaper", "lineno", "si", "letterpaper,onecolumn"]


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
        problems = log_problems(log) if result.returncode == 0 else [f"latexmk exit {result.returncode}"]
        problems += fonts(EXAMPLE / f"{name}.pdf") if (EXAMPLE / f"{name}.pdf").exists() else []
        print(f"{name}.tex: {'ok' if not problems else '; '.join(problems)}")
        failures += [f"{name}: {p}" for p in problems]

    source = (EXAMPLE / "main.tex").read_text()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copytree(EXAMPLE, work / "example", ignore=shutil.ignore_patterns("*.pdf", "*.aux", "*.log", "*.fls",
                                                                                   "*.fdb_latexmk", "*.bbl", "*.blg"))
        shutil.copy(ROOT / "latex" / "preprintstyle.cls", work / "preprintstyle.cls")
        folder = work / "example"
        for options in [*VARIANTS, "final"]:
            stem = "v_" + options.replace(",", "_")
            text = source.replace(r"\documentclass[cleveref]{preprintstyle}",
                                  rf"\documentclass[cleveref,{options}]{{preprintstyle}}")
            if text == source:
                sys.exit("main.tex: \\documentclass line not found")
            (folder / f"{stem}.tex").write_text(text)
            result = latexmk(folder, stem)
            log = (folder / f"{stem}.log").read_text(errors="replace")
            if options == "final":
                ok = result.returncode != 0 and "Placeholder left in a final version" in log
                print(f"option final: {'fails as intended' if ok else 'DID NOT FAIL'}")
                if not ok:
                    failures.append("final did not fail on \\ph{}")
                continue
            problems = log_problems(log) if result.returncode == 0 else [f"latexmk exit {result.returncode}"]
            print(f"option {options}: {'ok' if not problems else '; '.join(problems)}")
            failures += [f"{options}: {p}" for p in problems]

    for f in failures:
        print(f"FAILED: {f}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
