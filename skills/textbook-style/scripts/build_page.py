# /// script
# requires-python = ">=3.9"
# dependencies = ["markdown-it-py>=3"]
# ///
"""Build one textbook-style page from a Markdown piece and its config file.

Usage:
    python3 build_page.py <piece.md> <out_dir> [--config <config.json>] [--katex-fonts <url or path>]
If the import of markdown_it fails and uv is present:  uv run build_page.py ...
Math needs Node (any current version). The KaTeX copy is in vendor/katex.

Markdown conventions (see references/build.md):
    # Title            then optional "### Subtitle", then the answer paragraph (the big arc)
    ## Part            a part. "{-}" at the end, or "Preface: ...", gives a part without a number
    ### Unit           a unit, numbered "§ part.unit"
    $...$ and $$...$$  math; each displayed formula gets a number
    > note             a framed note (takeaway)
    ![caption](file)   a figure with a numbered caption
    [[notation]]       the place of the notation table from the config file
    <details>          a collapsed detail
"""
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

try:
    from markdown_it import MarkdownIt
except ImportError:
    sys.exit("markdown-it-py is missing. Run with uv:  uv run build_page.py <piece.md> <out_dir> ...   "
             "or install it:  pip install markdown-it-py")

sys.path.insert(0, str(Path(__file__).parent))
import ornaments as orn  # noqa: E402
from symlinks import index_rules, link_tex  # noqa: E402

SKILL = Path(__file__).parent.parent
ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV"]
KATEX_FONT_CDN = "https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/fonts/"


def arg(flag, default=None):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv else default


src_path, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
cfg_path = Path(arg("--config")) if arg("--config") else src_path.with_name("config.json")
cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
base_dir = cfg_path.parent if cfg_path.exists() else src_path.parent
src = src_path.read_text(encoding="utf-8")
report = {"edits": [], "warnings": []}
PART_LABEL = cfg.get("part_label", "Part")


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "x"


# ---- 0. Text edits and definition anchors from the config file -----------------------------------
for old, new in cfg.get("edits", []):
    if src.count(old) != 1:
        sys.exit(f"config edits: expected one match, found {src.count(old)}: {old!r}")
    src = src.replace(old, new)
    report["edits"].append([old, new])

TERMS = {}   # term -> {id, m}
for term, t in cfg.get("terms", {}).items():
    if "define" in t:
        d = t["define"]
        if src.count(d) != 1 or term not in d:
            sys.exit(f"config terms: {term!r}: the text of 'define' must contain the term and occur one time: {d!r}")
        k = d.rindex(term)
        tid = "def-" + slug(term)
        src = src.replace(d, d[:k] + f'<dfn id="{tid}">{term}</dfn>' + d[k + len(term):])
        TERMS[term] = {"id": tid, "m": t.get("meaning", "")}
    else:
        TERMS[term] = {"id": t["at"], "m": t.get("meaning", "")}
TERM_RE = re.compile(r"(?<![A-Za-z0-9])(" + "|".join(map(re.escape, sorted(TERMS, key=len, reverse=True))) + r")(?![A-Za-z0-9])") if TERMS else None

# ---- 1. Split the piece: lead, parts, closing note ----------------------------------------------
lead_lines, parts_md, fence = [], [], False
for line in src.split("\n"):
    if line.startswith("```"):
        fence = not fence
    if not fence and line.startswith("## "):
        parts_md.append([line])
    elif parts_md:
        parts_md[-1].append(line)
    else:
        lead_lines.append(line)
parts_md = ["\n".join(p) for p in parts_md]
lead_md = "\n".join(lead_lines)
closing_md = ""
last = parts_md[-1] if parts_md else lead_md
m = re.search(r"\n---\s*\n(?![\s\S]*\n#)([\s\S]+)$", last)
if m and m.group(1).strip():
    closing_md = m.group(1).strip()
    if parts_md:
        parts_md[-1] = last[:m.start()]
    else:
        lead_md = last[:m.start()]

