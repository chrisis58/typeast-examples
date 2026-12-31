# 社区图书馆借阅与预约系统投标文件

[English](README.md) · 简体中文 · [所有示例](../README.zh-CN.md)

读者在东站还书，西站已经有人预约。馆员怎么知道这本书该送到哪里？从[采购简报](BRIEF.md)出发，对照[技术响应](manuscript/technical/scope.md)和[验收用例](manuscript/technical/acceptance.md)，可以追踪同一个需求如何贯穿整份标书。

<a href="preview/Library-Bid.pdf"><img width="31%" src="preview/pages/cover.png" alt="虚构投标文件封面"></a>
<a href="manuscript/commercial/items.csv"><img width="31%" src="preview/pages/prices.png" alt="含税分项报价"></a>
<a href="manuscript/technical/schedule.md"><img width="31%" src="preview/pages/schedule.png" alt="八周进度计划"></a>

| 版本 | 稿件入口 | 可编辑的 Word | Word 导出的 PDF |
| --- | --- | --- | --- |
| 合订本 | [main.md](manuscript/main.md) | [Library-Bid.docx](preview/docx/Library-Bid.docx) | [26 页](preview/Library-Bid.pdf) |
| 商务报价册 | [commercial.md](manuscript/commercial.md) | [Library-Price.docx](preview/docx/Library-Price.docx) | [7 页](preview/Library-Price.pdf) |
| 技术响应册，不含报价 | [technical.md](manuscript/technical.md) | [Library-Technical.docx](preview/docx/Library-Technical.docx) | [21 页](preview/Library-Technical.pdf) |

## 在成品中查看样式

[样式定义](src/tenderkit/styles.py)由三个 `StyleSet` 提供。合订本实际使用全部 25 个样式。三份文件都在封面以深红粗体和细线突出虚构声明，签字、印章和现场核验结果均留空。

| 样式集 | 合订本中的位置 | 可复用的版式 |
| --- | --- | --- |
| `bid.front` · 8 项 | [封面](preview/pages/cover.png)、[目录](preview/pages/contents.png) | 项目名称、分册、封面信息、声明，两级目录含点引导线和 Word 页码域 |
| `bid.text` · 12 项 | [投标函](manuscript/commercial/letter.md)、[技术方案](manuscript/technical/index.md)、[放行单](preview/pages/release.png) | 三级标题、称谓、正文、签署栏、表单项、单位行、表题、表注、插图和图题 |
| `bid.forms` · 5 项 | [开标一览表](preview/pages/opening.png)、[报价](preview/pages/prices.png)、[进度](preview/pages/schedule.png)、[逐项响应](preview/pages/matrix.png) | 表格边框、双层表头、表文、金额和横向跨页表格 |

通过 `uv run --locked typeast inspect styles` 查看样式和渲染规则的对应关系。将同一条款从合订本切换到技术册时，R01 的链接从 6.1 改指 1.1，章号、图号、表号和目录随组合顺序生成。正文中的编号在构建时确定，修改 Markdown 后重新构建。

[跨馆归还时序图](preview/pages/transfer.png)用虚线箭头标出实物交接。[恢复时间轴](preview/pages/recovery.png)以故障时刻为零点，区分故障前的数据损失窗口和故障后的恢复时限。修改 [transfer.svg](manuscript/technical/assets/transfer.svg) 或 [recovery.svg](manuscript/technical/assets/recovery.svg) 后重新构建即可。请在构建机上安装宋体或思源宋体等中文字体。

若要查看数学公式、跨文件图表引用、文献表和期刊侧栏，参阅[文章示例](../article/README.zh-CN.md)。本工作区展示的是一份署名投标文件，未制作匿名技术标、资质证明、真实签章或可交互的电子签署控件。

## 构建三份文件

