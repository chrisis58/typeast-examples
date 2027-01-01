# KS2 mathematics · Paper 1, arithmetic

English · [简体中文](README.zh-CN.md)

Open **question 20** in both booklets. The standard paper sets up long multiplication in a square grid on page 10. The large-print paper gives it a full page on page 11. The teacher key shows the same expression, its result and the two marks available. All three start from [one question](manuscript/questions.md).

| 2024 practice edition | A4 pages | Editable paper | Print preview |
| --- | ---: | --- | --- |
| Standard | 20 | [DOCX](preview/KS2-Arithmetic-2024.docx) | [PDF](preview/KS2-Arithmetic-2024.pdf) |
| Modified large print | 24 | [DOCX](preview/KS2-Arithmetic-2024-Large.docx) | [PDF](preview/KS2-Arithmetic-2024-Large.pdf) |
| Teacher key | 2 | [DOCX](preview/KS2-Arithmetic-2024-Key.docx) | [PDF](preview/KS2-Arithmetic-2024-Key.pdf) |

<a href="preview/KS2-Arithmetic-2024.pdf"><img width="48%" src="preview/pages/grid.png" alt="Standard booklet with a fraction question and long multiplication"></a>
<a href="preview/KS2-Arithmetic-2024-Large.pdf"><img width="48%" src="preview/pages/large.png" alt="Large-print questions with fractions and answer lines"></a>

## One question bank, three layouts

```markdown
::: {#q20 .question .method}
6312 × 14
:::
```

- **Question content.** The [entry](manuscript/main.md) includes the 36 items once. A [post-parse hook](src/examkit/plan.py) checks IDs, answer spaces and the 40-mark total. The [profile](manuscript/defaults.yml) lists the last question on each page. The four `.method` questions each receive a full page in large print.
- **Editable Word objects.** [Transform and Write](src/examkit/questions.py) keep the item's state in `ctx.local`. Word tables form the grids, working areas and scoring strips. The fractions are native equations. [Profiles](manuscript/defaults.yml) mirror the binding edge for both pupil booklets and keep fixed left and right margins for the key. [Layout](src/examkit/booklet.py) places live page fields on the outer edge of the booklets.
- **Teacher copy.** Only `answers` reads [the key](manuscript/answers.yml) and records it as a snapshot dependency. Both pupil editions build without that file. Give pupils only their booklet. The public repository also contains solutions.

In a copy, change `689 + 38` to `588 + 38` in question 1 and update `q1` to `'626'` in the key. Rebuild all editions. [The tests](tests/test_exam.py) read the expressions and answers back from the Word tables and check each equality with exact arithmetic.

## Build

Run in this directory with [uv](https://docs.astral.sh/uv/) and Python 3.10 or later. The lock pins [Typeast 0.2.0a13](https://pypi.org/project/typeast/0.2.0a13/) from PyPI. You can build the DOCX files without installing Word or cloning the engine. Outputs and build reports go to `output/`.

```sh
uv sync --locked
uv run --locked typeast publish manuscript/main.md
uv run --locked typeast publish manuscript/main.md --profile large
uv run --locked typeast publish manuscript/main.md --profile answers
uv run --locked python -m unittest discover -s tests -v
```

For PDF export, use Windows with desktop Word, Arial and Cambria Math.

```sh
uv run --locked --extra word typeast publish manuscript/main.md --set 'build.post-publish=[export-pdf]'
uv run --locked --extra word typeast publish manuscript/main.md --profile large --set 'build.post-publish=[export-pdf]'
uv run --locked --extra word typeast publish manuscript/main.md --profile answers --set 'build.post-publish=[export-pdf]'
```

To compare with the originals, save the [two pupil PDFs](NOTICE.md) as `output/reference/standard.pdf` and `output/reference/large.pdf`. Run `uv run --locked --extra compare python tools/compare.py output/reference` after export. Add `--output preview` to check the included previews. See [measurements and differences](FINDINGS.md).

## Attribution

© Crown copyright 2024. Contains material developed by the Standards and Testing Agency for 2024 national curriculum assessments and licensed under Open Government Licence v3.0

[Sources, changes and licence](NOTICE.md) · [Original example code under MIT](LICENSE). These independent practice editions have no official status. Consult the original mark schemes and the modified-paper amendments for scoring decisions.
