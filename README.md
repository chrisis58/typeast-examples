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

## Versions and licenses

`main` lists the latest workspaces. Each workspace has its own version in `pyproject.toml`. For a tagged release, check out `<folder>-v<version>` and keep the matching `uv.lock`.

© 2026 Typeast Contributors. Original example code, documentation and the math note are available under the [MIT License](LICENSE). The journal article previews show a re-typeset [JOSS article by Sundararajan et al.](https://doi.org/10.21105/joss.07110) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [article notices](article/NOTICE.md) for attribution, changes and the terms for fonts, artwork and citation styles.
