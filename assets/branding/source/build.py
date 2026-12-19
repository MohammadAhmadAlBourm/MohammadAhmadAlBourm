"""Build the GitHub profile artwork from the Mohammad Al Bourm brand kit.

    pip install fonttools uharfbuzz
    python assets/branding/source/build.py "<path to Mohammad-Al-Bourm-Brand-Kit>"

The kit is only read. Logos and icons are copied unchanged; the
banner, philosophy panel, badges and buttons are composed here. All type is
converted to outlines because GitHub does not load fonts inside SVG images.
"""
import re
import shutil
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

if len(sys.argv) != 2:
    sys.exit(__doc__)
KIT = Path(sys.argv[1])
OUT = Path(__file__).resolve().parents[1]

# 04-Color-System/Tokens/tokens.json
MIDNIGHT, TIDE, HAZE, WHITE = "#0B1F3A", "#1C3D63", "#C9D4E0", "#FFFFFF"
COPPER_LIGHT = "#E08A4C"


# --- type -------------------------------------------------------------------

class Face:
    """One weight of a brand font that can be drawn as an SVG path."""

    def __init__(self, path, weight):
        font = TTFont(KIT / "05-Typography/Fonts" / path)
        axes = {a.axisTag: a.defaultValue for a in font["fvar"].axes}
        self.tt = instantiateVariableFont(font, {**axes, "wght": weight})
        self.glyphs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.upem = self.tt["head"].unitsPerEm
        self.cap = self.tt["OS/2"].sCapHeight / self.upem
        tmp = OUT / "source/.face.ttf"
        self.tt.save(tmp)
        self.hb = hb.Font(hb.Face(tmp.read_bytes()))
        tmp.unlink()

    def draw(self, text, x, y, size, tracking=0.0):
        """Return (path data, advance width) for text on baseline y."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {"kern": True, "liga": tracking == 0})
        scale, start = size / self.upem, x
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            at = (scale, 0, 0, -scale, x + pos.x_offset * scale, y - pos.y_offset * scale)
            self.glyphs[self.order[info.codepoint]].draw(TransformPen(pen, at))
            x += pos.x_advance * scale + tracking * size
        return pen.getCommands(), x - start - tracking * size


SORA = Face("Sora/Sora-VF.ttf", 600)
PLEX = Face("IBM-Plex-Sans/IBMPlexSans-VF.ttf", 400)
PLEX_SEMI = Face("IBM-Plex-Sans/IBMPlexSans-VF.ttf", 600)


def lines(face, rows, x, y, size, leading, fill, tracking=0.0):
    """Set rows of text as one path, first baseline at y."""
    d = "".join(face.draw(r, x, y + i * leading, size, tracking)[0] for i, r in enumerate(rows))
    return f'<path fill="{fill}" d="{d}"/>'


# --- brand parts ------------------------------------------------------------

def kit_svg(path):
    return (KIT / path).read_text(encoding="utf-8")


def place(path, box, x, y, height, drop_ground=False):
    """Nest an approved kit SVG, cropped to box, without redrawing it."""
    body = re.search(r"<svg[^>]*>(.*)</svg>", kit_svg(path), re.S).group(1)
    body = re.sub(r"<title.*?</title>", "", body, flags=re.S)
    body = re.sub(r' id="[^"]*"', "", body)
    if drop_ground:
        body = re.sub(r"^\s*<rect[^>]*/>", "", body)
    _, _, w, h = box
    return (f'<svg x="{x}" y="{y}" width="{w * height / h:.2f}" height="{height}" '
            f'viewBox="{" ".join(map(str, box))}">{body}</svg>')


def wedge(cx, y, width, fill=COPPER_LIGHT):
    """The keystone wedge: 1 wide, 0.68 high, 0.22 at the foot, point down."""
    a, b, h = width / 2, width * 0.11, width * 0.68
    return f'<path fill="{fill}" d="M{cx-a:g} {y:g}H{cx+a:g}L{cx+b:.2f} {y+h:.2f}H{cx-b:.2f}Z"/>'


def write(name, w, h, title, body):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w:g}" '
        f'height="{h:g}" role="img"><title>{title}</title>{body}</svg>\n',
        encoding="utf-8", newline="\n")


LOGO = "03-Selected-Logo/Primary-Logo/SVG/mab-primary-reversed.svg"
LOGO_BOX = (44, 36, 563, 184)          # trimmed to the M so it aligns with the text
ARCH = "06-Graphic-Elements/Illustrations/SVG/mab-illustration-layers-dark.svg"
ARCH_BOX = (120, 108, 1360, 814)       # trimmed to the drawing


# --- banner -----------------------------------------------------------------

def banner():
    title = "Mohammad Al Bourm. Engineering ideas. Architecting solutions."
    headline = ["Engineering ideas.", "Architecting solutions."]
    role = ["Senior Software Engineer | Software Architect"]

    w, h, m = 1280, 520, 56
    art_h = 300
    art_w = ARCH_BOX[2] * art_h / ARCH_BOX[3]
    art_x = w - m - art_w
    write("banner/banner.svg", w, h, title, "".join([
        f'<rect width="{w}" height="{h}" fill="{MIDNIGHT}"/>',
        wedge(art_x + art_w / 2, 0, 104),
        place(ARCH, ARCH_BOX, round(art_x, 2), h - m - art_h, art_h, drop_ground=True),
        place(LOGO, LOGO_BOX, m, 52, 90),
        lines(SORA, headline, m, 262, 54, 62, WHITE, -0.02),
        lines(PLEX_SEMI, role, m, 382, 27, 0, WHITE),
        lines(PLEX, ["Designing and building scalable .NET systems,",
                     "SaaS platforms, and enterprise APIs."], m, 430, 27, 37, HAZE),
    ]))

    w, h, m = 720, 1040, 48
    art_h = 320
    art_w = ARCH_BOX[2] * art_h / ARCH_BOX[3]
    write("banner/banner-mobile.svg", w, h, title, "".join([
        f'<rect width="{w}" height="{h}" fill="{MIDNIGHT}"/>',
        wedge(w - m - 45, 0, 90),
        place(ARCH, ARCH_BOX, round((w - art_w) / 2, 2), h - m - art_h, art_h, drop_ground=True),
        place(LOGO, LOGO_BOX, m, 52, 106),
        lines(SORA, headline, m, 272, 54, 64, WHITE, -0.02),
        lines(PLEX_SEMI, ["Senior Software Engineer", "Software Architect"], m, 410, 34, 44, WHITE),
        lines(PLEX, ["Designing and building scalable", ".NET systems, SaaS platforms,",
                     "and enterprise APIs."], m, 520, 34, 46, HAZE),
    ]))


# --- philosophy -------------------------------------------------------------

PRINCIPLES = [                         # rows break only in the mobile panel
    ("Clarity over cleverness", ["Code is read more than", "it is written."]),
    ("Boundaries matter", ["A clean seam beats", "a clever abstraction."]),
    ("Design for change", ["Requirements always shift.", "Leave room for it."]),
    ("Measure, then optimize", ["Performance work without", "numbers is guessing."]),
    ("Document the why", ["The what is in the code.", "The why is not."]),
]


def philosophy():
    title = "Engineering philosophy"

    def stones(x, right, y, step, head, body, wrap):
        out = []
        for i, (name, rows) in enumerate(PRINCIPLES):
            top = y + i * step
            if i:
                out.append(f'<path fill="{HAZE}" fill-opacity=".3" d="M{x} {top}H{right}V{top + 1.5}H{x}Z"/>')
            rows = rows if wrap else [" ".join(rows)]
            block = SORA.cap * head + body * (1.45 + 1.35 * (len(rows) - 1))
            base = top + (step - block) / 2 + SORA.cap * head
            out.append(wedge(x + 13, base - SORA.cap * head, 26))
            out.append(lines(SORA, [name], x + 48, base, head, 0, WHITE))
            out.append(lines(PLEX, rows, x + 48, base + body * 1.45, body, body * 1.35, HAZE))
        return "".join(out)

    w, h, m = 1280, 600, 56
    write("philosophy/philosophy.svg", w, h, title, "".join([
        f'<rect width="{w}" height="{h}" fill="{TIDE}"/>',
        lines(SORA, ["The best", "architecture is", "the one your", "team can still", "understand in", "two years."],
              m, 104, 54, 66, WHITE, -0.02),
        stones(590, w - m, 40, 104, 27, 25, wrap=False),
    ]))

    w, h, m = 720, 1260, 48
    write("philosophy/philosophy-mobile.svg", w, h, title, "".join([
        f'<rect width="{w}" height="{h}" fill="{TIDE}"/>',
        lines(SORA, ["The best architecture is", "the one your team can", "still understand in", "two years."],
              m, 100, 48, 60, WHITE, -0.02),
        stones(m, w - m, 320, 180, 34, 31, wrap=True),
    ]))


# --- badges and buttons -----------------------------------------------------

BADGES = {
    "csharp": "C#", "typescript": "TypeScript", "javascript": "JavaScript", "sql": "SQL",
    "dotnet": ".NET", "aspnet-core": "ASP.NET Core", "ef-core": "Entity Framework Core",
    "angular": "Angular", "rxjs": "RxJS",
    "sql-server": "SQL Server", "mysql": "MySQL", "postgresql": "PostgreSQL",
    "docker": "Docker", "git": "Git", "visual-studio": "Visual Studio",
    "postman": "Postman", "swagger": "Swagger",
}


def badges():
    h, gap, size, pad = 36, 5, 16, 16  # gap: clear space above each stone
    for slug, label in BADGES.items():
        key = slug == "dotnet"         # the one keystone in the wall
        left = pad + (24 if key else 0)
        d, adv = PLEX_SEMI.draw(label, left, gap + h / 2 + PLEX_SEMI.cap * size / 2, size)
        w = round(left + adv + pad)
        write(f"badges/{slug}.svg", w, h + gap, label,
              f'<rect y="{gap}" width="{w}" height="{h}" fill="{TIDE}"/>'
              + (wedge(pad + 8, gap, 20) if key else "")
              + f'<path fill="{WHITE}" d="{d}"/>')


def buttons():
    h, size, pad = 48, 18, 24
    for slug, label, solid in [("linkedin", "Connect on LinkedIn", True), ("email", "Send an email", False)]:
        for theme, ink, ground in [("light", MIDNIGHT, WHITE), ("dark", WHITE, MIDNIGHT)]:
            d, adv = PLEX_SEMI.draw(label, pad, h / 2 + PLEX_SEMI.cap * size / 2, size)
            w = round(adv + 2 * pad)
            box = (f'<rect width="{w}" height="{h}" fill="{ink}"/>' if solid else
                   f'<rect x="1" y="1" width="{w-2}" height="{h-2}" fill="none" stroke="{ink}" stroke-width="2"/>')
            write(f"buttons/{slug}-{theme}.svg", w, h, label,
                  box + f'<path fill="{ground if solid else ink}" d="{d}"/>')


# --- approved files, copied unchanged ---------------------------------------

def copies():
    logo = "03-Selected-Logo/Secondary-Logo/Horizontal/SVG/mab-horizontal-"
    icon = "06-Graphic-Elements/Icons/SVG-"
    jobs = [(f"{logo}color.svg", "logo/logo-light.svg"),
            (f"{logo}reversed.svg", "logo/logo-dark.svg")]
    for name in ("architecture", "backend", "frontend", "database", "security", "modernise",
                 "mail", "person", "consulting"):
        jobs += [(f"{icon}Color/mab-icon-{name}-color.svg", f"icons/{name}-light.svg"),
                 (f"{icon}Reversed/mab-icon-{name}-reversed.svg", f"icons/{name}-dark.svg")]
    for src, dst in jobs:
        shutil.copyfile(KIT / src, OUT / dst)


if __name__ == "__main__":
    for folder in ("logo", "banner", "philosophy", "badges", "buttons", "icons"):
        (OUT / folder).mkdir(exist_ok=True)
    banner(), philosophy(), badges(), buttons(), copies()
    print(f"Built {len(list(OUT.rglob('*.svg')))} SVG files in {OUT}")
