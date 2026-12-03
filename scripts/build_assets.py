"""Genera los SVG estaticos del perfil: header, separadores, tarjetas de proyecto y botones.

Uso: python scripts/build_assets.py
"""

import math
import random
from pathlib import Path

from svgkit import (ACCENT, BG, BG_DEEP, MUTED, PHOSPHOR, SUN, TEXT, esc, fonts_css,
                    glow_filter, scanlines_defs, svg_doc, window_defs, window_frame, wrap)

OUT = Path(__file__).resolve().parent.parent / "assets"


def write(name, content):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"ok  {path.relative_to(OUT.parent)}  ({len(content) // 1024} KB)")


# ---------------------------------------------------------------- header
def header():
    W, H, HZ, CX = 1200, 400, 290, 600
    title = "CARLOS ANDRÉS SPAGNOLO"
    sub = "> Senior Frontend Developer"
    small = ["C.A.S// OS", "SISTEMA EN LÍNEA", "TUCUMÁN, AR", "v2026"]

    rnd = random.Random(7)
    stars = "".join(
        f'<circle cx="{rnd.uniform(10, W - 10):.0f}" cy="{rnd.uniform(10, HZ - 40):.0f}" '
        f'r="{rnd.choice([0.8, 1, 1.3])}" fill="#fff" class="tw" '
        f'style="animation-delay:{rnd.uniform(0, 4):.1f}s"/>'
        for _ in range(70)
    )

    # Grilla en perspectiva: lineas horizontales que avanzan hacia el espectador
    F, dz, dur = 110, 2.0, 1.4
    hlines = []
    for k in range(22):
        z0 = 2.4 + k * dz
        ys = [HZ + F / (z0 - dz * t / 10) * 1.0 for t in range(11)]
        vals = ";".join(f"{min(y, H + 5):.1f}" for y in ys)
        hlines.append(
            f'<line x1="0" x2="{W}" y1="0" y2="0">'
            f'<animate attributeName="y1" values="{vals}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="{vals}" dur="{dur}s" repeatCount="indefinite"/></line>'
        )
    vlines = "".join(
        f'<line x1="{CX + i * 6}" y1="{HZ}" x2="{CX + i * 150}" y2="{H + 40}"/>' for i in range(-16, 17)
    )

    sun_r, sun_cy = 100, HZ - 15
    bands = "".join(
        f'<rect x="{CX - 120}" y="{sun_cy - 8 + i * 17}" width="240" height="{3 + i * 1.6:.1f}" fill="#000"/>'
        for i in range(8)
    )

    defs = f"""
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{BG_DEEP}"/><stop offset="0.55" stop-color="{BG}"/>
  <stop offset="1" stop-color="#3a0b4a"/></linearGradient>
<linearGradient id="sun" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{SUN}"/><stop offset="0.55" stop-color="#ff6c3a"/>
  <stop offset="1" stop-color="{ACCENT}"/></linearGradient>
<linearGradient id="chrome" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#ffffff"/><stop offset="0.45" stop-color="{PHOSPHOR}"/>
  <stop offset="0.52" stop-color="#1b6f9a"/><stop offset="1" stop-color="{ACCENT}"/></linearGradient>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.25" stop-color="#fff" stop-opacity="0.5"/>
  <stop offset="1" stop-color="#fff"/></linearGradient>
<radialGradient id="vig" cx="0.5" cy="0.5" r="0.75">
  <stop offset="0.6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.65"/></radialGradient>
<mask id="sunmask"><rect width="{W}" height="{H}" fill="#fff"/>{bands}<rect y="{HZ}" width="{W}" height="{H}" fill="#000"/></mask>
<mask id="groundmask"><rect y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#fade)"/></mask>
{glow_filter("glow", 4)}{glow_filter("glow2", 10)}{scanlines_defs()}"""

    css = fonts_css("".join([sub, "_", *small]), title) + f"""
.tw{{animation:tw 3s ease-in-out infinite}}
@keyframes tw{{50%{{opacity:.15}}}}
.flick{{animation:flick 6s infinite}}
@keyframes flick{{0%,100%{{opacity:1}}92%{{opacity:1}}93%{{opacity:.6}}94%{{opacity:1}}96%{{opacity:.75}}97%{{opacity:1}}}}"""

    typed = esc(sub)

    body = f"""
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<g>{stars}</g>
<g filter="url(#glow2)" opacity="0.55"><circle cx="{CX}" cy="{sun_cy}" r="{sun_r}" fill="url(#sun)" mask="url(#sunmask)"/></g>
<circle cx="{CX}" cy="{sun_cy}" r="{sun_r}" fill="url(#sun)" mask="url(#sunmask)"/>
<rect y="{HZ}" width="{W}" height="{H - HZ}" fill="{BG_DEEP}"/>
<g mask="url(#groundmask)" stroke="{PHOSPHOR}" stroke-width="1.6" filter="url(#glow)" opacity="0.9">{vlines}{"".join(hlines)}</g>
<line x1="0" x2="{W}" y1="{HZ}" y2="{HZ}" stroke="{ACCENT}" stroke-width="2" filter="url(#glow)"/>

<text x="40" y="46" class="vt" font-size="28" fill="{PHOSPHOR}">C.A.S// OS</text>
<g class="vt" font-size="22" fill="{TEXT}" opacity="0.85">
  <circle cx="{W - 222}" cy="40" r="6" fill="#39ff6a" filter="url(#glow)" class="blink"/>
  <text x="{W - 208}" y="46">SISTEMA EN LÍNEA</text>
  <text x="40" y="{H - 22}" fill="{MUTED}">TUCUMÁN, AR</text>
  <text x="{W - 40}" y="{H - 22}" text-anchor="end" fill="{MUTED}">v2026</text>
</g>

<g class="flick">
  <text x="{CX}" y="112" text-anchor="middle" class="orb" font-size="58" letter-spacing="3" fill="none" stroke="{ACCENT}" stroke-width="6" opacity="0.55" filter="url(#glow2)">{esc(title)}</text>
  <text x="{CX}" y="112" text-anchor="middle" class="orb" font-size="58" letter-spacing="3" fill="url(#chrome)" stroke="#fff" stroke-width="0.6">{esc(title)}</text>
</g>
<text x="{CX}" y="162" text-anchor="middle" class="vt" font-size="34" fill="{PHOSPHOR}" filter="url(#glow)">{typed}<tspan class="blink">_</tspan></text>

<rect width="{W}" height="{H}" fill="url(#scan)"/>
<rect width="{W}" height="{H}" fill="url(#vig)"/>"""
    write("header.svg", svg_doc(W, H, defs, body, css, "Carlos Andrés Spagnolo, Senior Frontend Developer"))


