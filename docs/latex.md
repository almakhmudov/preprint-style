# preprint-style in LaTeX

The class `latex/preprintstyle.cls` is built on `article` and needs pdfLaTeX with LaTeX 2023-11-01 or newer
(TeX Live 2024, or TeX Live 2023 updated); it was tested with TeX Live 2025. Build with `latexmk -pdf main.tex`.
The example is [`latex/example/main.tex`](../latex/example/main.tex), with its supplement
[`supplement.tex`](../latex/example/supplement.tex).

## Options

| option | effect |
|---|---|
| `a4paper` (default), `letterpaper` | paper size; the text block stays 177.8 mm wide |
| `si` | supplementary information: one column across the text block, body 11 / 14 pt, S before the numbers of sections, equations, figures, tables and pages, the label "Supplementary Information" above the title, no abstract or keywords |
| `lineno` | line numbers for review copies |
| `noplaceholders` | every `\ph{}` left in the text is an error, so the build fails |

Other options go to `article`.

## Title block and page 1

| command | effect |
|---|---|
| `\title{...}`, `\runningtitle{...}` | title; short title for the running head (default: the title) |
| `\author[marks]{name}` | an author; marks are the affiliation numbers, `*` for the corresponding author |
| `\orcid{0000-0000-0000-0000}` | after its `\author`: a green "iD" linked to orcid.org |
| `\affiliation[mark]{address}` | one affiliation per line |
| `\email{address}` | the corresponding author's address; several allowed |
| `\runningauthor{...}` | running head, right ("Author et al.") |
| `\version{2}`, `\date{...}` | the date line, "Version 2, 27 December 2026"; the date defaults to today, `\date{}` leaves it out |
| `\preprintnotice{...}` | a line above the page number on page 1, for the licence and "not peer reviewed"; none by default |
| `abstract` environment, `\keywords{...}` | between two rules under the title block; before `\maketitle` |

## Text

| command | effect |
|---|---|
| `\ph{text}` | placeholder in bold red; the log counts those left |
| `\panel{a}` | a panel letter as in figure-style: (a) |
| `\cite{key}` | superscript number; write it before the punctuation, it moves after it |
| `\cref`, `\Cref` | cleveref, always loaded: "Figure 1", "Table 1", "Eq. (1)" |

The class loads amsmath, newtxmath, siunitx, mhchem (version 4), booktabs, graphicx, microtype, caption, titlesec,
fancyhdr, enumitem, xcolor, achemso, hyperref and cleveref. Tables are set in the sans-serif font at 8 pt with
booktabs rules. Include figures at their natural size, without `width=`, so that 8 pt lettering stays 8 pt. The
statements after the conclusions are unnumbered sections (`\section*`); the example has them in the usual order:
Supporting Information, Author contributions, Conflicts of interest, Funding, Data availability, Acknowledgements.

## Supplementary information

With the option `si` the text runs in one column across the whole 177.8 mm block, so a figure drawn for the full
width of the main text keeps its size. Centre a narrower figure or table, with its caption as wide as the float,
through `\captionbox` of the caption package. A caption of one line is centred; a longer one is justified to the
width of the float, with its last line flush left:

```latex
\begin{figure}[htb]
  \centering
  \captionbox{Caption of the figure.\label{fig:s2}}{\includegraphics{figures/column}}
\end{figure}
```

A table works the same way, with the tabular as the second argument; its caption stays above it.

## References

ACS style with article titles and DOIs: `achemso.bst` through the achemso package (natbib, superscript numbers,
sorted and compressed, reference numbers in parentheses). achemso writes its settings to `acs-<jobname>.bib` next
to the document; keep that file out of version control. Author lists longer than 15 names are cut to the first
author and "et al.".