在 `tender/` 目录使用 Python 3.10 或更高版本和 [uv](https://docs.astral.sh/uv/)。工作区锁定 Typeast `0.2.0a11`，依赖中包含 Pandoc。默认构建将可编辑文档写入 `output/`，无需安装 Word。

```sh
uv sync --locked
uv run --locked typeast publish manuscript/main.md
uv run --locked typeast publish manuscript/commercial.md
uv run --locked typeast publish manuscript/technical.md
```

打开 `output/Library-Bid.docx`。目录中的章节名称可以直接跳转。页码栏的横线是待更新的 Word 域，在桌面 Word 中按 Ctrl+A 全选，再按 F9 更新。字体会影响分页，预览以宋体排印中文，数字和西文主要使用 Times New Roman。

## 试改两处

1. 把[分项报价](manuscript/commercial/items.csv)中 P08 的单价从 `1625.50` 改为 `1625.75`，重新构建商务报价册。四场培训共增加 1 元，总价从 151,712.00 元变成 151,713.00 元。对照投标函、开标一览表和分项表，核对大小写金额。技术册不读取报价文件。
2. 修改[建设范围](manuscript/technical/scope.md)里带 `{.answer req=R01}` 的句子，重新构建技术册。[横向响应矩阵](preview/pages/matrix.png)会同步引用新句子，点击“详见”可跳回正文。去掉该标记再执行 `parse`，就能在排版前看到漏答诊断。

与预览对照前请还原试改内容。项目名称、采购方和交付周期等共用信息在 [defaults.yml](manuscript/defaults.yml) 中维护。按评审顺序填写[需求清单](manuscript/matrix/requirements.csv)。CSV 解析、响应核对、书签和分节的实现见[插件说明](src/tenderkit/docs/bid.zh-CN.md)。

## 检查与测试

```sh
uv run --locked typeast parse manuscript/main.md --json
uv run --locked typeast inspect pipeline manuscript/main.md --final
uv run --locked typeast inspect renderer write::bid-table --lang zh-CN
uv run --locked python -m unittest discover -s tests -v
```

测试在临时副本中修改数据，构建三个入口，并对比直接渲染与从解析快照恢复后的文档内容。程序核对响应覆盖和报价计算。承诺是否真正满足采购要求仍需人工评审。

## 复现预览

在安装了桌面 Word 的 Windows 上，关闭已打开的输出文件。`pdf` 配置会更新页码域并导出 PDF。

```sh
uv run --locked --extra word typeast publish manuscript/main.md --profile pdf
uv run --locked --extra word typeast publish manuscript/commercial.md --profile pdf
uv run --locked --extra word typeast publish manuscript/technical.md --profile pdf
```

目视核对分页及链接后，运行 `uv run --no-project --with pymupdf python tools/preview.py` 更新 `preview/`。工具校验三份构建报告、核对页码和 PDF 跳转目标、清除 DOCX 副本中的本机编辑者姓名，并导出示例页面。只有准备预览时才需要 PyMuPDF。

## 版式参考

封面和表格参考北京市水务局公开的[采购文件封面](https://swj.beijing.gov.cn/zwgk/zfcg/zbcjgg/202504/P020250401554875009221.pdf#page=1)和[开标一览表、分项报价表及偏离表](https://swj.beijing.gov.cn/zwgk/zfcg/zbcjgg/202504/P020250401554875009221.pdf#page=79)（第 79–82 页）。正文使用小四号宋体，一级标题居中。报价和响应表格使用黑色细框，进度表用实心点标出工作周次，便于黑白打印。示例保留可跳转目录、分册页眉和连续页码。实际投标请按具体项目的格式要求编排。

## 来源与许可

两张 SVG 均为原创。跨馆流转参考[复旦大学图书馆的通借通还说明](https://library.fudan.edu.cn/xszl/e7/43/c42133a517955/page.htm)，时间轴参考 [AWS 对恢复时间目标和恢复点目标的说明](https://docs.aws.amazon.com/zh_cn/whitepapers/latest/disaster-recovery-workloads-on-aws/business-continuity-plan-bcp.html)。图中站点、编号和时限均取自本项目的虚构设定。

项目、机构、需求、报价、样例记录及投标文本均为本示例原创虚构，未使用真实招投标文件、企业证明、签名、印章或第三方插图。成品只供排版演示，不构成交易要约。原创文本、插图、数据、代码和说明文档采用 [MIT 许可证](LICENSE)，版权所有 © 2026 Typeast Contributors。仓库不分发字体安装文件。
