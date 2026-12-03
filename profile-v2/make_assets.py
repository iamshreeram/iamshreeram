#!/usr/bin/env python3
"""Generate every animated SVG used by the profile-v2 README variants.

Run:  python3 make_assets.py      -> writes ../assets/**.svg
All animation is SMIL (works inside <img> on GitHub, no JS, no external fonts).
Edit the CONTENT section below to change wording, then re-run.
"""
import math
import random
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

# ----------------------------------------------------------------- CONTENT
# All of this comes from the existing README.md.
NAME = "Shreeram"
HANDLE = "iamshreeram"
TYPING = [
    "SRE - Observability | Kernel Eng | eBPF",
    "Dev - Golang | Python | Rust",
    "Ops - Monitoring | Sys Eng | Infra",
    "Passion - Webassembly | P2P | LLM",
    "Phil - Cyber Eng (Hardware/Software)",
]
UTILITIES = ["gender-detection", "p2p-chat", "app-mon", "slack-sender", "go-kafka-stream",
             "bill-reader", "cert-checker", "executor-service (faas)"]
TOPICS = ["Genome Sequencing", "Networking", "Peer to Peer", "Blockchain", "Photography", "Digital Forensics"]
# (repo, one-line tag). Tags are my short guesses from the repo names: edit freely.
PROJECTS = [
    ("human-gender-detection", "computer vision / gender detection"),
    ("go-kafka-stream", "golang / kafka streams"),
    ("app-mon", "application monitoring"),
    ("simple-portfolio-page", "portfolio / web"),
    ("jmeter-plugin-slack-sender", "jmeter results to slack"),
    ("twitter-senti-analyzer", "nlp / sentiment analysis"),
    ("executor-service", "faas / run the OS as a service"),
    ("php-ssl-installer", "ssl automation"),
    ("mini-domain", "tiny domain utility"),
    ("quill", "rust / ai clipboard writer"),
    ("video-convertor", "rust + wasm / mkv to mp4 in browser"),
]
# Focus map (0..1). Purely illustrative: set your own values.
RADAR = [("SRE", .95), ("Observability", .9), ("Kernel / eBPF", .8), ("Go Py Rust", .9),
         ("WebAssembly", .7), ("P2P / Distributed", .72), ("LLM / MLOps", .65)]

# ------------------------------------------------------------------ THEMES
THEMES = {
    "orange": dict(bg="#0d1117", bg2="#161b22", a="#e56e39", b="#f5a623", c="#ff4d6d", fg="#e6edf3", mute="#8b949e", line="#30363d", dark=True),
    "aurora": dict(bg="#0b1020", bg2="#131a33", a="#7c5cff", b="#00d4ff", c="#ff6ec7", fg="#eef2ff", mute="#9aa6c8", line="#27315a", dark=True),
    "green": dict(bg="#06100a", bg2="#0c1a12", a="#3fb950", b="#a6ff00", c="#00e5a8", fg="#d7ffe3", mute="#6fae85", line="#17402a", dark=True),
    "synth": dict(bg="#12002b", bg2="#1d0845", a="#ff2e97", b="#00e5ff", c="#ffd300", fg="#fff0fb", mute="#b79ad6", line="#4a1a7a", dark=True),
    "light": dict(bg="#ffffff", bg2="#f6f8fa", a="#c2410c", b="#d97706", c="#be123c", fg="#1f2328", mute="#656d76", line="#d0d7de", dark=False),
    "mono": dict(bg="#0a0a0a", bg2="#141414", a="#fafafa", b="#a3a3a3", c="#737373", fg="#fafafa", mute="#8a8a8a", line="#2a2a2a", dark=True),
}

MONO = "'Fira Code','JetBrains Mono',Menlo,Consolas,monospace"
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"


# ----------------------------------------------------------------- helpers
def esc(s):
    return escape(str(s), {'"': "&quot;"})