# Notation table from the config file, at the marker [[notation]]
NOTATION_ROWS = cfg.get("notation", {}).get("rows")
if NOTATION_ROWS:
    table = ["<!--notation-->", "", "| Symbol | Meaning | Units |", "| --- | --- | --- |"]
    table += [f"| §§{r['show']}§§ | {r.get('meaning', '')} | {r.get('units', '')} |" for r in NOTATION_ROWS]
    marker = "\n".join(table)
    if "[[notation]]" not in src:
        report["warnings"].append("config has notation rows, and the text has no [[notation]] marker")
    lead_md = lead_md.replace("[[notation]]", marker)
    parts_md = [p.replace("[[notation]]", marker) for p in parts_md]

# ---- 2. Take the math out before the Markdown parser sees it -------------------------------------
RULES = index_rules(cfg.get("symbols", []))
SYM = {}
for r in cfg.get("symbols", []):
    k = r.get("key")
    if k and k not in SYM:
        if "row" in r:
            SYM[k] = {"id": f"gl-{r['row']}"}
        elif "at" in r:
            SYM[k] = {"id": r["at"], "m": r.get("meaning", "")}
for r in cfg.get("symbols", []):
    if r.get("key") and r["key"] not in SYM:
        sys.exit(f"config symbols: key {r['key']!r} has no target. Give one rule of the key a 'row' or an 'at'.")
NO_LINKS = set(cfg.get("no_links_parts", []))
math = []


def stash(text, part_no, part_id):
    def add(tex, display, linkable):
        tex = tex.strip()
        linked = None
        if linkable and RULES and part_id not in NO_LINKS:
            cand, used = link_tex(tex, part_no, RULES)
            linked = cand if used else None
        math.append({"tex": tex, "linked": linked, "display": display})
        return f"XMATH{'D' if display else 'I'}{len(math) - 1}X"

    text = re.sub(r"§§(.+?)§§", lambda m: add(m.group(1), False, False), text)
    text = re.sub(r"\$\$(.+?)\$\$", lambda m: add(m.group(1), True, True), text, flags=re.S)
    out = []
    for line in text.split("\n"):
        heading = line.startswith("#")
        out.append(re.sub(r"(?<!\\)\$(.+?)(?<!\\)\$", lambda m, h=heading: add(m.group(1), False, not h), line))
    return "\n".join(out).replace("\\$", "$")


def part_meta(md_text):
    """Number, id and label of a part, from its heading line."""
    head = md_text.split("\n", 1)[0][3:].strip()
    unnumbered = False
    mm = re.match(r"(.*?)\s*\{-\}\s*$", head)
    if mm:
        head, unnumbered = mm.group(1), True
    label = None
    mm = re.match(r"(?:Chapter|Part)\s+\w+[.:]\s*(.*)", head)
    if mm:
        head = mm.group(1)
    else:
        mm = re.match(r"(Preface|Foreword|Appendix[^:]*):\s*(.*)", head)
        if mm:
            label, head, unnumbered = mm.group(1), mm.group(2), True
    return head, label, unnumbered


parts = []
number = 0
for md_text in parts_md:
    title_md, label, unnumbered = part_meta(md_text)
    if unnumbered:
        no, pid = 0, slug(label or title_md)
    else:
        number += 1
        no, pid = number, f"part-{number}"
    body_md = md_text.split("\n", 1)[1] if "\n" in md_text else ""
    parts.append({"no": no, "id": pid, "label": label or (f"{PART_LABEL} {ROMAN[no]}" if no else ""),
                  "numeral": ROMAN[no] if no else "", "title_md": title_md, "md": body_md})

# Cross-references in body text: "Figure 2", "Part 3" (or the part label of the config)
def crossref(text):
    out = []
    for line in text.split("\n"):
        if not line.startswith("#") and not line.startswith("!["):
            line = re.sub(r"\bFigure (\d+)([A-Z]?)\b", r"[Figure \1\2](#fig-\1)", line)
            line = re.sub(rf"\b{re.escape(PART_LABEL)} (\d+)\b", lambda m: f"[{m.group(0)}](#part-{m.group(1)})", line)
        out.append(line)
    return "\n".join(out)


