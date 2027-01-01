# PackBox Studio 使用手册

[English](README.md) · 简体中文

从[上游 Markdown](https://github.com/sbarrak/packbox/blob/3b1b33e34500e1fe615dbfe2d486e818696c0c78/docs/PackBox-Studio-User-Manual.md) 和九张 PNG 重新生成可编辑的 Word 手册。构建时只读取[工作区原稿](manuscript/main.md)和配图。[原版 DOCX](https://github.com/sbarrak/packbox/blob/3b1b33e34500e1fe615dbfe2d486e818696c0c78/docs/PackBox-Studio-User-Manual.docx) 与[上游 PDF](https://github.com/sbarrak/packbox/blob/3b1b33e34500e1fe615dbfe2d486e818696c0c78/docs/PackBox-Studio-User-Manual.pdf) 仅用于对照。

[复排 DOCX](preview/PackBox-Studio-User-Manual.docx) · [30 页 Word 版 PDF](preview/PackBox-Studio-User-Manual.pdf) · [31 页印刷版 PDF](preview/PackBox-Studio-Print.pdf) · [对照记录与引擎问题](FINDINGS.zh-CN.md) · [来源与许可](NOTICE.md)

<a href="preview/PackBox-Studio-User-Manual.pdf"><img width="31%" src="preview/pages/dieline.png" alt="刀模图与标注"></a>
<a href="manuscript/main.md"><img width="31%" src="preview/pages/screen.png" alt="应用界面说明"></a>
<a href="manuscript/defaults.yml"><img width="31%" src="preview/pages/reference.png" alt="键盘与鼠标速查表"></a>

## 在本地构建

安装 [uv](https://docs.astral.sh/uv/) 和 Python 3.10 或更高版本后，在示例仓库根目录执行以下命令。基础构建和可选的 Word 集成都锁定 PyPI 版 [Typeast 0.2.0a13](https://pypi.org/project/typeast/0.2.0a13/)。生成 DOCX 无需安装 Microsoft Word。

```sh
cd manual
uv sync --locked
uv run --locked typeast publish manuscript/main.md
```

成品位于 `output/PackBox-Studio-User-Manual.docx`。在安装了桌面 Word 的 Windows 上，可使用以下命令导出与预览同源的 PDF。

```sh
uv sync --locked --extra word --extra compare
uv run --no-sync typeast publish manuscript/main.md --profile pdf
uv run --no-sync typeast publish manuscript/main.md --profile print
```

默认配置和 `pdf` 沿用原版 DOCX 的排版。`print` 让标题与下文、图片与图注同页，分别对齐上游 PDF 的章节和插图分页。印刷版 Word 文件及 PDF 在 `output/` 下以 `PackBox-Studio-Print` 命名。

## 动手修改

修改 `manuscript/main.md` 中第一个一级标题，重新构建后核对首页标题和页眉。修改图片下方单独加粗的说明，图注会随之更新，图片的简短替代文字保持原样。在水平线后添加一级标题即可另起一章。字体、字号和段距见 [defaults.yml](manuscript/defaults.yml)。

| 阶段 | [manualkit](src/manualkit/) 与 Typeast 的分工 |
| --- | --- |
| Transform | 把完整图注与 Pandoc Figure 配对，识别章节分隔符，保留界面文字中的直引号。 |
| Write | 排版原生表格、插图、提示框和命令，延续原版跨列表的操作步骤编号。 |
| Layout | 设置版心、页眉和页码域。 |
| Post-publish | 两种 PDF 配置都使用内置 `export-pdf`。Word 先重新分页再导出，保持跨页步骤编号连续。 |

## 验证结果

```sh
uv run --no-sync typeast inspect pipeline manuscript/main.md --final
uv run --no-sync python -m unittest discover -s tests -v
```

测试使用临时工作区，覆盖快照回放和替换稿件，不依赖上游成品。若要逐页对照，请将上方原版 DOCX 下载到当前目录并命名为 `reference.docx`，用同一台 Word 重新分页后导出 `reference-word.pdf`。将上游 PDF 另存为 `upstream.pdf`。安装对照依赖后执行以下命令。两种 PDF 对照都会检查第 1 至 42 步是否跨页、跨小节连续编号。省略 `--pdf`、`--print-pdf` 及各自的两个路径可单独检查 DOCX 结构和文本。对照文件不纳入版本控制。

```sh
uv run --no-sync python tools/compare.py reference.docx output/PackBox-Studio-User-Manual.docx --pdf reference-word.pdf output/PackBox-Studio-User-Manual.pdf --print-pdf upstream.pdf output/PackBox-Studio-Print.pdf
```

原始 [PackBox Studio 项目](https://github.com/sbarrak/packbox/blob/3b1b33e34500e1fe615dbfe2d486e818696c0c78/README.md) 由 sbarrak 发布，原作和复排示例均采用 MIT 许可。本例为独立复排，手册正文沿用英文。
