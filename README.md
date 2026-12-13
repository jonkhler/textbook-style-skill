# textbook-style

A skill for Claude: each piece explains as a good teacher of the field explains, and looks like a classic textbook in one ink. It works in the Claude app and in Claude Code from this one folder.

| You want | Command |
| --- | --- |
| Use it in Claude Code | `./install.sh code` |
| Use it in the Claude app | `./install.sh zip`, then upload `dist/textbook-style.zip` in Customize > Skills |
| Make it the default | `./install.sh line`, then put the line into "Instructions for Claude" in the app; `./install.sh claude-md` for Claude Code |
| Check that it works on this machine | `./install.sh test` |
| Remove it from Claude Code | `./install.sh uninstall` |

## What is where

| Path | Content |
| --- | --- |
| `skills/textbook-style/SKILL.md` | The rules: the leading rule, how to explain, the look, the links, build and deliver |
| `skills/textbook-style/references/` | Details: `explain.md`, `look.md`, `build.md` |
| `skills/textbook-style/scripts/` | `build_page.py` (Markdown to page), `check_page.py`, `figure_style.py`, `ornaments.py`, `symlinks.py`, `render_math.js` |
| `skills/textbook-style/assets/` | `tokens.json` (the look values), `style.css`, `page.js`, `glyphs.json` |
| `skills/textbook-style/vendor/katex/` | The math renderer, so that the build needs no network |
| `tests/example/` | A small test piece with its config file, its ornament file and its figure script |
| `install.sh`, `instruction-line.md` | Install, and the one line that makes the skill the default |

## What a machine needs

- Python 3.9 or later with `markdown-it-py`, and `matplotlib` for figures. With `uv`, the scripts get these packages themselves.
- Node, for the math.
- `zip`, only for `./install.sh zip`.

## Change the skill

This repository is the one source. Change a file here, run `./install.sh test`, then:

- Claude Code with a link (`./install.sh code`): nothing more.
- Claude app: run `./install.sh zip` and upload the file again.

The look values are in `skills/textbook-style/assets/tokens.json`. A design system artifact for decks and dashboards uses the same values.