lead_md = stash(crossref(lead_md), 0, "lead")
for p in parts:
    p["title_md"] = stash("# " + p["title_md"], p["no"], p["id"])[2:]
    p["md"] = stash(crossref(p["md"]), p["no"], p["id"])
closing_md = stash(closing_md, 0, "closing")

rendered = []
if math:
    node = shutil.which("node")
    if not node:
        sys.exit("The piece has math, and Node is not on this machine. Install Node, or build the page in Claude chat.")
    tmp_in, tmp_out = out_dir / ".math_in.json", out_dir / ".math_out.json"
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_in.write_text(json.dumps(math))
    res = subprocess.run([node, str(SKILL / "scripts" / "render_math.js"), str(tmp_in), str(tmp_out)], capture_output=True, text=True)
    if res.returncode != 0:
        sys.exit("Math failed to render:\n" + res.stderr)
    rendered = json.loads(tmp_out.read_text())
    report["math"] = json.loads(res.stderr.strip().split("\n")[-1])
    dropped = [l for l in res.stderr.split("\n") if l.startswith("links dropped")]
    if dropped:
        report["warnings"] += dropped
    tmp_in.unlink()
    tmp_out.unlink()

# ---- 3. Markdown to HTML -------------------------------------------------------------------------
md = MarkdownIt("commonmark", {"typographer": True}).enable(["table", "smartquotes"])
ORN = orn.load(base_dir / cfg["ornament"]) if cfg.get("ornament") else None
eq_counter, fig_counter, table_counter = {}, [0], [0]
figures_used = []
FIG_MAP = cfg.get("figure_map", {})


def eq_html(token_no, part):
    key = str(part["no"]) if part and part["no"] else (part["id"] if part else "lead")
    eq_counter[key] = eq_counter.get(key, 0) + 1
    n = eq_counter[key]
    shown = f"{part['no']}.{n}" if part and part["no"] else str(n)
    return (f'<div class="eq" id="eq-{key}-{n}"><div class="eq-body">XMATHD{token_no}X</div>'
            f'<span class="eq-no">({shown})</span></div>')


def place_equations(h, part):
    def split_par(m):
        pieces = re.split(r"\s*XMATHD(\d+)X\s*", m.group(1))
        out = []
        for i, piece in enumerate(pieces):
            if i % 2:
                out.append(eq_html(piece, part))
            elif piece.strip():
                out.append(f"<p>{piece.strip()}</p>")
        return "\n".join(out)

    pattern = r"<p>((?:(?!</p>).)*?XMATHD\d+X(?:(?!</p>).)*?)</p>|\s*XMATHD(\d+)X\s*"
    return re.sub(pattern, lambda m: split_par(m) if m.group(1) is not None else "\n" + eq_html(m.group(2), part) + "\n", h, flags=re.S)


def keep_hyphens(h):
    segs = re.split(r"(<[^>]+>|XMATH[DI]\d+X)", h)
    for i in range(0, len(segs), 2):
        segs[i] = re.sub(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)+", lambda m: f'<span class="nb">{m.group(0)}</span>', segs[i])
    return "".join(segs)


def glue_math(h):
    pat = r"([(\[“‘]*(?:[A-Za-z]+-)?)(XMATHI\d+X(?:[–-]?XMATHI\d+X)*)((?:-[A-Za-z]+)?(?:’s)?[)\].,;:!?’”]*)"

    def repl(m):
        if not m.group(1) and not m.group(3) and m.group(2).count("XMATHI") == 1:
            return m.group(0)
        return f'<span class="nw">{m.group(0)}</span>'
    return re.sub(pat, repl, h)


