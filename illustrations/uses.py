"""Examples for the five catalog entries on locating, making and sharing."""
from math import sqrt
from pathlib import Path
from runpy import run_path

from illustrations import Plate, INK, SOFT, LINE, TEAL, MINT, ICE, RED, BLUSH, GOLD, WHITE


def torus():
    p = Plate("三个问号随便涂，还能认出位置吗？",
              "这张循环图有 64 行 8 列。方向固定，每次准确读 3 行 4 列。",
              "全图有 512 个起点，每种读数只匹配其中一个。")
    # Use the paper's original 3×4 window, independently of the 4×4 study.
    study = run_path(str(Path(__file__).resolve().parents[1] / "research/row-erasure/verify.py"))
    rows = study["make_array"](study["PAPER"])
    pattern = "".join(r[:4] for r in rows[15:18])
    words = list(study["fills"](pattern))
    table = study["direct_lookup"](rows, (0, 1, 2))
    if len(words) != 8 or any(table[word] != [(15, 0)] for word in words):
        raise ValueError("Recheck the illustrated window in the paper's array")
    for x, caption, word in [(47, "问号可以改", pattern),
                             (370, "问号都涂白", words[0]), (699, "问号都涂黑", words[-1])]:
        p.text(x+105, 172, caption, 30)
        for i, bit in enumerate(word):
            a, b = x+i%4*54, 194+i//4*54
            color = {"?": GOLD, "0": WHITE, "1": INK}[bit]
            frame = GOLD if pattern[i] == "?" else LINE
            p.box(a, b, 47, 47, color, 4, frame, 4 if frame == GOLD else 2)
            if bit == "?":
                p.text(a+23, b+35, "?", 34)
    p.arrow(285, 272, 339)
    p.text(638, 283, "或", 33, SOFT)
    p.text(480, 421, "8 种填法都指向同一处，行 15、列 0（从 0 数）", 31, TEAL)
    return p


def mobius():
    p = Plate("纸条宽 10 厘米，长 17 厘米够吗？",
              "要扭半圈，把同色端点接起来。纸面要光滑，不能拉伸或穿过自己。",
              "长度必须大于宽度的 √3 倍。刚好等于也不行。")
    # Scale both dimensions by 18. The two sides to join point opposite ways.
    p.box(89, 212, 306, 180, ICE, 0, TEAL, 3)
    for x, start, end in [(89, 212, 392), (395, 392, 212)]:
        p.line(x, start, x, end, INK, 3)
        p.dot(x, start, 10, RED)
        p.dot(x, end, 10, INK)
        dy = 14 if end > start else -14
        p.path(f"M{x-10} 302 l10 {dy} 10 {-dy}", INK, 4)
    p.path("M89 188 v-6 H395 v6", SOFT, 2)
    p.text(242, 169, "长 17 厘米", 29)
    p.text(46, 313, "10", 30)
    p.text(242, 314, "扭半圈", 35, TEAL)
    p.line(464, 160, 464, 418)
    p.text(702, 188, "长度要超过", 32)
    p.text(702, 257, "10 × √3 厘米", 42, TEAL)
    p.text(702, 308, "约 17.32 厘米", 30, SOFT, 400)
    p.box(530, 345, 344, 70, BLUSH, 12)
    p.stamp(580, 380, False, 20)
    p.text(730, 392, "17 厘米不够", 34, RED)
    return p


