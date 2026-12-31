#!/usr/bin/env python3
"""Build one offline page about a journey from one text file. Python 3.10+, standard library only.

    python journey.py journey.md [-o journey.html]

The page holds the parts the file has: paths (`# path`), states (`# states`) and a test (`# test`).
`error:` means that nothing was written. `check:` names something to correct.
"""
from __future__ import annotations

import base64
import html
import json
from pathlib import Path
import re
import sys

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FEEL = {"ok": 0, "slow": 1, "stuck": 2, "lost": 3}
KINDS = ("code", "browser", "person", "data")
TEST = ("Question", "Who", "Better", "Worse", "Intent", "How", "Cases")
WORDS = {
    "en": {"ok": "Goes well", "slow": "Costs effort", "stuck": "Gets stuck", "lost": "Is lost", "done": "Solved", "missing": "Not solved", "unknown": "Not looked at",
           "code": "Seen in the code", "browser": "Seen on screen", "person": "Seen with people", "data": "From data", "Guess": "A guess",
           "test": "How we will know", "Who": "Who counts", "Intent": "How we know what they wanted", "How": "How it is done", "Cases": "How often it happens",
           "better": "It helps", "worse": "It harms", "keep": "Keep it", "fix": "Fix the harm", "undo": "Go back", "wait": "Not enough cases yet", "none": "Type the results",
           "cases": "Cases", "goal": "goal", "limit": "limit", "least": "It takes at least % cases, none of them with the harm, to say that it stays.", "uncounted": "not counted yet", "margin": "With % cases, a result can be off by up to ± # points.", "at": "or more", "under": "at most", "impossible": "There are more results than cases.", "today": "today"},
    "es": {"ok": "Va bien", "slow": "Cuesta", "stuck": "Se traba", "lost": "Se pierde", "done": "Resuelto", "missing": "Sin resolver", "unknown": "Sin mirar",
           "code": "Visto en el código", "browser": "Visto en pantalla", "person": "Visto con personas", "data": "Sale de datos", "Guess": "Es una suposición",
           "test": "Cómo lo sabremos", "Who": "Quién cuenta", "Intent": "Cómo sabemos qué quería", "How": "Cómo se hace", "Cases": "Cada cuánto pasa",
           "better": "Ayuda", "worse": "Hace daño", "keep": "Se queda", "fix": "Arreglar el daño", "undo": "Volver atrás", "wait": "Todavía faltan casos", "none": "Escribí los resultados",
           "cases": "Casos", "goal": "meta", "limit": "límite", "least": "Hacen falta al menos % casos, ninguno con daño, para decir que se queda.", "uncounted": "sin contar", "margin": "Con % casos, un resultado puede errar hasta ± # puntos.", "at": "o más", "under": "como máximo", "impossible": "Hay más resultados que casos.", "today": "hoy"},
}


class Stop(Exception):
    pass


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def inline(value: str) -> str:
    """Escaped text with `code` and **bold**."""
    value = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(value))
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", value)


# ---- the file -------------------------------------------------------------