def link_terms(h):
    if not TERM_RE:
        return h
    segs = re.split(r"(<[^>]+>)", h)
    skip, out = 0, []
    for seg in segs:
        if seg.startswith("<"):
            mm = re.match(r"<(/?)(a|code|dfn|h2|h3|figcaption|summary)\b", seg)
            if mm:
                skip += -1 if mm.group(1) else 1
            out.append(seg)
        elif skip > 0:
            out.append(seg)
        else:
            out.append(TERM_RE.sub(lambda m: f'<a class="term" href="#{TERMS[m.group(1)]["id"]}" data-term="{m.group(1)}">{m.group(1)}</a>', seg))
    return "".join(out)


def image_size(path):
    if path.suffix == ".svg":
        head = path.read_text(errors="ignore")[:2000]
        w = re.search(r'<svg[^>]*\bwidth="([\d.]+)', head, flags=re.S)
        hh = re.search(r'<svg[^>]*\bheight="([\d.]+)', head, flags=re.S)
        if w and hh:
            return round(float(w.group(1))), round(float(hh.group(1)))
        vb = re.search(r'viewBox="[\d.\-]+ [\d.\-]+ ([\d.]+) ([\d.]+)"', head)
        return (round(float(vb.group(1))), round(float(vb.group(2)))) if vb else (None, None)
    try:
        from PIL import Image
        return Image.open(path).size
    except Exception:
        return None, None


def blocks(h):
    """Figures, notes, tables, run-in heads, term links."""
    def fig(m):
        named, alt = m.group(1), m.group(2)
        real = base_dir / FIG_MAP.get(named, named)
        if not real.exists():
            sys.exit(f"figure file is missing: {real}")
        fig_counter[0] += 1
        n = fig_counter[0]
        figures_used.append(real)
        w, hh = image_size(real)
        dims = f' width="{w}" height="{hh}"' if w else ""
        return (f'<figure class="plate wide" id="fig-{n}"><img src="figures/{real.name}" alt="{alt}"{dims}>'
                f'<figcaption><span class="fig-no">Fig. {n}.</span>{alt}</figcaption></figure>')
    h = re.sub(r'<p><img src="([^"]+)" alt="([^"]*)" /></p>', fig, h)
    h = re.sub(r"<blockquote>\s*<p>(.*?)</p>\s*</blockquote>",
               lambda m: f'<aside class="takeaway">{orn.hand_svg()}<p>{m.group(1)}</p></aside>', h, flags=re.S)
    h = re.sub(r'(<aside class="takeaway">.*?<p>)<strong>', r'\1<strong class="runin">', h, flags=re.S)

    def table(m):
        table_counter[0] += 1
        return f'<div class="table-wrap wide"><table data-table="{table_counter[0]}">'
    h = re.sub(r"<table>", table, h).replace("</table>", "</table></div>")
    h = re.sub(r"(?<!<li>\n)<p><strong>", '<p><strong class="runin">', h)
    h = h.replace("<hr />", "")
    return glue_math(link_terms(h))


def drop_cap(h):
    m = re.search(r"<p>([A-Z])([A-Za-z]*)", h)
    first_block = re.search(r"<(p|ul|ol|div|figure|aside|h3|details)\b", h)
    if not m or not orn.GLYPHS.get(m.group(1)):
        return h
    letter, rest = m.group(1), m.group(2)
    return (h[:m.start()] + f'<p class="opening"><span class="initial">{orn.initial_svg(letter)}</span>'
            f'<span class="sr">{letter}</span><span class="lead">{rest}</span>' + h[m.end():])


# Lead: title, subtitle, answer
lead_html = md.render(lead_md)
mt = re.search(r"<h1>(.*?)</h1>", lead_html, flags=re.S)
if not mt:
    sys.exit("The piece needs a title line:  # Title")
title = mt.group(1)
ms = re.search(r"<h3>(.*?)</h3>", lead_html, flags=re.S)
subtitle = ms.group(1) if ms else ""
answer = place_equations(blocks(re.sub(r"<h[13]>.*?</h[13]>", "", lead_html, flags=re.S).strip()), None)
if not re.sub(r"<[^>]+>", "", answer).strip():
    report["warnings"].append("no answer paragraph before the first part: the big arc is not at the start")