def cake():
    p = Plate("蛋糕一大一小，两个人都愿意吗？",
              "蛋糕能随意切分。两人按各自的口味，给两种味道分配 10 分。",
              "小林拿草莓，小夏拿巧克力。两人都不想换。")
    # A third is berry, two thirds chocolate. Each person's values add up to ten.
    p.text(209, 179, "同一块蛋糕", 31)
    p.box(59, 231, 300, 123, "#ab7346", 9, INK, 3)
    p.box(59, 231, 100, 123, "#f0b5a4", 8)
    p.line(159, 232, 159, 353, WHITE, 5)
    for x in (86, 131):
        for y in (261, 300, 335):
            p.dot(x, y, 12, RED)
            p.line(x, y-9, x+5, y-17, TEAL, 5)
    for x in (190, 236, 282, 328):
        for y in (259, 295, 331):
            p.box(x-12, y-11, 24, 22, "#5c3320", 4)
    p.text(109, 405, "草莓", 29, RED)
    p.text(259, 405, "巧克力", 29)
    p.line(405, 164, 405, 419)
    for x, text in [(595, "草莓"), (729, "巧克力"), (864, "分到")]:
        p.text(x, 179, text, 30)
    for y, name, a, b, portion in [(253, "小林", 8, 2, "小份"), (366, "小夏", 3, 7, "大份")]:
        p.text(481, y+11, name, 30)
        for x, score in [(595, a), (729, b)]:
            p.box(x-56, y-37, 112, 74, TEAL if score > 5 else WHITE, 10, LINE, 2)
            p.text(x, y+12, f"{score} 分", 31, WHITE if score > 5 else SOFT)
        p.text(864, y+11, portion, 30, TEAL)
    return p


def hat():
    p = Plate("铺满整张平面后，挪一下还能重合吗？",
              "把无限大的地板平移一段距离，看看所有砖缝能不能同时对齐。",
              "帽子砖铺满平面后，局部能重复，整面却不会。")
    p.line(467, 159, 467, 425)
    p.text(229, 178, "普通方砖", 32)
    p.text(714, 178, "帽子砖，可以翻面", 32)
    for row in range(3):
        for col in range(6):
            p.box(66+55*col, 210+55*row, 51, 51, ICE, 1, TEAL, 2)
    p.box(121, 265, 51, 51, GOLD, 1, INK, 3)
    p.box(176, 265, 51, 51, GOLD, 1, INK, 3)
    p.arrow(146, 291, 201, INK)
    # Boundary vertices on a triangular lattice. Show the tile and its mirror
    # separately, rather than implying that a finite patch proves aperiodicity.
    outline = [(0, 0), (-1, -1), (0, -2), (2, -2), (2, -1), (4, -2), (5, -1),
               (4, 0), (3, 0), (2, 2), (0, 3), (0, 2), (-1, 1)]
    for ox, sign, color in [(554, 1, MINT), (874, -1, GOLD)]:
        points = [f"{ox+sign*30*(x+y/2):.2f} {278+15*sqrt(3)*y:.2f}" for x, y in outline]
        p.path("M"+" L".join(points)+" Z", INK, 4, color)
    p.text(229, 424, "向右挪一格就对齐", 30, TEAL)
    p.text(714, 424, "挪多远都不能全部对齐", 30, RED)
    return p


def match():
    p = Plate("两人都想去甲校，谁去乙校？",
              "每校一个名额。两人都先选甲校，甲校更想录取小林。",
              "小夏想换，甲校却不想换。这组配对就稳定了。")
    p.text(228, 179, "第一轮", 31)
    p.text(723, 179, "第二轮", 31)
    p.line(478, 160, 478, 426)
    for left in (48, 542):
        for y, student in [(242, "小林"), (338, "小夏")]:
            p.box(left, y-32, 120, 64, ICE, 11)
            p.text(left+60, y+11, student, 31, TEAL)
        for y, school in [(242, "甲校"), (338, "乙校")]:
            p.box(left+240, y-32, 120, 64, WHITE, 11, LINE, 2)
            p.text(left+300, y+11, school, 31)
        p.arrow(left+135, 242, left+224)
    p.path("M183 338 L272 268 l-5 18 M272 268 l-18 0", RED, 5)
    p.stamp(223, 307, False, 16)
    p.arrow(677, 338, 766)
    p.text(228, 429, "甲校暂留小林", 30)
    p.text(723, 429, "小夏改投乙校，被录取", 30, TEAL)
    return p


PLATES = {"torus": torus, "mobius": mobius, "cake": cake, "hat": hat, "match": match}