def svg(w, h, body, defs="", label=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{esc(label)}"><defs>{defs}</defs>{body}</svg>')


def save(rel, content):
    ET.fromstring(content)  # fail loudly on malformed XML
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return p


def fmt(v):
    return f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def typing(lines, cx, y, size, fill, accent, dwell=2.8, type_t=1.5, left=None, charw=0.6, anchor_prefix=""):
    """Typewriter that cycles through lines. Exact widths via textLength, cursor tracks the reveal edge."""
    n = len(lines)
    T = round(n * dwell, 2)
    defs, body = [], []
    ck, cx_vals = [], []
    for i, line in enumerate(lines):
        W = round(len(line) * size * charw, 1)
        x = left if left is not None else round(cx - W / 2, 1)
        a = i * dwell / T
        b = (i * dwell + type_t) / T
        c = ((i + 1) * dwell - 0.35) / T
        d = (i + 1) * dwell / T
        kt = ";".join(fmt(round(min(1.0, max(0.0, v)), 4)) for v in (0, a, b, c, d, 1))
        defs.append(f'<clipPath id="tc{i}"><rect x="{x}" y="{y - size}" width="0" height="{round(size * 1.6, 1)}">'
                    f'<animate attributeName="width" values="0;0;{W};{W};0;0" keyTimes="{kt}" dur="{T}s" repeatCount="indefinite"/></rect></clipPath>')
        body.append(f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" fill="{fill}" textLength="{W}" '
                    f'lengthAdjust="spacingAndGlyphs" clip-path="url(#tc{i})">{esc(line)}</text>')
        for tt, xx in ((a, x), (b, x + W), (c, x + W), (d, x)):
            ck.append(round(min(1.0, max(0.0, tt)), 4))
            cx_vals.append(round(xx, 1))
    if ck[-1] < 1:
        ck.append(1.0)
        cx_vals.append(cx_vals[-1])
    ck[0] = 0.0
    body.append(f'<rect y="{round(y - size * 0.95, 1)}" width="{round(size * 0.5, 1)}" height="{round(size * 1.15, 1)}" fill="{accent}" x="{cx_vals[0]}">'
                f'<animate attributeName="x" values="{";".join(str(v) for v in cx_vals)}" keyTimes="{";".join(fmt(v) for v in ck)}" dur="{T}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="1;0.25;1" dur="0.9s" repeatCount="indefinite"/></rect>')
    return "".join(defs), "".join(body)


def grad(id_, stops, x1=0, y1=0, x2=1, y2=0, extra=""):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" {extra}>{s}</linearGradient>'


def fade_grad(id_, color, peak):
    """Horizontal transparent -> color@peak -> transparent gradient (uses stop-opacity, portable)."""
    return (f'<linearGradient id="{id_}" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{color}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{color}" stop-opacity="{peak}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>')


def chip(label, t, color, h=26, fs=13, cw=8.0):
    w = len(label) * cw + 24
    return (f'<rect x="{-w / 2:.1f}" y="{-h / 2}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{t["bg2"]}" stroke="{color}" stroke-width="1.5"/>'
            f'<text y="{fs * 0.35:.1f}" text-anchor="middle" font-family="{MONO}" font-size="{fs}" fill="{t["fg"]}">{esc(label)}</text>')


# ----------------------------------------------------------------- banners
def banner_aurora(t):
    W, H = 900, 300
    blobs = ""
    for (cx, cy, r, col, dur, path) in ((200, 120, 150, t["a"], 16, "0 0;90 40;30 80;0 0"),
                                         (700, 200, 170, t["b"], 19, "0 0;-80 -30;-30 -70;0 0"),
                                         (470, 60, 120, t["c"], 13, "0 0;-60 60;60 30;0 0")):
        blobs += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}" opacity=".55"><animateTransform attributeName="transform" '
                  f'type="translate" values="{path}" dur="{dur}s" repeatCount="indefinite"/></circle>')
    d = (grad("bg", [(0, t["bg"]), (1, t["bg2"])], 0, 0, 1, 1) + grad("nm", [(0, t["b"]), (.5, t["a"]), (1, t["c"])])
         + '<filter id="bl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="48"/></filter>'
         + f'<clipPath id="fr"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
         + f'<pattern id="gr" width="30" height="30" patternUnits="userSpaceOnUse"><path d="M30 0H0V30" fill="none" stroke="{t["fg"]}" stroke-opacity=".05"/></pattern>')
    td, tb = typing(TYPING, 450, 238, 20, t["fg"], t["b"])
    body = (f'<g clip-path="url(#fr)"><rect width="{W}" height="{H}" fill="url(#bg)"/><g filter="url(#bl)">{blobs}</g>'
            f'<rect width="{W}" height="{H}" fill="url(#gr)"/>'
            f'<text x="450" y="142" text-anchor="middle" font-family="{SANS}" font-size="78" font-weight="800" fill="url(#nm)">{NAME}</text>'
            f'<text x="450" y="182" text-anchor="middle" font-family="{MONO}" font-size="16" letter-spacing="4" fill="{t["mute"]}">@{HANDLE.upper()}</text>'
            f'{tb}</g><rect width="{W}" height="{H}" rx="18" fill="none" stroke="{t["line"]}"/>')
    return svg(W, H, body, d + td, f"{NAME} banner")


def banner_terminal(t):
    W, H = 900, 320
    td, tb = typing(TYPING, 0, 214, 19, t["b"], t["a"], left=62)
    d = td
    body = (f'<rect width="{W}" height="{H}" rx="14" fill="{t["bg"]}" stroke="{t["line"]}"/>'
            f'<path d="M0 14a14 14 0 0 1 14-14h872a14 14 0 0 1 14 14v26H0z" fill="{t["bg2"]}"/>'
            f'<circle cx="26" cy="20" r="6" fill="#ff5f56"/><circle cx="48" cy="20" r="6" fill="#ffbd2e"/><circle cx="70" cy="20" r="6" fill="#27c93f"/>'
            f'<text x="450" y="25" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{t["mute"]}">{HANDLE}@github: ~</text>'
            f'<g font-family="{MONO}" font-size="19">'
            f'<text x="30" y="84" fill="{t["a"]}">$ <tspan fill="{t["fg"]}">whoami</tspan></text>'
            f'<text x="30" y="112" fill="{t["fg"]}">{NAME.lower()}  //  sre + python/golang developer</text>'
            f'<text x="30" y="156" fill="{t["a"]}">$ <tspan fill="{t["fg"]}">cat passion.txt</tspan></text>'
            f'<text x="30" y="214" fill="{t["a"]}">&gt;</text>{tb}'
            f'<text x="30" y="262" fill="{t["a"]}">$ <tspan fill="{t["fg"]}"> </tspan></text>'
            f'<rect x="56" y="246" width="11" height="20" fill="{t["fg"]}"><animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></rect>'
            f'<text x="30" y="298" font-size="13" fill="{t["mute"]}"># turning seemingly impossible ideas into tangible solutions through software</text></g>')
    return svg(W, H, body, d, "terminal banner")


def banner_network(t):
    W, H = 900, 300
    rng = random.Random(11)
    pts = [(rng.uniform(25, 875), rng.uniform(25, 275)) for _ in range(30)]
    edges = set()
    for i, (x, y) in enumerate(pts):
        near = sorted(((x - x2) ** 2 + (y - y2) ** 2, j) for j, (x2, y2) in enumerate(pts) if j != i)[:3]
        for dd, j in near:
            if dd < 190 ** 2:
                edges.add(tuple(sorted((i, j))))
    lines, flow, pk, nodes = "", "", "", ""
    for k, (i, j) in enumerate(sorted(edges)):
        (x1, y1), (x2, y2) = pts[i], pts[j]
        lines += f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{t["line"]}" stroke-width="1.2"/>'
        if k % 2 == 0:
            flow += (f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{t["a"]}" stroke-opacity=".6" stroke-dasharray="3 11">'
                     f'<animate attributeName="stroke-dashoffset" from="0" to="-28" dur="{1.5 + rng.random():.2f}s" repeatCount="indefinite"/></line>')
        if k % 3 == 0:
            pk += (f'<circle r="3" fill="{t["b"]}"><animateMotion path="M{x1:.0f} {y1:.0f} L{x2:.0f} {y2:.0f}" dur="{2 + rng.random() * 2:.2f}s" '
                   f'begin="-{rng.random() * 3:.2f}s" repeatCount="indefinite"/></circle>')
    for (x, y) in pts:
        nodes += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="4" fill="{t["a"]}"><animate attributeName="r" values="3;6.5;3" dur="{2 + rng.random() * 2:.2f}s" '
                  f'begin="{rng.random() * 2:.2f}s" repeatCount="indefinite"/></circle>')
    body = (f'<rect width="{W}" height="{H}" rx="18" fill="{t["bg"]}" stroke="{t["line"]}"/>{lines}{flow}{pk}{nodes}'
            f'<rect x="180" y="78" width="540" height="150" rx="18" fill="{t["bg"]}" fill-opacity=".82" stroke="{t["line"]}"/>'
            f'<text x="450" y="146" text-anchor="middle" font-family="{SANS}" font-size="58" font-weight="800" fill="{t["fg"]}">{NAME}</text>'
            f'<text x="450" y="184" text-anchor="middle" font-family="{MONO}" font-size="16" fill="{t["b"]}">peer to peer  .  distributed  .  decentralized</text>'
            f'<text x="450" y="210" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{t["mute"]}">node: {HANDLE}  status: online</text>')
    return svg(W, H, body, "", "p2p network banner")