before, _, after = title.partition(" for ")
title_h1 = (f'<span class="l">{keep_hyphens(before)}</span><span class="for">for</span><span class="l">{keep_hyphens(after)}</span>'
            if after else f'<span class="l">{keep_hyphens(title)}</span>')

for p in parts:
    body = place_equations(blocks(md.render(p["md"])), p)
    p["title"] = md.renderInline(p["title_md"])
    units = []

    def unit(m, p=p, units=units):
        t = re.sub(r"^\d+(?:\.\d+)*\.?\s+", "", m.group(1))
        k = len(units) + 1
        uid = f"u-{p['no']}-{k}" if p["no"] else f"u-{p['id']}-{k}"
        no = f"{p['no']}.{k}" if p["no"] else ""
        units.append((uid, no, t))
        sec = f'<span class="secno">§ {no}.</span> ' if no else ""
        return f'<h3 id="{uid}" data-sec="{("§ " + no) if no else html.escape(re.sub("<[^>]+>|XMATH[DI][0-9]+X", "", t))}">{sec}{keep_hyphens(t)}</h3>'
    body = re.sub(r"<h3>(.*?)</h3>", unit, body, flags=re.S)
    p["units"] = units
    p["html"] = drop_cap(body)
closing_html = blocks(md.render(closing_md)) if closing_md else ""

# Notation table: one anchor for each row
all_html = [answer] + [p["html"] for p in parts]
use_table = cfg.get("notation", {}).get("use_table")


def tag_rows(h):
    rows = iter(range(1000))
    return re.sub(r"(<tbody>.*?</tbody>)", lambda m: re.sub(r"<tr>", lambda _: f'<tr id="gl-{next(rows)}">', m.group(1)), h, count=1, flags=re.S)


def tag_notation(h):
    if NOTATION_ROWS and "<!--notation-->" in h:
        a, b = h.split("<!--notation-->", 1)
        return a + tag_rows(b)
    if use_table:
        mm = re.search(rf'<table data-table="{use_table}">', h)
        if mm:
            return h[:mm.start()] + tag_rows(h[mm.start():])
    return h


answer = tag_notation(answer)
for p in parts:
    p["html"] = tag_notation(p["html"])

# ---- 4. Contents and parts -----------------------------------------------------------------------
n_units = sum(len(p["units"]) for p in parts)
want_toc = cfg.get("contents", "auto")
show_toc = want_toc is True or (want_toc == "auto" and (n_units > 3 or len(parts) > 3))
toc = []
for p in parts:
    secs = "".join(f'<li><span class="num">{("§ " + no) if no else ""}</span><a href="#{uid}">{t}</a></li>' for uid, no, t in p["units"])
    secs = f'<ol class="secs">{secs}</ol>' if secs else ""
    lead_num = p["numeral"] + "." if p["numeral"] else ""
    name = p["title"] if p["numeral"] or not p["label"] else f'{p["label"]}. {p["title"]}'
    toc.append(f'<li><span class="num">{lead_num}</span><a href="#{p["id"]}">{name}</a>{secs}</li>')
toc_html = (f'<nav class="contents" id="contents" aria-label="Contents"><h2>Contents</h2><ol>{"".join(toc)}</ol></nav>' if show_toc else "")

part_html = []
for p in parts:
    label = f'<p class="chapter-no">{p["label"]}</p>' if p["label"] else ""
    part_html.append(
        f'<section class="chapter" id="{p["id"]}" data-chapter="{html.escape(p["label"] or re.sub("<[^>]+>|XMATH[DI][0-9]+X", "", p["title"]))}">\n'
        f'<header class="chapter-head">{orn.headpiece_svg(ORN)}{label}<h2>{keep_hyphens(p["title"])}</h2></header>\n{p["html"]}\n</section>')

