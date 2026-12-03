#!/usr/bin/env python3
"""Build gallery.html from the NN-*.md variants in this folder.

Usage:  python3 build_gallery.py      (writes gallery.html next to this file)
Requires: markdown-it-py   (pip install markdown-it-py)
Mermaid diagrams load from a CDN; if it is unreachable the diagram source is shown.
"""
import html
import json
import re
import re
from pathlib import Path

from markdown_it import MarkdownIt

HERE = Path(__file__).parent

META = {
    "01": ("Aurora hero", "Gradient banner, 4 status cards, scrolling topics, custom project cards.", "Vibrant"),
    "02": ("Terminal + accordions", "Typing terminal; everything folds open on click.", "Interactive"),
    "03": ("P2P network", "Nodes and packets moving over a mesh.", "Thematic"),
    "04": ("Flame graph", "Live flame-graph banner with a sampling sweep.", "SRE"),
    "05": ("Genome helix", "Animated DNA double helix.", "Thematic"),
    "06": ("Orbit skills", "Skills orbiting a core; two-column about.", "Visual"),
    "07": ("Minimal shimmer", "One banner, restrained text. Fast and elegant.", "Minimal"),
    "08": ("Heartbeat", "ECG dividers between sections.", "SRE"),
    "09": ("Bento", "Tile grid mixing text, radar, orbit, ticker.", "Modern"),
    "10": ("Adaptive light/dark", "Every image has a light twin (follows OS theme).", "Polished"),
    "11": ("Green console", "Hacker/SRE console and a live status board.", "Techy"),
    "12": ("Interactive", "Jump links, accordions, mindmap, say-hi link.", "Interactive"),
    "13": ("Mindmap", "Mermaid mindmap and idea-to-tool flow.", "Outline"),
    "14": ("Synthwave", "Neon sunset with a moving grid.", "Playful"),
    "15": ("Editorial mono", "Black and white, typographic, no cards.", "Elegant"),
    "16": ("Status page", "Reads like a service status page.", "SRE"),
    "17": ("MIX - morning (orange)", "Synthwave + helix + bento + orbit + flame. Morning theme.", "Mix"),
    "18": ("MIX - afternoon (aurora)", "Same layout, afternoon theme.", "Mix"),
    "19": ("MIX - evening (synth)", "Same layout, evening theme.", "Mix"),
    "20": ("MIX - night (green)", "Same layout, night theme.", "Mix"),
    "21": ("AUTO-CYCLE (no deps)", "Pure SVG: themes crossfade by themselves every 12s. No JS, no Action.", "Zero-dep"),
}


def make_md() -> MarkdownIt:
    md = MarkdownIt("commonmark", {"html": True, "linkify": False}).enable(["table", "strikethrough"])
    default_fence = md.renderer.rules["fence"]

    def fence(tokens, idx, options, env):
        tok = tokens[idx]
        if tok.info.strip() == "mermaid":
            return '<pre class="mermaid">%s</pre>\n' % html.escape(tok.content)
        return default_fence(tokens, idx, options, env)

    md.renderer.rules["fence"] = fence
    return md


def main() -> None:
    md = make_md()
    variants = []
    for path in sorted(HERE.glob("[0-9][0-9]-*.md")):
        num = path.name[:2]
        raw = path.read_text(encoding="utf-8")
        title, blurb, tag = META.get(num, (path.stem, "", ""))
        variants.append(
            {
                "id": num,
                "file": path.name,
                "title": title,
                "blurb": blurb,
                "tag": tag,
                "html": re.sub(r'(src|srcset)="assets/', r'\1="../assets/', md.render(raw)),
                "raw": raw,
            }
        )
    if not variants:
        raise SystemExit("no NN-*.md files found")

    data = json.dumps(variants).replace("</", "<\\/")  # keep </script> safe
    out = TEMPLATE.replace("/*__DATA__*/[]", data)
    (HERE / "gallery.html").write_text(out, encoding="utf-8")
    print("wrote gallery.html with %d variants" % len(variants))