def read(source: str) -> tuple[dict, str, list[dict], dict, list[str]]:
    """Head, answer, parts, test and what to correct."""
    checks: list[str] = []
    m = re.match(r"\s*---\s*\n(.*?)\n---\s*\n", source, re.S)
    if not m:
        raise Stop("the file starts with a head between two --- lines: title, lang")
    head = {k.strip(): v.strip() for k, _, v in (l.partition(":") for l in m[1].splitlines() if l.strip())}
    if not head.get("title"):
        raise Stop("the head has no title")
    answer, parts, test, fence, item = "", [], {}, None, None
    now = ""
    for number, line in enumerate(source[m.end():].splitlines(), source[:m.end()].count("\n") + 1):
        if fence is not None:
            if line.strip() == "```":
                item["sketch"], fence = fence, None
            else:
                fence.append(line.strip())
        elif line.strip() == "```sketch":
            if item is None:
                raise Stop(f"line {number}: a sketch goes inside a moment or a state (## …)")
            fence = []
        elif line.startswith("## "):
            if now not in ("path", "states"):
                raise Stop(f"line {number}: ## needs a # path or # states above it")
            title, _, state = line[3:].rpartition("|")
            state = state.strip()
            allowed = tuple(FEEL) if now == "path" else ("done", "missing", "unknown")
            if state not in allowed or not title.strip():
                raise Stop(f"line {number}: write ## Name | state, with state one of {', '.join(allowed)}")
            item = {"title": title.strip(), "state": state, "text": "", "seen": "", "kind": "", "guess": "", "sketch": []}
            parts[-1]["items"].append(item)
        elif line.startswith("# "):
            now, _, name = line[2:].strip().partition(" ")
            now, item = now.lower(), None
            if now not in ("path", "states", "test"):
                raise Stop(f"line {number}: a part is # path Name, # states Name or # test")
            if now != "test":
                parts.append({"kind": now, "name": name.strip(), "text": "", "items": []})
        elif not line.strip():
            continue
        elif now == "test":
            field = re.match(r"(\w+):\s*(.+)", line)
            if not field or field[1] not in TEST:
                raise Stop(f"line {number}: in # test each line is one of {', '.join(k + ':' for k in TEST)}")
            test[field[1]] = field[2].strip()
        elif item is not None:
            if field := re.match(r"Seen:\s*(\w+)[\s,.—–-]*(.*)", line):
                if field[1] not in KINDS:
                    raise Stop(f"line {number}: Seen: starts with {', '.join(KINDS)}")
                item["kind"], item["seen"] = field[1], field[2].strip()
            elif field := re.match(r"Guess:\s*(.*)", line):
                item["guess"] = field[1] or "?"
            else:
                item["text"] = f'{item["text"]} {line.strip()}'.strip()
        elif parts:
            parts[-1]["text"] = f'{parts[-1]["text"]} {line.strip()}'.strip()
        else:
            answer = f"{answer} {line.strip()}".strip()
    if fence is not None:
        raise Stop("a ``` block is not closed")
    if not answer:
        raise Stop("write the decision in one or two sentences before the first part")
    if not parts and not test:
        raise Stop("the file has no # path, # states or # test")

    if head.get("lang", "en")[:2] not in WORDS:
        checks.append(f'the labels have no words in "{head["lang"]}" and stay in English')
    if len(answer) > 260:
        checks.append(f"the decision takes {len(answer)} characters; keep one or two sentences")
    paths = [p for p in parts if p["kind"] == "path"]
    if len(paths) > 3:
        checks.append("more than three paths cannot be compared at a glance")
    for p in parts:
        if not p["items"]:
            raise Stop(f'"{p["name"] or p["kind"]}" has no ## inside')
        if p["kind"] == "path" and len(p["items"]) > 7:
            checks.append(f'"{p["name"]}" has {len(p["items"])} moments; seven at most, join the ones that go well')
        for i in p["items"]:
            if p is parts[0] and not i["kind"] and not i["guess"]:
                checks.append(f'"{i["title"]}": say how you know it: Seen: {"|".join(KINDS)} …, or Guess:')
            if len(i["text"]) > 150:
                checks.append(f'"{i["title"]}": {len(i["text"])} characters; one short sentence')
            if len(i["sketch"]) > 8:
                checks.append(f'"{i["title"]}": the sketch has {len(i["sketch"])} lines; eight at most')
        if not any(i["sketch"] for i in p["items"]):
            checks.append(f'"{p["name"]}" has no sketch: draw at least the moment that matters')
    if test:
        for key, what in (("Better", "what should improve"), ("Worse", "the harm that would undo it"), ("Intent", "how to know what they wanted, besides what they clicked")):
            if not test.get(key):
                raise Stop(f"# test has no {key}: ({what})")
        for key in ("Better", "Worse"):
            test[key.lower()] = measure(test[key], key)
    elif len(paths) > 1:
        checks.append("a change without # test: say how you will know that it helped")
    return head, answer, parts, test, checks


def measure(value: str, key: str) -> dict:
    """`They book another day | today 1/12 | 40%` → label, today's rate and the line to cross."""
    bits = [b.strip() for b in value.split("|")]
    line = re.fullmatch(r"(\d{1,3})\s*%", bits[-1])
    if len(bits) < 2 or not line or not 0 < int(line[1]) < 100:
        raise Stop(f'{key}: is written "what is counted | {"40%" if key == "Better" else "10%"}", with today\'s "3/12" in the middle if it is known')
    today = re.search(r"(\d+)\s*/\s*(\d+)", bits[1]) if len(bits) > 2 else None
    unknown = len(bits) > 2 and not today and re.search(r"not counted|sin contar", bits[1], re.I)
    if len(bits) > 2 and not today and not unknown:
        raise Stop(f"{key}: today is a count such as 3/12, or \"not counted\"")
    if today and not 0 <= int(today[1]) <= int(today[2]) > 0:
        raise Stop(f"{key}: today is written as cases out of a total, such as 3/12")
    return {"label": bits[0], "line": int(line[1]), "today": [int(today[1]), int(today[2])] if today else None, "unknown": bool(unknown)}


