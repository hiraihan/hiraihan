"""Draws banner-{light,dark}.svg and stack-{light,dark}.svg into assets/.

GitHub shows SVG files without web fonts, so all text is turned into outlines. Fonts, logos and the wolf come from the
portfolio, whose path is the only argument:

    pip install fonttools brotli uharfbuzz
    python build.py ../portfolio
"""
import io
import re
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

SITE = Path(sys.argv[1])
OUT = Path(__file__).parent / "assets"
FONTS = SITE / "node_modules"
SERIF, SANS = "@fontsource-variable/newsreader/files/newsreader-latin-opsz-", "@fontsource/ibm-plex-sans/files/ibm-plex-sans-latin-"


class Face:
    def __init__(self, file, **axes):
        font = TTFont(FONTS / f"{file}.woff2")
        font.flavor = None
        raw = io.BytesIO()
        font.save(raw)
        self.font = hb.Font(hb.Face(raw.getvalue()))
        self.font.set_variations(axes)
        self.names, self.em = font.getGlyphOrder(), font["head"].unitsPerEm
        self.glyphs = font.getGlyphSet(location=axes)

    def set(self, text, x, y, size, spacing=0.0):
        """Outline of `text` with its baseline at (x, y), and where it ends."""
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(self.font, buffer)
        k, pen = size / self.em, SVGPathPen(self.glyphs, lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for info, at in zip(buffer.glyph_infos, buffer.glyph_positions):
            self.glyphs[self.names[info.codepoint]].draw(TransformPen(pen, (k, 0, 0, -k, x + at.x_offset * k, y - at.y_offset * k)))
            x += at.x_advance * k + spacing * size
        return pen.getCommands(), x


roman, italic = Face(SERIF + "normal", opsz=56, wght=400), Face(SERIF + "italic", opsz=56, wght=400)
bold, medium = Face(SANS + "700-normal"), Face(SANS + "500-normal")
wolf = re.search(r"'(M209\.7 [^']+)'", (SITE / "src/components/WolfMark.tsx").read_text())[1]
eye = re.search(r'<path d="(M167\.6 [^"]+)"', (SITE / "src/components/Splash.astro").read_text())[1]

PAPER, INK, GREEN = "#f6f3ec", "#1a1916", "#234e3c"
THEMES = {
    "light": dict(sheet=PAPER, text=INK, muted="#5c584f", accent=GREEN, line="#d5d1c7", tile="#fdfbf6"),
    "dark": dict(sheet=INK, text=PAPER, muted="#b9b3a6", accent="#a3d9b1", line="#3b3933", tile="#24221e"),
}


def cut(x, y, w, h, c):
    return f"M{x} {y}H{x + w - c}L{x + w} {y + c}V{y + h}H{x}Z"


def banner(sheet, text, muted, accent, line, **_):
    W, H, BAR, X, SIZE, LEAD = 1200, 420, 64, 56, 58, 62
    words = ["calm", "clear", "solid", "light"]
    start = roman.set("Building ", X, 0, SIZE, -.02)[1]
    slot = max(roman.set(w, 0, 0, SIZE, -.02)[1] for w in words)
    y = 160
    lines = [
        (text, roman.set("Building ", X, y, SIZE, -.02)[0]),
        (text, roman.set("software", start + slot + SIZE * .22, y, SIZE, -.02)[0]),
        (text, roman.set("systems and interfaces", X, y + LEAD, SIZE, -.02)[0]),
        (accent, italic.set("from backend kernels", X, y + 2 * LEAD, SIZE, -.02)[0]),
        (accent, italic.set("to spatial craft.", X, y + 3 * LEAD, SIZE, -.02)[0]),
    ]
    swap = "".join(
        f'<path class="word" style="animation-delay:{i * 3 - 12.4:g}s"{"" if i == 0 else " opacity=\"0\""} d="{roman.set(w, start, y, SIZE, -.02)[0]}"/>'
        for i, w in enumerate(words)
    )
    name, end = bold.set("MUHAMMAD RAIHAN", X, 40, 21, .05)
    role = medium.set("SRE · Full-stack & Creative Developer", end + 72, 39.5, 18)[0]
    town_width = bold.set("YOGYAKARTA", 0, 0, 18, .06)[1]
    town = bold.set("YOGYAKARTA", 1068 - town_width / 2, 39, 18, .06)[0]
    ticks = "".join(f'<path d="M0 {-150 if i % 5 else -141}V-164" transform="rotate({i * 6})"/>' for i in range(60))
    guides = "".join(f"M{x} {BAR}V{H}" for x in (300, 600, 900))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">Muhammad Raihan, SRE, full-stack and creative developer in Yogyakarta. Building calm software systems and interfaces, from backend kernels to spatial craft.</title>
<style>
.word{{animation:word 12s cubic-bezier(.22,1,.36,1) infinite}}
.orbit{{animation:orbit 24s linear infinite}}
.eye{{animation:blink 6s linear infinite;transform-box:fill-box;transform-origin:center}}
@keyframes word{{0%{{transform:translateY({LEAD}px);opacity:0}}4%,25%{{transform:none;opacity:1}}29%,to{{transform:translateY(-{LEAD}px);opacity:0}}}}
@keyframes orbit{{to{{transform:rotate(360deg)}}}}
@keyframes blink{{0%,94%,to{{transform:none}}97%{{transform:scaleY(.08)}}}}
@media (prefers-reduced-motion:reduce){{.word,.orbit,.eye{{animation:none}}}}
</style>
<clipPath id="sheet"><path d="{cut(0, 0, W, H, 34)}"/></clipPath>
<clipPath id="slot"><path d="M0 {y - 47}H{W}V{y + 15}H0Z"/></clipPath>
<g clip-path="url(#sheet)">
<path fill="{sheet}" d="M0 0H{W}V{H}H0Z"/>
<path stroke="{line}" opacity=".5" d="{guides}"/>
<path fill="{text}" d="M0 0H{W}V{BAR}H0Z"/>
<path fill="{GREEN}" d="M952 0H{W}V{BAR}H936Z"/>
<path fill="{sheet}" d="{name}"/>
<path fill="{sheet}" opacity=".72" d="{role}"/>
<path fill="{PAPER}" d="{town}"/>
{"".join(f'<path fill="{fill}" d="{d}"/>' for fill, d in lines)}
<g fill="{text}" clip-path="url(#slot)">{swap}</g>
<g transform="translate(968 242)">
<g stroke="{muted}" stroke-width="2" opacity=".75">{ticks}</g>
<circle r="126" fill="none" stroke="{line}"/>
<g class="orbit"><path fill="none" stroke="{accent}" stroke-width="2" d="M-109.1 -63A126 126 0 0 1 0 -126"/><path fill="{accent}" d="M-6 -132H6V-120H-6Z"/></g>
<g transform="scale(.375) translate(-256 -256)"><path fill="{text}" fill-rule="evenodd" d="{wolf}"/><path class="eye" fill="{accent}" d="{eye}"/></g>
</g>
</g>
</svg>
'''


def luminance(color):
    parts = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in parts)
    return .2126 * r + .7152 * g + .0722 * b


def contrast(a, b):
    lo, hi = sorted((luminance(a), luminance(b)))
    return (hi + .05) / (lo + .05)


STACK = {
    "rust": "Rust", "go": "Go", "python": "Python", "typescript": "TypeScript", "react": "React", "nextdotjs": "Next.js", "vuedotjs": "Vue",
    "astro": "Astro", "postgresql": "PostgreSQL", "docker": "Docker", "linux": "Linux", "threedotjs": "Three.js", "blender": "Blender", "luau": "Luau",
}
sprite = (SITE / "public/stack-logos.svg").read_text()
brands = dict(re.findall(r"(\w+): '(#\w{6})'", (SITE / "src/data/stackLogos.ts").read_text()))


def stack(text, line, tile, **_):
    W, H, GAP, ROW = 162, 62, 11, 7
    tiles = []
    for i, (key, label) in enumerate(STACK.items()):
        x, y = i % ROW * (W + GAP), i // ROW * (H + GAP)
        logo = re.search(rf'<symbol id="{key}" viewBox="0 0 24 24">(.*?)</symbol>', sprite, re.S)[1]
        fill = brands[key] if contrast(brands[key], tile) >= 2 else text
        tiles.append(
            f'<path fill="{tile}" stroke="{line}" d="{cut(x + .5, y + .5, W - 1, H - 1, 10)}"/>'
            f'<g fill="{fill}" transform="translate({x + 15} {y + 18}) scale(1.0833)">{logo}</g>'
            f'<path fill="{text}" d="{medium.set(label, x + 52, y + 37.5, 18.5)[0]}"/>'
        )
    credit = re.search(r"<!--.*?-->", sprite, re.S)[0]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {2 * H + GAP}" role="img" aria-labelledby="t">
{credit}
<title id="t">{", ".join(STACK.values())}</title>
{"".join(tiles)}
</svg>
'''


for theme, colors in THEMES.items():
    (OUT / f"banner-{theme}.svg").write_text(banner(**colors))
    (OUT / f"stack-{theme}.svg").write_text(stack(**colors))