def banner_trace(t):
    W, H = 900, 300
    rng = random.Random(5)
    names = ["http.Serve", "kafka.consume", "ebpf.probe", "wasm.run", "p2p.sync", "db.query", "json.Marshal",
             "tls.handshake", "gc.mark", "slack.send", "cert.check", "rust::poll"]
    cols = [t["a"], t["b"], t["c"]]
    rects = ""

    def split(x, w, level):
        nonlocal rects
        y = 292 - (level + 1) * 26
        for idx, (cx, cw, nm) in enumerate(w):
            col = cols[(level + idx) % 3]
            rects += (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{level * .35 + rng.random() * .25:.2f}s" dur=".5s" fill="freeze"/>'
                      f'<rect x="{cx:.1f}" y="{y}" width="{cw:.1f}" height="24" rx="3" fill="{col}" fill-opacity="{.62 + rng.random() * .3:.2f}"/>'
                      + (f'<text x="{cx + 6:.1f}" y="{y + 16}" font-family="{MONO}" font-size="11" fill="#0d1117">{esc(nm)}</text>' if cw > 85 else "")
                      + "</g>")

    def build(x, w, level):
        if level >= 5 or w < 30:  # max 5 levels so stacks stay below the subtitle (y>=162)
            return
        k = rng.randint(2, 4) if w > 160 else rng.randint(1, 2)
        ws = [rng.uniform(.5, 1.5) for _ in range(k)]
        s = sum(ws)
        usable = w * rng.uniform(.82, .98)
        cur = x + (w - usable) * rng.random()
        kids = []
        for q in ws:
            cw = usable * q / s - 2
            kids.append((cur, cw, rng.choice(names)))
            cur += cw + 2
        split(x, kids, level)
        for (cx, cw, _) in kids:
            build(cx, cw, level + 1)

    split(0, [(0, W, "main()")], -0)
    build(0, W, 1)
    d = fade_grad("sw", t["fg"], .33)
    body = (f'<rect width="{W}" height="{H}" rx="18" fill="{t["bg"]}" stroke="{t["line"]}"/>'
            f'<text x="40" y="82" font-family="{SANS}" font-size="58" font-weight="800" fill="{t["fg"]}">{NAME}</text>'
            f'<text x="42" y="116" font-family="{MONO}" font-size="17" fill="{t["b"]}">SRE - Observability | Kernel Eng | eBPF</text>'
            f'<text x="42" y="140" font-family="{MONO}" font-size="12" fill="{t["mute"]}">continuous profile: everything below is a flame graph of how I think</text>'
            f'{rects}<rect y="150" width="70" height="150" fill="url(#sw)"><animate attributeName="x" from="-70" to="900" dur="5s" repeatCount="indefinite"/></rect>')
    return svg(W, H, body, d, "flame graph banner")


def banner_helix(t):
    W, H = 900, 300
    N, F = 28, 20
    x0, x1 = 440, 880
    dur = "5s"
    v = lambda a: ";".join(str(i) for i in a)
    cols = []
    for j in range(N):
        x = x0 + j * (x1 - x0) / (N - 1)
        ph = j * 0.5
        y1s, y2s, r1s, r2s = [], [], [], []
        for f in range(F + 1):
            p = ph + 2 * math.pi * f / F
            s, c = math.sin(p), math.cos(p)
            y1s.append(round(150 + 78 * s, 1))
            y2s.append(round(150 - 78 * s, 1))
            r1s.append(round(4.6 + 2.2 * c, 2))
            r2s.append(round(4.6 - 2.2 * c, 2))
        cols.append((x, y1s, y2s, r1s, r2s))
    body = ""
    # backbone strands: segments joining neighbouring columns (drawn first, behind rungs and nodes)
    for j in range(N - 1):
        xa, a1, a2, _, _ = cols[j]
        xb, b1, b2, _, _ = cols[j + 1]
        for ya, yb, col in ((a1, b1, t["a"]), (a2, b2, t["b"])):
            body += (f'<line x1="{xa:.1f}" x2="{xb:.1f}" y1="{ya[0]}" y2="{yb[0]}" stroke="{col}" stroke-width="2.4" stroke-opacity=".75" stroke-linecap="round">'
                     f'<animate attributeName="y1" values="{v(ya)}" dur="{dur}" repeatCount="indefinite"/><animate attributeName="y2" values="{v(yb)}" dur="{dur}" repeatCount="indefinite"/></line>')
    for j, (x, y1s, y2s, r1s, r2s) in enumerate(cols):
        if j % 2 == 0:  # base-pair rungs on every other column keeps it airy
            body += (f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y1s[0]}" y2="{y2s[0]}" stroke="{t["mute"]}" stroke-opacity=".4" stroke-width="1.5">'
                     f'<animate attributeName="y1" values="{v(y1s)}" dur="{dur}" repeatCount="indefinite"/><animate attributeName="y2" values="{v(y2s)}" dur="{dur}" repeatCount="indefinite"/></line>')
        body += (f'<circle cx="{x:.1f}" cy="{y1s[0]}" r="{r1s[0]}" fill="{t["a"]}"><animate attributeName="cy" values="{v(y1s)}" dur="{dur}" repeatCount="indefinite"/><animate attributeName="r" values="{v(r1s)}" dur="{dur}" repeatCount="indefinite"/></circle>'
                 f'<circle cx="{x:.1f}" cy="{y2s[0]}" r="{r2s[0]}" fill="{t["b"]}"><animate attributeName="cy" values="{v(y2s)}" dur="{dur}" repeatCount="indefinite"/><animate attributeName="r" values="{v(r2s)}" dur="{dur}" repeatCount="indefinite"/></circle>')
    body = (f'<rect width="{W}" height="{H}" rx="18" fill="{t["bg"]}" stroke="{t["line"]}"/>{body}'
            f'<text x="40" y="132" font-family="{SANS}" font-size="62" font-weight="800" fill="{t["fg"]}">{NAME}</text>'
            f'<text x="42" y="170" font-family="{MONO}" font-size="16" fill="{t["a"]}">Phil - Cyber Eng (Hardware/Software)</text>'
            f'<text x="42" y="200" font-family="{MONO}" font-size="13" fill="{t["mute"]}">Genome Sequencing | Digital Forensics</text>'
            f'<text x="42" y="222" font-family="{MONO}" font-size="13" fill="{t["mute"]}">Networking | Blockchain | Photography</text>')
    return svg(W, H, body, "", "dna helix banner")