# ---- 5. Assemble -----------------------------------------------------------------------------------
tokens = json.loads((SKILL / "assets" / "tokens.json").read_text())
root_css = ":root{" + "".join(f"--{k}:{v};" for k, v in tokens.items()) + "color-scheme:light}"
css = (SKILL / "assets" / "style.css").read_text().replace("/*TOKENS*/", root_css)
katex_css = ""
if math:
    katex_css = (SKILL / "vendor" / "katex" / "katex.min.css").read_text().replace("url(fonts/", f"url({arg('--katex-fonts', KATEX_FONT_CDN)}")
plain = lambda s: html.unescape(re.sub(r"<.*?>|XMATH[DI]\d+X", "", s)).strip()
plain_title = plain(title)
desc = cfg.get("description") or (plain(answer).split(". ")[0][:300] + ". A textbook-style page in one ink, with numbered formulas and links from each symbol to its definition.")
script = ((SKILL / "assets" / "page.js").read_text()
          .replace("__SYM__", json.dumps(SYM)).replace("__TERM__", json.dumps(TERMS)))
contents_link = '<a href="#contents">Contents</a>' if show_toc else '<a href="#title">Start</a>'
closing = f'<footer class="colophon">{orn.headpiece_svg(ORN, 3, 30, "headpiece small")}{closing_html}</footer>' if closing_html else ""

page = f"""<!DOCTYPE html>
<html lang="{cfg.get('lang', 'en')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(plain_title)}</title>
<meta name="claude:search" content="{html.escape(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Old+Standard+TT:ital,wght@0,400;0,700;1,400&family=Courier+Prime&display=swap">
<style>{katex_css}</style>
<style>
{css}</style>
</head>
<body>
{orn.defs_svg(ORN)}
<div class="running">{contents_link}<button type="button" id="back" hidden>&larr; Back to your place</button><span class="here" id="here"></span></div>
<main>
<section class="titlepage" id="title">
<div class="title-block">
<h1>{title_h1}</h1>
{f'<p class="subtitle">{subtitle}</p>' if subtitle else ''}
</div>
{orn.headpiece_svg(ORN, 3, 30, "headpiece small")}
<div class="abstract">{answer}</div>
{toc_html}
</section>
{chr(10).join(part_html)}
{closing}
</main>
<div id="pop" role="tooltip" hidden></div>
<script>{script}</script>
</body>
</html>
"""

# ---- 6. Put the rendered math back, then check the link targets -----------------------------------
used = set()


def put(m):
    i = int(m.group(2))
    used.add(i)
    return rendered[i]["html"]


page = re.sub(r"XMATH([DI])(\d+)X", put, page)
ids = set(re.findall(r'\bid="([^"]+)"', page))
missing = sorted({v["id"] for v in list(TERMS.values()) + list(SYM.values())} - ids)
if missing:
    sys.exit(f"link targets are missing in the page: {missing}. Valid targets look like: gl-0 (row of the notation table), "
             f"eq-2-3, u-3-2, part-4, def-<term>.")

out_dir.mkdir(parents=True, exist_ok=True)
if figures_used:
    (out_dir / "figures").mkdir(exist_ok=True)
    for f in figures_used:
        shutil.copy(f, out_dir / "figures" / f.name)
(out_dir / "index.html").write_text(page, encoding="utf-8")

report.update({
    "page": str(out_dir / "index.html"),
    "size_kb": len(page.encode()) // 1024,
    "parts": [{"label": p["label"], "title": plain(p["title"]), "units": len(p["units"])} for p in parts],
    "formulas": len(math),
    "formulas_with_symbol_links": sum(1 for r in rendered if r.get("linked")),
    "symbol_links": len(re.findall(r'data-sym="', page)),
    "term_links": len(re.findall(r'class="term"', page)),
    "figures": [f.name for f in figures_used],
    "contents_list": show_toc,
})
(out_dir / "build-report.json").write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