# ---- the page --------------------------------------------------------------

def sketch(lines: list[str]) -> str:
    """A screen drawn with a few lines of text."""
    out = []
    for line in filter(None, lines):
        new = line.startswith("+ ")
        line = line[2:].strip() if new else line
        if m := re.fullmatch(r"(\d{1,3})%\s*(.*)", line):
            tag, kind, inner = "div", "bar", f'<span>{inline(m[2])}</span><i style="--v:{min(100, int(m[1]))}%"></i>'
        elif re.fullmatch(r"(\[[^\]]+\]\s*)+", line):
            tag, kind, inner = "div", "keys", "".join(f"<span>{inline(b)}</span>" for b in re.findall(r"\[([^\]]+)\]", line))
        else:
            start, rest = line[:2], line[2:].strip()
            tag, kind, inner = {
                "# ": ("b", "name", inline(rest)), "> ": ("div", "field", inline(rest) or "&nbsp;"), "~ ": ("div", "pic", inline(rest)), "! ": ("div", "bad", inline(rest)),
                "- ": ("div", "row", "".join(f"<span>{inline(c.strip())}</span>" for c in rest.split("|"))),
            }.get(start, ("div", "say", inline(line)) if line != ">" else ("div", "field", "&nbsp;"))
        out.append(f'<{tag} class="{kind}{" new" if new else ""}">{inner}</{tag}>')
    return f'<div class="paper">{"".join(out)}</div>' if out else ""


def known(i: dict, w: dict) -> str:
    seen = f'<p class="seen">{w[i["kind"]]}{": " + inline(i["seen"]) if i["seen"] else ""}</p>' if i["kind"] else ""
    guess = f'<p class="seen guess">{w["Guess"]}{": " + inline(i["guess"]) if i["guess"] != "?" else ""}</p>' if i["guess"] else ""
    return seen + guess


def line_of(items: list[dict]) -> str:
    """How the task goes, as one line that falls where it breaks."""
    n, high, drop = len(items), 16, 26
    at = [((k + .5) / n * 100, high + FEEL[i["state"]] * drop) for k, i in enumerate(items)]
    d = f"M0 {high} C{at[0][0] / 2:.2f} {high} {at[0][0] / 2:.2f} {at[0][1]} {at[0][0]:.2f} {at[0][1]}"
    for (x0, y0), (x1, y1) in zip(at, at[1:]):
        mid = (x0 + x1) / 2
        d += f" C{mid:.2f} {y0} {mid:.2f} {y1} {x1:.2f} {y1}"
    if items[-1]["state"] != "lost":
        d += f" L100 {at[-1][1]}"
    dots = "".join(f'<i class="{i["state"]}" style="left:{x:.2f}%;top:{y}px"></i>' for i, (x, y) in zip(items, at))
    return f'<div class="line" aria-hidden="true"><svg viewBox="0 0 100 110" preserveAspectRatio="none"><path d="{d}" vector-effect="non-scaling-stroke"/></svg>{dots}</div>'


def strip(p: dict, w: dict) -> str:
    cells = "".join(
        f'<li class="{i["state"]}"><p class="state">{w[i["state"]]}</p><h3>{inline(i["title"])}</h3>{sketch(i["sketch"])}<div class="told">{f"<p>{inline(i["text"])}</p>" if i["text"] else ""}{known(i, w)}</div></li>' for i in p["items"])
    text = f'<p class="about">{inline(p["text"])}</p>' if p["text"] else ""
    return f'<section class="path" style="--n:{len(p["items"])}"><h2>{inline(p["name"])}</h2>{text}<div class="film" tabindex="0" role="group" aria-label="{esc(p["name"])}"><div class="reel">{line_of(p["items"])}<ol>{cells}</ol></div></div></section>'


def wall(p: dict, w: dict) -> str:
    order = {"missing": 0, "unknown": 1, "done": 2}
    cells = "".join(
        f'<li class="{i["state"]}">{sketch(i["sketch"]) or "<div class='paper none'></div>"}<div><p class="state">{w[i["state"]]}</p><h3>{inline(i["title"])}</h3>{f"<p>{inline(i["text"])}</p>" if i["text"] else ""}{known(i, w)}</div></li>'
        for i in sorted(p["items"], key=lambda i: order[i["state"]]))
    text = f'<p class="about">{inline(p["text"])}</p>' if p["text"] else ""
    return f'<section class="states"><h2>{inline(p["name"])}</h2>{text}<ul>{cells}</ul></section>'


