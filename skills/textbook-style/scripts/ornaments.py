"""Engraved ornaments in one ink: the capital at the start of a part, the headpiece above a part head,
and the pointing hand of a note.

The ornaments of a piece are drawn from its subject. The piece gives a small Python file (config key
"ornament") with one or two functions:

    def ground():          # the line pattern behind each capital, in a 100 x 100 box
        return {"thin": [polyline, ...], "thick": [polyline, ...]}

    def headpiece_cell():  # one cell of the chain above each part head, centred on (0, 0)
        return {"w": 56, "h": 26, "thin": [polyline, ...], "thick": [polyline, ...], "dot": True}

A polyline is a list of (x, y) points; add the string "Z" as last item to close it. Draw curves that mean
something in the subject (level lines, orbits, a lattice, a spectrum, a tree). Do not copy the ornaments
of another piece. Without such a file, the page uses plain rules: fine hatching and a ruled headpiece.

This module needs only the Python standard library. The letter outlines come from assets/glyphs.json.
"""
import importlib.util
import json
from pathlib import Path

GLYPHS = json.loads((Path(__file__).parent.parent / "assets" / "glyphs.json").read_text())


def path_d(polylines):
    out = []
    for pl in polylines:
        close = bool(pl) and pl[-1] == "Z"
        pts = pl[:-1] if close else pl
        if len(pts) < 2:
            continue
        out.append("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + ("Z" if close else ""))
    return "".join(out)


def load(ornament_file):
    """Load the ornament file of a piece. Returns a module, or None."""
    if not ornament_file:
        return None
    spec = importlib.util.spec_from_file_location("piece_ornament", str(ornament_file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _plain_ground():
    return {"thin": [[(6.5, y), (93.5, y)] for y in [8 + 2.6 * k for k in range(33)]], "thick": []}


def defs_svg(mod=None):
    """Hidden <svg> with the shared drawings. Put it once at the start of <body>."""
    g = mod.ground() if mod and hasattr(mod, "ground") else _plain_ground()
    cell = mod.headpiece_cell() if mod and hasattr(mod, "headpiece_cell") else None
    cell_svg = ""
    if cell:
        cell_svg = (f'<g id="orn-cell" fill="none" stroke="currentColor">'
                    f'<path d="{path_d(cell.get("thin", []))}" stroke-width=".55"/>'
                    f'<path d="{path_d(cell.get("thick", []))}" stroke-width="1"/>'
                    + ('<circle r="1.5" fill="currentColor" stroke="none"/>' if cell.get("dot") else "") + '</g>')
    return (
        '<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>'
        '<clipPath id="orn-field"><rect x="6.5" y="6.5" width="87" height="87"/></clipPath>'
        '<g id="orn-ground" fill="none" stroke="currentColor" clip-path="url(#orn-field)">'
        f'<path d="{path_d(g.get("thin", []))}" stroke-width=".5"/><path d="{path_d(g.get("thick", []))}" stroke-width="1.1"/></g>'
        '<g id="orn-frame" fill="none" stroke="currentColor">'
        '<rect x="1.3" y="1.3" width="97.4" height="97.4" stroke-width="2.6"/>'
        '<rect x="5" y="5" width="90" height="90" stroke-width=".6"/></g>'
        f'{cell_svg}<path id="orn-hand" d="{GLYPHS["hand"]}" fill="currentColor"/>'
        '</defs></svg>'
    )


def initial_svg(letter):
    """The capital of an opening paragraph: letter on the ground, in a double frame."""
    d = GLYPHS.get(letter.upper())
    if not d:
        return ""
    return (
        '<svg class="initial-art" viewBox="0 0 100 100" aria-hidden="true" focusable="false">'
        '<use href="#orn-ground"/><use href="#orn-frame"/>'
        f'<path d="{d}" fill="none" style="stroke:var(--paper)" stroke-width="5" stroke-linejoin="round"/>'
        f'<path d="{d}" fill="currentColor"/></svg>'
    )


def headpiece_svg(mod=None, n=5, rule=46, cls="headpiece"):
    """A chain of n cells between two hairlines that end in small lozenges. Without a cell: one long rule."""
    cell = mod.headpiece_cell() if mod and hasattr(mod, "headpiece_cell") else None
    cw, ch = (cell["w"], cell["h"]) if cell else (0, 10)
    if not cell:
        rule = rule + 60
    w = n * cw + 2 * rule + 12
    h = ch + 4
    cx, cy = w / 2, h / 2
    uses = "".join(f'<use href="#orn-cell" x="{cx + (i - (n - 1) / 2) * cw:.1f}" y="{cy:.1f}"/>' for i in range(n)) if cell else ""
    xl, xr = cx - n * cw / 2, cx + n * cw / 2

    def loz(x):
        return (f'<path d="M{x - 3.2:.1f} {cy:.1f}L{x:.1f} {cy - 3.2:.1f}L{x + 3.2:.1f} {cy:.1f}L{x:.1f} {cy + 3.2:.1f}Z" fill="currentColor"/>')
    rules = (f'<path d="M{xl - rule:.1f} {cy:.1f}H{xl:.1f}M{xr:.1f} {cy:.1f}H{xr + rule:.1f}" stroke="currentColor" stroke-width=".8" fill="none"/>'
             + loz(xl - rule - 3.2) + loz(xr + rule + 3.2) + ("" if cell else loz(cx)))
    return f'<svg class="{cls}" viewBox="0 0 {w:.0f} {h:.0f}" aria-hidden="true" focusable="false">{uses}{rules}</svg>'


def hand_svg():
    return '<svg class="hand" viewBox="0 0 100 64" aria-hidden="true" focusable="false"><use href="#orn-hand"/></svg>'
