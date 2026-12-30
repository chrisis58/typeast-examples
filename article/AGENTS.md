# Typeast 文章工作区

先读 [中文指南](README.zh-CN.md) 或 [English guide](README.md)，在含 `pyproject.toml` 的目录运行 `uv sync --locked`。

- 论文内容、实例参数、单位、图像替代文本、引文和数据放在 `manuscript/<稿件>/`。每篇文章用独立的入口，期刊信息仅通过该稿的 `include` 引入。
- 保持 `src/articlekit/` 可复用。不要根据姓名、标题文字、文献序号、图号、固定表格维度、特定公式内容或预期页码编写分支。可通过栏目角色、语义锚点、样式、显式参数或配置表达作者意图。
- 普通正文使用内置 `composable-markdown` 和 `.compose`。CSV Parser 在解析时用 `ctx.resources.add()` 登记数据文件，行列变化应从数据和列宽参数反映到成品。用 `@renderer.transform` 操作 AST，`@renderer.write` 处理匹配的原生 Word 对象，`@renderer.layout` 处理整节。全局操作使用 `@hook` 命名空间下的阶段装饰器。在 `Plugin.install` 注册扩展，并同步更新双语说明和离线帮助。
- 入口声明 `classes: [article]`，子稿按用途使用 `article-heading`、`data-table` 或普通 Markdown。标题和参考文献由 Pandoc 生成，`layout::article-page` 匹配 `:root`。两篇成品各保持一个 Word 节，普通章节不加 `.section`。
- 保持 `reference/` 的原始归档不变。复排稿保留作者、来源、许可及改动说明，见 [NOTICE](NOTICE.md)。不能用整页截图替代文字、表格或数学式。
- 修改后运行 `uv run --locked python -m unittest discover -s tests`，按指南对两篇执行 `parse` 和 `publish`，用 `inspect pipeline --final` 复查规则匹配，再执行 `uv run --locked python tools/verify.py`。稿件专属预期只放在核验工具里。版式改动应在 Word 或 Word 导出的 PDF 中检查这两篇。
- `preview/` 保存两篇稿件的 DOCX、PDF 和构建清单。更新快照时，逐页检查成品并核对清单中的 SHA-256。论文 PDF 有改动时，按指南更新 `preview/pages/` 的六页预览。新结果写入 `output/`。不要打包虚拟环境、缓存、包含机器路径的报告或临时文件。
