# Library bid plugin

Each entry composes a front section and one or more volumes. Register `tenderkit::Plugin` in `pyproject.toml`. Enable `bid-review` in `build.post-parse`. This workspace only uses the public Typeast extension points.

## Parse data with bid-data

Use a metadata-only Markdown file and compose it where the table should appear.

```yaml
---
parser: bid-data
dataset: prices
source: items.csv
---
```

The UTF-8 CSV must be in the template directory or a subdirectory. Headers are exact and IDs start with an uppercase ASCII letter. Values become literal Pandoc cells. The parser registers each CSV as a snapshot dependency.

- `prices` takes `id,item,unit,quantity,unit_price`. Use a positive integer quantity and a nonnegative price in yuan with up to two decimals. Arithmetic uses integer fen and the total must be below one trillion yuan.
- `matrix` takes `id,requirement,check`. Keep one row per requirement in review order.

## Join the response with bid-review

`[Project]{.value key=project}` reads `bid.project`. The entry supplies `edition`. A price table supplies `amount` and `capital`. A missing field stops parsing. Each level-one or level-two heading needs a unique Word bookmark ID of up to 40 characters, starting with an ASCII letter and continuing with letters, digits or underscores.

```markdown
# Service area {#scope}

[All three desks share one circulation ledger.]{.answer req=R01}
```

Give each requirement exactly one answer in a chapter. Use `status=满足` (default), `status=优于` or `status=偏离`. The hook builds the index under `Div.contents`, fills the matrix with plain text and links each row to its chapter. A missing, duplicate or unlisted answer fails parsing. Chapter numbers follow the entry’s composition order.

## Word styles and renderers

Run `typeast inspect styles` for the registered sets. Override defaults by key under `docx.styles`. For example, `BidBody` accepts `size-pt: 12` and appears as 投标正文 in Word.

- `transform::bid-volume` starts an exclusive section and exports its label. Do not nest volumes.
- `write::bid-front` uses `bid.front` for the cover and two levels of links with dot leaders and `PAGEREF` fields.
- `write::bid-prose` uses `bid.text` for three outline levels. Bookmarks stay inside their headings. Top-level headings start on a new page. Mark appendices with `.annex` and place `Div.caption` before a table for a chapter-relative number kept with the header.
- Put `![跨馆归还与预约取书时序](assets/transfer.svg){#fig_transfer width=15.4cm}` in its own paragraph in a technical chapter. `bid-review` numbers the Pandoc `Figure` caption by chapter and preserves the original image alt text. `svg-rasterize` converts SVGs to PNG before rendering. `write::bid-figure` centers each diagram and keeps it with the caption below.
- `write::bid-signature` keeps the lines in `Div.signoff` together. Use `Div.salutation` for the address and `Div.form-head`, `Div.unit` and `Div.note` for fields, units and notes.
- `write::bid-table` uses `bid.forms`. `Div.opening` expects a four-column table with two header rows. `Div.payments`, `Div.deviations`, `Div.calendar` and `Div.checklist` control column widths and alignment. The matrix links to the closest preceding level-one or level-two heading.
- `layout::bid-page` applies A4 margins, running labels and continuous page fields. Set `wide: true` on the matrix volume for landscape layout.

The default build does not run Word. Use the `pdf` profile with desktop Word on Windows to fill the page fields and export a PDF.
