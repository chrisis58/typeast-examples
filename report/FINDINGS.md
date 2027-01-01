# Reprint findings

[简体中文](FINDINGS.zh-CN.md) · [Reproduce the comparison](README.md#build) · [Sources](NOTICE.md)

## What matched

The archived PDFs and the desktop Microsoft Word exports are each five US Letter pages. The first two pages present the employee groups, pages 3 and 4 contain Tables A-1 and A-2, and page 5 has the two-column Technical Note. The two issues share the same template. Each issue uses the figures released on its publication date.

The offline comparison checks both stories, the 26 chart labels and their dates, the location of each nonzero column, all 144 table values, the dates and preliminary flags, the row labels and notes, and the two columns separately. It normalizes whitespace and quotation marks, and ignores dots in label leaders. The largest difference in column height was 0.12 pt. The largest vertical difference for a table value was 1.74 pt. Word 365 recognized two native charts and two editable tables in each DOCX. In a disposable June copy, editing the first embedded sheet's B14 from −0.1 to 0.7 updated the chart in Word. The original was left untouched.

A second Word check saved each report under a new name and reopened it with repair disabled. Both copies retained five pages, two native charts, two tables and six sections. In a fresh, offline installation of the pinned workspace, restoring a PARSE snapshot in another Python process reproduced all 15 Word XML and relationship parts per issue. Chart caches and embedded cell values are checked separately by the [test suite](tests/test_report.py).

## Deliberate differences

The title block identifies the reprint in place of the agency marks. Word lays out its own chart labels, table leaders and superscripts. The appendix uses Arial in place of Helvetica. In the Technical Note the column break stays at the same paragraph, but line wrapping and the bottom of each column differ. The official reference is a PDF. There is no original Word file in this workspace.

## Engine observations

- **P1, package integrity.** On [85b28b7](https://github.com/chrisis58/typeast/commit/85b28b750233d8d352499c0563b344b46675eb7d), removing a chart XML part, its relationship file or the embedded workbook separately from copies still passed the engine's package check. A complete ZIP and a readable main story can conceal a broken chart. The local development Writer now follows the chart references and checks embedded targets. On copies of the four charts, all 12 missing-part cases now give `invalid_docx` and a part name. Removing just the embedded file's content type made the package unreadable to python-docx. That case is now diagnosed at `[Content_Types].xml`. The engine does not open external links or judge workbook data.
- **P2, reusable typography.** The nameplate uses expanded letter spacing, the heading uses small caps and the table uses decimal and dotted tab stops. The pinned build requires direct Word formatting for these. The updated `docx.styles` supports `letter-spacing-pt`, `small-caps` and `tab-stops`. In an isolated copy we moved the tracking, small caps, decimal stops and dot leaders into named styles. Word exported both issues with identical page images at a 1,100-pixel long side. The pinned build and the updated wheel also matched on all ten pages.
- **Workspace concerns.** The definition of real earnings, the choice of vintage, chart label spacing and the switch from a chart's Pandoc table to an editable Office chart belong in the plugin. In a Word table, a decimal stop aligns a number without an extra leading tab. Adding the tab can wrap dollar amounts. The PDF comparison checks this independently of the stored cell text.
