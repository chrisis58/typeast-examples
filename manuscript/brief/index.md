---
title: Counting paths on a square grid
renderer: article
layout: article-page
authors:
  - name: Typeast Contributors
build:
  output-filename: GridPaths
---

# A counting argument

Start at the lower left corner of a square grid. Each step moves one unit up or one unit right. How many shortest routes reach the opposite corner?

Every shortest route across an $n$ by $n$ grid has $2n$ steps. Choosing which $n$ steps move up determines all the remaining steps. This gives [](#eq_paths), with small examples in [](#tab_paths).

::: {#eq_paths}

$$
P(n) = \binom{2n}{n}
$$

:::

[Small grid counts](counts.md){.compose}

## Check the first example

::: keep-together

For $n=1$ there are only two routes. Both have the same length.

- Move right, then up.
- Move up, then right.

:::

On a three-by-three grid, three of the six steps must move up, giving twenty possible routes.

::: {#tab_directions}

: Moves in one example route.

| Direction | Steps |
|:----------|------:|
| Up        | 3     |
| Right     | 3     |

:::

The counts in [](#tab_directions) describe a single route. The last column of [](#tab_paths) counts all shortest routes.