TEMPLATE = r"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Profile README gallery v2 - iamshreeram</title>
<style>
:root{--bg:#0d1117;--panel:#161b22;--border:#30363d;--fg:#e6edf3;--muted:#8b949e;--accent:#e56e39;--link:#58a6ff;--code:#161b22;--tbl:#161b22}
[data-theme=light]{--bg:#f6f8fa;--panel:#ffffff;--border:#d0d7de;--fg:#1f2328;--muted:#656d76;--accent:#c2410c;--link:#0969da;--code:#f6f8fa;--tbl:#f6f8fa}
*{box-sizing:border-box}
html,body{margin:0;height:100%}
body{background:var(--bg);color:var(--fg);font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;display:flex;flex-direction:column}
header{display:flex;align-items:center;gap:16px;padding:12px 20px;border-bottom:1px solid var(--border);background:var(--panel)}
header h1{font-size:16px;margin:0;font-weight:600}
header h1 span{color:var(--accent)}
header .sp{flex:1}
button,.btn{background:var(--bg);color:var(--fg);border:1px solid var(--border);border-radius:6px;padding:5px 12px;font:inherit;cursor:pointer}
button:hover{border-color:var(--accent)}
button.on{background:var(--accent);color:#fff;border-color:var(--accent)}
.wrap{flex:1;display:flex;min-height:0}
nav{width:300px;flex:none;overflow:auto;border-right:1px solid var(--border);background:var(--panel);padding:10px}
nav a{display:block;padding:10px 12px;border-radius:8px;color:var(--fg);text-decoration:none;border:1px solid transparent;margin-bottom:4px}
nav a:hover{background:var(--bg)}
nav a.active{background:var(--bg);border-color:var(--accent)}
nav .n{color:var(--accent);font-weight:700;margin-right:6px}
nav .t{font-weight:600}
nav .tag{float:right;font-size:11px;color:var(--muted);border:1px solid var(--border);border-radius:999px;padding:0 8px}
nav .b{display:block;color:var(--muted);font-size:12px;margin-top:2px}
main{flex:1;overflow:auto;padding:24px}
.toolbar{max-width:1012px;margin:0 auto 12px;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.toolbar .name{font-weight:600}
.toolbar .file{color:var(--muted);font-family:ui-monospace,Menlo,monospace;font-size:12px}
.card{max-width:1012px;margin:0 auto;border:1px solid var(--border);border-radius:6px;background:var(--bg);overflow:hidden}
.card .bar{padding:10px 16px;border-bottom:1px solid var(--border);background:var(--panel);font-size:13px;display:flex;align-items:center;gap:8px;color:var(--muted)}
.card .bar b{color:var(--fg)}
.md{padding:32px 40px;word-wrap:break-word}
pre.raw{margin:0;padding:24px 28px;white-space:pre-wrap;word-break:break-word;font:12px/1.55 ui-monospace,Menlo,monospace;color:var(--fg)}
.hidden{display:none!important}
/* GitHub-like markdown */
.md h1,.md h2{border-bottom:1px solid var(--border);padding-bottom:.3em}
.md h1{font-size:2em}.md h2{font-size:1.5em}.md h3{font-size:1.25em}
.md h1,.md h2,.md h3,.md h4{margin:24px 0 16px;font-weight:600;line-height:1.25}
.md>*:first-child{margin-top:0}
.md p,.md ul,.md ol,.md table,.md pre,.md blockquote,.md details{margin:0 0 16px}
.md a{color:var(--link);text-decoration:none}.md a:hover{text-decoration:underline}
.md img{max-width:100%;vertical-align:middle}
.md code{background:var(--code);border:1px solid var(--border);border-radius:6px;padding:.1em .4em;font:85% ui-monospace,Menlo,monospace}
.md pre{background:var(--code);border:1px solid var(--border);border-radius:6px;padding:16px;overflow:auto;line-height:1.45}
.md pre code{background:none;border:0;padding:0;font-size:85%}
.md blockquote{margin-left:0;padding:0 1em;color:var(--muted);border-left:.25em solid var(--border)}
.md hr{border:0;border-top:1px solid var(--border);margin:24px 0}
.md table{border-collapse:collapse;display:block;max-width:100%;overflow:auto}
.md table:not([width]){width:max-content}
.md th,.md td{border:1px solid var(--border);padding:6px 13px}
.md tr:nth-child(2n){background:var(--tbl)}
.md details>summary{cursor:pointer}
.md details[open]>summary{margin-bottom:8px}
.md pre.mermaid{background:transparent;border:0;text-align:center}
.md td table,.md table table{display:table}
.md div[align=center],.md p[align=center]{text-align:center}
.md [align=right]{text-align:right}
/* gh-dark-mode-only / gh-light-mode-only fragments */
[data-theme=dark] .md img[src$="#gh-light-mode-only"]{display:none}
[data-theme=light] .md img[src$="#gh-dark-mode-only"]{display:none}
.note{max-width:1012px;margin:12px auto 0;color:var(--muted);font-size:12px}
@media(max-width:800px){.wrap{flex-direction:column}nav{width:100%;max-height:200px;border-right:0;border-bottom:1px solid var(--border)}.md{padding:20px}}
</style>
</head>
<body>
<header>
  <h1>README gallery v2 <span>/ iamshreeram</span></h1>
  <span class="sp"></span>
  <button id="prev" title="Previous (left arrow)">&larr; Prev</button>
  <button id="next" title="Next (right arrow)">Next &rarr;</button>
  <button id="theme" title="Toggle page theme">Light</button>
</header>
<div class="wrap">
  <nav id="nav"></nav>
  <main>
    <div class="toolbar">
      <span class="name" id="vname"></span><span class="file" id="vfile"></span>
      <span style="flex:1"></span>
      <button id="btnPreview" class="on">Preview</button>
      <button id="btnRaw">Markdown</button>
      <button id="btnCopy">Copy markdown</button>
    </div>
    <div class="card">
      <div class="bar"><b>iamshreeram</b> / <span>README.md</span></div>
      <div id="preview" class="md"></div>
      <pre id="raw" class="raw hidden"></pre>
    </div>
    <div class="note">
      Preview notes: all images are local SVGs from ../assets, so this works offline (Mermaid diagrams need internet).
      Pictures that use <code>prefers-color-scheme</code> follow your operating-system theme; the toggle above changes this page and the
      <code>#gh-dark-mode-only</code> / <code>#gh-light-mode-only</code> icons. Use arrow keys to move between variants.
    </div>
  </main>
</div>

<script type="module">
const V = /*__DATA__*/[];
const $ = (id) => document.getElementById(id);
let cur = 0, mermaidReady = null;

function loadMermaid() {
  if (mermaidReady) return mermaidReady;
  mermaidReady = import("https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs")
    .then((m) => m.default)
    .catch(() => null);
  return mermaidReady;
}

async function renderMermaid() {
  const nodes = $("preview").querySelectorAll("pre.mermaid");
  if (!nodes.length) return;
  const mermaid = await loadMermaid();
  if (!mermaid) return;  // CDN unreachable: diagram source stays visible
  const dark = document.documentElement.dataset.theme === "dark";
  mermaid.initialize({ startOnLoad: false, theme: dark ? "dark" : "default" });
  try { await mermaid.run({ nodes }); } catch (e) { /* leave source text */ }
}

function buildNav() {
  $("nav").innerHTML = V.map((v, i) =>
    `<a href="#${v.id}" data-i="${i}"><span class="tag">${v.tag}</span><span class="n">${v.id}</span><span class="t">${v.title}</span><span class="b">${v.blurb}</span></a>`
  ).join("");
}

function show(i, scroll = true) {
  cur = (i + V.length) % V.length;
  const v = V[cur];
  $("preview").innerHTML = v.html;
  $("raw").textContent = v.raw;
  $("vname").textContent = `${v.id} - ${v.title}`;
  $("vfile").textContent = v.file;
  document.querySelectorAll("nav a").forEach((a) => a.classList.toggle("active", +a.dataset.i === cur));
  if (location.hash !== "#" + v.id) history.replaceState(null, "", "#" + v.id);
  if (scroll) document.querySelector("main").scrollTo({ top: 0 });
  renderMermaid();
}

function setMode(raw) {
  $("preview").classList.toggle("hidden", raw);
  $("raw").classList.toggle("hidden", !raw);
  $("btnPreview").classList.toggle("on", !raw);
  $("btnRaw").classList.toggle("on", raw);
}

$("btnPreview").onclick = () => setMode(false);
$("btnRaw").onclick = () => setMode(true);
$("btnCopy").onclick = async () => {
  try { await navigator.clipboard.writeText(V[cur].raw); $("btnCopy").textContent = "Copied"; }
  catch { $("btnCopy").textContent = "Copy failed"; }
  setTimeout(() => ($("btnCopy").textContent = "Copy markdown"), 1500);
};
$("prev").onclick = () => show(cur - 1);
$("next").onclick = () => show(cur + 1);
$("theme").onclick = () => {
  const r = document.documentElement;
  const next = r.dataset.theme === "dark" ? "light" : "dark";
  r.dataset.theme = next;
  $("theme").textContent = next === "dark" ? "Light" : "Dark";
  renderMermaid();
  show(cur, false);
};
document.addEventListener("keydown", (e) => {
  if (e.key === "ArrowLeft") show(cur - 1);
  if (e.key === "ArrowRight") show(cur + 1);
});
window.addEventListener("hashchange", () => {
  const i = V.findIndex((v) => "#" + v.id === location.hash);
  if (i >= 0 && i !== cur) show(i);
});

buildNav();
const start = V.findIndex((v) => "#" + v.id === location.hash);
show(start >= 0 ? start : 0, false);
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
