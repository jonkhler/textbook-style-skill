"""Check a built page against the rules of the skill.

Usage: python3 check_page.py <out_dir> [--piece <piece.md>] [--config <config.json>]
Prints one line for each check. Exit code 1 when a check fails. A warning does not fail the run:
read it, and change the piece or give the reason.
"""
import colorsys
import html
import json
import re
import sys
from pathlib import Path

out = Path(sys.argv[1])
arg = lambda f: sys.argv[sys.argv.index(f) + 1] if f in sys.argv else None
page = (out / "index.html").read_text(encoding="utf-8")
cfg = json.loads(Path(arg("--config")).read_text()) if arg("--config") else {}
fails = 0


def say(kind, text):
    global fails
    fails += kind == "FAIL"
    print(f"{kind}: {text}")


body = page[page.index("<main>"):page.index("</main>")]
strip = lambda h: html.unescape(re.sub(r"<span class=\"katex\">.*?</span></span></span>|<[^>]+>", " ", h, flags=re.S))

# 1. Formulas
say("FAIL" if "math-error" in page or re.search(r"XMATH[DI]\d+X", page) else "PASS", "each formula is rendered")

# 2. Links inside the page
ids = set(re.findall(r'\bid="([^"]+)"', page))
broken = sorted(set(re.findall(r'href="#([^"]+)"', page)) - ids)
say("FAIL" if broken else "PASS", "each link target exists" + (f": missing {broken}" if broken else ""))

# 3. The big arc first, at each level
m = re.search(r'<div class="abstract">(.*?)</div>\s*(?:<nav|</section>)', body, flags=re.S)
answer = strip(m.group(1)) if m else ""
sentences = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z(\"“])", answer.strip()) if s.strip()]
if not sentences:
    say("FAIL", "the piece has no answer paragraph before the first part")
else:
    say("WARN" if len(sentences) > 5 else "PASS", f"the answer at the start has {len(sentences)} sentences (big arc: at most five)")
parts = re.findall(r'<section class="chapter" id="([^"]+)" data-chapter="([^"]*)">(.*?)</section>', body, flags=re.S)
say("WARN" if len(parts) > 5 else "PASS", f"the piece has {len(parts)} parts (at most five under one parent)")
for pid, label, ph in parts:
    units = len(re.findall(r"<h3 ", ph))
    if units > 5:
        say("WARN", f"{label or pid} has {units} units (at most five under one parent)")
    after = ph.split("</header>", 1)[1].lstrip()
    after = re.sub(r"^<figure.*?</figure>\s*", "", after, flags=re.S)
    if not after.startswith("<p"):
        say("WARN", f"{label or pid} does not start with a sentence that gives its message")

# 4. One ink: no colour in the figures
def chroma(r, g, b):
    return colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)[1] if max(r, g, b) - min(r, g, b) > 24 else 0.0


coloured = []
for f in sorted((out / "figures").glob("*")) if (out / "figures").exists() else []:
    if f.suffix == ".svg":
        text = f.read_text(errors="ignore")
        for hx in set(re.findall(r"#([0-9a-fA-F]{6})\b", text)):
            if chroma(*(int(hx[i:i + 2], 16) for i in (0, 2, 4))) > 0.2:
                coloured.append(f"{f.name} #{hx}")
    else:
        try:
            from PIL import Image
            im = Image.open(f).convert("RGB").resize((64, 64))
            if any(chroma(*px) > 0.35 for px in im.getdata()):
                coloured.append(f.name)
        except ImportError:
            say("WARN", f"{f.name}: not checked for colour (Pillow is missing)")
say("FAIL" if coloured else "PASS", "the figures have one ink and no colour" + (f": {coloured[:6]}" if coloured else ""))

# 5. Terms that the text uses and does not define
text = strip(re.sub(r"<code>.*?</code>|<h1>.*?</h1>", " ", body, flags=re.S))
known = set(cfg.get("terms", {})) | set(cfg.get("known_terms", []))
found = {}
for w in re.findall(r"\b(?:[A-Z]{2,}[a-z]?s?|[A-Z][a-z]+[A-Z][A-Za-z]*)\b", text):
    w = re.sub(r"s$", "", w) if re.fullmatch(r"[A-Z]{2,}s", w) else w
    if w not in known and not re.fullmatch(r"[IVXLC]+", w):
        found[w] = found.get(w, 0) + 1
if found:
    say("WARN", "terms that look like abbreviations and have no definition link: "
        + ", ".join(f"{k} ({v})" for k, v in sorted(found.items(), key=lambda kv: -kv[1])[:20])
        + ". Define each one in the text and in config 'terms', or list it in config 'known_terms'.")
else:
    say("PASS", "each abbreviation has a definition link")

say("PASS" if not fails else "FAIL", f"page size {len(page.encode()) // 1024} KB; {fails} failed checks")
sys.exit(1 if fails else 0)
