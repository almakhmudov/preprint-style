# preprint-style

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25699082-blue)](https://doi.org/10.5281/zenodo.25699082)

One look for preprints and their supplementary information, in LaTeX and in Word: the same A4 page, two columns of
85 mm in a 177.8 mm text block, fonts, sizes, headings, captions, tables and ACS-style references. Figures drawn at
their printed size with the matching figure style, [figure-style](https://github.com/almakhmudov/figure-style), go
in at 100 %.

![Page 1 of the example in LaTeX (left) and in Word (right)](docs/latex-word.png)

The examples, with dummy content: [main text](latex/example/main.pdf) and
[supplement](latex/example/supplement.pdf) in LaTeX; [main text](word/example.pdf) and
[supplement](word/example-si.pdf) in Word. Matching figure style:
[figure-style](https://github.com/almakhmudov/figure-style).

## Installation

Copy the files into the project, pinned to one version, so that the manuscript does not change when the style does:

```sh
v=v0.1.1
base=https://raw.githubusercontent.com/almakhmudov/preprint-style/$v
curl -LO $base/latex/preprintstyle.cls          # LaTeX
curl -LO $base/word/preprint-style.dotx         # Word, main text
curl -LO $base/word/preprint-style-si.dotx      # Word, supplementary information
curl -LO $base/word/preprint-style-acs.csl      # Zotero citation style for Word
```

Each file names its version. `SHA256SUMS` lists the checksums of the four files for checking a copy later.

## Quick start

**LaTeX** (pdfLaTeX, LaTeX 2023-11-01 or newer):

```latex
\documentclass{preprintstyle}       % options: letterpaper, si, lineno, noplaceholders
\title{Title of the article}
\author[1,*]{First Author} \orcid{0000-0000-0000-0000}
\affiliation[1]{Department, Institution, Postcode City, Country}
\email{name@example.org}
\version{1}                         % date line: "Version 1, <today>"
\preprintnotice{This preprint has not been peer reviewed. Licence: CC BY 4.0.}
\begin{abstract} ... \end{abstract}
\keywords{keyword; keyword}
\begin{document}
\maketitle
...
\bibliography{references}
\end{document}
```

Build with `latexmk -pdf main.tex`. The option `si` sets the supplementary information: one column across the
text block, numbers with S.

**Word:** open `preprint-style.dotx` (or `-si.dotx` for a supplement) to start a document, replace the sample text,
and apply the styles from the Styles pane. Install `preprint-style-acs.csl` in Zotero and choose "ACS
(preprint-style)" in Word.

## Documentation

- [LaTeX](docs/latex.md): options, commands, references, supplement.
- [Word](docs/word.md): styles, sections, captions, Zotero, and the known differences from LaTeX.
- [Style guide](STYLE_GUIDE.md): every number of the page and type, and the reasons for them.
- [Changelog](CHANGELOG.md) and [contributing](CONTRIBUTING.md).

## How to cite

Cite the version you used, with its own DOI. For version 0.1.1:

> Makhmudov, A. (2026). *preprint-style* (Version v0.1.1) [Computer software]. Zenodo.
> https://doi.org/10.5281/zenodo.25699438

| version | DOI |
|---|---|
| all versions (resolves to the latest) | [10.5281/zenodo.25699082](https://doi.org/10.5281/zenodo.25699082) |
| 0.1.1 | [10.5281/zenodo.25699438](https://doi.org/10.5281/zenodo.25699438) |
| 0.1.0 | [10.5281/zenodo.25699083](https://doi.org/10.5281/zenodo.25699083) |

"Cite this repository" on GitHub reads [`CITATION.cff`](CITATION.cff) and gives the DOI of all versions.

## Licence

MIT (see [`LICENSE`](LICENSE)), except `word/preprint-style-acs.csl`, which is under
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) like the CSL style it is derived from.