# ---------------------------------------------------------------- separadores de seccion
SECTIONS = [
    ("01", "sobre-mi", "Sobre mí"),
    ("02", "stack", "Stack"),
    ("03", "proyectos", "Proyectos destacados"),
    ("04", "actividad", "Actividad en GitHub"),
    ("05", "contacto", "Contacto"),
]


def sections():
    W, H = 1200, 64
    for num, slug, label in SECTIONS:
        prompt = f"// {num}"
        path = f"~/{slug}"
        right = label.upper()
        css = fonts_css(prompt + path + right + "$_")
        defs = (
            f'<linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{ACCENT}"/>'
            f'<stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></linearGradient>' + glow_filter("g", 3)
        )
        body = f"""
<text x="0" y="40" class="vt" font-size="36" filter="url(#g)"><tspan fill="{ACCENT}">{prompt}</tspan><tspan fill="{PHOSPHOR}" dx="14">{path}</tspan><tspan fill="{PHOSPHOR}" class="blink" dx="6">_</tspan></text>
<text x="{W}" y="40" text-anchor="end" class="vt" font-size="24" fill="{MUTED}" letter-spacing="2">{esc(right)}</text>
<rect x="0" y="54" width="{W}" height="2" fill="url(#ln)" filter="url(#g)"/>"""
        write(f"sections/{num}-{slug}.svg", svg_doc(W, H, defs, body, css, f"{num} {label}"))


# ---------------------------------------------------------------- tarjetas de proyecto
PROJECTS = [
    ("termometro-urbano", "TERMOMETRO-URBANO.EXE", "2026",
     "Mapa de calor 3D del Gran San Miguel de Tucumán: cuánto se calienta el suelo de cada barrio, medido con 13 veranos de imágenes satelitales Landsat.",
     ["Next.js", "TypeScript", "deck.gl", "MapLibre", "Python"], "demo"),
    ("trazobit", "TRAZOBIT.EXE", "2025",
     "Firmá documentos PDF directamente en el navegador. Sin registro y sin guardar nada en servidores, con historial local en IndexedDB.",
     ["Next.js", "TypeScript", "Tailwind", "shadcn/ui", "pdf-lib"], "demo"),
    ("philco-lamp-controller", "PHILCO-LAMP.EXE", "2026",
     "PWA que controla una lámpara Philco Smart Color por Bluetooth (Telink BLE Mesh), en reemplazo de la app oficial discontinuada.",
     ["JavaScript", "Web Bluetooth", "PWA"], "demo"),
    ("control-my-stick", "CONTROL-MI-STICK.EXE", "2026",
     "App Android que convierte el teléfono en un control remoto Bluetooth (HID) para Xiaomi Mi TV Stick y Android TV.",
     ["Kotlin", "Jetpack Compose", "Bluetooth HID"], "código"),
    ("sombrias-creaciones", "SOMBRIAS.EXE", "2024",
     "Probate disfraces de Halloween con IA. Proyecto para la hackathon de Cloudinary y midudev.",
     ["Next.js", "TypeScript", "Tailwind", "Cloudinary AI"], "demo"),
    ("helmsman-task", "HELMSMAN-TASK.EXE", "2024",
     "Tablero kanban estilo Jira para gestionar proyectos y tareas, con persistencia en localStorage.",
     ["Next.js", "TypeScript", "Tailwind"], "demo"),
]


