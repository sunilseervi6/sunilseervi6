#!/usr/bin/env python3
"""Build the profile card: profile/dark.svg and profile/light.svg.

Left: the ASCII portrait from profile/ascii-art.txt.
Right: a visitor's question answered by a (pretend) RAG pipeline: retrieved
chunks with scores, then an answer that cites them. Edit QUESTION, CHUNKS,
ANSWER and CONTACT below to change what it says.

Run after editing:  python3 profile/generate.py
"""

import re
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
TEXT_WIDTH = 58  # characters per line on the right-hand side

QUESTION = "who is sunil?"

# (chunk id, similarity score, text)
CHUNKS = [
    ("about-01", 0.94, "software developer, React + Python"),
    ("stack-01", 0.91, "frontend: React, JavaScript, HTML, CSS"),
    ("stack-02", 0.89, "backend: Python, FastAPI, GraphQL, SQL"),
    ("stack-03", 0.87, "ai: RAG, AI agents, Qdrant, LangChain"),
    ("now-01", 0.85, "building AI agents"),
    ("now-02", 0.83, "learning LLM evals and system design"),
]

ANSWER = (
    "Sunil is a software developer who builds web apps end to end "
    "[about-01]. Lately he's adding AI to the mix: RAG systems and AI "
    "agents [stack-03][now-01]."
)

CONTACT = [
    ("email", "sunilseervik6@gmail.com"),
    ("youtube", "techbiteswithsunil"),
    ("x", "@sunilseervik"),
]

THEMES = {
    "dark": {
        "bg": "#161b22",
        "art": "#c9d1d9",
        "text": "#c9d1d9",
        "dim": "#8b949e",
        "prompt": "#3fb950",
        "string": "#a5d6ff",
        "id": "#ffa657",
        "score": "#d2a8ff",
        "ok": "#3fb950",
    },
    "light": {
        "bg": "#f6f8fa",
        "art": "#24292f",
        "text": "#24292f",
        "dim": "#6e7781",
        "prompt": "#1a7f37",
        "string": "#0a3069",
        "id": "#953800",
        "score": "#8250df",
        "ok": "#1a7f37",
    },
}

FONT_SIZE = 16
CHAR_W = 9.65  # generous monospace advance at 16px, so columns never overlap
LINE_H = 20
PAD = 20
GAP = 30  # space between portrait and text

CITATION = re.compile(r"(\[[a-z]+-\d+\])")


def cited(text):
    """Split text into spans, colouring [chunk-id] citations."""
    return [("id" if CITATION.fullmatch(p) else "text", p) for p in CITATION.split(text) if p]


def build_lines():
    """Return the right-hand side as a list of lines; each line is a list of
    (css_class, text) spans. An empty list is a blank line."""
    id_w = max(len(cid) for cid, _, _ in CHUNKS) + 3  # brackets + one space
    cites = re.findall(r"\[([a-z]+-\d+)\]", ANSWER)
    known = {cid for cid, _, _ in CHUNKS}
    verified = sum(c in known for c in cites)

    lines = [
        [("prompt", "rag> "), ("text", "query("), ("string", f'"{QUESTION}"'), ("text", ")")],
        [],
        [("dim", "  embed → hybrid search → rerank → sufficiency "), ("ok", "✓")],
        [],
        [("dim", f"  retrieved {len(CHUNKS)} chunks")],
    ]
    for cid, score, text in CHUNKS:
        lines.append(
            [
                ("text", "  "),
                ("id", f"[{cid}]".ljust(id_w)),
                ("score", f"{score:.2f}  "),
                ("text", text),
            ]
        )
    lines += [[], [("prompt", "rag> "), ("text", "answer")]]
    for row in textwrap.wrap(ANSWER, TEXT_WIDTH - 2):
        lines.append([("text", "  ")] + cited(row))
    lines += [
        [],
        [
            ("dim", f"  citations {verified}/{len(cites)} verified "),
            ("ok", "✓" if verified == len(cites) else "✗"),
            ("dim", " · hallucinations 0"),
        ],
        [],
        [("prompt", "rag> "), ("text", "contact")],
    ]
    key_w = max(len(k) for k, _ in CONTACT) + 1
    for key, value in CONTACT:
        lines.append([("dim", f"  {key}:".ljust(key_w + 3)), ("string", value)])
    return lines


def render(theme, art_lines, lines):
    c = THEMES[theme]
    art_cols = max(len(line) for line in art_lines)
    text_x = PAD + art_cols * CHAR_W + GAP
    rows = max(len(art_lines), len(lines))
    width = round(text_x + TEXT_WIDTH * CHAR_W + PAD)
    height = PAD * 2 + rows * LINE_H

    # centre the shorter column vertically against the taller one
    art_top = PAD + (rows - len(art_lines)) * LINE_H // 2
    text_top = PAD + (rows - len(lines)) * LINE_H // 2

    styles = " ".join(f".{name} {{ fill: {c[name]}; }}" for name in c if name != "bg")
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="ConsolasFallback, Consolas, '
        f"'SF Mono', Menlo, 'Courier New', monospace\" font-size=\"{FONT_SIZE}px\">",
        f"<style>{styles} text, tspan {{ white-space: pre; }}</style>",
        f'<rect width="{width}" height="{height}" rx="15" fill="{c["bg"]}"/>',
    ]
    for i, line in enumerate(art_lines):
        y = art_top + (i + 1) * LINE_H - 5
        out.append(
            f'<text x="{PAD}" y="{y}" class="art" xml:space="preserve">{escape(line)}</text>'
        )
    for i, spans in enumerate(lines):
        if not spans:
            continue
        y = text_top + (i + 1) * LINE_H - 5
        inner = "".join(f'<tspan class="{cls}">{escape(t)}</tspan>' for cls, t in spans)
        out.append(f'<text x="{text_x:.1f}" y="{y}" xml:space="preserve">{inner}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    art_lines = (HERE / "ascii-art.txt").read_text().rstrip("\n").splitlines()
    lines = build_lines()
    for theme in THEMES:
        (HERE / f"{theme}.svg").write_text(render(theme, art_lines, lines))
    print("wrote profile/dark.svg and profile/light.svg")


if __name__ == "__main__":
    main()
