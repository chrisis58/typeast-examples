# Real Earnings monthly report

English · [简体中文](README.zh-CN.md)

Change one observation and watch the lead paragraph, an editable Word chart and a statistical table change together. [One manuscript](manuscript/main.md) produces both five-page issues.

| Issue | Source observations | Editable report | Print preview |
| --- | --- | --- | --- |
| June 2025 | [YAML](manuscript/data/2025-06.yml) | [DOCX](preview/Real-Earnings-2025-06.docx) | [PDF](preview/Real-Earnings-2025-06.pdf) |
| May 2025 | [YAML](manuscript/data/2025-05.yml) | [DOCX](preview/Real-Earnings-2025-05.docx) | [PDF](preview/Real-Earnings-2025-05.pdf) |

[![Monthly changes](preview/pages/chart.png)](preview/Real-Earnings-2025-06.pdf)

## Why two issues?

The May release gave real average weekly earnings of $387.74 for May. The June release revised that same observation to $387.53. The two files preserve the numbers as published, including the reported percentage changes. Recomputing percentages from rounded dollar amounts or querying a live series would change the historical record.

In a **copy** of the June data, change the last value of `all.monthly.real_hourly` and rebuild. Compare the first paragraph, the last column of Chart 1 and the last monthly value in Table A-1. Those three places share a value. Other published measures remain independent. Word's **Edit Data** command opens the sheet embedded in each chart. To update the whole publication, edit the YAML and rebuild.

[Nameplate and heading styles](manuscript/defaults.yml) control letter spacing and small caps. The [table rule](src/reportkit/native.py) assigns `Statistical Label` to row labels and `Statistical Value` to numbers. Edit those two styles in Word to adjust dot leaders and decimal alignment across both tables.

## Build

Use Python 3.10 or later and [uv](https://docs.astral.sh/uv/) from this directory. The lock selects [Typeast 0.2.0a13](https://pypi.org/project/typeast/0.2.0a13/) from PyPI. No other repository is required.

```sh
uv sync --locked
uv run --locked typeast publish manuscript/main.md
uv run --locked typeast publish manuscript/main.md --profile may
uv run --locked python -m unittest discover -s tests -v
```

DOCX files and build reports go to `output/`. To create the PDFs, use Windows with desktop Word and the Arial and Times New Roman fonts.

```sh
uv run --locked --extra word typeast publish manuscript/main.md --set 'build.post-publish=[export-pdf]'
uv run --locked --extra word typeast publish manuscript/main.md --profile may --set 'build.post-publish=[export-pdf]'
```

## What the plugin does

1. [Post-parse](src/reportkit/issue.py) declares the issue file as a snapshot dependency and expands the prose and four Pandoc tables. Two hold the observations behind the charts. Inspect them with `uv run --locked typeast parse manuscript/main.md -o output/issue.json`.
2. [Transform and Write](src/reportkit/chart.py) pass each series through node-local state. Each native Word chart carries its own Excel sheet and cached values. The DOCX build runs without Excel.
3. [Word formatting](src/reportkit/native.py) aligns numeric cells on the decimal point and sets the technical note in two columns. The title of the note spans both columns.

For the optional comparison, download the two [BLS originals](NOTICE.md) with their original filenames into `output/reference/`, export both PDFs and run `uv run --locked --extra compare python tools/compare.py output/reference`. See [findings and limits](FINDINGS.md).

[Original code under MIT](LICENSE) · [BLS sources and permissions](NOTICE.md)