def cards():
    W, H = 600, 300
    for i, (slug, title, year, desc, stack, kind) in enumerate(PROJECTS):
        color = PHOSPHOR if i % 2 == 0 else ACCENT
        other = ACCENT if color == PHOSPHOR else PHOSPHOR
        lines = wrap(desc, 50)
        cta = "> abrir demo" if kind == "demo" else "> ver código"
        all_text = title + year + desc + "".join(stack) + cta + "[]_"
        css = fonts_css(all_text)
        defs = window_defs("c", color)

        desc_svg = "".join(
            f'<text x="34" y="{122 + j * 28}" class="vt" font-size="25" fill="{TEXT}">{esc(l)}</text>'
            for j, l in enumerate(lines[:4])
        )
        tags, tx = [], 34
        for tag in stack:
            tw = len(tag) * 9.2 + 18
            tags.append(
                f'<rect x="{tx}" y="226" width="{tw:.0f}" height="28" rx="4" fill="none" stroke="{other}" stroke-opacity="0.8"/>'
                f'<text x="{tx + tw / 2:.0f}" y="246" text-anchor="middle" class="vt" font-size="21" fill="{other}">{esc(tag)}</text>'
            )
            tx += tw + 7

        body = f"""
{window_frame(8, 8, W - 16, H - 16, title, color, "c")}
<text x="34" y="84" class="vt" font-size="24" fill="{other}">[{year}]</text>
{desc_svg}
{"".join(tags)}
<text x="{W - 34}" y="84" text-anchor="end" class="vt" font-size="24" fill="{color}">{esc(cta)}<tspan class="blink">_</tspan></text>"""
        write(f"projects/{slug}.svg", svg_doc(W, H, defs, body, css, f"{title}: {desc}"))


# ---------------------------------------------------------------- botones de contacto
BUTTONS = [
    ("linkedin", "LINKEDIN", PHOSPHOR),
    ("email", "EMAIL", ACCENT),
    ("portfolio", "PORTFOLIO", SUN),
    ("cv", "DESCARGAR CV", PHOSPHOR),
]


def buttons():
    W, H = 260, 64
    for slug, label, color in BUTTONS:
        text = f"[ {label} ]"
        css = fonts_css(text)
        defs = glow_filter("g", 3)
        body = f"""
<rect x="6" y="6" width="{W - 12}" height="{H - 12}" rx="6" fill="{BG}" stroke="{color}" stroke-width="2" filter="url(#g)"/>
<text x="{W / 2}" y="{H / 2 + 9}" text-anchor="middle" class="vt" font-size="30" fill="{color}">{esc(text)}</text>"""
        write(f"buttons/{slug}.svg", svg_doc(W, H, defs, body, css, label))


# ---------------------------------------------------------------- footer
def footer():
    W, H, HZ, CX = 1200, 120, 0, 600
    msg = "fin de la transmisión. gracias por la visita"
    css = fonts_css(msg + "_")
    vlines = "".join(
        f'<line x1="{CX + i * 10}" y1="0" x2="{CX + i * 120}" y2="{H}"/>' for i in range(-14, 15)
    )
    hl = "".join(
        f'<line x1="0" x2="{W}" y1="{80 / (z * 0.6) :.1f}" y2="{80 / (z * 0.6):.1f}"/>'
        for z in [x / 4 for x in range(3, 30)]
    )
    defs = (
        glow_filter("g", 3)
        + f'<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/>'
        f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="m"><rect width="{W}" height="{H}" fill="url(#f)"/></mask>'
    )
    body = f"""
<g mask="url(#m)" stroke="{PHOSPHOR}" stroke-width="1.2" opacity="0.7" filter="url(#g)">{vlines}{hl}</g>
<line x1="0" x2="{W}" y1="1" y2="1" stroke="{ACCENT}" stroke-width="2" filter="url(#g)"/>
<rect x="{CX - 300}" y="34" width="600" height="44" fill="{BG_DEEP}" opacity="0.85"/>
<text x="{CX}" y="64" text-anchor="middle" class="vt" font-size="28" fill="{TEXT}">{esc(msg)}<tspan class="blink" fill="{PHOSPHOR}">_</tspan></text>"""
    write("footer.svg", svg_doc(W, H, defs, body, css, "Fin de la transmisión"))


if __name__ == "__main__":
    header()
    sections()
    cards()
    buttons()
    footer()
