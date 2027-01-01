# Typeast Examples

English · [简体中文](README.zh-CN.md)

Each example is a self-contained [Typeast](https://github.com/chrisis58/typeast) workspace. Pick a folder, read its guide and run the commands there. Each workspace has its own `pyproject.toml`, `uv.lock`, source files and tests.

## [Article](article/README.md)

The workspace pins Typeast `0.2.0a11`. Build a six-page journal article and a one-page mathematics note with one Python plugin. Markdown sections, equations, figures, citations and CSV data become an editable Word document.

<a href="article/preview/MocoExtendProblem.pdf"><img width="31%" src="article/preview/pages/paper-1.png" alt="Journal article with publication sidebar"></a>
<a href="article/manuscript/paper/sections/showcases.md"><img width="31%" src="article/preview/pages/paper-4.png" alt="Three numbered equations"></a>
<a href="article/manuscript/paper/tables/costs.csv"><img width="31%" src="article/preview/pages/paper-5.png" alt="Plot and editable results table"></a>

[Workspace guide](article/README.md) · [Article DOCX](article/preview/MocoExtendProblem.docx) · [Article PDF](article/preview/MocoExtendProblem.pdf) · [Math note PDF](article/preview/GridPaths.pdf)

With [uv](https://docs.astral.sh/uv/) and Python 3.10 or newer, start with the short note. The DOCX build runs without Microsoft Word.

```sh
git clone https://github.com/chrisis58/typeast-examples.git
cd typeast-examples/article
uv sync --locked
uv run --locked typeast publish manuscript/brief/index.md
```

Open `output/brief/GridPaths.docx`. The [pipeline notes](article/preview/GridPaths.pipeline.md) list the Transform, Write and Layout rules that ran. Append `5,10,252` to [counts.csv](article/manuscript/brief/counts.csv) and publish again to see Table 1 grow by one row.

## [Community library bid](tender/README.md)

Build a 26-page Chinese proposal, a commercial offer and a separate technical response with Typeast `0.2.0a11`. One CSV drives the prices in all three commercial forms. The [response matrix](tender/preview/pages/matrix.png) links 20 requirements to individual clauses. The combined bid uses [25 named Word styles](tender/README.md#find-the-styles-in-the-documents), including a two-level contents page, three heading levels, grouped column headings, signature blocks and [numbered diagrams](tender/preview/pages/transfer.png).

<a href="tender/preview/Library-Bid.pdf"><img width="31%" src="tender/preview/pages/cover.png" alt="Fictional library bid cover"></a>
<a href="tender/manuscript/commercial/items.csv"><img width="31%" src="tender/preview/pages/prices.png" alt="Itemized CNY quotation"></a>
<a href="tender/manuscript/technical/schedule.md"><img width="31%" src="tender/preview/pages/schedule.png" alt="Eight-week implementation schedule"></a>

[Guide](tender/README.md) · [Bid DOCX](tender/preview/docx/Library-Bid.docx) · [Bid PDF](tender/preview/Library-Bid.pdf) · [Commercial PDF](tender/preview/Library-Price.pdf) · [Technical PDF](tender/preview/Library-Technical.pdf)

From the parent directory of your clone, run the following to create `output/Library-Bid.docx` in the tender workspace.

```sh
cd typeast-examples/tender
uv sync --locked
uv run --locked typeast publish manuscript/main.md
```

The [buyer’s brief](tender/BRIEF.md), proposal and data are original, fictional materials under the [MIT License](tender/LICENSE). No real bidder documents or third-party tender text were used.

## [PackBox Studio user manual](manual/README.md)

Rebuild a real software handbook from [its Markdown](manual/manuscript/main.md) and nine original illustrations. The 30-page Word edition and 31-page print edition include 16 editable tables, numbered procedures and a keyboard reference. The workspace pins [Typeast 0.2.0a12](https://pypi.org/project/typeast/0.2.0a12/) from PyPI.

<a href="manual/preview/PackBox-Studio-User-Manual.pdf"><img width="31%" src="manual/preview/pages/dieline.png" alt="Dieline and labels"></a>
<a href="manual/manuscript/main.md"><img width="31%" src="manual/preview/pages/screen.png" alt="PackBox Studio window"></a>
<a href="manual/manuscript/defaults.yml"><img width="31%" src="manual/preview/pages/reference.png" alt="Keyboard and mouse tables"></a>

[Guide](manual/README.md) · [Word](manual/preview/PackBox-Studio-User-Manual.docx) · [Word PDF](manual/preview/PackBox-Studio-User-Manual.pdf) · [Print PDF](manual/preview/PackBox-Studio-Print.pdf) · [Comparison](manual/FINDINGS.md) · [Source and MIT notices](manual/NOTICE.md)

Run `cd manual`, `uv sync --locked` and `uv run --locked typeast publish manuscript/main.md` from the repository root. The original manual and artwork are © 2026 sbarrak.

## [Real Earnings monthly report](report/README.md)

A single observation feeds a sentence, a Word column chart with an embedded Excel sheet and a table. Compare the May figures in the [May](report/preview/Real-Earnings-2025-05.pdf) and [June](report/preview/Real-Earnings-2025-06.pdf) issues to see how a later revision leaves the previous report intact.

<a href="report/preview/Real-Earnings-2025-06.docx"><img width="31%" src="report/preview/pages/chart.png" alt="Editable monthly chart"></a>
<a href="report/manuscript/data/2025-06.yml"><img width="31%" src="report/preview/pages/table.png" alt="Statistical table with decimal tabs"></a>
<a href="report/manuscript/technical.md"><img width="31%" src="report/preview/pages/note.png" alt="Two-column technical note"></a>

Run `cd report`, `uv sync --locked` and `uv run --locked typeast publish manuscript/main.md`. Add `--profile may` for the earlier issue. [BLS public-domain material and attribution](report/NOTICE.md) · [MIT code](report/LICENSE) · [Comparison](report/FINDINGS.md).

## [Arithmetic exam](exam/README.md)

One file holds 36 questions. In the [standard paper](exam/preview/KS2-Arithmetic-2024.pdf) question 20 uses a grid for long multiplication. The [large-print paper](exam/preview/KS2-Arithmetic-2024-Large.pdf) gives it an entire page. Only the [teacher key](exam/preview/KS2-Arithmetic-2024-Key.pdf) reads the answers. The tests read the typeset calculations back from Word and verify all 40 marks.

<a href="exam/preview/KS2-Arithmetic-2024.docx"><img width="31%" src="exam/preview/pages/grid.png" alt="A fraction and long multiplication on a Word grid"></a>
<a href="exam/manuscript/questions.md"><img width="31%" src="exam/preview/pages/large.png" alt="Large-print fractions and answer lines"></a>
<a href="exam/preview/KS2-Arithmetic-2024-Key.docx"><img width="31%" src="exam/preview/pages/key.png" alt="Teacher copy with results and marks"></a>

Run `cd exam`, `uv sync --locked` and `uv run --locked typeast publish manuscript/main.md`. Add `--profile large` or `--profile answers` to switch editions. Adapted from the Standards and Testing Agency’s 2024 KS2 mathematics tests. [Crown copyright and Open Government Licence v3.0](exam/NOTICE.md) · [MIT code](exam/LICENSE) · [Comparison](exam/FINDINGS.md).

## Versions and licenses

`main` lists the latest workspaces. Each workspace has its own version in `pyproject.toml`. For a tagged release, check out `<folder>-v<version>` and keep the matching `uv.lock`.

© 2026 Typeast Contributors. Original example code, documentation and the math note are available under the [MIT License](LICENSE). The journal article previews show a re-typeset [JOSS article by Sundararajan et al.](https://doi.org/10.21105/joss.07110) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [article notices](article/NOTICE.md) for attribution, changes and the terms for fonts, artwork and citation styles.
