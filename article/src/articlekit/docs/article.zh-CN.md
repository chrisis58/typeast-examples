# 一篇文章共用一个 Word 节

入口声明 `title` 和 `classes: [article]`。内置 `composable-markdown` 将正文包在 `Div.article` 中。`transform::article` 通过 `ctx.section.export()` 导出题录。`layout::article-page` 在 `:root` 读取 `ctx.exports`，使题名、正文和参考文献共用一个 Word 节。`short-title` 可以缩短页眉页脚中的题名。

`affiliations` 用键名标识机构，作者的 `affiliation` 可写一个键或一组键。`author-index` 按首次出现的顺序分配单位编号。作者、ORCID 和通讯作者标记可省略。

用独占一段的 `[章节](part.md){.compose #part}` 组合子稿。在 `part.md` 中写入 `classes: [article-heading]`、`heading: Methods`，可选的 `level` 范围为 1 至 6。`transform::article-heading` 插入标题，链接目标仍在外层 Div 上。只在确实需要 Word 分节时使用 `.section`。

省略 `provide.publication` 即使用普通文章版式。期刊示例通过独立文件加载刊头、DOI 和外链。需要侧栏时将 `provide.page.left-pt` 设为至少 129。在参考文献标题下放置空的 `{#refs}` 围栏 Div，让 Citeproc 在此插入文献表。

`article-resources` 在 post-parse 阶段通过 `ctx.view.select("Div.article")` 查询文章作用域，登记排版需要的图片。图片来自 `assets` 指定的目录，包括按需使用的期刊标志、链接图标和 ORCID 图标。只有 post-render 队列包含 `embed-fonts` 时才登记 `font-dir` 中的字体。使用草稿配置或传入 `--skip-hook embed-fonts` 时无需复制字体。跨目录恢复完整快照时，在新目录安装插件，保留工作区配置和已登记文件的相对位置。快照中已保存正文和组合章节的标题。无需复制 Markdown 源稿，也无需创建只存放源稿的目录。若图片或字体发生变化，Typeast 会给出警告，并使用当前文件渲染。
