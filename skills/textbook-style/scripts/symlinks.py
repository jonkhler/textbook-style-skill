"""Wrap known symbols inside a TeX formula with \\htmlData{sym=KEY}{...}.

The page then links each wrapped symbol to its definition. The rules come from the config file of the
piece (key "symbols"). A symbol is wrapped only when a rule matches it, so a symbol with two meanings
gets a link only where its meaning is certain.

One rule is a dict:
  key       name of the symbol entry; null means "match, and give no link" (stops later rules)
  base      the TeX of the symbol without subscript: "q", "\\gamma", "\\dot{L}", "\\mathrm{SW}"
  sub       missing or null: the symbol must have no subscript
            "*": any subscript, or none
            list: the subscript must be in the list ("" = none); write it without outer braces: "a-r"
  prime     true: must have a prime; false: must have none; missing: both
  sup       list: the superscript must be in the list ("" = none)
  not_sup   list: the superscript must not be in the list
  next      the next character after the symbol must be this one, for example "("
  not_next  the next character must not be this one
  parts     list of part numbers where the rule applies (0 = the text before the first part)
  not_parts list of part numbers where the rule does not apply
Rules are tried in the order of the list. The first rule that matches decides.
"""
import re

TOK = re.compile(r"\\[A-Za-z]+|\\.|[A-Za-z]|\s+|.", re.S)
VERBATIM_ARG = {"\\text", "\\textrm", "\\textit", "\\textbf", "\\operatorname", "\\begin", "\\end", "\\label", "\\tag"}
WRAP_ARG = {"\\mathrm", "\\mathcal", "\\mathbb", "\\mathbf", "\\mathsf", "\\boldsymbol", "\\dot", "\\ddot",
            "\\hat", "\\bar", "\\tilde", "\\vec", "\\widehat", "\\widetilde", "\\overline"}


def _strip(s):
    return s[1:-1] if s is not None and s.startswith("{") and s.endswith("}") else s


def index_rules(rules):
    idx = {}
    for r in rules:
        idx.setdefault(r["base"], []).append(r)
    return idx


def link_tex(tex, part, idx):
    """Return (tex with wrappers, list of (key, body)). idx = index_rules(rules)."""
    t = TOK.findall(tex)
    n = len(t)
    out, used = [], []

    def group(i):
        if i < n and t[i] == "{":
            depth, j = 0, i
            while j < n:
                if t[j] == "{":
                    depth += 1
                elif t[j] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            return "".join(t[i:j + 1]), j + 1
        return (t[i], i + 1) if i < n else ("", i)

    def suffix(i):
        """Primes, subscript and superscript after a base. Returns (text, sub, sup, primes, next index)."""
        j, text, sub, sup, primes = i, "", None, None, 0
        while j < n and (t[j] == "'" or t[j] in "_^"):
            if t[j] == "'":
                text += "'"
                primes += 1
                j += 1
            else:
                g, j2 = group(j + 1)
                if t[j] == "_":
                    sub = g
                else:
                    sup = g
                text += t[j] + g
                j = j2
        return text, sub, sup, primes, j

    def nxt(j):
        while j < n and t[j].isspace():
            j += 1
        return t[j] if j < n else ""

    def match(base, i_after):
        """Try the rules of this base. Returns (key or None, suffix text, next index) or None when no rule matches."""
        s, sub, sup, primes, j = suffix(i_after)
        after = nxt(j)
        sub_n, sup_n = _strip(sub) or "", _strip(sup) or ""
        for r in idx.get(base, ()):
            want = r.get("sub")
            if want is None:
                if sub is not None:
                    continue
            elif want != "*" and sub_n not in want:
                continue
            if "prime" in r and bool(primes) != bool(r["prime"]):
                continue
            if "sup" in r and sup_n not in r["sup"]:
                continue
            if "not_sup" in r and sup_n in r["not_sup"]:
                continue
            if "next" in r and after != r["next"]:
                continue
            if "not_next" in r and after == r["not_next"]:
                continue
            if "parts" in r and part not in r["parts"]:
                continue
            if "not_parts" in r and part in r["not_parts"]:
                continue
            return r.get("key"), s, j
        return None

    def emit(base, i_after):
        """Write the base (wrapped when a rule gives a key). Returns the next index."""
        m = match(base, i_after) if base in idx else None
        if m and m[0]:
            key, s, j = m
            used.append((key, base + s))
            out.append("\\htmlData{sym=%s}{%s}" % (key, base + s))
            return j
        out.append(base)
        return i_after

    i = 0
    while i < n:
        tok = t[i]
        if tok in VERBATIM_ARG:
            g, j = group(i + 1)
            out.append(tok + g)
            i = j
        elif tok in WRAP_ARG:
            g, j = group(i + 1)
            i = emit(tok + g, j)
        elif tok == "_":
            g, j = group(i + 1)
            out.append("_" + g)
            i = j
        elif (len(tok) == 1 and tok.isalpha()) or (tok.startswith("\\") and tok in idx):
            i = emit(tok, i + 1)
        else:
            out.append(tok)
            i += 1
    return "".join(out), used
