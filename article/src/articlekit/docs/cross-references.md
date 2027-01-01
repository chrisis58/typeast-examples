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

`fig_`, `tab_` and `eq_` are conventions of this plugin. `cross-references` checks object structure during `post-parse`. Run `typeast parse manuscript/paper/index.md` to catch duplicate IDs or missing targets.

Use `![Caption](image.png){#fig_demo alt="Description"}` to supply alternative text. `write::figure-alt` locates drawings in `ctx.elements` for each `Div.article Figure` and preserves that description on the picture.

When you omit both `width` and `height`, `local-images` sets A4 margins and image width from `provide.page` before Pandoc converts the document. For a single full-width figure, `write::figure-alt` restores the fractional point lost to rounding on both the drawing and the picture, preserving the aspect ratio. Set a width or height to choose a different size.
