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

## 版本与许可

`main` 收录最新示例。文章工作区的版本为 `0.3.0`，示例和 Typeast 引擎各自独立编号。复现指定版本的教程时，请检出教程引用的 `article-v<版本>` 标签并保留对应的 `uv.lock`。

版权所有 © 2026 Typeast Contributors。原创示例代码、文档及数学短稿采用 [MIT 许可证](LICENSE)。上图为 Sundararajan 等人 [JOSS 论文](https://doi.org/10.21105/joss.07110)的复排预览，沿用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。作者署名、改动以及字体、图像和引用样式的许可详见[文章工作区的来源与许可](article/NOTICE.md)。
