# How the page looks

The look keeps the eye on the main line: one ink, a quiet page, and no item that is noticeable and not important. This file has four parts: the page, the figures, the ornaments, and other kinds of output.

## The page

Two sources define the look.

| Source | What the look takes from it |
| --- | --- |
| Landau and Lifshitz, Course of Theoretical Physics | Part heads in capitals, section signs, numbered equations, ruled tables, black line figures |
| Dive Into HTML5, https://mislav.github.io/diveintohtml5/ | Large type, wide line spacing, one narrow column, drop capitals, ornaments, boxed notes |

The build script makes this look. Do not write the page by hand. The values are in `assets/tokens.json`, and the rules are in `assets/style.css`.

| Value | Setting |
| --- | --- |
| Ink and paper | `#1d1b18` on `#f8f6ef`; soft ink `#5a554c` for captions; hairline `#cfc8b8` |
| Type | Old Standard TT for text, KaTeX for math, Courier Prime for code |
| Measure | Text column 34rem (about 680 px); figures and tables up to 62rem (about 1240 px) |

Parts of the page, only where the content needs them:

- Contents list: the build adds it for a piece with more than three units.
- Notation table: for a piece with more than a few symbols. Put `[[notation]]` in the text.
- Figure at the start of a unit: where a picture carries the idea.

## Figures

- Draw each figure with a script from data or from a formula. Do not draw data by hand.
- Use `scripts/figure_style.py`: serif labels, no grid, transparent background, SVG format.
- Thin line = reference. Heavy line or filled mark = the method. Dashed line or open mark = baseline.
- Show one message in each panel, and write the message as the panel title.
- Compare the plotted values with the source table before you deliver.

Limit: a heat map cannot use line style. It uses a scale of grey tones.

## Ornaments

Each piece has its own capitals and headpiece, drawn from its subject. Write a small file `ornament.py` next to the piece and name it in the config file (key `ornament`). `scripts/ornaments.py` describes the two functions.

- Draw curves that mean something in the subject: level lines, orbits, a lattice, a spectrum, a tree, a path of the method.
- Use only lines in one ink: thin lines for the pattern, one thick line for the main object.
- Do not copy the ornament file of another piece.
- Without an ornament file, the page uses plain rules. Use this only when the subject gives no curve.

The form of the file (the curves here are only a placeholder: circles around one point):

```python
import math

def ring(cx, cy, r, n=48):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)] + ["Z"]

def ground():            # pattern behind each capital, in a 100 x 100 box
    return {"thin": [ring(50, 50, r) for r in range(8, 70, 6)], "thick": [ring(50, 50, 26)]}

def headpiece_cell():    # one cell of the chain above each part head, centred on (0, 0)
    return {"w": 56, "h": 26, "thin": [ring(0, 0, r) for r in (4, 8)], "thick": [ring(0, 0, 12)], "dot": True}
```

## Decks, dashboards and design canvases

The rules of parts 1 and 2 of `SKILL.md` apply to each kind of output. One slide or one panel is one unit: its title is its message.

- In the Claude app: make a deck from the Slides type, a dashboard from the Data type and a canvas from the Design type. If a design system with the name "Textbook style" is listed, use it. If not, use the values of `assets/tokens.json`.
- In Claude Code: write the deck as one HTML file that uses the values of `assets/tokens.json` and the rules of `assets/style.css`.
- Use no colour in a chart. Use line style, mark shape, hatching or grey tones.
