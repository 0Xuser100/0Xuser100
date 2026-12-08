"""Generates the "Who am I" card in light and dark variants.

A terminal answering `whoami --json` on the left, a "now shipping" board on
the right. Lines type in one after another; the status dots breathe.
Run `python assets/whoami.py` from the repo root after editing.
"""

from html import escape
from pathlib import Path

MONO = "ui-monospace,'SF Mono','Cascadia Mono',Menlo,Consolas,monospace"
SANS = "'Helvetica Neue',Helvetica,Arial,sans-serif"

W, H = 1200, 410
TERM_X, TERM_W = 0, 744
BOARD_X, BOARD_W = 772, 428
LINE_H = 25
STEP = 0.11  # seconds between lines

THEMES = {
    "dark": {
        "ground": "#0B0F14", "panel": "#0F1620", "bar": "#151E2A", "rule": "#1E2A38",
        "text": "#E6EDF3", "muted": "#7D8FA3", "key": "#00D4FF", "string": "#A5E3A0",
        "punct": "#5D6F82", "accent": "#FF7A5C", "ok": "#3FB950", "wip": "#E3B341",
    },
    "light": {
        "ground": "#FFFFFF", "panel": "#F6F8FA", "bar": "#EAEEF2", "rule": "#D3DDE6",
        "text": "#0B0F14", "muted": "#57606A", "key": "#0969DA", "string": "#1A7F37",
        "punct": "#8C959F", "accent": "#C2410C", "ok": "#1A7F37", "wip": "#9A6700",
    },
}

# (key, value). A list value renders as a JSON array; None closes nothing special.
PROFILE = [
    ("name", "Mahmoud Abdelhamid"),
    ("role", "AI Engineer @ ThinkTech"),
    ("location", "Egypt · remote-friendly"),
    ("builds", ["production RAG", "multi-agent backends"]),
    ("also_builds", ["LLM evaluation", "fine-tuning & serving"]),
    ("stack", ["Python", "FastAPI", "Dapr", "Temporal", "AKS"]),
    ("open_to", ["freelance AI work", "research collabs"]),
    ("superpower", "LLM demos → systems that survive prod"),
]

SHIPPING = [
    ("ok", "SaudiLendGateAI", "financial statements → credit insights"),
    ("ok", "MCP-Borsa", "multi-agent brokerage chat over SSE"),
    ("ok", "Baseera", "company research on the Cloudflare edge"),
    ("wip", "civil-code-llm", "QLoRA → vLLM → agent · in progress"),
]

BADGES = ["Kaggle Expert", "ECPC coach", "1000+ solved"]


def s(text: str) -> str:
    return escape(text, quote=False)


def json_line(key, value, last, t):
    """One `"key": value,` line as coloured tspans."""
    parts = [f'<tspan fill="{t["key"]}">"{s(key)}"</tspan><tspan fill="{t["punct"]}">: </tspan>']
    parts.append(f'<tspan fill="{t["punct"]}">{" " * (12 - len(key))}</tspan>')
    if isinstance(value, list):
        items = f'<tspan fill="{t["punct"]}">, </tspan>'.join(
            f'<tspan fill="{t["string"]}">"{s(v)}"</tspan>' for v in value
        )
        parts.append(f'<tspan fill="{t["punct"]}">[</tspan>{items}<tspan fill="{t["punct"]}">]</tspan>')
    else:
        parts.append(f'<tspan fill="{t["string"]}">"{s(value)}"</tspan>')
    if not last:
        parts.append(f'<tspan fill="{t["punct"]}">,</tspan>')
    return "".join(parts)


def plain_len(key, value):
    if isinstance(value, list):
        body = "[" + ", ".join(f'"{v}"' for v in value) + "]"
    else:
        body = f'"{value}"'
    return 2 + len(key) + 2 + 2 + max(0, 12 - len(key)) + len(body) + 1