def banner_shimmer(t):
    W, H = 900, 250
    d = (f'<linearGradient id="sh" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="360" y2="0" spreadMethod="repeat">'
         f'<stop offset="0" stop-color="{t["fg"]}"/><stop offset=".45" stop-color="{t["fg"]}"/><stop offset=".6" stop-color="{t["a"]}"/><stop offset=".75" stop-color="{t["fg"]}"/><stop offset="1" stop-color="{t["fg"]}"/>'
         f'<animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="360 0" dur="3.2s" repeatCount="indefinite"/></linearGradient>')
    td, tb = typing(TYPING, 450, 196, 19, t["mute"], t["a"])
    body = (f'<rect width="{W}" height="{H}" rx="18" fill="{t["bg"]}" stroke="{t["line"]}"/>'
            f'<text x="450" y="118" text-anchor="middle" font-family="{SANS}" font-size="88" font-weight="800" letter-spacing="-2" fill="url(#sh)">{NAME}</text>'
            f'<rect x="370" y="140" height="3" rx="1.5" width="0" fill="{t["a"]}"><animate attributeName="width" from="0" to="160" dur="1.2s" fill="freeze"/></rect>{tb}')
    return svg(W, H, body, d + td, f"{NAME} shimmer banner")


def banner_synth(t):
    W, H = 900, 330
    hz = 250
    stripes = "".join(f'<rect x="300" y="{188 + i * 10}" width="300" height="{1.5 + i * 0.8:.1f}" fill="{t["bg"]}"/>' for i in range(6))
    hl = ""
    n = 8
    ypos = lambda f: hz + 80 * f * f
    for k in range(n):
        a, b = ypos(k / n), ypos((k + 1) / n)
        hl += (f'<line x1="0" x2="900" y1="{a:.1f}" y2="{a:.1f}" stroke="{t["a"]}" stroke-width="1.4">'
               f'<animate attributeName="y1" values="{a:.1f};{b:.1f}" dur="1.4s" repeatCount="indefinite"/><animate attributeName="y2" values="{a:.1f};{b:.1f}" dur="1.4s" repeatCount="indefinite"/>'
               f'<animate attributeName="opacity" values="{.15 + .85 * (k / n):.2f};1" dur="1.4s" repeatCount="indefinite"/></line>')
    vl = "".join(f'<line x1="450" y1="{hz}" x2="{450 + (i - 10) * 90}" y2="{H}" stroke="{t["a"]}" stroke-opacity=".7"/>' for i in range(21))
    td, tb = typing(TYPING, 450, 138, 17, t["b"], t["c"])
    d = (grad("sun", [(0, t["c"]), (1, t["a"])], 0, 0, 0, 1)
         + f'<filter id="gl" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
         + f'<clipPath id="fr"><rect width="{W}" height="{H}" rx="18"/></clipPath><clipPath id="sunclip"><rect x="0" y="0" width="900" height="{hz}"/></clipPath>' + td)
    body = (f'<g clip-path="url(#fr)"><rect width="{W}" height="{H}" fill="{t["bg"]}"/>'
            f'<g clip-path="url(#sunclip)"><circle cx="450" cy="232" r="82" fill="url(#sun)"/>{stripes}</g>'
            f'<rect y="{hz}" width="{W}" height="{H - hz}" fill="{t["bg"]}"/><line x1="0" x2="900" y1="{hz}" y2="{hz}" stroke="{t["b"]}" stroke-width="2"/>'
            f'<g clip-path="url(#fr)"><svg x="0" y="{hz}" width="900" height="{H - hz}" viewBox="0 {hz} 900 {H - hz}" overflow="hidden">{vl}{hl}</svg></g>'
            f'<text x="450" y="92" text-anchor="middle" font-family="{SANS}" font-size="64" font-weight="900" letter-spacing="8" fill="{t["fg"]}" filter="url(#gl)">{NAME.upper()}</text>'
            f'{tb}</g><rect width="{W}" height="{H}" rx="18" fill="none" stroke="{t["line"]}"/>')
    return svg(W, H, body, d, "synthwave banner")


def banner_editorial(t):
    W, H = 900, 270
    td, tb = typing(TYPING, 450, 212, 17, t["mute"], t["fg"])
    body = (f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>'
            f'<text x="450" y="132" text-anchor="middle" font-family="{SANS}" font-size="112" font-weight="900" letter-spacing="-4" fill="{t["fg"]}" fill-opacity="0" '
            f'stroke="{t["fg"]}" stroke-width="1.6" stroke-dasharray="2600" stroke-dashoffset="2600">{HANDLE}'
            f'<animate attributeName="stroke-dashoffset" from="2600" to="0" dur="2.4s" fill="freeze"/>'
            f'<animate attributeName="fill-opacity" from="0" to="1" begin="1.8s" dur="1s" fill="freeze"/></text>'
            f'<rect x="60" y="160" width="780" height="1" fill="{t["line"]}"/>'
            f'<text x="60" y="186" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{t["mute"]}">SRE / DEV / OPS / PASSION / PHIL</text>'
            f'<text x="840" y="186" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{t["mute"]}">GITHUB.COM/{HANDLE.upper()}</text>{tb}')
    return svg(W, H, body, td, "editorial banner")


