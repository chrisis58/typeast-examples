# Typeast 文章示例

[English](README.md) · 简体中文 · [全部示例](../README.zh-CN.md)

这个独立工作区展示了如何用 [Typeast](https://github.com/chrisis58/typeast) 0.2.0a13 从 Markdown 和 CSV 生成可编辑的 Word 文档。两篇文章共用[同一个插件](src/articlekit/__init__.py)和[同一套构建队列](manuscript/defaults.yml)。

| 稿件与源码 | 演示内容 | 成品预览 |
| --- | --- | --- |
| [MocoExtendProblem](manuscript/paper/index.md) | 组合章节、图表和公式的跨文件引用、BibTeX 引文、[期刊侧栏](manuscript/paper/issue.yml) | [DOCX](preview/MocoExtendProblem.docx) · [PDF](preview/MocoExtendProblem.pdf) · [管线](preview/MocoExtendProblem.pipeline.md) |
| [Counting paths on a square grid](manuscript/brief/index.md) | 普通文章版式、单个公式、CSV 表和 Markdown 表 | [DOCX](preview/GridPaths.docx) · [PDF](preview/GridPaths.pdf) · [管线](preview/GridPaths.pipeline.md) |

先试着在[短稿的 CSV](manuscript/brief/counts.csv) 末尾添加一行 `5,10,252`，重新构建短稿。第一张表会多一行，正文引用和后面那张 Markdown 表的编号保持不变。删除刚添加的行即可恢复原稿。

## 运行与检查

在 `article/` 工作区内运行。需要 uv 和 Python 3.10 或更高版本。首次安装通常需要联网，默认发布无需 Word。`preview/` 保存已验收的样例，重新构建不会覆盖这些文件。

```powershell
uv sync --locked
uv run --locked typeast parse manuscript/paper/index.md
uv run --locked typeast parse manuscript/brief/index.md
uv run --locked typeast inspect pipeline manuscript/paper/index.md --final --format plain
uv run --locked typeast publish manuscript/paper/index.md
uv run --locked typeast publish manuscript/brief/index.md
uv run --locked python -m unittest discover -s tests
uv run --locked python tools/verify.py
```

`parse` 完成组合和交叉引用检查，默认只返回诊断。加 `-o output/paper.json` 可导出标准 Pandoc JSON。`inspect pipeline --final` 还会执行预渲染、Transform 和延迟回调，列出 Write 与 Layout 的计划。实际排版请运行 `render` 或 `publish`。

成品写入 `output/paper/` 和 `output/brief/`。每次默认发布同时生成 `.pipeline.md`，记录各阶段统计及成品校验值。完整的 `.build.json` 含本机路径，发布后队列全部返回时才写入最终结果，留在本机查阅。

**草稿**可以跳过字体嵌入和发布队列。`render -o` 和 `parse -o` 都要求目标文件尚不存在。需要在固定路径重复构建时，使用 `publish`。

```powershell
uv run --locked typeast render manuscript/paper/index.md --profile draft -o output/draft.docx
```

**PDF 发布**需要 Windows 桌面版 Word。可选依赖只安装到本项目的虚拟环境。`pdf` 配置启用 Typeast 内置的 `export-pdf`，用同一入口同时生成 DOCX 和 PDF。

```powershell
uv run --locked --extra word typeast publish manuscript/paper/index.md --profile pdf
uv run --locked --extra word typeast publish manuscript/brief/index.md --profile pdf
uv run --locked --extra word python tools/verify.py
```

[六页预览图](preview/pages/)来自仓库中的论文 PDF。验收新版 PDF 后，在 `article/` 中用 Poppler 重新生成预览图。

```sh
pdftoppm -scale-to 1200 -png preview/MocoExtendProblem.pdf preview/pages/paper
```

## 从一份新稿开始

在 `manuscript/` 内新建目录和 `index.md`。入口需要 `title` 和 `classes: [article]`，作者和期刊信息可省略。下例可以独立发布，公式和引用都是原生、可编辑的 Word 元素。

```markdown
---
title: Sums of consecutive numbers
classes: [article]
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

在入口中用独占一段的 `[Methods](methods.md){.compose #methods}` 引入子稿。下例中的 `Div.article-heading` 只插入标题，组合链接的 `#methods` 仍然指向整段子稿。`level` 取 1 至 6。全文共用一个 Word 节，页面布局匹配 `:root`，同时覆盖 Pandoc 生成的题名和参考文献。普通章节无需添加触发分节的 `.section`。内容自足的子稿可单独渲染。引用全文文献库或其他章节时，通过文章入口构建来解析这些引用。

```markdown
---
classes: [article-heading]
heading: Methods
level: 1
---

Describe the method here.
```

普通图片写作 `![Caption](figure.png){#fig_demo width=180pt}`。图、表、公式的锚点分别使用 `fig_`、`tab_`、`eq_` 前缀。`[](#fig_demo)` 自动显示带不间断空格的英文编号。`[the diagram](#fig_demo)` 保留自定义文字。无标识的独立公式保留原样。图表和编号公式放在正文中，允许先引用、后定义。书签 ID 最长 40 个字符，仅使用英文字母、数字和下划线。

省略 `width` 和 `height` 时，正文中的单图按 A4 版心等比缩放。用 `provide.page.left-pt` 和 `right-pt` 调整栏宽。已有宽度或高度的图片沿用作者的设置，仍受可用页面尺寸限制。

[期刊论文入口](manuscript/paper/index.md)通过 `bibliography` 和 `csl` 选择 BibTeX 文献库与样式。参考文献标题后的空围栏 Div `{#refs}` 指定 Pandoc Citeproc 插入文献表的位置，使标题书签覆盖整个文献表。

### 从 CSV 生成表格

[表格模板](manuscript/paper/tables/costs.md) 和 [数据](manuscript/paper/tables/costs.csv) 分开维护。正文使用 `[Results](tables/costs.md){.compose}`。模板中的 `source` 相对该模板解析，CSV 为 UTF-8 编码，第一行是表头。`math-columns` 使用从 1 开始的列号。其他字段按普通文本处理，CSV 内容不会作为 Markdown 执行。

```markdown
---
parser: csv-table
classes: [data-table]
source: results.csv
anchor: tab_results
math-columns: [1]
widths: [2, 3, 3]
---

Performance by model.
```

可删除 `widths` 改用等宽，或为每列设置一个正数权重。`data-table` 也可处理单张 Markdown 表。普通 Markdown 表的锚点写法见 [短稿](manuscript/brief/index.md)。

### 检查解析快照

Typeast 0.2.0a13 使用版本 5 的完整快照。恢复 0.2.0a9 的快照时若遇到 `invalid_parsed_document`，请用相同版本的源稿和原构建参数重新解析。`typeast parse -o` 仍导出标准 Pandoc JSON。

CSV Parser 用 `ctx.resources.add(source, field="source")` 登记相对表格模板的路径。完整快照保存已解析的表格和 CSV 的 SHA-256。修改 CSV 后，恢复快照再渲染会收到警告，表格仍保留原有行。需要新数据时，重新解析源文件即可。

`article-resources` 只登记本次构建所需的[版式图片与字体](src/articlekit/docs/article.zh-CN.md)。跨目录恢复时，先安装插件，再复制工作区配置和已登记的资源，保留它们的相对位置。只存放 Markdown 的目录可以省略。标志或字体发生变化时，恢复渲染会给出警告，成品采用新文件。

```python
from pathlib import Path
from typeast.workspace import ParsedDocument, parse, render_bytes

entry = Path("manuscript/brief/index.md")
saved = parse(entry, profile="draft").to_json()
restored = ParsedDocument.from_json(saved, config=Path("pyproject.toml"))
docx = render_bytes(restored)
```

## 各接入点的职责

[工作区配置](pyproject.toml)加载 `articlekit::Plugin`，由 [install 方法](src/articlekit/__init__.py)注册 Parser、Renderer 和 Hook。[构建队列](manuscript/defaults.yml)指定 Hook，三个 Renderer 阶段通过选择器匹配节点。

| 阶段 | 职责 |
| --- | --- |
| [pre-parse](src/articlekit/inputs.py) | `author-index` 按单位首次出现的顺序编号。 |
| [parser](src/articlekit/inputs.py) | `composable-markdown` 组合正文，`csv-table` 将 CSV 和 Markdown 表题转成 Pandoc Table。 |
| [post-parse](src/articlekit/content.py) | `cross-references` 登记图、表和公式，再解析前向引用。 |
| [post-parse](src/articlekit/__init__.py) | `article-resources` 通过 `ctx.view` 查询文章作用域，登记本次构建所需的主题图片与嵌入字体。 |
| [pre-render](src/articlekit/content.py) | `local-images` 检查本地图片，在 Pandoc 转换前应用页边距，给未指定宽高的图片设置栏宽。 |
| [Transform](src/articlekit/content.py) | `Div.article` 通过 `ctx.section.export()` 导出题录，`Div.article-heading` 插入标题，`Div.data-table` 分配列宽。规则通过 `ctx.meta.param()` 读取局部参数。 |
| [Write](src/articlekit/body.py) | `Div.article Table, Div.data-table Table` 通过 `ctx.native` 设置三线表，同时命中两个选择器也只执行一次。`Div.article Figure` 保留图片替代文字，按比例补回 Pandoc 截去的不足一磅的栏宽。 |
| [Layout](src/articlekit/layout.py) | `layout::article-page` 在 `:root` 读取 `ctx.exports` 和 `ctx.meta.inject()`，设置署名、页眉页脚及可选的期刊侧栏。 |
| [post-render](src/articlekit/body.py) | `print-styles` 处理段落、代码和公式，[`embed-fonts`](src/articlekit/embed.py) 嵌入字体。 |
| [pre-publish](src/articlekit/release.py) | `check-links` 检查书签、外部链接及本机路径。 |
| [post-publish](src/articlekit/release.py) | `build-notes` 核对 DOCX 摘要并生成可分享的管线清单。PDF 配置还会运行 `export-pdf`。 |

离线帮助默认使用英文，添加 `--lang zh-CN` 可查看中文。Renderer 的完整标识包含阶段，无歧义时也可以用短名称。

```powershell
uv run --locked typeast inspect parsers csv-table --lang zh-CN
uv run --locked typeast inspect renderer transform::article --lang zh-CN
uv run --locked typeast inspect renderer write::article-table --lang zh-CN
uv run --locked typeast inspect renderer layout::article-page --lang zh-CN
uv run --locked typeast inspect hooks cross-references --lang zh-CN
uv run --locked typeast inspect hooks article-resources --lang zh-CN
uv run --locked typeast inspect styles article.math --lang zh-CN
```

## 版式与核验

本例面向单篇 A4 英文文章。默认使用普通页边距。加载 [issue.yml](manuscript/paper/issue.yml) 后，左栏容纳期刊信息。刊头、图标与字体目录由 [pyproject.toml](pyproject.toml) 指定。字体内部名称沿用先前制作的 MEP Sans 与 MEP Small。新稿使用自己的题录及获准使用的标志。多栏、跨节编号和不同纸张需要额外的版式设计。

[归档源稿](reference/paper.md) 与 [原刊 PDF](reference/joss.07110.pdf) 只用于核对。插件既不读取这些对照稿，也不依赖固定页数。[验收脚本](tools/verify.py) 单独维护两篇样稿的预期值。

## 许可

版权所有 © 2026 Typeast Contributors。本工作区的原创代码、文档和[网格路径示例](manuscript/brief/index.md)采用 [MIT 许可证](LICENSE)。

Sundararajan 等人的 [JOSS 论文](https://doi.org/10.21105/joss.07110)、论文插图及复排稿继续采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。[APA 引用样式](manuscript/apa.csl)保留 CC BY-SA 3.0 声明。字体、刊头和图标保留各自的许可与权利声明，预览文件中使用的这些资源也遵循原有条款。来源、改动、署名及字体许可详见 [NOTICE.md](NOTICE.md)。
