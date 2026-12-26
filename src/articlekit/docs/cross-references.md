# Cross-references

Add `{#fig_overview}` to a captioned image. Wrap a captioned Markdown table in a fenced Div with `{#tab_results}`. Use a separate Div around each numbered display.

```markdown
See [](#eq_energy).

::: {#eq_energy}

$$
E=mc^2
$$

:::
```

The hook first indexes the assembled article and then resolves links. Use `[](#fig_overview)` for a nonbreaking numbered label, or `[overview](#fig_overview)` to keep your wording. An unlabelled display stays unnumbered. Keep IDs within 40 ASCII letters, digits and underscores, including the prefix.