# -------------------------------------------------------------- components
def orbit(t):
    W, H = 900, 420
    cx, cy = 450, 210
    rings = [(70, ["Go", "Python", "Rust"], 26, t["a"], False),
             (126, ["eBPF", "Linux", "Kafka", "WASM"], 38, t["b"], True),
             (182, ["P2P", "MLOps", "TTS", "Blockchain", "LLM"], 56, t["c"], False)]
    body = f'<rect width="{W}" height="{H}" rx="18" fill="{t["bg"]}" stroke="{t["line"]}"/>'
    for r, items, dur, col, rev in rings:
        body += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["line"]}" stroke-dasharray="3 8"/>'
        inner, n = "", len(items)
        for k, it in enumerate(items):
            off = k * 360 / n
            if rev:
                a_from, a_to = -off - 360, -off
            else:
                a_from, a_to = -off, -off - 360
            inner += (f'<g transform="rotate({off:.1f} {cx} {cy})"><g transform="translate({cx + r} {cy})"><g>'
                      f'<animateTransform attributeName="transform" type="rotate" from="{a_from:.1f} 0 0" to="{a_to:.1f} 0 0" dur="{dur}s" repeatCount="indefinite"/>'
                      f'{chip(it, t, col)}</g></g></g>')
        o_from, o_to = (360, 0) if rev else (0, 360)
        body += (f'<g><animateTransform attributeName="transform" type="rotate" from="{o_from} {cx} {cy}" to="{o_to} {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/>{inner}</g>')
    body += (f'<circle cx="{cx}" cy="{cy}" r="46" fill="none" stroke="{t["a"]}"><animate attributeName="r" values="46;66;46" dur="3s" repeatCount="indefinite"/><animate attributeName="opacity" values=".6;0;.6" dur="3s" repeatCount="indefinite"/></circle>'
             f'<circle cx="{cx}" cy="{cy}" r="46" fill="url(#core)"/>'
             f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="800" fill="#fff">{HANDLE}</text>')
    d = f'<radialGradient id="core"><stop offset="0" stop-color="{t["b"]}"/><stop offset="1" stop-color="{t["a"]}"/></radialGradient>'
    return svg(W, H, body, d, "skills orbit")


def cards_now(t):
    W, H = 900, 210
    cards = [("NOW", ["Webassembly", "Text to speech", "MLOps", "P2P networks"], "mostly Rust, Golang", t["a"]),
             ("LEARNING", ["Low resource", "computing"], "currently", t["b"]),
             ("COLLABORATE", ["Distributed systems", "Decentralized", "applications"], "let's build", t["c"]),
             ("ASK ME ABOUT", ["Philosophy of", "Cyber Engineering", "(Hardware/Software)"], "any time", t["a"])]
    body = ""
    for i, (lab, lines, foot, col) in enumerate(cards):
        x = i * 230
        txt = "".join(f'<text x="20" y="{78 + k * 25}" font-family="{SANS}" font-size="16" font-weight="600" fill="{t["fg"]}">{esc(s)}</text>' for k, s in enumerate(lines))
        body += (f'<g transform="translate({x} 0)" opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{i * .18:.2f}s" dur=".6s" fill="freeze"/>'
                 f'<animateTransform attributeName="transform" type="translate" from="{x} 24" to="{x} 0" begin="{i * .18:.2f}s" dur=".6s" fill="freeze"/>'
                 f'<rect width="210" height="{H}" rx="16" fill="{t["bg2"]}" stroke="{col}" stroke-opacity=".35"><animate attributeName="stroke-opacity" values=".25;1;.25" dur="4s" begin="{i}s" repeatCount="indefinite"/></rect>'
                 f'<rect x="0" y="22" width="4" height="22" rx="2" fill="{col}"/>'
                 f'<text x="20" y="38" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{col}">{lab}</text>'
                 f'<circle cx="190" cy="34" r="4" fill="{col}"><animate attributeName="opacity" values="1;.2;1" dur="1.8s" begin="{i * .3}s" repeatCount="indefinite"/></circle>'
                 f'{txt}<text x="20" y="{H - 20}" font-family="{MONO}" font-size="12" fill="{t["mute"]}">{esc(foot)}</text></g>')
    return svg(W, H, body, "", "now, learning, collaborate, ask me")


def radar(t):
    W, H = 600, 400
    cx, cy, R = 300, 200, 115
    n = len(RADAR)
    ang = lambda i: -math.pi / 2 + 2 * math.pi * i / n
    pt = lambda i, v: (cx + R * v * math.cos(ang(i)), cy + R * v * math.sin(ang(i)))
    body = f'<rect width="{W}" height="{H}" rx="18" fill="{t["bg"]}" stroke="{t["line"]}"/>'
    for lvl in (.25, .5, .75, 1):
        body += f'<polygon points="{" ".join("%.1f,%.1f" % pt(i, lvl) for i in range(n))}" fill="none" stroke="{t["line"]}"/>'
    for i, (lab, v) in enumerate(RADAR):
        x, y = pt(i, 1)
        body += f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{t["line"]}"/>'
        lx, ly = pt(i, 1.2)
        anc = "middle" if abs(lx - cx) < 12 else ("start" if lx > cx else "end")
        body += f'<text x="{lx:.1f}" y="{ly + 4:.1f}" text-anchor="{anc}" font-family="{MONO}" font-size="15" fill="{t["fg"]}">{esc(lab)}</text>'
    final = " ".join("%.1f,%.1f" % pt(i, v) for i, (_, v) in enumerate(RADAR))
    zero = " ".join("%.1f,%.1f" % (cx, cy) for _ in RADAR)
    body += (f'<polygon points="{zero}" fill="{t["a"]}" fill-opacity=".28" stroke="{t["a"]}" stroke-width="2.2"><animate attributeName="points" from="{zero}" to="{final}" dur="1.6s" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/>'
             f'<animate attributeName="fill-opacity" values=".2;.4;.2" dur="4s" begin="1.6s" repeatCount="indefinite"/></polygon>')
    for i, (_, v) in enumerate(RADAR):
        x, y = pt(i, v)
        body += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{t["b"]}" opacity="0"><animate attributeName="opacity" from="0" to="1" begin="1.4s" dur=".4s" fill="freeze"/></circle>'
    return svg(W, H, body, "", "focus map")


def marquee(t):
    W, H = 900, 124

    def row(items, y, rev, color):
        x, parts = 0.0, ""
        widths = [len(s) * 8.0 + 38 for s in items]
        total = sum(widths) + 14 * len(items)
        for copy in range(3):
            for s, w in zip(items, widths):
                parts += (f'<g transform="translate({x:.1f} 0)"><rect width="{w:.1f}" height="32" rx="16" fill="{t["bg2"]}" stroke="{t["line"]}"/>'
                          f'<circle cx="16" cy="16" r="4" fill="{color}"/><text x="30" y="21" font-family="{MONO}" font-size="13" fill="{t["fg"]}">{esc(s)}</text></g>')
                x += w + 14
        a, b = (-total, 0) if rev else (0, -total)
        return (f'<g transform="translate(0 {y})"><g><animateTransform attributeName="transform" type="translate" from="{a:.1f} 0" to="{b:.1f} 0" dur="{total / 45:.1f}s" repeatCount="indefinite"/>{parts}</g></g>')

    d = (f'<linearGradient id="fd"><stop offset="0" stop-color="#000"/><stop offset=".08" stop-color="#fff"/><stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
         f'<mask id="mk"><rect width="{W}" height="{H}" fill="url(#fd)"/></mask>')
    body = f'<g mask="url(#mk)">{row(UTILITIES, 14, False, t["a"])}{row(TOPICS, 70, True, t["b"])}</g>'
    return svg(W, H, body, d, "utilities and favourite topics")


def project_card(t, idx, name, tag):
    """Compact card (270x68 + 3px margin). Shown 3 per row."""
    W, H = 270, 68
    col = [t["a"], t["b"], t["c"]][idx % 3]
    d = fade_grad("sh", t["fg"], .13) + f'<clipPath id="cc"><rect width="{W}" height="{H}" rx="10"/></clipPath>'
    fs = 13 if len(name) <= 20 else 11.5
    body = (f'<g transform="translate(3 3)"><g clip-path="url(#cc)"><rect width="{W}" height="{H}" fill="{t["bg2"]}"/>'
            f'<rect width="4" height="{H}" fill="{col}"/>'
            f'<path d="M18 25h6l2 3h10v12H18z" fill="none" stroke="{col}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<text x="46" y="31" font-family="{MONO}" font-size="{fs}" font-weight="700" fill="{t["fg"]}">{esc(name)}</text>'
            f'<text x="46" y="50" font-family="{SANS}" font-size="11" fill="{t["mute"]}">{esc(tag)}</text>'
            f'<rect y="0" width="80" height="{H}" fill="url(#sh)"><animate attributeName="x" from="-80" to="{W}" dur="{5 + (idx % 4)}s" begin="{(idx * 0.7) % 4:.1f}s" repeatCount="indefinite"/></rect></g>'
            f'<rect width="{W}" height="{H}" rx="10" fill="none" stroke="{t["line"]}"/></g>')
    return svg(W + 6, H + 6, body, d, f"{name}: {tag}")


def divider_ecg(t):
    W, H = 900, 56
    per = [(0, 28), (30, 28), (38, 22), (46, 28), (60, 28), (66, 34), (72, 5), (80, 51), (86, 28), (110, 28), (122, 19), (134, 28), (180, 28)]
    pts = [(x + k * 180, y) for k in range(5) for (x, y) in per]
    dstr = "M" + " L".join(f"{x} {y}" for x, y in pts)
    d = '<filter id="gl" x="-10%" y="-50%" width="120%" height="200%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    body = (f'<path d="{dstr}" pathLength="1000" fill="none" stroke="{t["line"]}" stroke-width="2" stroke-linejoin="round"/>'
            f'<path d="{dstr}" pathLength="1000" fill="none" stroke="{t["a"]}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="130 870" filter="url(#gl)">'
            f'<animate attributeName="stroke-dashoffset" from="130" to="-870" dur="3.4s" repeatCount="indefinite"/></path>')
    return svg(W, H, body, d, "heartbeat divider")


