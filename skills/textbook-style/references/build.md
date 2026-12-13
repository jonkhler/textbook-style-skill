# Build and deliver

One script makes the page from two files: the piece in Markdown, and the config file of the piece. This file has four parts: the commands, the Markdown, the config file, and the checks.

## Commands

```
python3 scripts/build_page.py piece.md out/ --config config.json
python3 scripts/check_page.py out/ --config config.json
```

- Output: `out/index.html`, `out/figures/` and `out/build-report.json`.
- Needs: Python 3.9 or later with `markdown-it-py`; Node for math (the KaTeX copy is in `vendor/katex`); `matplotlib` for figure scripts.
- If an import fails and `uv` is present: `uv run scripts/build_page.py ...` gets the packages.
- Without `--config`, the script reads `config.json` next to the piece, if it is there.
- The page gets its text typeface and the math typefaces from the web. All other parts are inside the page.

## Markdown of a piece

| Markdown | Result |
| --- | --- |
| `# Title`, then optional `### Subtitle` | Title page |
| Text before the first `##` | The answer at the start: the big arc |
| `## Part title` | A part with a number. `## Title {-}` or `## Preface: Title` gives no number |
| `### Unit title` | A unit, with the number `§ part.unit` |
| `$...$`, `$$...$$` | Math. Each displayed formula gets a number `(part.n)` |
| `> **Takeaway.** ...` | Framed note with a pointing hand |
| `![Caption](figures/name.svg)` | Figure with the caption `Fig. n. Caption` |
| `[[notation]]` | The notation table from the config file |
| `<details><summary>Title</summary> ... </details>` | Collapsed detail |
| `Figure 2`, `Part 3` in the text | Link to that figure or part |
| A last block after a line `---` | Closing note in small type |

## Config file

All keys are optional. A piece with no symbols and no terms needs no config file.

```json
{
  "description": "Two to four sentences on what the page is, for search.",
  "part_label": "Part",
  "ornament": "ornament.py",
  "contents": "auto",
  "notation": {"rows": [{"show": "x_k", "meaning": "Point after $k$ steps", "units": "length"}]},
  "symbols": [
    {"key": "x", "base": "x", "sub": "*", "row": 0},
    {"key": "u", "base": "u", "sub": ["r"], "at": "eq-2-3"}
  ],
  "terms": {
    "GD": {"meaning": "Gradient descent", "define": "Gradient descent (GD)"},
    "EGNN": {"at": "u-6-1"}
  },
  "known_terms": ["GPU"],
  "edits": [["old text, one match", "new text"]],
  "figure_map": {"figures/a.png": "figures/a.svg"}
}
```

Symbols. Each entry is one rule; the rules are tried in order, and the first match decides (`scripts/symlinks.py` has the full list of conditions).

- `base`: the TeX of the symbol without subscript, for example `q`, `\\gamma`, `\\dot{L}`, `\\mathrm{SW}`.
- `sub`: missing = no subscript; `"*"` = any; a list = one of these (`""` = none).
- `next`, `not_next`, `prime`, `sup`, `not_sup`, `parts`, `not_parts`: more conditions, for a symbol with two meanings.
- `key: null`: match and give no link. Put such a rule before the general rule.
- Target: `row` = row of the notation table (from 0), or `at` = an id in the page.

Ids in the page: `gl-0` (row of the notation table), `eq-2-3` (formula 2.3), `u-3-2` (unit § 3.2), `part-4`, `fig-1`, `def-<term>`.

Terms. `define` is the place in the text that defines the term. It must contain the term and occur one time. `at` is for a term that a whole unit or part describes.

`"notation": {"use_table": 1}` uses the first table of the text as notation table, for a text that has one already.

## Checks

`check_page.py` prints one line for each check.

| Check | Kind |
| --- | --- |
| Each formula is rendered | fail |
| Each link target exists | fail |
| The figures have one ink and no colour | fail |
| The answer at the start has at most five sentences | warning |
| At most five parts, and at most five units in a part | warning |
| Each part starts with a sentence that gives its message | warning |
| Terms that look like abbreviations and have no definition | warning |

A warning does not stop the delivery. Change the piece, or give the user the reason. The checks do not replace the test of each rule in `SKILL.md`: read the first lines of each level before you deliver.
