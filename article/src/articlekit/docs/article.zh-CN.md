# 文章

入口声明 `renderer: article` 和 `layout: article-page`，整篇共用一个连续的 Word 节。`title` 是正文题名，`short-title` 可缩短页眉页脚中的题名。作者列表可省略。

`affiliations` 用键名标识机构，作者的 `affiliation` 可写一个键或一组键。`author-index` 按首次出现的顺序分配单位编号。ORCID 和通讯作者标记可省略。

用 `[章节](part.md){.compose #part}` 组合子稿。多篇正文子稿共用一节时，建议统一使用 `renderer: section` 并提供 `heading`，避免各子稿重复导出页眉题名。`level` 范围为 1 至 6。

省略 `provide.publication` 即使用普通文章版式。需要期刊侧栏时，可从独立文件加载刊头、DOI 和外链，并将左页边距设为至少 129 pt。
