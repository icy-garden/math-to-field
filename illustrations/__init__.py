"""Shared SVG primitives for the study and catalogue illustrations."""
from html import escape
from math import cos, pi, sin

INK, SOFT, LINE = "#122f42", "#405e69", "#b6c9c9"
TEAL, MINT, ICE = "#006e64", "#9ae4c7", "#d6f0e7"
RED, BLUSH, GOLD = "#b33c28", "#f8dfd4", "#ffca61"
BG, WHITE = "#faf8f1", "#ffffff"


class Plate:
    """960 x 540 artboard. Only basic SVG shapes and local system fonts."""
    def __init__(self, question, context, lesson):
        self.out = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540" '
            'viewBox="0 0 960 540" role="img" aria-labelledby="title desc" xml:lang="zh-CN">',
            f'<title id="title">{escape(question)}</title>',
            f'<desc id="desc">{escape(context)} {escape(lesson)}</desc>',
            '<g font-family="Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" '
            'stroke-linecap="round" stroke-linejoin="round">',
        ]
        self.box(0, 0, 960, 540, BG)
        self.box(0, 0, 13, 133, TEAL)
        self.text(38, 62, question, 44, INK, 700, "start")
        self.text(40, 112, context, 29, SOFT, 400, "start")
        self.box(0, 460, 960, 80, INK)
        self.arrow(36, 500, 75, GOLD)
        self.text(100, 512, lesson, 32, WHITE, 700, "start")

    def box(self, x, y, w, h, fill, r=0, stroke="none", sw=0):
        self.out.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" '
                        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def dot(self, x, y, r, fill, stroke="none", sw=0):
        self.out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}" '
                        f'stroke="{stroke}" stroke-width="{sw}"/>')

    def path(self, path, color=INK, width=4, fill="none"):
        self.out.append(f'<path d="{path}" fill="{fill}" stroke="{color}" stroke-width="{width}"/>')

    def line(self, x, y, u, v, color=LINE, width=2):
        self.path(f"M{x:g} {y:g} L{u:g} {v:g}", color, width)

    def arrow(self, x, y, end, color=TEAL):
        self.line(x, y, end, y, color, 6)
        self.path(f"M{end-13} {y-12} l13 12 -13 12", color, 6)

    def text(self, x, y, s, size=30, color=INK, weight=700, anchor="middle"):
        self.out.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{weight}" '
                        f'text-anchor="{anchor}" fill="{color}">{escape(str(s))}</text>')

    def stamp(self, x, y, success, r=17):
        self.dot(x, y, r, TEAL if success else RED)
        if success:
            self.path(f"M{x-8} {y} l6 6 11 -13", WHITE, 4)
        else:
            self.path(f"M{x-6} {y-6} l12 12 m0 -12 l-12 12", WHITE, 4)

    def finish(self):
        return "\n".join([*self.out, "</g>", "</svg>", ""])


def ring(p, x, y, radius, colors, thickness=23, gap=.13):
    """Separate wedges, starting at twelve o'clock and proceeding clockwise."""
    step = 2*pi/len(colors)
    for i, color in enumerate(colors):
        a = step*(i+gap/2)-pi/2
        b = step*(i+1-gap/2)-pi/2
        def pt(r, angle):
            return f"{x+r*cos(angle):.2f} {y+r*sin(angle):.2f}"
        r = radius-thickness
        p.path(f"M{pt(radius,a)} A{radius} {radius} 0 0 1 {pt(radius,b)} "
               f"L{pt(r,b)} A{r} {r} 0 0 0 {pt(r,a)} Z", "none", 0, color)


def bike(p, x, y, scale=1):
    p.out.append(f'<g transform="translate({x} {y}) scale({scale})">')
    for wheel in (-57, 57):
        p.dot(wheel, 0, 35, "none", INK, 7)
        p.dot(wheel, 0, 4, INK)
    p.path("M-57 0 L-23 -46 L-6 0 Z M-6 0 L35 -48 H-23 M57 0 L26 -68 H47", TEAL, 8)
    p.path("M-23 -46 L-28 -60 M-39 -60 H-15", INK, 7)
    p.dot(-6, 0, 9, GOLD, INK, 3)
    p.path("M47 -56 H81 L76 -34 H54Z", INK, 4, GOLD)
    p.out.append("</g>")


def lamp(p, x, y, scale=1):
    p.out.append(f'<g transform="translate({x} {y}) scale({scale})">')
    p.path("M-14 -74 L-51 -2 H51 L14 -74 Z", "none", 0, "#ffebbc")
    p.line(-39, 0, -39, -77, INK, 7)
    p.path("M-39 -77 Q-39 -98 -18 -98 H-7 Q0 -98 0 -87", INK, 7)
    p.dot(0, -76, 10, GOLD, INK, 3)
    p.path("M-22 -76 L-12 -90 H12 L22 -76Z", INK, 3, TEAL)
    p.line(-50, 0, -28, 0, INK, 6)
    p.out.append("</g>")
