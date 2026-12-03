"""Utilidades compartidas para generar los SVG del perfil (estetica SPAGNOLO//OS)."""

import base64
import re
import urllib.parse
import urllib.request
from xml.sax.saxutils import escape

# Paleta del portfolio (carlos-spagnolo.vercel.app, tema por defecto)
PHOSPHOR = "#00ffff"
ACCENT = "#ff00ff"
SUN = "#ffd319"
BG = "#0d0c1d"
BG_DEEP = "#07060f"
TEXT = "#e0e0ff"
MUTED = "#8a88b8"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"


def esc(text):
    return escape(str(text))


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def font_face(family, weight, text):
    """Descarga de Google Fonts solo los glifos usados y devuelve un @font-face embebido."""
    chars = "".join(sorted(set(text + " ")))
    query = urllib.parse.urlencode({"family": f"{family}:wght@{weight}", "text": chars})
    css = _get(f"https://fonts.googleapis.com/css2?{query}").decode("utf-8")
    url = re.search(r"url\((https://[^)]+)\)", css).group(1)
    data = _get(url)
    fmt, mime = ("woff2", "font/woff2") if data[:4] == b"wOF2" else ("truetype", "font/ttf")
    b64 = base64.b64encode(data).decode("ascii")
    return (
        f"@font-face{{font-family:'{family}';font-weight:{weight};"
        f"src:url(data:{mime};base64,{b64}) format('{fmt}');}}"
    )


def fonts_css(vt323_text="", orbitron_text=""):
    parts = []
    if vt323_text:
        parts.append(font_face("VT323", 400, vt323_text))
    if orbitron_text:
        parts.append(font_face("Orbitron", 900, orbitron_text))
    return "".join(parts)


def scanlines_defs(pid="scan"):
    return (
        f'<pattern id="{pid}" width="4" height="4" patternUnits="userSpaceOnUse">'
        f'<rect width="4" height="2" fill="#000" opacity="0.22"/></pattern>'
    )


def glow_filter(fid="glow", std=3):
    return (
        f'<filter id="{fid}" x="-50%" y="-50%" width="200%" height="200%">'
        f'<feGaussianBlur stdDeviation="{std}" result="b"/>'
        f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )


def window_frame(x, y, w, h, title, color=PHOSPHOR, uid="w"):
    """Ventana estilo SPAGNOLO//OS con barra de titulo y controles."""
    bar = 38
    cx = x + w - 24
    return f"""
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{BG}" stroke="{color}" stroke-width="1.5" filter="url(#glow-{uid})" opacity="0.95"/>
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{BG}" stroke="{color}" stroke-width="1.5"/>
<path d="M{x} {y + 10} a10 10 0 0 1 10 -10 h{w - 20} a10 10 0 0 1 10 10 v{bar - 10} h-{w} z" fill="{BG_DEEP}"/>
<line x1="{x}" y1="{y + bar}" x2="{x + w}" y2="{y + bar}" stroke="url(#bar-{uid})" stroke-width="2"/>
<text x="{x + 18}" y="{y + 26}" class="vt" font-size="24" fill="{color}">{esc(title)}</text>
<g stroke="{MUTED}" stroke-width="2" fill="none">
  <line x1="{cx - 62}" y1="{y + 24}" x2="{cx - 50}" y2="{y + 24}"/>
  <rect x="{cx - 36}" y="{y + 13}" width="11" height="11"/>
  <path d="M{cx - 6} {y + 13} l11 11 M{cx + 5} {y + 13} l-11 11"/>
</g>"""


def window_defs(uid, color=PHOSPHOR):
    return (
        glow_filter(f"glow-{uid}", 4)
        + f'<linearGradient id="bar-{uid}" x1="0" x2="1"><stop offset="0" stop-color="{color}"/>'
        f'<stop offset="1" stop-color="{ACCENT}"/></linearGradient>'
    )


def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for word in words:
        if len(cur) + len(word) + (1 if cur else 0) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}" if cur else word
    if cur:
        lines.append(cur)
    return lines


def svg_doc(w, h, defs, body, css, label):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
<title>{esc(label)}</title>
<defs>{defs}</defs>
<style>{css}
.vt{{font-family:'VT323',ui-monospace,Consolas,monospace}}
.orb{{font-family:'Orbitron','Segoe UI',sans-serif;font-weight:900}}
.blink{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
{body}
</svg>
"""
