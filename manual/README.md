# PackBox Studio user manual

English · [简体中文](README.zh-CN.md)

Rebuild the [original Markdown](https://github.com/sbarrak/packbox/blob/3b1b33e34500e1fe615dbfe2d486e818696c0c78/docs/PackBox-Studio-User-Manual.md) as an editable technical manual. Typeast reads [the manuscript](manuscript/main.md) and nine original PNGs. The [upstream DOCX](https://github.com/sbarrak/packbox/blob/3b1b33e34500e1fe615dbfe2d486e818696c0c78/docs/PackBox-Studio-User-Manual.docx) and [published PDF](https://github.com/sbarrak/packbox/blob/3b1b33e34500e1fe615dbfe2d486e818696c0c78/docs/PackBox-Studio-User-Manual.pdf) are comparison targets only.

[Editable Word manual](preview/PackBox-Studio-User-Manual.docx) · [30-page Word PDF](preview/PackBox-Studio-User-Manual.pdf) · [31-page print PDF](preview/PackBox-Studio-Print.pdf) · [Comparison and engine findings](FINDINGS.md) · [Credits](NOTICE.md)

<a href="preview/PackBox-Studio-User-Manual.pdf"><img width="31%" src="preview/pages/dieline.png" alt="Dieline and labels"></a>
<a href="manuscript/main.md"><img width="31%" src="preview/pages/screen.png" alt="PackBox Studio window"></a>
<a href="manuscript/defaults.yml"><img width="31%" src="preview/pages/reference.png" alt="Keyboard and mouse tables"></a>

## Build the manual

Run these commands from the examples repository with [uv](https://docs.astral.sh/uv/) and Python 3.10 or later. Both the standard build and the optional Word integration use [Typeast 0.2.0a12](https://pypi.org/project/typeast/0.2.0a12/) from PyPI. You can create the DOCX without Microsoft Word.

```sh
cd manual
uv sync --locked
uv run --locked typeast publish manuscript/main.md
```

Find the result in `output/PackBox-Studio-User-Manual.docx`. On Windows with desktop Word, use the two profiles below to reproduce the PDF previews.

```sh
uv sync --locked --extra word --extra compare
uv run --no-sync typeast publish manuscript/main.md --profile pdf
uv run --no-sync typeast publish manuscript/main.md --profile print
```

The default and `pdf` profiles follow the original DOCX. The `print` profile follows the upstream PDF’s pagination by keeping headings and figures with their following paragraphs. It generates a second Word file and PDF named `PackBox-Studio-Print` in `output/`.

## Try a change

Edit the first H1 in `manuscript/main.md` and rebuild. The title and page header change together. Edit a bold legend below an image to change the caption while keeping its short alternative text. Insert an H1 after a horizontal rule to start a new chapter. Document styles live in [defaults.yml](manuscript/defaults.yml).

| Stage | Responsibilities of [manualkit](src/manualkit/) and Typeast |
| --- | --- |
| Transform | Pair full captions with Pandoc figures, interpret chapter dividers and preserve straight quotes for UI labels. |
| Write | Format native tables, size illustrations, shade notices and commands, and maintain the original continuous step numbering. |
| Layout | Set the page geometry, running title and page field. |
| Post-publish | Both PDF profiles use the built-in `export-pdf` hook. Word repaginates before export so numbered steps continue across pages. |

## Verify the result

```sh
uv run --no-sync typeast inspect pipeline manuscript/main.md --final
uv run --no-sync python -m unittest discover -s tests -v
```

Tests use temporary workspaces and cover snapshot replay and a different manuscript. They do not need the original binaries. For a visual comparison, download the upstream DOCX linked above as `reference.docx` in this folder. Repaginate and export it with the same Word installation as `reference-word.pdf`. Save the original published PDF as `upstream.pdf`. With the comparison extra installed, run the command below. Both PDF checks verify that steps 1 through 42 run continuously across pages and sections. Omit both PDF options and their paths to check only Word structure and text. Keep reference files out of commits.

```sh
uv run --no-sync python tools/compare.py reference.docx output/PackBox-Studio-User-Manual.docx --pdf reference-word.pdf output/PackBox-Studio-User-Manual.pdf --print-pdf upstream.pdf output/PackBox-Studio-Print.pdf
```

The original [PackBox Studio project](https://github.com/sbarrak/packbox/blob/3b1b33e34500e1fe615dbfe2d486e818696c0c78/README.md) by sbarrak and this re-typesetting use the MIT license. This is an independent example. The manual remains in English.
