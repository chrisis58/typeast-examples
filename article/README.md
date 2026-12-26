# Typeast Article Example

English · [简体中文](README.zh-CN.md) · [All examples](../README.md)

This standalone workspace builds editable Word documents from Markdown and CSV with [Typeast](https://github.com/chrisis58/typeast) 0.2.0a2. Two articles share the same [plugin](src/articlekit/__init__.py) and [build queues](manuscript/defaults.yml).

| Article source | Features | Preview |
| --- | --- | --- |
| [MocoExtendProblem](manuscript/paper/index.md) | Composed sections, cross-file references, equations, [CSV data](manuscript/paper/tables/costs.csv), citations and a [journal sidebar](manuscript/paper/issue.yml) | [DOCX](preview/MocoExtendProblem.docx) · [PDF](preview/MocoExtendProblem.pdf) · [Pipeline](preview/MocoExtendProblem.pipeline.md) |
| [Counting paths on a square grid](manuscript/brief/index.md) | A plain article with one equation, a CSV table and a Markdown table | [DOCX](preview/GridPaths.docx) · [PDF](preview/GridPaths.pdf) · [Pipeline](preview/GridPaths.pipeline.md) |

Try appending `5,10,252` to [the short article’s CSV](manuscript/brief/counts.csv) and rebuilding it. The first table grows by one row. The second table and all reference numbers stay the same. Remove the extra row to restore the example.

## Build both articles

Run these commands in the `article/` workspace. Rebuilding writes to `output/` and leaves the checked-in `preview/` files untouched. Install uv and use Python 3.10 or newer. The first sync normally needs network access. The default DOCX build works without Microsoft Word.

```powershell
uv sync --locked
uv run --locked typeast inspect pipeline manuscript/paper/index.md --format plain
uv run --locked typeast check manuscript/paper/index.md
uv run --locked typeast check manuscript/brief/index.md
uv run --locked typeast publish manuscript/paper/index.md --no-diff
uv run --locked typeast publish manuscript/brief/index.md --no-diff
uv run --locked python -m unittest discover -s tests
uv run --locked python tools/verify.py
```

Find the results in `output/paper/` and `output/brief/`. A portable `.pipeline.md` records the document digest and extension statistics. The engine writes the complete publication trace into the local `.build.json` after the last callback returns. This report contains local paths.

For a quick preview, skip font embedding and the publication callbacks.

```powershell
uv run --locked typeast render manuscript/paper/index.md --profile draft -o output/draft.docx
```

To export a PDF alongside the DOCX, use the optional Word dependencies and the built-in `export-pdf` action on Windows with desktop Word.

```powershell
uv run --locked --extra word typeast publish manuscript/paper/index.md --profile pdf --no-diff
uv run --locked --extra word typeast publish manuscript/brief/index.md --profile pdf --no-diff
```

The [six page previews](preview/pages/) are rendered from the checked-in PDF. After verifying a new PDF, regenerate them with Poppler from `article/`.

```sh
pdftoppm -scale-to 1200 -png preview/MocoExtendProblem.pdf preview/pages/paper
```

## Start an article

Create `manuscript/my-article/index.md` and publish that path. A title is required. The byline, affiliation keys, ORCIDs, short title, issue information, figures and bibliography are optional.

```markdown
---
title: Sums of consecutive numbers
renderer: article
layout: article-page
authors:
  - name: Example Author
---

# A useful identity

Pairing the first term with the last gives [](#eq_sum).

::: {#eq_sum}

$$
S_n = \frac{n(n+1)}{2}
$$

:::
```

To add a chapter, put `[Methods](methods.md){.compose #methods}` in its own paragraph. The child template declares `renderer: section`, `heading: Methods` and optionally `level: 1`. Use this renderer for multiple prose fragments within an article so they share one Word section without exporting conflicting running titles.

Use `![Caption](figure.png){#fig_demo width=180pt}` for a figure and `[](#fig_demo)` for its automatically numbered link. An explicit description like `[the diagram](#fig_demo)` keeps its wording. The prefixes `fig_`, `tab_` and `eq_` identify numbered objects. Keep IDs unique, at most 40 ASCII letters, digits and underscores. Unlabelled displays stay unnumbered. The [brief](manuscript/brief/index.md) shows a named native Markdown table.

To include a dataset, write `[Results](tables/results.md){.compose}`. In the table template, `source` points to a UTF-8 CSV in the same folder or below. The header supplies the column names. `math-columns` selects one-based columns containing TeX expressions without delimiters. All other cells are treated as literal values. `widths` assigns relative weights or defaults to equal widths.

```markdown
---
parser: csv-table
renderer: data-table
source: results.csv
anchor: tab_results
math-columns: [1]
widths: [2, 3, 3]
---

Performance by model.
```

## Follow the extensions

| Stage | Responsibility |
| --- | --- |
| [pre-parse](src/articlekit/inputs.py) | `author-index` resolves named affiliations in order of first use. |
| [parser](src/articlekit/inputs.py) | Built-in `markdown` composes the manuscript. `csv-table` reads a dataset and a Markdown caption into a native Pandoc table. |
| [post-parse](src/articlekit/content.py) | `cross-references` indexes named objects, resolves forward links and keeps the number with its label. |
| [pre-render](src/articlekit/content.py) | `local-images` checks artwork and fills missing dimensions from the available A4 column width. |
| [renderer](src/articlekit/content.py) | `section` adds a heading. `data-table` assigns widths to a single CSV or Markdown table. `article` owns the section and exports its metadata. |
| [layout](src/articlekit/layout.py) | `article-page` combines `ctx.exports` with injected page and publication settings. It adds running furniture and an optional sidebar. |
| [post-render](src/articlekit/body.py) | `print-styles` formats editable body content, equations, code and links. `embed-fonts` [embeds the theme fonts](src/articlekit/embed.py). |
| [pre-publish](src/articlekit/release.py) | `check-links` validates internal targets and rejects private paths in the DOCX package. |
| [post-publish](src/articlekit/release.py) | `build-notes` checks the on-disk digest and writes a portable summary. The PDF profile also runs `export-pdf`. |

Inspect individual extensions in English or add `--lang zh-CN` to read the Chinese guides.

```powershell
uv run --locked typeast inspect parsers csv-table
uv run --locked typeast inspect renderers article
uv run --locked typeast inspect hooks cross-references
uv run --locked typeast inspect layouts article-page
uv run --locked typeast inspect styles article.math
```

## Layout and verification

The theme targets single-section English articles on A4. Omit `provide.publication` for the plain layout. The journal sidebar needs at least 129 pt of left margin. Asset and font folders are configured in [pyproject.toml](pyproject.toml). The embedded font names MEP Sans and MEP Small identify the bundled typefaces. Use your own authorized marks for new publications. Different paper sizes or multi-section numbering require layout changes.

The archived [author manuscript](reference/paper.md) and [journal PDF](reference/joss.07110.pdf) serve as references only. The [acceptance script](tools/verify.py) holds the example-specific expectations separately from the extensions. The engine is free to paginate each article from its content.

## License

Copyright © 2026 Typeast Contributors. The [MIT License](LICENSE) covers the original code, documentation and [grid paths example](manuscript/brief/index.md) in this workspace.

The [JOSS paper by Sundararajan et al.](https://doi.org/10.21105/joss.07110), its figures and the adapted article remain under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [APA citation style](manuscript/apa.csl) retains its CC BY-SA 3.0 notice. The fonts, journal masthead and icons retain their respective licences and rights, including when embedded in previews. See [NOTICE.md](NOTICE.md) for sources, changes, attribution and font licences.
