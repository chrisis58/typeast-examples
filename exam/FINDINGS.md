# Booklet comparison

[简体中文](FINDINGS.zh-CN.md) · [Build and compare](README.md#build) · [Official sources](NOTICE.md)

## Results

The [comparison tool](tools/compare.py) checks the SHA-256 of each official paper and compares it to the corresponding Word PDF. It checks page size, page count, question order, operators, digits, stacked fractions, superscripts and the edges of the response areas. It reads the PDFs independently of the Markdown.

| Pupil edition | Pages with questions | Matching prompts and answer spaces | Largest question number shift | Largest answer edge shift |
| --- | --- | ---: | ---: | ---: |
| Standard, 20 pages | 4–17 | 36/36 | 5.68 pt | 7.25 pt |
| Modified large print, 24 pages | 4–20 | 36/36 | 5.79 pt | 9.94 pt |

Shifts are the largest change along either axis in PDF points. In the standard paper, question 23 starts slightly higher in the original. Large-print line lengths vary in the original. The reprint uses a consistent length and squared corners. The largest measured answer edge shift is about 3.5 mm. The table measures only question pages. The tool also checks cover and instruction wording, scoring strips, method prompts, blank pages and page numbers, ignoring the replaced print codes. We visually reviewed all pages including the new attribution.

Each pupil DOCX has 15 native fractions. The standard edition uses 21 columns of squares for working, plus a question number and a marking strip. Questions 6, 12, 15 and 16 put the response inside the expression. In large print, questions 20, 25, 30 and 36 have a page each. Both editions preserve the original page breaks and omit official marks.

The extra two-page key gives one exact answer to each question. [Tests](tests/test_exam.py) read the expressions, Word fractions, powers and answers from the key and check every result and the sum of **40 marks**. Removing the answer file leaves pupil output unchanged. The practice editions have no official or accessibility certification. See the [originals](NOTICE.md) for alternative answers and marking exceptions.

We also saved and reopened temporary copies in desktop Word with repair disabled. The three counts of equations stayed at 15, 15 and 24 for the standard, large-print and teacher editions. Page and table counts were unchanged. A clean offline install reproduced the Word XML and relationships of each edition when another Python process rendered its serialized PARSE snapshot.

## Findings for Typeast

- **P1 · Fit images before writing.** A reference with a 23 cm page and 1 cm side margins admits a 20 cm image. Overriding the margins to 5 cm used to leave the image at 20 cm, even after overriding the page size to A4. A separate wide-image test reproduced the fault. The development Writer now sends Pandoc a private copy of the reference with the configured geometry. The image measured 12.98 cm for the 13 cm text area and 10.97 cm for the 11 cm A4 text area. The template stayed byte-for-byte intact. Specify `page-size` if the reference has no paper width.
- **P2 · Duplex margins.** The pinned [engine revision](https://github.com/chrisis58/typeast/commit/85b28b750233d8d352499c0563b344b46675eb7d) needs [Layout](src/examkit/booklet.py) to set the mirror flag and margins. The local development version also accepts `docx.margin-cm` with `top`, `bottom`, `inside`, `outside` or fixed `left`, `right` edges. A temporary copy moved all three sets of margins into separate profiles. This matters because mappings merge recursively. The key uses fixed sides, so it must not inherit the booklet's inside and outside keys.
- **Keep in the workspace.** The allocation of marks, choice of working space and per-page question limits are editorial decisions. The grid explicitly disables first-row styling to keep the default table style from ruling the first row. The teacher key alone registers the answer file as a PARSE resource.

We exported all three editions with desktop Word using the pinned engine, the local wheel, and the temporary profile configuration. Rendering each PDF page to PNG with a 1,100-pixel long side gave identical images across the three builds for all 46 pages. That check compares builds of the reprint, separate from the original-paper measurements above.
