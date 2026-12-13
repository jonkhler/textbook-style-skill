---
name: textbook-style
description: Use for each artifact, page, report, explainer, tutorial, write-up, deck or dashboard that explains a method, teaches a topic or reports results. It makes the piece explain as a good teacher of the field explains (the big arc first, at each level) and gives it a one-ink classic-textbook look with linked symbols. Use it also when the user asks for "the textbook style" or "the book style".
---

# Textbook style

Make each piece explain as a good teacher of the field explains, and look like a classic textbook. One rule leads: the big arc comes first, at each level of the piece. Three groups of rules follow from it: how to explain, how the page looks, and how the reader moves in the page. This folder holds the rules, the build script and the look.

Big arc = the three to five sentences that go from the question to the answer.

## How to work

1. Plan: write the big arc, name the reader, and put the concepts in an order where each one uses only earlier ones.
2. Write the piece in Markdown by the rules below. If the user gives a Markdown file, keep the text of the author.
3. Write the config file of the piece: its symbols, its terms and its notation table (`references/build.md`).
4. Draw the figures with a script, and draw the ornaments from the subject (`references/look.md`).
5. Build, check, read the warnings, then deliver (`references/build.md`).

## 1. The leading rule: the big arc first

This rule comes before each other rule. The usual fault of an AI text is many details around a buried main line, and that fault costs the most for a reader with ADHD. ADHD does not change what the reader understands. It changes the cost to read.

1. Write the big arc before the text. If it does not fit in five sentences, the plan is not ready.
2. Show the big arc at the start of the piece, as a picture where possible.
3. Apply the rule at each level: piece, part, unit, paragraph. Each level has one message, and the message comes first.
4. Give one parent at most five parts. Each part says in its first line where it is on the big arc.
5. Keep a detail only when the next step needs it. If not, delete the detail or collapse it (`<details>`).

Test: read only the first lines of one level. They must give the message of the level above.

- Wrong: the piece starts with background and definitions, and the answer is in the last part.
- Right: the piece starts with the answer in a few sentences and one picture. Background comes where a step needs it.
- Limit: a piece of one paragraph needs no picture and no parts.

## 2. How to explain

Build the piece as a good teacher of the field builds a lecture: one question, one line of thought, each step on the earlier step. Do not copy the structure of an earlier piece. The structure comes from the subject.

A unit teaches one thing: a concept, a method, a claim, a result or a rule. Each unit takes the reader through five moves: need, idea, exact form, example and limit, takeaway.

Test: a reader who knows only the earlier units can follow each unit.

Read `references/explain.md` before you write. It has the plan steps, the five moves for each kind of unit, and a right and a wrong case. Read `references/wording.md` for the wording rules: sentences, terms, numbers and size limits.

## 3. How the page looks

The look keeps the eye on the main line: one ink on a paper tint, a quiet page, and no item that is noticeable and not important. Two sources define it: the Landau and Lifshitz textbooks, and Dive Into HTML5 (https://mislav.github.io/diveintohtml5/).

- Use no colour. In a figure, line style and mark shape tell the series apart.
- Draw each figure with a script from data or from a formula. Use `scripts/figure_style.py`.
- Draw the capitals and the ornaments from the subject of the piece. Do not reuse the ornaments of another piece.
- Number a formula, rule a table and frame a takeaway, where the content has one.

Test: the page has one ink value and its tints, and no item pulls the eye from the main line.

Read `references/look.md` for the exact values, the figure rules, the ornament file, and decks, dashboards and design canvases.

## 4. How the reader moves

Links give a lost term back at once, and one button brings the reader back to the place. The build script makes the links from the config file.

- Link each symbol in a formula to its definition. The page shows the meaning on hover.
- Link each abbreviation to the place of its definition.
- Do not link a symbol where its meaning is not certain. Write the rule so that it does not match there.
- Tell the user each term that the text uses and does not define. `check_page.py` lists them.

Test: from each symbol and each abbreviation, one click shows the definition and one click goes back.

## 5. Build and deliver

```
python3 scripts/build_page.py piece.md out/ --config config.json
python3 scripts/check_page.py out/ --config config.json
```

- The build needs Python with `markdown-it-py`, and Node for math. If the import fails and `uv` is present, run `uv run scripts/build_page.py ...`.
- In the Claude app: publish `out/index.html` and `out/figures/` as one artifact. Publish a change to the same artifact.
- In Claude Code: write `out/` into the repository, next to the source of the piece, and tell the user the path.
- A deck, a dashboard or a design canvas: use the same rules of parts 1 and 2 and the same look (`references/look.md`, last part).
- Do not change the text of an author, except for the edits in the config file. Tell the user each edit.
- A short answer in the chat is not a piece. This skill does not apply to it.
