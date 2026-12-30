# An article in one Word section

Give the entry a `title` and `classes: [article]`. The built-in `composable-markdown` parser wraps its body in `Div.article`. `transform::article` exports the byline with `ctx.section.export()`. `layout::article-page` reads `ctx.exports` on `:root` so the title, body and references share a Word section. `short-title` can shorten the running title.

List institutions under `affiliations`. Each author’s `affiliation` can be a key or a list of keys. The `author-index` hook assigns numbers in order of first use. Authors, ORCIDs and corresponding-author marks are optional.

Put `[Part](part.md){.compose #part}` in its own paragraph. In `part.md` use `classes: [article-heading]`, `heading: Methods` and an optional `level` from 1 to 6. `transform::article-heading` inserts the heading and keeps the link target on the containing Div. Reserve `.section` for a deliberate Word section boundary.

Leave `provide.publication` unset for a plain layout. The journal example includes an issue file with a logo, DOI and links. Set `provide.page.left-pt` to at least 129 for a sidebar. Place an empty `{#refs}` fenced Div under the references heading to insert the Citeproc bibliography there.
