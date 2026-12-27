"""Check that the Zotero style word/preprint-style-acs.csl writes references as achemso.bst does (preprint-style v0.1.0).

    python tools/check_csl.py

Renders tools/csl_check_items.json with pandoc (--citeproc) and the style, then compares entry by entry:

1. the five example references with latex/example/main.bbl, which latexmk writes when it builds main.tex;
2. synthetic records with 2, 15 and 16 authors and one without a DOI with what achemso.bst writes for the same
   records (all authors up to 15; from 16 the first author and "et al."; no DOI, no link);
3. the five example references with the reference list of word/example.docx (text only).

The example records are Crossref's metadata as Zotero imports them by DOI; two fields are set as in
latex/example/example.bib (the page of Wong 2011 is "441", not "441-441"; the article number of Wilkinson 2016 is
the page). Needs pandoc 3 on PATH.
"""

from __future__ import annotations

import html
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSL = ROOT / "word" / "preprint-style-acs.csl"
ITEMS = ROOT / "tools" / "csl_check_items.json"
BBL = ROOT / "latex" / "example" / "main.bbl"
DOCX = ROOT / "word" / "example.docx"
EXAMPLE_KEYS = ["wong2011", "hunter2007", "harris2020", "virtanen2020", "wilkinson2016"]
NAMES15 = "; ".join(f"Author{i}, A. B." for i in range(1, 16))
EXPECTED = {  # achemso.bst output for the same records (checked with TeX Live 2025)
    "authors2": "Author1, A. B.; Author2, A. B. Synthetic record. *Journal of Tests* **2020**, *12*, 100–110, "
    "DOI: 10.0000/authors2.",
    "authors15": f"{NAMES15} Synthetic record. *Journal of Tests* **2020**, *12*, 100–110, DOI: 10.0000/authors15.",
    "authors16": "Author1, A. B. et al. Synthetic record. *Journal of Tests* **2020**, *12*, 100–110, "
    "DOI: 10.0000/authors16.",
    "nodoi": "Author, C. Synthetic record without DOI. *Journal of Tests* **2019**, *4*, 7.",
}


def render() -> dict[str, str]:
    with tempfile.TemporaryDirectory() as tmp:
        doc = Path(tmp) / "refs.md"
        doc.write_text('---\nnocite: "@*"\n---\n')
        out = subprocess.run(
            ["pandoc", str(doc), "--citeproc", f"--csl={CSL}", f"--bibliography={ITEMS}", "-t", "html",
             "--wrap=none"],
            capture_output=True, text=True, check=True,
        ).stdout
    entries = {}
    for key, body in re.findall(r'<div id="ref-([^"]+)" class="csl-entry"[^>]*>(.*?)</div>\s*</div>', out, re.S):
        text = re.search(r'<div class="csl-right-inline">(.*)', body, re.S).group(1)
        text = re.sub(r"</?em>", "*", text)
        text = re.sub(r"</?strong>", "**", text)
        text = html.unescape(re.sub(r"<[^>]+>", "", text))
        entries[key] = " ".join(text.split())
    return entries


def latex_entries() -> dict[str, str]:
    bbl = BBL.read_text()
    entries = {}
    for key, body in re.findall(r"\\bibitem\[[^\]]*\]\{([^}]*)\}\n(.*?)\\relax", bbl, re.S):
        e = " ".join(body.split()).replace("~", " ").replace(r"\latin{et al.}", "et al.").replace(r"\&", "&")
        e = e.replace("--", "–")
        e = re.sub(r"\\emph\{([^}]*)\}", r"*\1*", e)
        e = re.sub(r"\\textbf\{([^}]*)\}", r"**\1**", e)
        e = re.sub(r"\\doi\{([^}]*)\}", r"\1", e)
        entries[key] = " ".join(e.split()) + "."
    return entries


def docx_entries() -> list[str]:
    xml = zipfile.ZipFile(DOCX).read("word/document.xml").decode()
    out = []
    for para in re.findall(r"<w:p>(?:(?!</w:p>).)*?<w:pStyle w:val=\"Bibliography\"/>.*?</w:p>", xml, re.S):
        text = html.unescape("".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", para)))
        out.append(re.sub(r"^\(\d+\)", "", text).strip())
    return out


def plain(text: str) -> str:
    return text.replace("*", "")


def main() -> int:
    got = render()
    failures = 0

    def report(label: str, expected: str, actual: str | None) -> None:
        nonlocal failures
        if expected == actual:
            print(f"{label}: identical")
        else:
            failures += 1
            print(f"{label}: DIFFERENT\n  expected: {expected}\n  CSL:      {actual}")

    latex = latex_entries() if BBL.exists() else {}
    if not latex:
        print(f"{BBL.relative_to(ROOT)} missing: build latex/example/main.tex first")
        failures += 1
    for key in EXAMPLE_KEYS:
        if key in latex:
            report(f"{key} (LaTeX)", latex[key], got.get(key))
    for key, expected in EXPECTED.items():
        report(f"{key} (achemso rule)", expected, got.get(key))
    for key, text in zip(EXAMPLE_KEYS, docx_entries(), strict=True):
        report(f"{key} (Word example)", plain(got.get(key, "")), text)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
