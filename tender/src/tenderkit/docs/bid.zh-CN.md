# 图书馆投标插件

每个入口组合导读和一个或多个分册。在 `pyproject.toml` 注册 `tenderkit::Plugin`，在 `build.post-parse` 启用 `bid-review`。工作区通过 Typeast 的公开扩展接口接入。

## 用 bid-data 读取数据

在需要表格的位置组合一份仅含文件头的 Markdown。

```yaml
---
parser: bid-data
dataset: prices
source: items.csv
---
```

CSV 采用 UTF-8 编码，放在模板所在目录或其子目录。表头按下列字段顺序填写，编号以大写英文字母开头。解析器把各列作为纯文本写入 Pandoc 表格，并将 CSV 登记为快照依赖。

- `prices` 使用 `id,item,unit,quantity,unit_price`。数量取正整数，单价以元为单位，非负，最多两位小数。计算全程使用整数分，合计须小于一万亿元。
- `matrix` 使用 `id,requirement,check`。每项需求一行，行序即评审顺序。

## 用 bid-review 核对响应

`[项目]{.value key=project}` 读取 `bid.project`。入口提供 `edition`，价格表提供 `amount` 与 `capital`。缺少所引用的值时停止解析。一级、二级标题使用唯一的 Word 书签 ID，以英文字母开头，仅含英文字母、数字和下划线，最长 40 个字符。

```markdown
# 服务范围 {#scope}

[三个服务台共用一份流通账。]{.answer req=R01}
```

每项需求在正文对应章节中回答一次。可标记 `status=满足`、`status=优于` 或 `status=偏离`，默认“满足”。Hook 在 `Div.contents` 中生成两级目录，提取回答的纯文本填入矩阵，并链接到对应章节。漏答、重复作答、引用清单外编号都会导致解析失败。章节编号随入口的组合顺序生成。

## Word 样式与渲染规则

用 `typeast inspect styles` 查看样式集。可在 `docx.styles` 下用样式键覆盖默认值。例如将 `BidBody` 的 `size-pt` 设为 `12`。Word 样式窗格中对应的显示名为“投标正文”。

- `transform::bid-volume` 标记独立分节，为 Layout 导出分册名称。分册之间不能嵌套。
- `write::bid-front` 使用 `bid.front` 排版封面和两级目录，附点引导线、内部链接与 `PAGEREF` 域。
- `write::bid-prose` 使用 `bid.text` 保留三级大纲，书签位于标题段中。一级标题另起一页。`.annex` 标记一级附录标题。`Div.caption` 置于表前，按章编号，并与表头同页。
- 在技术章节中将 `![跨馆归还与预约取书时序](assets/transfer.svg){#fig_transfer width=15.4cm}` 单独成段。`bid-review` 按章给 Pandoc `Figure` 的图题编号，保留图片的原始替代文字。`svg-rasterize` 在渲染前把 SVG 转为 PNG。`write::bid-figure` 将“投标插图”和“投标图题”居中排在同页。
- `write::bid-signature` 将 `Div.signoff` 内的签署段落保持在同页。`Div.salutation` 用于顶格称谓，`Div.form-head`、`Div.unit` 和 `Div.note` 分别用于表单项、计量单位与表注。
- `write::bid-table` 使用 `bid.forms`。`Div.opening` 包含四列表，前两行组成双层表头。`Div.payments`、`Div.deviations`、`Div.calendar` 和 `Div.checklist` 分别调整结算、偏离、进度和放行表的列宽与对齐。矩阵的“详见”链接指向最近的一级或二级标题。
- `layout::bid-page` 设置 A4 纸张、页边距、分册页眉和连续页码。矩阵分册设置 `wide: true` 后横向排版。

默认构建不调用 Word。安装桌面 Word 的 Windows 环境可使用 `pdf` 配置更新页码域并导出 PDF。