def trial(t: dict, w: dict) -> str:
    """Where the result falls decides what happens next. The margin is the 95% adjusted-Wald interval."""
    b, h = t["better"], t["worse"]
    top = min(100, h["line"] * 3)
    x, y = h["line"] / top * 100, 100 - b["line"]
    data = {"better": b["line"], "worse": h["line"], "top": top, "today": [b["today"], h["today"]], "words": {k: w[k] for k in ("keep", "fix", "undo", "wait", "none", "margin", "least", "impossible")}}
    zones = f'<b class="z keep" style="left:0;top:0;width:{x:.1f}%;height:{y}%"><span>{w["keep"]}</span></b><b class="z fix" style="left:{x:.1f}%;top:0;right:0;height:{y}%"><span>{w["fix"]}</span></b><b class="z undo" style="left:0;right:0;top:{y}%;bottom:0"><span>{w["undo"]}</span></b>'
    old = ""
    if b["today"]:
        rate = b["today"][0] / b["today"][1] * 100
        old = f'<u style="top:{100 - rate:.1f}%"><span>{w["today"]} {rate:.0f}%</span></u>'
    now = lambda m: f' <small>{w["today"]} {m["today"][0]}/{m["today"][1]}</small>' if m["today"] else f' <small>{w["today"]}: {w["uncounted"]}</small>' if m["unknown"] else ""
    rows = "".join(f"<div><dt>{w[k]}</dt><dd>{inline(t[k])}</dd></div>" for k in ("Who", "Intent", "How", "Cases") if t.get(k))
    return f'''<section class="test" data-test="{esc(json.dumps(data, ensure_ascii=False))}"><div class="ask"><h2>{w["test"]}</h2>{f'<p class="about">{inline(t["Question"])}</p>' if t.get("Question") else ""}
<form><label><span>{w["cases"]}</span><input inputmode="numeric" name="n" autocomplete="off"></label>
<label class="up"><span>{inline(b["label"])}{now(b)}</span><input inputmode="numeric" name="b" autocomplete="off"><em>{w["goal"]}: {b["line"]}% {w["at"]}</em></label>
<label class="down"><span>{inline(h["label"])}{now(h)}</span><input inputmode="numeric" name="h" autocomplete="off"><em>{w["limit"]}: {h["line"]}% {w["under"]}</em></label></form>
<p class="verdict" role="status">{w["none"]}</p><p class="margin"></p></div>
<div class="map" role="img" aria-label="{w["keep"]}: ≥ {b["line"]}% + ≤ {h["line"]}%"><span class="ya">{w["better"]}</span><div class="plot">{zones}{old}<i class="dot" hidden><s></s><s></s></i></div><span class="xa">{w["worse"]}</span></div>
<dl>{rows}</dl></section>'''


def page(head: dict, answer: str, parts: list[dict], test: dict) -> str:
    lang = head.get("lang", "en")[:2]
    w = WORDS.get(lang, WORDS["en"])
    body = "".join((strip if p["kind"] == "path" else wall)(p, w) for p in parts) + (trial(test, w) if test else "")
    font = base64.b64encode((ASSETS / "fonts" / "instrument-sans-latin-wght-normal.woff2").read_bytes()).decode()
    asset = lambda name: (ASSETS / name).read_text(encoding="utf-8")
    return f'''<!doctype html>
<html lang="{esc(head.get("lang", "en"))}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark">
<title>{esc(head["title"])}</title>
<style>@font-face{{font-family:"Instrument Sans";font-weight:400 700;src:url(data:font/woff2;base64,{font}) format("woff2")}}{asset("journey.css")}</style>
</head>
<body>
<header><h1>{esc(head["title"])}</h1><p class="answer">{inline(answer)}</p></header>
<main>{body}</main>
<script>{asset("journey.js")}</script>
</body>
</html>
'''


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    out = Path(args[args.index("-o") + 1]) if "-o" in args[:-1] else None
    if out:
        del args[args.index("-o"):args.index("-o") + 2]
    if len(args) != 1 or args[0].startswith("-"):
        print(__doc__.strip())
        return 0 if args in (["-h"], ["--help"]) else 2
    source = Path(args[0]).resolve()
    out = (out or source.with_suffix(".html")).resolve()
    try:
        head, answer, parts, test, checks = read(source.read_text(encoding="utf-8-sig"))
        if out == source:
            raise Stop("the page would replace its own source; use another name with -o")
        out.write_text(page(head, answer, parts, test), encoding="utf-8", newline="\n")
    except (Stop, OSError, UnicodeDecodeError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 1
    print(out)
    for line in checks:
        print("check: " + line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
