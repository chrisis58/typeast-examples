# CSV 表格

在 UTF-8 格式的 CSV 旁创建一个 Markdown 模板。

```markdown
---
parser: csv-table
renderer: data-table
source: measurements.csv
anchor: tab_readings
widths: [2, 1]
---

各传感器的读数。
```

首行作为表头，每行列数应相同。带引号的逗号、方括号、竖线按普通数据读取。`math-columns: [1]` 可将第一列数据作为不带美元符号的 TeX 数学式处理。可选的 `widths` 数组按正数比例分配列宽。CSV 必须位于模板所在目录或其子目录。正文用 `[](#tab_readings)` 引用此表。
