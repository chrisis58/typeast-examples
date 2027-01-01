# 实际工资统计月报

[English](README.md) · 简体中文

修改一个观测值，导语、可编辑的 Word 柱状图和统计表会同步变化。[一份 Markdown](manuscript/main.md) 生成两期五页月报。

| 报告期 | 发布时的数据 | 可编辑文档 | 印刷预览 |
| --- | --- | --- | --- |
| 2025 年 6 月 | [YAML](manuscript/data/2025-06.yml) | [DOCX](preview/Real-Earnings-2025-06.docx) | [PDF](preview/Real-Earnings-2025-06.pdf) |
| 2025 年 5 月 | [YAML](manuscript/data/2025-05.yml) | [DOCX](preview/Real-Earnings-2025-05.docx) | [PDF](preview/Real-Earnings-2025-05.pdf) |

[![月度变化图](preview/pages/chart.png)](preview/Real-Earnings-2025-06.pdf)

## 为什么保留两期数据

5 月报告公布的 5 月实际平均周薪为 387.74 美元，6 月报告将其修订为 387.53 美元。每期保留当时发布的数值和变化率。用最新数据覆盖历史观测，或根据已取整的金额反算变化率，都会改变原报告。

在 6 月数据的**副本**中修改 `all.monthly.real_hourly` 的末项后重新构建。对照导语、图 1 最后一根柱和表 A-1 月度变化部分的末列，三处都读取这一个值。其他独立发布的指标保持原值。Word 的“编辑数据”可以打开图表内嵌的 Excel 工作表。需要更新整份月报时，修改 YAML 后重新构建。

[报头与标题样式](manuscript/defaults.yml)控制字距和小型大写字母。[表格规则](src/reportkit/native.py)将行名和数值分别映射到 `Statistical Label` 和 `Statistical Value`。在 Word 中修改这两个样式，即可统一调整两张表的点引导符和小数点对齐位置。

## 构建

在本目录使用 Python 3.10 及以上版本和 [uv](https://docs.astral.sh/uv/)。锁文件指定 PyPI 上的 [Typeast 0.2.0a13](https://pypi.org/project/typeast/0.2.0a13/)，无需相邻仓库。

```sh
uv sync --locked
uv run --locked typeast publish manuscript/main.md
uv run --locked typeast publish manuscript/main.md --profile may
uv run --locked python -m unittest discover -s tests -v
```

DOCX 和构建报告位于 `output/`。如需生成 PDF，请在安装了桌面 Word、Arial 和 Times New Roman 的 Windows 上运行以下命令。

```sh
uv run --locked --extra word typeast publish manuscript/main.md --set 'build.post-publish=[export-pdf]'
uv run --locked --extra word typeast publish manuscript/main.md --profile may --set 'build.post-publish=[export-pdf]'
```

## 扩展如何分工

1. [Post-parse](src/reportkit/issue.py) 把当期数据文件登记为快照资源，填入正文并生成四张 Pandoc 表，其中两张存放图表观测值。运行 `uv run --locked typeast parse manuscript/main.md -o output/issue.json` 即可查看。
2. [Transform 和 Write](src/reportkit/chart.py) 用节点的局部状态传递数据。每张原生 Word 图表都带有独立的 Excel 工作表和缓存值。生成 DOCX 无需安装 Excel。
3. [Word 排版规则](src/reportkit/native.py) 让各列数字按小数点对齐，技术说明标题通栏，正文分为两栏。

如需核对原版，将[两份 BLS 原件](NOTICE.md)按原文件名放入 `output/reference/`，导出两期 PDF 后运行 `uv run --locked --extra compare python tools/compare.py output/reference`。详见[复排与引擎记录](FINDINGS.zh-CN.md)。

[原创代码采用 MIT 许可](LICENSE) · [BLS 原件及复用条件](NOTICE.md)
