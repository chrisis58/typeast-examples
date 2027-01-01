# 交叉引用

带题注的图片使用 `{#fig_overview}`。用带 `{#tab_results}` 的围栏 Div 包裹有表题的 Markdown 表格。每个需要编号的独立公式使用一个 Div。

```markdown
See [](#eq_energy).

::: {#eq_energy}

$$
E=mc^2
$$

:::
```

先在组合后的全文建立索引，再解析链接。`[](#fig_overview)` 生成不会从编号中间换行的英文引用，`[示意图](#fig_overview)` 保留自选文字。无锚点的独立公式不编号。ID 连同前缀最多 40 个英文字符、数字或下划线。

`fig_`、`tab_` 和 `eq_` 是文章插件的约定。`cross-references` 在 `post-parse` 阶段检查编号对象的结构。运行 `typeast parse manuscript/paper/index.md` 即可发现重复标识和缺失目标。

图片可用 `![题注](image.png){#fig_demo alt="替代文字"}`。`write::figure-alt` 在 `Div.article Figure` 的 `ctx.elements` 中定位绘图对象，保留图片的替代文字。

省略 `width` 和 `height` 时，`local-images` 根据 `provide.page` 在 Pandoc 转换前设置 A4 页边距和图宽。对于单图，`write::figure-alt` 同步校正 Word 绘图框和图片的尺寸，补回整磅取整产生的栏宽差，同时保持纵横比。指定宽度或高度即可自行控制尺寸。
