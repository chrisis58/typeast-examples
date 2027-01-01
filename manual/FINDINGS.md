# Reproduction notes

[简体中文](FINDINGS.zh-CN.md) · [Verification commands](README.md#verify-the-result) · [Sources](NOTICE.md)

## Two reference editions

[Typeast 289214b](https://github.com/chrisis58/typeast/commit/289214bb85db081880c0d10f771c3f0c1e1324ca) and Pandoc 3.8.2.1 produced the editable manual. Desktop Word 16.0 on Windows exported both the upstream DOCX and the new DOCX as 30 pages. Both files were opened read-only and repaginated just before export.

The upstream PDF has 31 pages. Its producer is LibreOffice 24.2, with Carlito and DejaVu Sans Mono among the actual fonts. The upstream DOCX specifies Calibri and Consolas. Part 5 takes an extra page in the published PDF. Part 6 starts on page 24 in Word and page 25 in the upstream PDF. The plugin follows the chapter structure and lets the content flow between chapter dividers.

The separate `print` profile matches the published PDF’s 31 pages. It keeps headings with their content and pictures with their legends, applies widow control to prose, permits table cells to split and reduces the bottom margin from 57 to 55 pt. No page-number conditions are involved. The fold sequence and legend stay together on page 22. Font rendering, kerning and wrapping still vary between Word and LibreOffice.

## Checks

- Both DOCX files have the same A4 geometry, margins, header and footer distances, and table dimensions in rows and columns. They contain 368 body paragraphs, 16 tables, 236 cells and nine pictures with identical display dimensions and matching sets of embedded SHA-256 digests.
- Seven paragraphs and five cells in the reference display literal backticks or asterisks from nested markup. The new edition renders the code and emphasis. Removing these delimiters from the differing original strings yields the same text in every paragraph and cell.
- [The comparison tool](tools/compare.py) rasterized the two Word exports with PDFium at 96 dpi. Extracted line counts matched on every page. A pixel counted if any RGB channel differed by more than 16. Across both renders 0.0801% of positions crossed that threshold. There were no such pixels on 21 pages. Pages 5, 6, 7, 10, 11, 14, 17, 26 and 29 differed, with a maximum of 0.470% on one page. These measurements apply to this environment.
- For the 31-page edition, the first ten normalized characters of each page’s first and last body lines agree with the published PDF. PDF extraction differs on pages 14 and 27 around a Command key and a hyphenated command. These two PDF renderers are not compared pixel by pixel.
- The 30-page Word reference numbers procedures continuously, splits a table row across pages 9 and 10 and ends page 19 with the next step heading. These choices are preserved. Check page flow after editing.

## Engine fixes and verification

The workspace now pins [Typeast 0.2.0a13](https://pypi.org/project/typeast/0.2.0a13/). Both editions matched the a12 builds in text and rendered pixels at 144 dpi on all 30 Word pages and 31 print pages. Checks covered 16 tables, 236 cells and nine figures. The original preview checks follow.

The previews use [Typeast 0.2.0a12 from PyPI](https://pypi.org/project/typeast/0.2.0a12/). We rebuilt the default, `pdf` and `print` profiles with the release and [development commit 6451db0](https://github.com/chrisis58/typeast/commit/6451db0107af5c4b7f0e9c5d6c33e0fa203de42e) on the same computer. After unpacking each DOCX, only the creation and modification timestamps in `docProps/core.xml` differed. Both Word exports matched their development builds and the earlier previews page by page. All 61 pages had identical extracted text and identical RGB pixels at 96 dpi. Both editions numbered the instructions from 1 through 42 without restarting.

### P1 · Numbering across page breaks

In Word 16.0, calling `ExportAsFixedFormat` immediately after opening the upstream DOCX read-only restarted the list on page 6 at 1 after step 4. Both generated DOCX files reproduced the problem. Reading `ListParagraphs.Count` had no effect. The built-in `export-pdf` now calls `Repaginate()` before export without updating fields or saving the document. Both profiles continue at step 5. Look for `repaginate` in `export-pdf.report.timings_seconds`. The manual no longer needs a local export hook.

### Other issues reproduced in a minimal workspace

| Priority | Initial observation | Current behavior |
| --- | --- | --- |
| P2 | Setting heading sizes to 17, 13.5 and 11.5 points left `w:szCs` at 40, 32 and 28 half-points. | With `size-pt`, both `w:sz` and `w:szCs` read 34, 27 and 23 half-points. Layout no longer patches sizes. |
| P2 | YAML alias errors in `defaults.yml` only identified the file. | `invalid_template` identifies the line, column and where available the key, and suggests `include` for shared values. |
| P2 | An explicit source path silently bypassed the obsolete `[tool.typeast].entry`. | `invalid_workspace` identifies the key. Remove it and pass the source path directly. |
| P3 | Empty `build` and `manual` properties appeared in `docProps/custom.xml`. | The Writer removes empty text placeholders for top-level mappings and preserves scalar values, including explicit empty strings. |

## Local conventions

Pandoc reads two blank pipe-table headers as empty TableHead nodes. The grid rule restores the pale band without treating the first data record as labels. Bold figure legends, continuous instructions and page breaks at chapter dividers are publication choices for this manual. The rules do not branch on product names, literal headings or page numbers.
