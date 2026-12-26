# Article

Select `renderer: article` and `layout: article-page` in the entry. The article owns one continuous Word section. Use `title` for the heading and an optional `short-title` for running text. The byline accepts no authors, a single author, or several authors.

Write named affiliations under `affiliations`. Each author may specify `affiliation` as a key or a list of keys. The `author-index` hook assigns numbers in order of first use. ORCID and corresponding-author marks are optional.

Use `[Part](part.md){.compose #part}` to include a child with `renderer: section` and a `heading`. Set `level` from 1 to 6. For a single article layout, use `section` on repeated prose parts so they do not all export the same running title.

Leave `provide.publication` unset for the plain layout. A journal entry may include a separate issue file with a logo, DOI and links. The sidebar needs a left margin of at least 129 pt.