def divider_pulse(t):
    W, H = 900, 28
    body = (f'<line x1="0" x2="900" y1="14" y2="14" stroke="{t["line"]}" stroke-width="2"/>'
            f'<line x1="0" x2="900" y1="14" y2="14" stroke="{t["a"]}" stroke-width="2" stroke-dasharray="60 840" pathLength="900"><animate attributeName="stroke-dashoffset" from="60" to="-840" dur="3s" repeatCount="indefinite"/></line>'
            f'<circle r="5" cy="14" fill="{t["b"]}"><animate attributeName="cx" values="0;900" dur="3s" repeatCount="indefinite"/></circle>'
            f'<circle r="5" cy="14" fill="none" stroke="{t["b"]}"><animate attributeName="cx" values="0;900" dur="3s" repeatCount="indefinite"/><animate attributeName="r" values="5;13;5" dur="1s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></circle>')
    return svg(W, H, body, "", "pulse divider")


def _wave_path(width, amp, base, phase, period=450, closed=False, H=0):
    pts = [(x, base + amp * math.sin(2 * math.pi * x / period + phase)) for x in range(0, width + 1, 10)]
    p = "M" + " L".join(f"{x} {y:.1f}" for x, y in pts)
    return p + (f" L{width} {H} L0 {H} Z" if closed else "")


def divider_wave(t):
    W, H = 900, 60
    body = ""
    for k, (amp, ph, dur, col, op) in enumerate(((10, 0, 7, t["a"], .9), (7, 2, 11, t["b"], .7), (5, 4, 15, t["c"], .55))):
        body += (f'<path d="{_wave_path(1800, amp, 30, ph)}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="2">'
                 f'<animateTransform attributeName="transform" type="translate" from="0 0" to="-450 0" dur="{dur}s" repeatCount="indefinite"/></path>')
    return svg(W, H, body, "", "wave divider")


def footer_wave(t):
    W, H = 900, 110
    body = ""
    for amp, ph, dur, col, op in ((12, 0, 9, t["a"], .35), (10, 2, 13, t["b"], .35), (8, 4, 17, t["c"], .5)):
        body += (f'<path d="{_wave_path(1800, amp, 55 + amp, ph, closed=True, H=H)}" fill="{col}" fill-opacity="{op}">'
                 f'<animateTransform attributeName="transform" type="translate" from="0 0" to="-450 0" dur="{dur}s" repeatCount="indefinite"/></path>')
    return svg(W, H, f'<svg x="0" y="0" width="{W}" height="{H}" viewBox="0 0 {W} {H}" overflow="hidden">{body}</svg>', "", "footer wave")