def build(t):
    for key, value in PROFILE:
        assert plain_len(key, value) <= 72, f"{key} is too long for the terminal"

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
        'aria-label="Who am I: Mahmoud Abdelhamid, AI Engineer in Egypt. Builds production RAG, multi-agent '
        'backends, LLM evaluation, fine-tuning and serving. Now shipping SaudiLendGateAI, MCP-Borsa, Baseera, '
        'and civil-code-llm in progress.">',
        "<style>",
        "  @keyframes type { from { opacity: 0; transform: translateX(-6px) } to { opacity: 1; transform: none } }",
        "  .ln { opacity: 0; animation: type .38s ease-out forwards }",
        "  @keyframes blink { 0%, 49% { opacity: 1 } 50%, 100% { opacity: 0 } }",
        "  .cur { animation: blink 1.1s steps(1) infinite }",
        "  @keyframes breathe { 0%, 100% { opacity: .35; transform: scale(1) } 50% { opacity: 0; transform: scale(2.6) } }",
        "  .halo { transform-box: fill-box; transform-origin: center; animation: breathe 2.4s ease-in-out infinite }",
        "  @media (prefers-reduced-motion: reduce) { .ln { animation: none; opacity: 1 } .cur, .halo { animation: none } }",
        "</style>",
        f'<rect width="{W}" height="{H}" fill="{t["ground"]}"/>',
    ]

    # ---- terminal -------------------------------------------------------
    out += [
        f'<rect x="{TERM_X + 1}" y="1" width="{TERM_W - 2}" height="{H - 2}" rx="12" fill="{t["panel"]}" stroke="{t["rule"]}"/>',
        f'<path d="M{TERM_X + 1} 13 a12 12 0 0 1 12 -12 h{TERM_W - 26} a12 12 0 0 1 12 12 v29 h-{TERM_W - 2} z" fill="{t["bar"]}"/>',
        f'<line x1="{TERM_X + 1}" y1="42" x2="{TERM_X + TERM_W - 1}" y2="42" stroke="{t["rule"]}"/>',
    ]
    for i, color in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        out.append(f'<circle cx="{TERM_X + 24 + i * 20}" cy="21.5" r="6" fill="{color}"/>')
    out.append(
        f'<text x="{TERM_X + TERM_W / 2}" y="26" text-anchor="middle" font-family="{MONO}" font-size="13" '
        f'fill="{t["muted"]}">mahmoud@0xuser100: ~</text>'
    )

    x, y = TERM_X + 28, 78
    lines = [
        f'<tspan fill="{t["accent"]}">$ </tspan><tspan fill="{t["text"]}">whoami --json</tspan>',
        f'<tspan fill="{t["punct"]}">{{</tspan>',
    ]
    for i, (key, value) in enumerate(PROFILE):
        lines.append("  " .replace(" ", " ") + json_line(key, value, i == len(PROFILE) - 1, t))
    lines.append(f'<tspan fill="{t["punct"]}">}}</tspan>')

    for i, body in enumerate(lines):
        delay = round(0.25 + i * STEP, 2)
        out.append(
            f'<text class="ln" style="animation-delay:{delay}s" x="{x}" y="{y + i * LINE_H}" '
            f'font-family="{MONO}" font-size="15" xml:space="preserve">{body}</text>'
        )
    prompt_y = y + len(lines) * LINE_H + 6
    delay = round(0.25 + len(lines) * STEP, 2)
    out.append(
        f'<text class="ln" style="animation-delay:{delay}s" x="{x}" y="{prompt_y}" font-family="{MONO}" '
        f'font-size="15"><tspan fill="{t["accent"]}">$ </tspan><tspan class="cur" fill="{t["key"]}">▍</tspan></text>'
    )

    # ---- now shipping board ---------------------------------------------
    bx = BOARD_X
    out += [
        f'<rect x="{bx + 1}" y="1" width="{BOARD_W - 2}" height="{H - 2}" rx="12" fill="{t["panel"]}" stroke="{t["rule"]}"/>',
        f'<text x="{bx + 28}" y="44" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{t["muted"]}">NOW SHIPPING</text>',
        f'<line x1="{bx + 28}" y1="60" x2="{bx + BOARD_W - 28}" y2="60" stroke="{t["rule"]}"/>',
    ]
    row_y = 102
    for i, (state, name, sub) in enumerate(SHIPPING):
        cy = row_y + i * 66
        color = t[state]
        delay = round(0.6 + i * 0.25, 2)
        out += [
            f'<g class="ln" style="animation-delay:{delay}s">',
            f'  <circle class="halo" style="animation-delay:{i * 0.6}s" cx="{bx + 36}" cy="{cy - 5}" r="6" fill="{color}"/>',
            f'  <circle cx="{bx + 36}" cy="{cy - 5}" r="5" fill="{color}"/>',
            f'  <text x="{bx + 56}" y="{cy}" font-family="{SANS}" font-size="18" font-weight="700" fill="{t["text"]}">{s(name)}</text>',
            f'  <text x="{bx + 56}" y="{cy + 24}" font-family="{MONO}" font-size="12.5" fill="{t["muted"]}">{s(sub)}</text>',
            "</g>",
        ]

    # badges along the bottom of the board
    by = H - 46
    cx = bx + 28
    out.append(f'<g class="ln" style="animation-delay:{round(0.6 + len(SHIPPING) * 0.25, 2)}s">')
    for badge in BADGES:
        w = int(len(badge) * 7.6) + 22
        out += [
            f'  <rect x="{cx}" y="{by - 17}" width="{w}" height="26" rx="13" fill="none" stroke="{t["key"]}" stroke-opacity=".55"/>',
            f'  <text x="{cx + w / 2}" y="{by}" text-anchor="middle" font-family="{MONO}" font-size="12.5" fill="{t["key"]}">{s(badge)}</text>',
        ]
        cx += w + 10
    out.append("</g>")
    assert cx - 10 <= bx + BOARD_W - 20, "badges overflow the board"

    out.append("</svg>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    here = Path(__file__).parent
    for name, theme in THEMES.items():
        (here / f"whoami-{name}.svg").write_text(build(theme), encoding="utf-8")
        print(f"wrote whoami-{name}.svg")
