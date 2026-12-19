"""Small diagrams for five of the mathematical results in the catalogue."""
from math import cos, pi, sin

from illustrations import BG, BLUSH, GOLD, ICE, INK, LINE, MINT, RED, SOFT, TEAL, WHITE, Plate


def kakeya():
    p = Plate("每个方向都放得下针，要占几维？",
              "空间范围有限，边界也算。针等长、没有粗细，换方向时可换位置。",
              "能容纳各个方向就要有 3 维，体积却可以为零。")
    p.line(480, 158, 480, 424)
    # Orthographic views of a horizontal disk and a solid ball of equal diameter.
    for x in (237, 717):
        if x == 717:
            p.dot(x, 262, 114, ICE, TEAL, 3)
            p.path(f"M{x} 148 a46 114 0 0 1 0 228 a46 114 0 0 1 0 -228", LINE, 2)
        p.path(f"M{x-114} 262 a114 44 0 0 1 228 0 a114 44 0 0 1 -228 0",
               TEAL, 3, ICE)
        for i in range(5):
            dx, dy = 114*cos(pi*i/5), 44*sin(pi*i/5)
            p.line(x-dx, 262-dy, x+dx, 262+dy, TEAL, 4)
        if x == 717:
            for sign in (-1, 1):
                p.line(x-72, 262+sign*88, x+72, 262-sign*88, INK, 4)
        c = RED if x == 237 else INK
        p.line(x, 157, x, 367, c, 6)
        p.dot(x, 262, 6, WHITE, c, 3)
        p.stamp(x+155, 180, x == 717, 21)
    p.text(237, 425, "平面放不下竖直的针", 32, RED)
    p.text(717, 425, "实心球里，方向任选", 32, TEAL)
    return p


def telescope():
    p = Plate("同一个对象，两种简化总能对上吗？",
              "在拓扑学中，任选一个素数，把高度定在 2 或更高。",
              "每组这样的参数都能找到反例。两种简化不能随意互换。")
    p.box(48, 229, 205, 126, INK, 15)
    p.text(150, 284, "同一个谱", 36, WHITE)
    p.text(150, 327, "数学对象", 26, MINT, 400)
    p.path("M253 292 H300 M300 203 V381", INK, 5)
    for y, label, outcome, c, shade in [
            (203, "望远镜局部化", "结果甲", TEAL, ICE),
            (381, "色局部化", "结果乙", RED, BLUSH)]:
        p.arrow(300, y, 350, INK)
        p.box(370, y-46, 264, 92, WHITE, 12, LINE, 2)
        p.text(502, y+11, label, 32)
        p.arrow(655, y, 710, c)
        p.box(730, y-46, 171, 92, shade, 12)
        p.text(815, y+12, outcome, 35, c)
    p.text(815, 309, "≠", 52)
    return p


def lines():
    p = Plate("两两相交都成 60°，能摆几条线？",
              "平面上的直线都要经过同一个点。每一对只看较小的夹角。",
              "固定一个锐角后，维数足够高时的精确上限也已知。")
    p.line(480, 158, 480, 424)
    for x in (237, 717):
        for i in range(3):
            dx, dy = 132*cos(pi*i/3), 132*sin(pi*i/3)
            p.line(x-dx, 264-dy, x+dx, 264+dy, INK, 5)
        if x == 237:
            for i in range(3):
                a, b = i*pi/3, (i+1)*pi/3
                p.path(f"M{x+52*cos(a):.2f} {264-52*sin(a):.2f} "
                       f"A52 52 0 0 0 {x+52*cos(b):.2f} {264-52*sin(b):.2f}", TEAL, 5)
                p.text(x+103*cos((a+b)/2), 274-103*sin((a+b)/2), "60°", 28, TEAL)
        else:
            p.line(x-114.32, 330, x+114.32, 198, RED, 6)
            p.path(f"M{x+83} 264 A83 83 0 0 0 {x+71.88} 222.5", RED, 5)
            p.text(x+134, 240, "30°", 31, RED)
        p.dot(x, 264, 7, WHITE, INK, 3)
    p.text(237, 426, "三条线，夹角都一样", 32, TEAL)
    p.text(717, 426, "加上红线，夹角变小了", 32, RED)
    return p


def cube():
    p = Plate("只拨一个开关，还能正常工作吗？",
              "三个开关有八种状态。绿点表示可用，沿一条线走只拨一个开关。",
              "八种里超过一半可用，必有一个绿点连着至少两个绿点。")
    p.line(480, 158, 480, 424)
    for x, usable in [(237, {0, 3, 5, 6}), (717, {0, 1, 3, 7, 6})]:
        # A parity class (no edges) and an induced path on five vertices.
        def vertex(v):
            back = (v >> 2) & 1
            return x-113+149*(v & 1)+77*back, 224+141*((v >> 1) & 1)-65*back

        for v in range(8):
            for bit in (1, 2, 4):
                if v & bit:
                    continue
                w = v | bit
                live = v in usable and w in usable
                if (v, w) == (6, 7):
                    # Separate the two edges that cross only in projection.
                    p.line(*vertex(v), *vertex(w), BG, 16)
                p.line(*vertex(v), *vertex(w), TEAL if live else LINE, 8 if live else 4)
        for v in range(8):
            live = v in usable
            if live and v == 3 and x == 717:
                p.dot(*vertex(v), 25, GOLD)
            p.dot(*vertex(v), 14, TEAL if live else BG, WHITE if live else SOFT, 3)
    p.text(237, 428, "4 种可用，却无路可走", 30, RED)
    p.text(717, 428, "5 种可用，从圈中能走两条路", 30, TEAL)
    return p


def fair():
    p = Plate("面积都一样，包边就一样长吗？",
              "把 6 × 3 的展板平分成三块。每块面积都是 6，图中数字是周长。",
              "凸形展板分成几份都行，有办法让面积和周长都相等。")
    p.line(480, 158, 480, 424)
    # One 2 by 3 piece and two 4 by 1.5 pieces versus three 2 by 3 pieces.
    for x, pieces in [
            (51, [(0, 0, 2, 3), (2, 0, 4, 1.5), (2, 1.5, 4, 1.5)]),
            (531, [(i, 0, 2, 3) for i in (0, 2, 4)])]:
        for a, b, w, h in pieces:
            left, top = x+62*a, 172+62*b
            c, shade = (TEAL, ICE) if w == 2 else (RED, BLUSH)
            p.box(left, top, 62*w, 62*h, shade, 0, INK, 4)
            p.text(left+31*w, top+31*h+14, int(2*(w+h)), 43, c)
    p.text(237, 422, "同样大，包边相差 1", 32, RED)
    p.text(717, 422, "换个切法，每块都用 10", 32, TEAL)
    return p


PLATES = {"kakeya": kakeya, "telescope": telescope, "lines": lines, "cube": cube, "fair": fair}
