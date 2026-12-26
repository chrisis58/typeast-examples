# Typeast 文章工作区

先读 [中文指南](README.zh-CN.md) 或 [English guide](README.md)，在含 `pyproject.toml` 的目录运行 `uv sync --locked`。

- 论文内容、实例参数、单位、图像替代文本、引文和数据放在 `manuscript/<稿件>/`。每篇文章用独立的入口，期刊信息仅通过该稿的 `include` 引入。
- 保持 `src/articlekit/` 可复用。不要根据姓名、标题文字、文献序号、图号、固定表格维度、特定公式内容或预期页码编写分支。可通过栏目角色、语义锚点、样式、显式参数或配置表达作者意图。
- 普通正文使用内置 Markdown 和 `.compose`。CSV 使用独立模板，行列变化应从数据和列宽参数反映到成品。按用途选择 Parser、Renderer、Layout 或 Hook。在 `Plugin.install` 注册新入口，再在模板或配置中启用。
- 保持 `reference/` 的原始归档不变。复排稿保留作者、来源、许可及改动说明，见 [NOTICE](NOTICE.md)。不能用整页截图替代文字、表格或数学式。
- 修改后运行 `uv run --locked python -m unittest discover -s tests`，按指南对两篇执行 `check` 和 `publish`，再执行 `uv run --locked python tools/verify.py`。稿件专属预期只放在核验工具里。版式改动应在 Word 或 Word 导出的 PDF 中检查这两篇。
- `preview/` 保存两篇稿件的 DOCX、PDF 和构建清单。更新快照时，逐页检查成品并核对清单中的 SHA-256。论文 PDF 有改动时，按指南更新 `preview/pages/` 的六页预览。新结果写入 `output/`。不要打包虚拟环境、缓存、包含机器路径的报告或临时文件。
