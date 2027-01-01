# 英国 KS2 数学试卷 · 第一卷算术

[English](README.md) · 简体中文

对照两份试卷的**第 20 题**。普通卷在第 10 页给出竖式和方格，大字卷在第 11 页留出一整页演算空间。教师页列出同一算式、答案和分值。三种版面共用[同一道 Markdown 原题](manuscript/questions.md)。

| 2024 年练习版 | A4 页数 | 可编辑文稿 | 打印预览 |
| --- | ---: | --- | --- |
| 普通卷 | 20 | [DOCX](preview/KS2-Arithmetic-2024.docx) | [PDF](preview/KS2-Arithmetic-2024.pdf) |
| 大字卷 | 24 | [DOCX](preview/KS2-Arithmetic-2024-Large.docx) | [PDF](preview/KS2-Arithmetic-2024-Large.pdf) |
| 教师参考答案 | 2 | [DOCX](preview/KS2-Arithmetic-2024-Key.docx) | [PDF](preview/KS2-Arithmetic-2024-Key.pdf) |

<a href="preview/KS2-Arithmetic-2024.pdf"><img width="48%" src="preview/pages/grid.png" alt="普通卷的分数题和竖式乘法"></a>
<a href="preview/KS2-Arithmetic-2024-Large.pdf"><img width="48%" src="preview/pages/large.png" alt="大字卷的分数题和作答线"></a>

## 同一份题目如何生成三种版面

```markdown
::: {#q20 .question .method}
6312 × 14
:::
```

- **题目与分值**　[入口文件](manuscript/main.md)只组合一次 36 道题。[解析后 Hook](src/examkit/plan.py) 核对题号、答案位置和 40 分的总分。[版本配置](manuscript/defaults.yml)只需列出各页最后一道题的编号。四道带 `.method` 的题在大字卷各占一页。
- **Word 原生对象**　[Transform 与 Write](src/examkit/questions.py) 通过 `ctx.local` 传递单题信息。方格、竖式和评分栏均用 Word 表格绘制，分数保留为可编辑公式。[配置](manuscript/defaults.yml)为两份学生卷设置内外侧镜像页边距，为教师答案设置固定左右边距。[Layout](src/examkit/booklet.py) 把自动页码放在学生卷的外侧。
- **教师用卷**　只有 `answers` 会读取[答案文件](manuscript/answers.yml)并将它登记为快照依赖。移走该文件，两份学生卷仍可构建。公开仓库含答案，分发给学生时只需提供对应试卷。

在副本中把第 1 题的 `689 + 38` 改成 `588 + 38`，再把答案文件中的 `q1` 改成 `'626'`。重建三份文档后，[测试](tests/test_exam.py)会从 Word 表格读回算式与答案，以精确分数逐题验算。

## 构建

在本目录使用 [uv](https://docs.astral.sh/uv/) 和 Python 3.10 或更高版本。锁文件固定到 PyPI 上的 [Typeast 0.2.0a13](https://pypi.org/project/typeast/0.2.0a13/)。生成 DOCX 无需安装 Word 或另行克隆引擎仓库。文档与构建报告写入 `output/`。

```sh
uv sync --locked
uv run --locked typeast publish manuscript/main.md
uv run --locked typeast publish manuscript/main.md --profile large
uv run --locked typeast publish manuscript/main.md --profile answers
uv run --locked python -m unittest discover -s tests -v
```

导出 PDF 需要 Windows 桌面版 Word 以及 Arial 和 Cambria Math 字体。

```sh
uv run --locked --extra word typeast publish manuscript/main.md --set 'build.post-publish=[export-pdf]'
uv run --locked --extra word typeast publish manuscript/main.md --profile large --set 'build.post-publish=[export-pdf]'
uv run --locked --extra word typeast publish manuscript/main.md --profile answers --set 'build.post-publish=[export-pdf]'
```

如需和原件比较，请将[两份学生卷原件](NOTICE.md)另存为 `output/reference/standard.pdf` 和 `output/reference/large.pdf`。导出后运行 `uv run --locked --extra compare python tools/compare.py output/reference`。追加 `--output preview` 可核对随仓库提供的成品。详见[复排记录与差异](FINDINGS.zh-CN.md)。

## 来源与许可

© Crown copyright 2024. Contains material developed by the Standards and Testing Agency for 2024 national curriculum assessments and licensed under Open Government Licence v3.0

[原始资料、改编范围与许可](NOTICE.md) · [示例原创代码采用 MIT 许可](LICENSE)。本示例为独立复排的练习用卷。正式评分请以原版评分细则和大字卷修订说明为准。
