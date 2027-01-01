# 手册复排记录

[English](FINDINGS.md) · [复核命令](README.zh-CN.md#验证结果) · [原版与许可](NOTICE.md)

## 先区分两份参照

使用 [Typeast 289214b](https://github.com/chrisis58/typeast/commit/289214bb85db081880c0d10f771c3f0c1e1324ca) 和 Pandoc 3.8.2.1。原版 DOCX 在 Windows 桌面 Word 16.0 导出 30 页。复排 DOCX 在同一环境也导出 30 页。两份文件均以只读方式打开，在导出 PDF 前重新分页。

上游发布的 PDF 为 31 页，元数据标明 LibreOffice 24.2，实际字体包括 Carlito 和 DejaVu Sans Mono。原版 DOCX 指定 Calibri 和 Consolas。两份上游文件从第 5 部分开始出现影响后续章节的分页差异。第 6 部分在 Word 中从第 24 页开始，在上游 PDF 中从第 25 页开始。复排保留 Word 的自然分页，未按页码插入补偿。

另设 `print` 印刷配置，按上游 PDF 排出 31 页。标题与下文同页，图片和图注同页，正文启用孤行控制，表内允许拆行，下边距从 57 磅减到 55 磅。折叠步骤图和图注一起落在第 22 页。两种排版软件的字体、字距和折行仍有区别。

## 验收结果

- 两份 DOCX 的 A4 纸张、页边距、页眉页脚距离和表格行列结构一致。368 个正文段落、16 张表、236 个单元格，9 幅图片逐一同尺寸，嵌入图像的 SHA-256 集合一致。
- 原版 DOCX 有 7 个段落和 5 个单元格显示嵌套 Markdown 的反引号或星号。复排按语义显示代码和强调。仅从这些差异处的原文去掉标记后，段落文本和单元格逐项相同。
- [对照脚本](tools/compare.py) 使用 PDFium 在 96 dpi 比较同一 Word 的两份导出。30 页逐页提取的行数一致。任一 RGB 通道差值大于 16 计为不同。21 页无超阈值像素，全书超阈值比例为 0.0801%。有差异的页为 5、6、7、10、11、14、17、26、29，单页最高 0.470%。此数值只适用于本次环境。
- 印刷版与上游 PDF 的 31 页逐页对照。各页正文首行和末行在规范化后的前 10 个字符均匹配。第 14、27 页提取出的文字在 Command 键符号顺序和命令断词位置有差异。两种不同排版软件的 PDF 未做像素等同比较。
- 30 页的 Word 原稿采用跨小节连续的步骤编号，第 9 页的表格首行跨页，第 19 页页尾为下一步标题。这里沿用原稿的版式。修改内容后应重新检查分页。

## 引擎修复与复验

当前工作区锁定 [Typeast 0.2.0a13](https://pypi.org/project/typeast/0.2.0a13/)。与原来的 a12 构建逐页对照，Word 版 30 页、印刷版 31 页的文字和 144 DPI 像素一致。16 张表、236 个单元格和 9 幅图的核验均通过。下文保留生成仓库预览时的记录。

当前预览使用 [PyPI 版 Typeast 0.2.0a12](https://pypi.org/project/typeast/0.2.0a12/) 生成。在同一台电脑上分别用发布版和[开发提交 6451db0](https://github.com/chrisis58/typeast/commit/6451db0107af5c4b7f0e9c5d6c33e0fa203de42e) 构建默认、`pdf`、`print` 三种配置。逐份解包 DOCX 后，只有 `docProps/core.xml` 中的创建和修改时间不同。将两版 Word 导出的 PDF 分别与开发版重建结果、原有预览逐页比较，61 页的提取文字和 96 dpi 下的 RGB 像素完全一致。两版操作步骤均从 1 连续编号至 42。

### P1 · 跨页步骤编号

Word 16.0 只读打开原版 DOCX 后立即调用 `ExportAsFixedFormat`，第 6 页会从第 4 步跳回第 1 步。两份复排 DOCX 也能复现。单独读取 `ListParagraphs.Count` 无效。现在内置 `export-pdf` 在导出前执行 `Repaginate()`，无需更新域或保存原件。两版第 6 页均接续第 5 步，构建报告的 `export-pdf.report.timings_seconds` 中可查 `repaginate`。手册已移除本地导出 Hook。

### 最小工作区复现的其他问题

| 优先级 | 初次复现 | 当前行为 |
| --- | --- | --- |
| P2 | 三级标题设为 17、13.5、11.5 磅后，`w:szCs` 仍为模板的 40、32、28 半磅。 | 设置 `size-pt` 后，`w:sz` 和 `w:szCs` 同为 34、27、23 半磅。已移除 Layout 的字号补丁。 |
| P2 | `defaults.yml` 中的 YAML 别名报错时只有文件名。 | `invalid_template` 标明别名所在的行列，能确定键名时给出字段，提示用 `include` 复用参数。 |
| P2 | 显式传入路径时，旧的 `[tool.typeast].entry` 被静默忽略。 | `invalid_workspace` 指向该键。请移除它并直接传入源文件路径。 |
| P3 | `docProps/custom.xml` 中出现 `build` 和 `manual` 空属性。 | Writer 清理顶层映射产生的空文本占位，保留作者提供的标量，包括显式空字符串。 |

## 示例自身的约定

Pandoc 将两个空的管道表头读成空的 TableHead。插件保留浅色空表头，避免把首条数据当作列名。独立加粗图注、单列操作步骤的连续编号和跨章分页属于这本手册的出版约定。更换产品或改写标题无需修改 Python 规则。
