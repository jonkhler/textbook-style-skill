# textbook-style

A skill for Claude: each piece explains as a good teacher of the field explains, and looks like a classic textbook in one ink. One folder works in the Claude app and in Claude Code. The repository also has the source of a design system for decks and dashboards.

| You want | Do this |
| --- | --- |
| The skill in Claude Code | `./install.sh code` |
| The skill in the Claude app | `./install.sh zip`, then upload `dist/textbook-style.zip` in Customize > Skills |
| The skill as the default | `./install.sh line`, then put the line into "Instructions for Claude" in the app; `./install.sh claude-md` for Claude Code |
| The design system for decks and dashboards | Follow `design-system/README.md` |
| A check on this machine | `./install.sh test` |

## Before you install

- Claude app: skills and code execution must be on for your account. On a Team or Enterprise plan, an owner of the organization sets this.
- Claude Code: the machine needs Python 3.9 or later and Node. With `uv`, the scripts get their Python packages themselves. Without `uv`: `pip install markdown-it-py matplotlib`.
- `zip` is necessary only for `./install.sh zip`.

## First use

Start a new chat or a new Claude Code session after the install. Then ask for a piece with no words about style, for example:

- `Explain to me why gradient descent needs a step size limit, as an artifact.`
- `Turn docs/notes.md into a page.`
- `Make a deck that reports the results in results.csv.`

Claude plans the big arc, writes the piece, draws the figures and the ornaments, builds the page and runs the checks. To remove the skill from Claude Code: `./install.sh uninstall`.

## What is where

| Path | Content |
| --- | --- |
| `skills/textbook-style/SKILL.md` | The rules: the leading rule, how to explain, the look, the links, build and deliver |
| `skills/textbook-style/references/` | Details: `explain.md`, `wording.md`, `look.md`, `build.md` |
| `skills/textbook-style/scripts/` | `build_page.py` (Markdown to page), `check_page.py`, `figure_style.py`, `ornaments.py`, `symlinks.py`, `render_math.js` |
| `skills/textbook-style/assets/`, `vendor/katex/` | The look values, the stylesheet, the page script, the letter outlines, and the math renderer |
| `design-system/` | Source of the design system "Textbook style", and how to make it in your account |
| `tests/example/` | A small test piece with its config file, its ornament file and its figure script |
| `install.sh`, `instruction-line.md` | Install, and the one line that makes the skill the default |

## What the repository does not hold

- Your own instructions for Claude. The skill has default wording rules (`references/wording.md`); your instructions win over them.
- A deck builder for Claude Code. For a deck, the skill has rules and the look values only.
- The page gets its text typeface and its math typefaces from the web when a reader opens it.

## Change the skill

This repository is the one source. Change a file, run `./install.sh test`, then:

- Claude Code with a link (`./install.sh code`): nothing more.
- Claude app: run `./install.sh zip` and upload the file again.

## Licence

MIT, see `LICENSE`. Parts from other projects are in `THIRD_PARTY.md`.