def status_board(t):
    W, H = 900, 400
    G, AMB, BLU = "#3fb950", "#d29922", "#58a6ff"
    rows = [("SRE / Observability / eBPF", "Operational", G, 0, G),
            ("Golang / Python / Rust", "Operational", G, 0, G),
            ("Webassembly / TTS / MLOps / P2P", "In progress", AMB, 14, AMB),
            ("Low resource computing", "Learning", BLU, 22, BLU),
            ("Distributed systems / Decentralized apps", "Open to collaborate", G, 10, t["a"])]
    body = (f'<rect width="{W}" height="{H}" rx="16" fill="{t["bg"]}" stroke="{t["line"]}"/>'
            f'<text x="32" y="46" font-family="{SANS}" font-size="22" font-weight="700" fill="{t["fg"]}">{HANDLE} status</text>'
            f'<rect x="590" y="22" width="278" height="34" rx="17" fill="{G}" fill-opacity=".14" stroke="{G}"/>'
            f'<circle cx="612" cy="39" r="5" fill="{G}"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>'
            f'<text x="628" y="44" font-family="{MONO}" font-size="13" font-weight="700" fill="{G}">ALL SYSTEMS OPERATIONAL</text>')
    bw, gap = 11.0, 3.0
    for r, (nm, st, col, tail, tailcol) in enumerate(rows):
        y = 96 + r * 60
        body += (f'<text x="32" y="{y}" font-family="{MONO}" font-size="14" fill="{t["fg"]}">{esc(nm)}</text>'
                 f'<text x="868" y="{y}" text-anchor="end" font-family="{MONO}" font-size="13" font-weight="700" fill="{col}">{esc(st)}</text>')
        for i in range(60):
            c = tailcol if i >= 60 - tail else G
            if (r * 7 + i * 13) % 37 == 0 and i < 50:
                c = AMB
            body += (f'<rect x="{32 + i * (bw + gap):.1f}" y="{y + 10}" width="{bw}" height="20" rx="2.5" fill="{c}" opacity=".6">'
                     f'<animate attributeName="opacity" values=".55;1;.55" dur="3.2s" begin="{(i * 0.05 + r * .2) % 3.2:.2f}s" repeatCount="indefinite"/></rect>')
    return svg(W, H, body, "", "status board")


