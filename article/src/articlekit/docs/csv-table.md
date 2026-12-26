# CSV table

Use a small Markdown template beside the UTF-8 CSV.

```markdown
---
parser: csv-table
renderer: data-table
source: measurements.csv
anchor: tab_readings
widths: [2, 1]
---

Readings by sensor.
```

The first row supplies column headings. All records must have the same number of fields. Quoted commas, brackets and pipes stay literal. `math-columns: [1]` interprets column 1 in data rows as TeX math without dollar delimiters. The optional `widths` array uses positive relative weights. The parser accepts only CSV files in or below its own directory. Reference the example with `[](#tab_readings)`.
