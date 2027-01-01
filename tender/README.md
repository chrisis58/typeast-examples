# A bid for a community library system

English · [简体中文](README.zh-CN.md) · [All examples](../README.md)

A reader returns a book at the east branch. Another reader has reserved it at the west branch. Follow the handoff from the [fictional buyer’s brief](BRIEF.md) through the [technical response](manuscript/technical/scope.md) to the [acceptance tests](manuscript/technical/acceptance.md). The proposal is written in Chinese.

<a href="preview/Library-Bid.pdf"><img width="31%" src="preview/pages/cover.png" alt="Fictional library bid cover"></a>
<a href="manuscript/commercial/items.csv"><img width="31%" src="preview/pages/prices.png" alt="Itemized CNY quotation"></a>
<a href="manuscript/technical/schedule.md"><img width="31%" src="preview/pages/schedule.png" alt="Eight-week implementation schedule"></a>

| Edition | Source | Editable Word | Word PDF |
| --- | --- | --- | --- |
| Complete bid | [main.md](manuscript/main.md) | [Library-Bid.docx](preview/docx/Library-Bid.docx) | [26 pages](preview/Library-Bid.pdf) |
| Commercial offer | [commercial.md](manuscript/commercial.md) | [Library-Price.docx](preview/docx/Library-Price.docx) | [7 pages](preview/Library-Price.pdf) |
| Technical response, no prices | [technical.md](manuscript/technical.md) | [Library-Technical.docx](preview/docx/Library-Technical.docx) | [21 pages](preview/Library-Technical.pdf) |

## Find the styles in the documents

The combined bid uses all 25 named Word styles in [three Typeast style sets](src/tenderkit/styles.py). A thin line and bold dark red text highlight the fiction notice on each cover. Signatures, seals and inspection results are blank.

| Style set | Where to look | Features |
| --- | --- | --- |
| `bid.front` · 8 styles | [Cover](preview/pages/cover.png), [contents](preview/pages/contents.png) | Project, edition, particulars, notice, two levels of links with dot leaders and page fields |
| `bid.text` · 12 styles | [Letter](manuscript/commercial/letter.md), [technical chapters](manuscript/technical/index.md), [cutover form](preview/pages/release.png) | Three heading levels, address, body, signature block, form fields, units, diagrams, numbered captions and notes |
| `bid.forms` · 5 styles | [Opening sheet](preview/pages/opening.png), [prices](preview/pages/prices.png), [schedule](preview/pages/schedule.png), [responses](preview/pages/matrix.png) | Grid, grouped column headings, cells, amounts and landscape tables with repeated headers |

Run `uv run --locked typeast inspect styles` to see which renderers use each set. R01 links to clause 6.1 in the combined bid and 1.1 in the technical volume. Rebuilding from Markdown updates the clause, figure and table numbers and the contents.

The [transfer diagram](preview/pages/transfer.png) marks the physical handover with a dashed arrow. The [recovery timeline](preview/pages/recovery.png) separates the data loss window before an outage from the recovery deadline after it. Edit [transfer.svg](manuscript/technical/assets/transfer.svg) or [recovery.svg](manuscript/technical/assets/recovery.svg) and rebuild with a Chinese font such as SimSun or Noto Serif CJK SC installed.

See the [article example](../article/README.md) for equations, cross-file references, a bibliography and a journal sidebar. This bid identifies the bidder. Anonymous submissions, actual credentials and interactive signing controls are outside its scope.

## Build the documents

Use Python 3.10 or later and [uv](https://docs.astral.sh/uv/) in `tender/`. This workspace pins Typeast `0.2.0a13` and includes Pandoc. The default build writes editable documents to `output/` without launching Word.

```sh
uv sync --locked
uv run --locked typeast publish manuscript/main.md
uv run --locked typeast publish manuscript/commercial.md
uv run --locked typeast publish manuscript/technical.md
```

Open `output/Library-Bid.docx`. The chapter names are links. To fill in the page references shown as dashes, select the document in desktop Word and update its fields with Ctrl+A, then F9. Pagination can vary with fonts. The previews use SimSun for Chinese and primarily Times New Roman for Latin text and numbers.

## Try two edits

1. In [items.csv](manuscript/commercial/items.csv), change the P08 unit price from `1625.50` to `1625.75`. Rebuild the commercial offer. Four sessions add exactly one yuan to the total, from 151,712.00 to 151,713.00. Compare the letter, opening summary and price table. The technical entry never loads the price file.
2. In [scope.md](manuscript/technical/scope.md), edit the sentence marked `{.answer req=R01}`. Rebuild the technical response. The [landscape matrix](preview/pages/matrix.png) quotes the revised sentence and links back to the chapter. Remove the marker and run `parse` to see the missing response reported before Word is involved.

Undo the trial edits before comparing with the published samples. Edit shared project facts in [defaults.yml](manuscript/defaults.yml). Keep the [requirements](manuscript/matrix/requirements.csv) in review order. The [plugin guide](src/tenderkit/docs/bid.md) explains how the CSV parser, post-parse checks, bookmarks and section rules work.

## Inspect and test

```sh
uv run --locked typeast parse manuscript/main.md --json
uv run --locked typeast inspect pipeline manuscript/main.md --final
uv run --locked typeast inspect renderer write::bid-table --lang en
uv run --locked python -m unittest discover -s tests -v
```

Tests edit temporary copies, exercise each entry and compare a live render with a restored parse snapshot. The sample checks coverage and arithmetic. Reviewers still decide whether an answer actually meets the requirement.

## Reproduce the previews

On Windows with desktop Word, the `pdf` profile updates the page fields and exports PDFs. Close any existing output files first.

```sh
uv run --locked --extra word typeast publish manuscript/main.md --profile pdf
uv run --locked --extra word typeast publish manuscript/commercial.md --profile pdf
uv run --locked --extra word typeast publish manuscript/technical.md --profile pdf
```

Check the page breaks and links visually. To refresh `preview/`, run `uv run --no-project --with pymupdf python tools/preview.py`. It checks the three reports, matches page references with PDF destinations, removes the local editor name from DOCX copies and renders sample pages. PyMuPDF is only used to prepare previews.

## Layout reference

The [cover](https://swj.beijing.gov.cn/zwgk/zfcg/zbcjgg/202504/P020250401554875009221.pdf#page=1) and [bid forms on pages 79–82](https://swj.beijing.gov.cn/zwgk/zfcg/zbcjgg/202504/P020250401554875009221.pdf#page=79) of a procurement document published by the Beijing Water Authority informed the layout. The example uses 12 pt SimSun body text, centered chapter headings, thin black table grids and dots to mark active weeks in print. It retains a linked contents page, running volume labels and continuous pagination. Follow the specific buyer’s instructions for an actual submission.

## Provenance

Both SVGs are original drawings. The workflow draws on [Fudan University Library’s guide to borrowing across branches](https://library.fudan.edu.cn/xszl/e7/43/c42133a517955/page.htm). The timeline follows [AWS’s explanation of recovery time and recovery point objectives](https://docs.aws.amazon.com/zh_cn/whitepapers/latest/disaster-recovery-workloads-on-aws/business-continuity-plan-bcp.html). The locations, identifiers and time limits belong to the fictional project.

The project, organizations, requirements, pricing, sample records and proposal were created for this example. No real tender, bidder documents, signatures, seals or third-party illustrations were used. The examples are illustrative and have no transactional effect. The original text, diagrams, data, code and documentation are available under the [MIT License](LICENSE), © 2026 Typeast Contributors. No font installation files are distributed.