def strip_flame(t):
    """Name-less flame graph strip (4 levels) for the mix layout."""
    W, H = 900, 132
    rng = random.Random(8)
    names = ["http.Serve", "kafka.consume", "ebpf.probe", "wasm.run", "p2p.sync", "db.query", "tls.handshake", "rust::poll"]
    cols = [t["a"], t["b"], t["c"]]
    rects = ""

    def add(x, w, level, nm):
        nonlocal rects
        y = H - 8 - (level + 1) * 25
        col = cols[(level + int(x) // 7) % 3]
        rects += (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{level * .3 + rng.random() * .25:.2f}s" dur=".5s" fill="freeze"/>'
                  f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="23" rx="3" fill="{col}" fill-opacity="{.62 + rng.random() * .3:.2f}"/>'
                  + (f'<text x="{x + 6:.1f}" y="{y + 15}" font-family="{MONO}" font-size="11" fill="#0d1117">{esc(nm)}</text>' if w > 90 else "") + "</g>")

    def build(x, w, level):
        if level >= 4 or w < 30:
            return
        k = rng.randint(2, 4) if w > 160 else rng.randint(1, 2)
        ws = [rng.uniform(.5, 1.5) for _ in range(k)]
        tot = sum(ws)
        usable = w * rng.uniform(.82, .98)
        cur = x + (w - usable) * rng.random()
        for q in ws:
            cw = usable * q / tot - 2
            nm = rng.choice(names)
            add(cur, cw, level, nm)
            build(cur, cw, level + 1)
            cur += cw + 2

    add(0, W, 0, "main()")
    build(0, W, 1)
    d = fade_grad("sw", t["fg"], .33)
    body = (f'<rect width="{W}" height="{H}" rx="14" fill="{t["bg"]}" stroke="{t["line"]}"/>{rects}'
            f'<rect y="0" width="70" height="{H}" fill="url(#sw)"><animate attributeName="x" from="-70" to="900" dur="5s" repeatCount="indefinite"/></rect>')
    return svg(W, H, body, d, "flame graph strip")


def strip_helix(t):
    """Name-less DNA helix strip for the mix layout."""
    W, H = 900, 120
    N, F, cy, amp = 36, 14, 60, 40
    v = lambda a: ";".join(str(i) for i in a)
    cols = []
    for j in range(N):
        x = 24 + j * (W - 48) / (N - 1)
        ph = j * 0.54
        y1s, y2s, r1s, r2s = [], [], [], []
        for f in range(F + 1):
            p = ph + 2 * math.pi * f / F
            sn, cs = math.sin(p), math.cos(p)
            y1s.append(round(cy + amp * sn, 1))
            y2s.append(round(cy - amp * sn, 1))
            r1s.append(round(3.4 + 1.6 * cs, 2))
            r2s.append(round(3.4 - 1.6 * cs, 2))
        cols.append((x, y1s, y2s, r1s, r2s))
    body = f'<rect width="{W}" height="{H}" rx="14" fill="{t["bg"]}" stroke="{t["line"]}"/>'
    for j in range(N - 1):
        xa, a1, a2, _, _ = cols[j]
        xb, b1, b2, _, _ = cols[j + 1]
        for ya, yb, col in ((a1, b1, t["a"]), (a2, b2, t["b"])):
            body += (f'<line x1="{xa:.1f}" x2="{xb:.1f}" y1="{ya[0]}" y2="{yb[0]}" stroke="{col}" stroke-width="2" stroke-opacity=".75" stroke-linecap="round">'
                     f'<animate attributeName="y1" values="{v(ya)}" dur="5s" repeatCount="indefinite"/><animate attributeName="y2" values="{v(yb)}" dur="5s" repeatCount="indefinite"/></line>')
    for j, (x, y1s, y2s, r1s, r2s) in enumerate(cols):
        if j % 2 == 0:
            body += (f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y1s[0]}" y2="{y2s[0]}" stroke="{t["mute"]}" stroke-opacity=".4" stroke-width="1.3">'
                     f'<animate attributeName="y1" values="{v(y1s)}" dur="5s" repeatCount="indefinite"/><animate attributeName="y2" values="{v(y2s)}" dur="5s" repeatCount="indefinite"/></line>')
        body += (f'<circle cx="{x:.1f}" cy="{y1s[0]}" r="{r1s[0]}" fill="{t["a"]}"><animate attributeName="cy" values="{v(y1s)}" dur="5s" repeatCount="indefinite"/><animate attributeName="r" values="{v(r1s)}" dur="5s" repeatCount="indefinite"/></circle>'
                 f'<circle cx="{x:.1f}" cy="{y2s[0]}" r="{r2s[0]}" fill="{t["b"]}"><animate attributeName="cy" values="{v(y2s)}" dur="5s" repeatCount="indefinite"/><animate attributeName="r" values="{v(r2s)}" dur="5s" repeatCount="indefinite"/></circle>')
    return svg(W, H, body, "", "dna helix strip")


# ------------------------------------------------------- pure-SVG theme cycling
# A README cannot run JavaScript or read the clock, so instead ONE svg holds every theme as a layer and
# crossfades through them forever with SMIL. No scripts, no Action, no dependencies at view time.
CYCLE_SLOT, CYCLE_FADE = 12.0, 1.5     # seconds each theme is shown / crossfade length


def _prefix_ids(inner, pfx):
    """Make every id (and its url(#id) references) unique per layer so layers don't share gradients/clips."""
    for i in sorted(set(re.findall(r'\sid="([^"]+)"', inner)), key=len, reverse=True):
        inner = inner.replace(f'id="{i}"', f'id="{pfx}{i}"').replace(f"url(#{i})", f"url(#{pfx}{i})")
    return inner


def cycle_svg(svgs, label):
    n = len(svgs)
    S, f = CYCLE_SLOT, CYCLE_FADE
    T = S * n
    W, H = re.match(r'<svg [^>]*viewBox="0 0 (\d+) (\d+)"', svgs[0]).groups()
    kt = lambda pts: ";".join(f"{p / T:.5f}".rstrip("0").rstrip(".") if 0 < p < T else ("0" if p <= 0 else "1") for p in pts)
    layers = ""
    for i, sv in enumerate(svgs):
        inner = _prefix_ids(re.match(r"<svg [^>]*>(.*)</svg>$", sv, re.S).group(1), f"L{i}-")
        if i == 0:
            op = [(0, 1), (S - f, 1), (S, 0), (T - f, 0), (T, 1)]
            dp = [(0, "inline"), (S, "none"), (T - f, "inline"), (T, "inline")]
            init = ("inline", 1)
        elif i == n - 1:
            op = [(0, 0), (i * S - f, 0), (i * S, 1), (T - f, 1), (T, 0)]
            dp = [(0, "none"), (i * S - f, "inline"), (T, "none")]
            init = ("none", 0)
        else:
            op = [(0, 0), (i * S - f, 0), (i * S, 1), ((i + 1) * S - f, 1), ((i + 1) * S, 0), (T, 0)]
            dp = [(0, "none"), (i * S - f, "inline"), ((i + 1) * S, "none"), (T, "none")]
            init = ("none", 0)
        layers += (f'<g display="{init[0]}" opacity="{init[1]}">'
                   f'<animate attributeName="opacity" values="{";".join(str(v) for _, v in op)}" keyTimes="{kt([t for t, _ in op])}" dur="{T:g}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="display" calcMode="discrete" values="{";".join(v for _, v in dp)}" keyTimes="{kt([t for t, _ in dp])}" dur="{T:g}s" repeatCount="indefinite"/>'
                   f'{inner}</g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(label)}">{layers}</svg>')


# -------------------------------------------------------------------- main
MIX_THEMES = ("orange", "aurora", "synth", "green")


def main():
    made = []
    add = lambda rel, c: made.append(save(rel, c))
    add("banner-aurora.svg", banner_aurora(THEMES["aurora"]))
    add("banner-terminal-orange.svg", banner_terminal(THEMES["orange"]))
    add("banner-terminal-green.svg", banner_terminal(THEMES["green"]))
    add("banner-network.svg", banner_network(THEMES["aurora"]))
    add("banner-trace.svg", banner_trace(THEMES["orange"]))
    add("banner-helix.svg", banner_helix(THEMES["green"]))
    add("banner-shimmer-dark.svg", banner_shimmer(THEMES["orange"]))
    add("banner-shimmer-light.svg", banner_shimmer(THEMES["light"]))
    add("banner-synth.svg", banner_synth(THEMES["synth"]))
    add("banner-editorial.svg", banner_editorial(THEMES["mono"]))
    add("orbit-orange.svg", orbit(THEMES["orange"]))
    add("orbit-aurora.svg", orbit(THEMES["aurora"]))
    add("radar-orange.svg", radar(THEMES["orange"]))
    add("radar-light.svg", radar(THEMES["light"]))
    add("status-orange.svg", status_board(THEMES["orange"]))
    add("status-green.svg", status_board(THEMES["green"]))
    for th in ("orange", "aurora", "green", "synth", "light"):
        add(f"cards-now-{th}.svg", cards_now(THEMES[th]))
        add(f"marquee-{th}.svg", marquee(THEMES[th]))
        add(f"divider-ecg-{th}.svg", divider_ecg(THEMES[th]))
        add(f"divider-pulse-{th}.svg", divider_pulse(THEMES[th]))
        add(f"divider-wave-{th}.svg", divider_wave(THEMES[th]))
        add(f"footer-wave-{th}.svg", footer_wave(THEMES[th]))
        for i, (n, tag) in enumerate(PROJECTS):
            add(f"cards/{n}-{th}.svg", project_card(THEMES[th], i, n, tag))
    for th in MIX_THEMES:
        add(f"mix-banner-{th}.svg", banner_synth(THEMES[th]))
        add(f"mix-orbit-{th}.svg", orbit(THEMES[th]))
        add(f"mix-radar-{th}.svg", radar(THEMES[th]))
        add(f"mix-helix-{th}.svg", strip_helix(THEMES[th]))
        add(f"mix-flame-{th}.svg", strip_flame(THEMES[th]))
    # one svg per component that crossfades through every MIX theme (README uses these)
    each = lambda fn: [fn(THEMES[t]) for t in MIX_THEMES]
    add("cyc-banner.svg", cycle_svg(each(banner_synth), "Shreeram"))
    add("cyc-cards-now.svg", cycle_svg(each(cards_now), "now, learning, collaborate, ask me about"))
    add("cyc-helix.svg", cycle_svg(each(strip_helix), "dna helix"))
    add("cyc-radar.svg", cycle_svg(each(radar), "focus map"))
    add("cyc-orbit.svg", cycle_svg(each(orbit), "skills orbit"))
    add("cyc-flame.svg", cycle_svg(each(strip_flame), "flame graph"))
    add("cyc-marquee.svg", cycle_svg(each(marquee), "utilities and topics"))
    add("cyc-footer.svg", cycle_svg(each(footer_wave), "footer wave"))
    for i, (n, tag) in enumerate(PROJECTS):
        add(f"cards/cyc-{n}.svg", cycle_svg([project_card(THEMES[t], i, n, tag) for t in MIX_THEMES], n))
    print(f"wrote {len(made)} svg files to {OUT}")


if __name__ == "__main__":
    main()
