"""Five illustrated examples for the mathematics catalogue."""
from itertools import combinations
from math import pi, sin

from illustrations import BLUSH, GOLD, ICE, INK, LINE, RED, SOFT, TEAL, WHITE, Plate


def hexagon():
    p = Plate("撒下 30 个点，能圈出空六边形吗？",
              "在平面上放 30 个不同的点，任何三个都不在一条直线上。",
              "满足这个条件，就一定能找到内部空着的凸六边形。")
    vertices = [(-85, -45), (-26, -96), (77, -59), (95, 39), (37, 85), (-72, 53)]
    outside = [
        (158, 105), (-121, 111), (-59, 114), (134, 44), (111, -8), (141, -95),
        (-123, 0), (-168, 93), (-134, 70), (82, 107), (-161, 32), (169, -37),
        (158, 13), (-157, -77), (72, -99), (-126, -115), (31, -107), (-85, -104),
        (-160, -25), (120, 87), (-124, -55), (138, -60), (-24, 94), (165, 68)]

    def side(a, b, c):
        return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])

    edges = list(zip(vertices, vertices[1:]+vertices[:1]))
    if (any(side(*t) == 0 for t in combinations(vertices+outside, 3))
            or any(side(a, b, c) < 0 for a, b in edges for c in vertices)
            or any(all(side(a, b, c) > 0 for a, b in edges) for c in outside)):
        raise ValueError("Invalid empty hexagon illustration")
    for cx, label in [(230, "先看这 30 个点"), (730, "连起 6 点，里面 0 点")]:
        if cx == 730:
            path = "M"+" L".join(f"{cx+x} {268+y}" for x, y in vertices)+" Z"
            p.path(path, TEAL, 5, ICE)
        for x, y in vertices+outside:
            chosen = cx == 730 and (x, y) in vertices
            p.dot(cx+x, 268+y, 11 if chosen else 7, TEAL if chosen else INK)
        p.text(cx, 435, label, 31, TEAL if cx == 730 else INK)
    p.arrow(435, 268, 519)
    return p


def prime():
    p = Plate("键盘上的 7 坏了，还能写多少素数？",
              "素数只有两个正因数，1 和它自己。看看右边哪些素数还能打出来。",
              "十进制里，禁用任意一个数字，仍能写出无穷多个素数。")
    for i in range(10):
        x, y = 50 + 75*(i % 5), 186 + 84*(i//5)
        p.box(x, y, 65, 72, BLUSH if i == 7 else INK, 10)
        p.text(x+32, y+50, i, 39, RED if i == 7 else WHITE)
        if i == 7:
            p.line(x+9, y+62, x+56, y+10, RED, 5)
    p.text(232, 404, "这个键不能用", 31, RED)
    p.line(462, 165, 462, 420)
    for y, good, label, values in [(181, True, "不含 7，能写", (61, 83, 103)),
                                   (329, False, "含有 7，写不了", (17, 79, 107))]:
        color = TEAL if good else RED
        p.text(691, y, label, 30, color)
        for j, n in enumerate(values):
            x = 508 + 115*j
            p.box(x, y+20, 102, 67, ICE if good else BLUSH, 10)
            p.text(x+51, y+67, n, 37, color)
        p.stamp(885, y+54, good, 21)
    return p


def sorting():
    p = Plate("把一队人倒过来，怎么走出波浪线？",
              "只许相邻两人换位。从所有最短倒序方案里等概率抽一种。",
              "人数很大时，缩放后的轨迹很可能都接近正弦曲线。")
    # A shortest reversal. Each column is one additional adjacent swap.
    order = [1, 2, 3, 4, 5]
    paths = {i: [f"M82 {132+45*i}"] for i in order}
    for t, j in enumerate((1, 2, 0, 1, 3, 2, 1, 0, 3, 1), 1):
        order[j], order[j+1] = order[j+1], order[j]
        for rank, i in enumerate(order, 1):
            paths[i].append(f"L{82+34*t} {132+45*rank}")
    if order != [5, 4, 3, 2, 1]:
        raise ValueError("Illustrated swaps do not reverse the queue")
    for i in (1, 2, 4, 5, 3):
        color = TEAL if i == 3 else SOFT
        p.path(" ".join(paths[i]), color if i == 3 else LINE, 8 if i == 3 else 4)
        p.text(49, 142+45*i, i, 29, color)
        p.text(456, 142+45*(6-i), i, 29, color)
    p.line(497, 154, 497, 433)
    p.line(553, 267, 903, 267)
    p.path("M"+" L".join(f"{553+3.5*t:g} {267-90*sin(pi*t/100):.2f}"
                         for t in range(101)), TEAL, 8)
    p.text(728, 341, "正弦曲线示意", 30, SOFT, 400)
    p.text(253, 425, "5 人换位，跟着 3 号走", 30, TEAL)
    p.text(728, 425, "人数很多时的一种走势", 30, TEAL)
    return p


def dedekind():
    p = Plate("多开一个开关，灯不能反而灭掉",
              "哪些亮灯规则符合这个要求？先用两个开关试一试。",
              "两个开关共有 6 种合格规则。九个开关的总数也已算清。")
    for i, label in enumerate(("全关", "打开一个", "再开一个")):
        x = 357 + 193*i
        p.text(x, 177, label, 29, SOFT)
        for j in (0, 1):
            left = x - 60 + 65*j
            p.box(left, 195, 55, 31, TEAL if j < i else LINE, 15)
            p.dot(left+(39 if j < i else 16), 210, 11, WHITE)
    for y, good, label in [(282, True, "至少开一个就亮"), (391, False, "只开一个才亮")]:
        p.text(150, y+11, label, 29)
        for i in range(3):
            x = 357 + 193*i
            on = i == 1 or (i == 2 and good)
            p.dot(x, y, 35, GOLD if on else INK)
            p.text(x, y+10, "亮" if on else "灭", 29, INK if on else WHITE)
            if i < 2:
                p.arrow(x+56, y, x+137, RED if i == 1 and not good else SOFT)
        p.stamp(874, y, good, 23)
    return p


def schur():
    p = Plate("给数字上色，怎么躲开同色加法？",
              "两个同色数相加，结果不能也同色。一个数也可以加自己。",
              "用五种颜色，从 1 能排到 160。排到 161 一定会撞色。")
    p.text(236, 187, "先用两种颜色", 32)
    for i in range(4):
        x = 94 + 94*i
        p.dot(x, 281, 39, TEAL if i in (0, 3) else GOLD)
        p.text(x, 295, i+1, 40, WHITE if i in (0, 3) else INK)
    p.text(236, 394, "排到 4 没有同色加法", 30, TEAL)
    p.line(469, 158, 469, 426)
    p.text(706, 187, "5 涂哪种颜色都会撞", 32)
    for y, nums, bg, fg in [(266, (1, 4, 5), TEAL, WHITE), (381, (2, 3, 5), GOLD, INK)]:
        for i, n in enumerate(nums):
            p.dot(548+141*i, y, 36, bg)
            p.text(548+141*i, y+13, n, 38, fg)
        p.text(619, y+13, "+", 41)
        p.text(759, y+13, "=", 41)
        p.stamp(912, y, False, 18)
    return p


PLATES = {
    "hex": hexagon,
    "prime": prime,
    "sort": sorting,
    "dedekind": dedekind,
    "schur": schur,
}
