# Contributing

The LaTeX class and the Word templates share their numbers: a change to one is made in both, in
`latex/preprintstyle.cls` and `tools/build_dotx.py`, then the templates, the examples and the pictures are built
again. The reasons behind each number are in [`STYLE_GUIDE.md`](STYLE_GUIDE.md); record a new decision in its
decision log.

## Tasks

The tools run with [pixi](https://pixi.sh); the LaTeX tasks need TeX Live on `PATH`.

```sh
pixi run dotx            # write the Word templates, word/example.docx and word/example-si.docx
pixi run reproducible    # build again and compare: the same file, or the same XML parts
pixi run check-dotx      # list every style with font, size and spacing, and the sections
pixi run latex           # build the LaTeX examples
pixi run check-latex     # examples, option variants, noplaceholders, embedded fonts, words inside the block
pixi run check-bbox      # every word of the four example PDFs inside the text block
pixi run check-csl       # the Zotero style against the LaTeX references (pandoc)
pixi run -e figures figures   # draw the example figures with figure-style v0.5.0
pixi run -e figures compare   # docs/latex-word.png and docs/latex-word-si.png
pixi run checksums       # write SHA256SUMS after a change to a distributed file
```

## Word examples as PDF

`word/example.pdf` and `word/example-si.pdf` are exported by Microsoft Word for Mac, then given their title and
authors, which the export leaves out:

```sh
osascript tools/word_to_pdf.applescript "$PWD/word/example.docx" "$PWD/word/example.pdf"
python tools/pdf_info.py word/example.pdf "A two-column preprint set with preprint-style: page, type and references" "Ada Example, Ben Sample, Cleo Placeholder"
```

and the same for `example-si`.

## Versions

Semantic versions with tags `vX.Y.Z`. A change that alters how an existing document looks is at least a minor
version. Each distributed file names its version: the class in `\ProvidesClass` and its first line, the templates
in their document properties. Record every change in [`CHANGELOG.md`](CHANGELOG.md).
