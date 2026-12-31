# An article in one Word section

Give the entry a `title` and `classes: [article]`. The built-in `composable-markdown` parser wraps its body in `Div.article`. `transform::article` exports the byline with `ctx.section.export()`. `layout::article-page` reads `ctx.exports` on `:root` so the title, body and references share a Word section. `short-title` can shorten the running title.

List institutions under `affiliations`. Each author’s `affiliation` can be a key or a list of keys. The `author-index` hook assigns numbers in order of first use. Authors, ORCIDs and corresponding-author marks are optional.

Put `[Part](part.md){.compose #part}` in its own paragraph. In `part.md` use `classes: [article-heading]`, `heading: Methods` and an optional `level` from 1 to 6. `transform::article-heading` inserts the heading and keeps the link target on the containing Div. Reserve `.section` for a deliberate Word section boundary.

Leave `provide.publication` unset for a plain layout. The journal example includes an issue file with a logo, DOI and links. Set `provide.page.left-pt` to at least 129 for a sidebar. Place an empty `{#refs}` fenced Div under the references heading to insert the Citeproc bibliography there.

The `article-resources` post-parse hook checks `ctx.view.select("Div.article")` and records the images the layout will read from `assets`. These can include the journal logo, link icon and ORCID icon. It also records the faces in `font-dir` when the post-render queue includes `embed-fonts`. The draft profile and `--skip-hook embed-fonts` omit the font files. To render a saved snapshot elsewhere, install the plugin and copy the workspace configuration and the recorded files with their relative paths. The snapshot contains the article and composed headings. You can omit the source Markdown and directories that contained only Markdown. If an image or font changes, Typeast warns and renders with the current file.
