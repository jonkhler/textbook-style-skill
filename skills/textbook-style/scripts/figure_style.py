# /// script
# requires-python = ">=3.9"
# dependencies = ["matplotlib"]
# ///
"""Figure style of the textbook look: black line art in one ink, serif labels, no grid.

Use it in the figure script of a piece:

    import sys; sys.path.insert(0, "<skill folder>/scripts")
    import figure_style as fs
    fs.apply()
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.plot(x, y_ref, **fs.REFERENCE, label="exact")
    ax.plot(x, y_new, **fs.METHOD, **fs.MARK_METHOD, label="the method")
    ax.plot(x, y_old, **fs.BASELINE, **fs.MARK_BASELINE, label="baseline")
    fs.save(fig, "figures/result.svg")

Line style tells the series apart, because the page has no colour:
    REFERENCE   thin solid line, open circle       the exact or known answer
    METHOD      heavy solid line, filled circle    the thing that the piece is about
    METHOD_ALT  heavy dotted line, filled triangle a second form of it
    BASELINE    dashed line, open square           what it is compared with
A filled area uses hatching or a grey tone, not a colour. The fonts come with matplotlib, so the
figure looks the same on each machine.
"""
import json
from pathlib import Path

_tokens = json.loads((Path(__file__).parent.parent / "assets" / "tokens.json").read_text())
INK, PAPER = _tokens["ink"], _tokens["paper"]
DASH, DOTS = (0, (5, 3)), (0, (1, 2.2))

REFERENCE = {"color": INK, "lw": 0.9, "ls": "-"}
METHOD = {"color": INK, "lw": 2.3, "ls": "-"}
METHOD_ALT = {"color": INK, "lw": 1.9, "ls": DOTS}
BASELINE = {"color": INK, "lw": 1.2, "ls": DASH}
MARK_REFERENCE = {"marker": "o", "ms": 5.2, "mfc": PAPER, "mec": INK, "mew": 0.9}
MARK_METHOD = {"marker": "o", "ms": 5.6, "mfc": INK, "mec": INK}
MARK_METHOD_ALT = {"marker": "^", "ms": 6.0, "mfc": INK, "mec": INK}
MARK_BASELINE = {"marker": "s", "ms": 5.2, "mfc": PAPER, "mec": INK, "mew": 1.0}
BAR_METHOD = {"facecolor": INK, "edgecolor": INK, "lw": 0.8}
BAR_BASELINE = {"facecolor": "none", "edgecolor": INK, "lw": 0.8, "hatch": "////"}


def apply():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": "serif", "font.serif": ["STIXGeneral", "DejaVu Serif"], "mathtext.fontset": "stix",
        "font.size": 10.5, "svg.fonttype": "path",
        "text.color": INK, "axes.edgecolor": INK, "axes.labelcolor": INK, "axes.linewidth": 0.8,
        "axes.facecolor": "none", "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
        "xtick.color": INK, "ytick.color": INK, "xtick.direction": "in", "ytick.direction": "in",
        "legend.frameon": False, "hatch.linewidth": 0.7, "hatch.color": INK, "savefig.transparent": True,
    })
    return plt


def panel_title(ax, text):
    ax.set_title(text, fontsize=11.5, fontstyle="italic", color=INK, pad=9)


def save(fig, path):
    """Write the figure as SVG with a transparent background."""
    import matplotlib.pyplot as plt
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)
    return path
