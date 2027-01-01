# Typeast 示例集

[English](README.md) · 简体中文

每个示例都是独立的 [Typeast](https://github.com/chrisis58/typeast) 工作区，各自维护 `pyproject.toml`、`uv.lock`、源文件和测试。选择一个示例，进入对应目录后按指南运行即可。

## [文章排版](article/README.zh-CN.md)

文章工作区锁定 Typeast `0.2.0a11`。同一个 Python 插件可以排出六页期刊论文和一页数学短稿。Markdown 章节、公式、插图、引文和 CSV 数据共同生成一份可编辑的 Word 文档。

<a href="article/preview/MocoExtendProblem.pdf"><img width="31%" src="article/preview/pages/paper-1.png" alt="带有期刊信息侧栏的论文首页"></a>
<a href="article/manuscript/paper/sections/showcases.md"><img width="31%" src="article/preview/pages/paper-4.png" alt="三个带编号的公式"></a>
<a href="article/manuscript/paper/tables/costs.csv"><img width="31%" src="article/preview/pages/paper-5.png" alt="实验曲线与可编辑的结果表"></a>

[工作区指南](article/README.zh-CN.md) · [论文 DOCX](article/preview/MocoExtendProblem.docx) · [论文 PDF](article/preview/MocoExtendProblem.pdf) · [数学短稿 PDF](article/preview/GridPaths.pdf)

安装 [uv](https://docs.astral.sh/uv/) 和 Python 3.10 或更高版本后，可以先构建短稿。生成 DOCX 无需安装 Microsoft Word。

```sh
git clone https://github.com/chrisis58/typeast-examples.git
cd typeast-examples/article
uv sync --locked
uv run --locked typeast publish manuscript/brief/index.md
```

打开 `output/brief/GridPaths.docx` 查看成品。[管线清单](article/preview/GridPaths.pipeline.md)列出实际执行的 Transform、Write 和 Layout 规则。在 [counts.csv](article/manuscript/brief/counts.csv) 末尾追加 `5,10,252`，再次发布就能看到表 1 多出一行。

## [社区图书馆投标文件](tender/README.zh-CN.md)

使用 Typeast `0.2.0a11` 从同一套稿件生成 26 页合订本、商务报价册和独立的技术响应册。一份 CSV 联动投标函、开标一览表和分项表的金额。20 项需求可从[逐项响应表](tender/preview/pages/matrix.png)跳到具体条款。合订本使用 [25 个 Word 命名样式](tender/README.zh-CN.md#在成品中查看样式)，包括两级目录、三级标题、双层表头、签署栏和[按章编号的插图](tender/preview/pages/transfer.png)。

<a href="tender/preview/Library-Bid.pdf"><img width="31%" src="tender/preview/pages/cover.png" alt="虚构投标文件封面"></a>
<a href="tender/manuscript/commercial/items.csv"><img width="31%" src="tender/preview/pages/prices.png" alt="含税分项报价"></a>
<a href="tender/manuscript/technical/schedule.md"><img width="31%" src="tender/preview/pages/schedule.png" alt="八周进度计划"></a>

[工作区指南](tender/README.zh-CN.md) · [合订本 DOCX](tender/preview/docx/Library-Bid.docx) · [合订本 PDF](tender/preview/Library-Bid.pdf) · [商务册 PDF](tender/preview/Library-Price.pdf) · [技术册 PDF](tender/preview/Library-Technical.pdf)

从克隆仓库的上一级目录运行以下命令，在投标工作区生成 `output/Library-Bid.docx`。

```sh
cd typeast-examples/tender
uv sync --locked
uv run --locked typeast publish manuscript/main.md
```

[采购简报](tender/BRIEF.md)、投标文件和数据均为原创虚构材料，采用 [MIT 许可证](tender/LICENSE)，未使用真实企业资料或第三方标书。

## [PackBox Studio 使用手册](manual/README.zh-CN.md)

从[原版 Markdown](manual/manuscript/main.md) 和九张插图复排真实软件手册。Word 版 30 页，印刷版 31 页，含 16 张可编辑表格、连续编号的操作步骤和快捷键速查表。工作区锁定 PyPI 发布的 [Typeast 0.2.0a12](https://pypi.org/project/typeast/0.2.0a12/)。

<a href="manual/preview/PackBox-Studio-User-Manual.pdf"><img width="31%" src="manual/preview/pages/dieline.png" alt="刀模图与标注"></a>
<a href="manual/manuscript/main.md"><img width="31%" src="manual/preview/pages/screen.png" alt="应用界面说明"></a>
<a href="manual/manuscript/defaults.yml"><img width="31%" src="manual/preview/pages/reference.png" alt="键盘与鼠标速查表"></a>

[工作区指南](manual/README.zh-CN.md) · [DOCX](manual/preview/PackBox-Studio-User-Manual.docx) · [Word 版 PDF](manual/preview/PackBox-Studio-User-Manual.pdf) · [印刷版 PDF](manual/preview/PackBox-Studio-Print.pdf) · [对照记录](manual/FINDINGS.zh-CN.md) · [来源与 MIT 许可](manual/NOTICE.md)

从仓库根目录依次运行 `cd manual`、`uv sync --locked` 和 `uv run --locked typeast publish manuscript/main.md`。原手册和插图由 sbarrak 发布。

## [实际工资统计月报](report/README.zh-CN.md)

同一个观测值同时写入导语、内嵌 Excel 工作表的 Word 柱状图和统计表。对照 [5 月版](report/preview/Real-Earnings-2025-05.pdf)与 [6 月版](report/preview/Real-Earnings-2025-06.pdf)中的 5 月数据，可以看到历史值如何随当期报告保留。

<a href="report/preview/Real-Earnings-2025-06.docx"><img width="31%" src="report/preview/pages/chart.png" alt="月度变化原生图表"></a>
<a href="report/manuscript/data/2025-06.yml"><img width="31%" src="report/preview/pages/table.png" alt="按小数点对齐的统计表"></a>
<a href="report/manuscript/technical.md"><img width="31%" src="report/preview/pages/note.png" alt="双栏技术说明"></a>

从仓库根目录依次运行 `cd report`、`uv sync --locked` 和 `uv run --locked typeast publish manuscript/main.md`。追加 `--profile may` 可生成上期报告。[BLS 公共领域材料及署名](report/NOTICE.md) · [MIT 许可代码](report/LICENSE) · [复排记录](report/FINDINGS.zh-CN.md)。

## [算术试卷](exam/README.zh-CN.md)

一份 Markdown 保存 36 道题。[普通卷](exam/preview/KS2-Arithmetic-2024.pdf)第 20 题用方格排出乘法竖式，[大字卷](exam/preview/KS2-Arithmetic-2024-Large.pdf)为同一道题留出一整页。只有生成[教师参考页](exam/preview/KS2-Arithmetic-2024-Key.pdf)时才读取答案文件。测试从 Word 读回排好的算式，逐题验算并核对 40 分的总分。

<a href="exam/preview/KS2-Arithmetic-2024.docx"><img width="31%" src="exam/preview/pages/grid.png" alt="普通卷中的分数和竖式乘法方格"></a>
<a href="exam/manuscript/questions.md"><img width="31%" src="exam/preview/pages/large.png" alt="大字卷中的分数和作答线"></a>
<a href="exam/preview/KS2-Arithmetic-2024-Key.docx"><img width="31%" src="exam/preview/pages/key.png" alt="教师页的答案与分值"></a>

从仓库根目录依次运行 `cd exam`、`uv sync --locked` 和 `uv run --locked typeast publish manuscript/main.md`。追加 `--profile large` 或 `--profile answers` 切换版本。题目取自英国 Standards and Testing Agency 2024 年 KS2 数学考试。[原件与英国政府开放许可](exam/NOTICE.md) · [MIT 许可代码](exam/LICENSE) · [复排记录](exam/FINDINGS.zh-CN.md)。

## 版本与许可

`main` 收录最新示例。各工作区独立编号，版本见各自的 `pyproject.toml`。复现已打标签的版本时，请检出 `<目录名>-v<版本>` 并保留对应的 `uv.lock`。

版权所有 © 2026 Typeast Contributors。原创示例代码、文档及数学短稿采用 [MIT 许可证](LICENSE)。文章示例中的预览为 Sundararajan 等人 [JOSS 论文](https://doi.org/10.21105/joss.07110)的复排预览，沿用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。作者署名、改动以及字体、图像和引用样式的许可详见[文章工作区的来源与许可](article/NOTICE.md)。
