# 来源与许可

## 论文

© 2025 Aravind Sundararajan, Varun Joshi, Brian R. Umberger and Matthew C. O’Neill.

[MocoExtendProblem: Interface Between OpenSim and MATLAB for Rapidly Developing Direct Collocation Goals in Moco](https://doi.org/10.21105/joss.07110). *Journal of Open Source Software* 10(108), 7110. [期刊页面及许可](https://joss.theoj.org/papers/10.21105/joss.07110) · [正式 PDF](https://joss.theoj.org/papers/10.21105/joss.07110.pdf) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

- `reference/paper.md` 来自[作者仓库中的公开源稿](https://github.com/Aravind-Sundararajan/MocoExtendProblem/blob/e3743292764514f90df2b8af6994b04bd4eb40d7/paper/paper.md)，与该提交的文件逐字节一致。对应 Git blob 为 `93a6d1ab74ebef105cbf2f09edb0461a169b9cd5`。
- `reference/paper.bib` 来自[同一提交的 BibTeX](https://github.com/Aravind-Sundararajan/MocoExtendProblem/blob/e3743292764514f90df2b8af6994b04bd4eb40d7/paper/paper.bib)，移除排版没有使用的摘要字段，保留书目信息。构建用的 `manuscript/paper/paper.bib` 给首条期刊名中的 `on` 添加了大小写保护。
- 正式 PDF 原样存放于 `reference/`。两幅论文插图和刊头取自该 PDF 中的独立图像，ORCID 与外链图标取自首页。刊头和标识仅用来展示论文出处和原版布局。保留各自权利人的标识权利。
- 本次复排将原稿拆为 Markdown 章节及独立 CSV，改用相对链接、公式围栏、具名锚点和跨文件引用。调整了题录与作者单位的组织方式，将一处合并引文改用分号分隔，以同时标引 Delp 与 Seth。为表格首列补上 Goal 表头，为两幅图增加替代文本，并在图注中使用不换行连字符。数学表达式、实验数值和 MATLAB 代码保持原样。
- 期刊信息由独立配置提供。复排版使用短页脚、独立排版的侧栏和可编辑的 Word 公式与表格，代码按行长调整字宽，分页由 Word 自动决定。论文内容与图在本复排中按 CC BY 4.0 提供。再分发应保留作者和原文、许可链接并指出后续改动。此示例为独立复排，未获作者、期刊或 ORCID 背书。

## 另一篇样稿

`manuscript/brief/` 为本工作区独立编写的数学示例。作者栏仅演示排版，未在该期刊发表。表中数值按组合数计算。它使用普通文章布局，不使用期刊标识。

## 参考文献样式

[APA CSL](https://github.com/citation-style-language/styles/blob/master/apa.csl) 由原文件 `info` 所列的 CSL 贡献者维护。随包保留原文件、贡献者及 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) 声明。对应 Git blob 为 `d663d1e1b728c5fbc70dea233e1c0d09121e8909`。

## 字体

`MEP Sans` 和 `MEP Small` 为本例制作的 TrueType 衍生字体，基于 Antonis Tsolomitis 的 [New Computer Modern 8.1.1](https://ctan.org/pkg/newcomputermodern) 四款 GUST 授权的 Sans 字体。原始发行包可从 [CTAN](https://mirrors.ctan.org/fonts/newcomputermodern.zip) 获取。随包提供 [GUST 字体许可](fonts/GUST-FONT-LICENSE.txt)、[NewCM 授权说明](fonts/NewCM-License.txt)与[转换脚本](tools/convert_fonts.py)。原始版本的归档 SHA-256 为 `9cc2e55835ab9adac227ccf1b8ed68bc0f73845489ea3533b88a1f56bd05d79a`。

| 发行文件 | 来源 |
| --- | --- |
| MEPSans-Regular.ttf | NewCMSans10-Book.otf |
| MEPSans-Italic.ttf | NewCMSans10-BookOblique.otf |
| MEPSans-Bold.ttf | NewCMSans10-Bold.otf |
| MEPSmall-Regular.ttf | NewCMSans08-Book.otf |

使用 fontTools 4.69.1 转换曲线为 TrueType 轮廓，另取家族名并写入样式、字体信息。保留原文件的嵌入权限。需要重新转换时，可运行 `uv run --no-project --with fonttools==4.69.1 tools/convert_fonts.py path/to/newcomputermodern.zip`。

[Hack](https://github.com/source-foundry/Hack) Regular 与 Italic 来自项目发布的 TTF，保留[原字体许可证](fonts/Hack-LICENSE.md)。对应 Git blob 分别为 `92a90cb06e0535afa79f6cba26ceece15a7f7959` 与 `d26198a321a5ce0f2a9c26d0f96e02eaa5f461b4`。
