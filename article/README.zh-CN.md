# Typeast 文章示例

[English](README.md) · 简体中文 · [全部示例](../README.zh-CN.md)

这个独立工作区展示了如何用 [Typeast](https://github.com/chrisis58/typeast) 0.2.0a2 从 Markdown 和 CSV 生成可编辑的 Word 文档。两篇文章共用[同一个插件](src/articlekit/__init__.py)和[同一套构建队列](manuscript/defaults.yml)。

| 稿件与源码 | 演示内容 | 成品预览 |
| --- | --- | --- |
| [MocoExtendProblem](manuscript/paper/index.md) | 组合章节、图表和公式的跨文件引用、BibTeX 引文、[期刊侧栏](manuscript/paper/issue.yml) | [DOCX](preview/MocoExtendProblem.docx) · [PDF](preview/MocoExtendProblem.pdf) · [管线](preview/MocoExtendProblem.pipeline.md) |
| [Counting paths on a square grid](manuscript/brief/index.md) | 普通文章版式、单个公式、CSV 表和 Markdown 表 | [DOCX](preview/GridPaths.docx) · [PDF](preview/GridPaths.pdf) · [管线](preview/GridPaths.pipeline.md) |

先试着在[短稿的 CSV](manuscript/brief/counts.csv) 末尾添加一行 `5,10,252`，重新构建短稿。第一张表会多一行，正文引用和后面那张 Markdown 表的编号保持不变。删除刚添加的行即可恢复原稿。

## 运行与检查

在 `article/` 工作区内运行。需要 uv 和 Python 3.10 或更高版本。首次安装通常需要联网，默认发布无需 Word。`preview/` 保存已验收的样例，重新构建不会覆盖这些文件。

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

成品写入 `output/paper/` 和 `output/brief/`。每次默认发布同时生成 `.pipeline.md`，记录各阶段统计及成品校验值。完整的 `.build.json` 含本机路径，发布后队列全部返回时才写入最终结果，留在本机查阅。

**草稿**可以跳过字体嵌入以及发布队列，输出到单独路径。

```powershell
uv run --locked typeast render manuscript/paper/index.md --profile draft -o output/draft.docx
```

**PDF 发布**需要 Windows 桌面版 Word。可选依赖只安装到本项目的虚拟环境。`pdf` 配置启用 Typeast 内置的 `export-pdf`，用同一入口同时生成 DOCX 和 PDF。

```powershell
uv run --locked --extra word typeast publish manuscript/paper/index.md --profile pdf --no-diff
uv run --locked --extra word typeast publish manuscript/brief/index.md --profile pdf --no-diff
```

[六页预览图](preview/pages/)来自仓库中的论文 PDF。验收新版 PDF 后，在 `article/` 中用 Poppler 重新生成预览图。

```sh
pdftoppm -scale-to 1200 -png preview/MocoExtendProblem.pdf preview/pages/paper
```

## 从一份新稿开始

在 `manuscript/` 内新建目录和 `index.md`。下例可以独立发布，公式和引用都是原生、可编辑的 Word 元素。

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

### 组合章节

在入口用 `[Methods](methods.md){.compose #methods}` 引入一个文件，组合链接单独占一段。被引入的正文子稿使用下面的结构。`section` 根据局部字段生成标题，和父文章共用同一 Word 节。多份章节使用 `section`，避免多个内置 Markdown 渲染器向同一节重复导出页眉标题。

```markdown
---
renderer: section
heading: Methods
level: 1
---

Describe the method here.
```

普通图片写作 `![Caption](figure.png){#fig_demo width=180pt}`。图、表、公式的锚点分别使用 `fig_`、`tab_`、`eq_` 前缀。`[](#fig_demo)` 自动显示带不间断空格的英文编号。`[the diagram](#fig_demo)` 保留自定义文字。无标识的独立公式保留原样。图表和编号公式放在正文中，允许先引用、后定义。书签 ID 最长 40 个字符，仅使用英文字母、数字和下划线。

### 从 CSV 生成表格

[表格模板](manuscript/paper/tables/costs.md) 和 [数据](manuscript/paper/tables/costs.csv) 分开维护。正文使用 `[Results](tables/costs.md){.compose}`。模板中的 `source` 相对该模板解析，CSV 为 UTF-8 编码，第一行是表头。`math-columns` 使用从 1 开始的列号。其他字段按普通文本处理，CSV 内容不会作为 Markdown 执行。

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

可删除 `widths` 改用等宽，或为每列设置一个正数权重。`data-table` 也可处理单张 Markdown 表。普通 Markdown 表的锚点写法见 [短稿](manuscript/brief/index.md)。

## 各接入点的职责

| 入口 | 示例与处理结果 |
| --- | --- |
| [pre-parse](src/articlekit/inputs.py) | `author-index` 根据单位键首次出现的顺序编号，支持多单位、无单位和无 ORCID |
| [parser](src/articlekit/inputs.py) | 内置 `markdown` 读取正文并组合子稿，自定义 `csv-table` 将 CSV 和表题转换为 Pandoc Table |
| [post-parse](src/articlekit/content.py) | `cross-references` 两次遍历完整 AST，登记可编号对象、补全链接，报告重复或未定义目标 |
| [pre-render](src/articlekit/content.py) | `local-images` 核对本地图片，仅为未指定宽高的图片补上栏宽 |
| [renderer](src/articlekit/content.py) | `section` 生成章节标题，`data-table` 分配列宽，`article` 建立逻辑节并通过 `ctx.section.export` 把题录交给版式层 |
| [layout](src/articlekit/layout.py) | `article-page` 从 `ctx.exports` 读取作者信息，从 `ctx.inject` 读取页边距和可选出版信息。样式集区分作者、单位和编号公式 |
| [post-render](src/articlekit/body.py) | `print-styles` 设置段落、图题、公式编号、三线表、链接颜色和代码宽度。`embed-fonts` [嵌入字体](src/articlekit/embed.py) |
| [pre-publish](src/articlekit/release.py) | `check-links` 只读检查内部链接、外部关系及本机路径 |
| [post-publish](src/articlekit/release.py) | `build-notes` 校验落盘文件并生成摘要。`pdf` 配置另外执行内置 `export-pdf` |

用内置 `inspect` 查看扩展说明。省略语言选项时显示英文。

```powershell
uv run --locked typeast inspect parsers csv-table --lang zh-CN
uv run --locked typeast inspect renderers article --lang zh-CN
uv run --locked typeast inspect hooks cross-references --lang zh-CN
uv run --locked typeast inspect layouts article-page
uv run --locked typeast inspect styles article.math
```

## 版式与核验

本例面向单篇 A4 英文文章。默认使用普通页边距。加载 [issue.yml](manuscript/paper/issue.yml) 后，左栏容纳期刊信息。刊头、图标与字体目录由 [pyproject.toml](pyproject.toml) 指定。字体内部名称沿用先前制作的 MEP Sans 与 MEP Small。新稿使用自己的题录及获准使用的标志。多栏、跨节编号和不同纸张需要额外的版式设计。

[归档源稿](reference/paper.md) 与 [原刊 PDF](reference/joss.07110.pdf) 只用于核对。插件既不读取这些对照稿，也不依赖固定页数。[验收脚本](tools/verify.py) 单独维护两篇样稿的预期值。

## 许可

版权所有 © 2026 Typeast Contributors。本工作区的原创代码、文档和[网格路径示例](manuscript/brief/index.md)采用 [MIT 许可证](LICENSE)。

Sundararajan 等人的 [JOSS 论文](https://doi.org/10.21105/joss.07110)、论文插图及复排稿继续采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。[APA 引用样式](manuscript/apa.csl)保留 CC BY-SA 3.0 声明。字体、刊头和图标保留各自的许可与权利声明，预览文件中使用的这些资源也遵循原有条款。来源、改动、署名及字体许可详见 [NOTICE.md](NOTICE.md)。
