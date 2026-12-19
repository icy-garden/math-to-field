"""Worked visual examples for the eleven short deductions in the graph."""
from illustrations import (GOLD, ICE, INK, LINE, RED, SOFT, TEAL, WHITE, Plate)


def singleton():
    p = Plate("写法不同，就有两个集合吗？",
              "甲和乙各写下一张清单，都只收录同一个对象 a。",
              "只要成员完全相同，两个名字就指向同一个集合。")
    for x, title in ((262, "清单甲"), (698, "清单乙")):
        p.text(x, 176, title, 31)
        p.box(x-134, 201, 268, 169, WHITE, 19, LINE, 3)
        p.dot(x, 285, 57, TEAL)
        p.text(x, 303, "a", 61, WHITE)
        p.text(x, 419, "只有一个成员", 29, SOFT)
    p.text(480, 305, "=", 75)
    return p


def die_example(rule):
    settings = {
        "empty": ("掷一次普通骰子，能掷出 7 吗？", "骰子只有六面，每一面都一样容易出现。",
                  "没有一个面满足条件，掷出 7 的概率就是 0。"),
        "add": ("掷出 1 或 2 的机会有多大？", "六个面一样可能，掷出 1 和掷出 2 不会同时发生。",
                "两种结果互不重叠，概率可以直接相加。"),
        "rest": ("掷不到 6 的机会有多大？", "六个面一样可能。先找出掷到 6 的那一份，余下的都算。",
                 "一件事和它的反面，概率加起来刚好是 1。"),
    }
    p = Plate(*settings[rule])
    for i in range(1, 7):
        x = 115 + (i-1)*146
        fill = (TEAL if i == 1 else INK) if rule == "add" and i < 3 else WHITE
        if rule == "rest":
            fill = RED if i == 6 else TEAL
        p.box(x-56, 181, 112, 112, fill, 18, LINE, 2)
        for dx, dy, allowed in [(-29,-29,(2,3,4,5,6)), (29,29,(2,3,4,5,6)),
                                (29,-29,(4,5,6)), (-29,29,(4,5,6)),
                                (0,0,(1,3,5)), (-29,0,(6,)), (29,0,(6,))]:
            if i in allowed:
                p.dot(x+dx, 237+dy, 10, INK if fill == WHITE else WHITE)
        p.text(x, 341, i, 29, SOFT)
    p.text(480, 421, {"empty": "符合条件的面数    0 / 6", "add": "1 / 6   +   1 / 6   =   1 / 3",
                      "rest": "1   −   1 / 6   =   5 / 6"}[rule], 43, RED if rule == "empty" else TEAL)
    return p


def linearity():
    p = Plate("两个游戏一起玩，平均能拿几分？",
              "只抛一次公平硬币。正面两个游戏都得分，反面都得零分。",
              "两个游戏输赢完全同步，平均分仍然可以相加。")
    for i, (label, x) in enumerate([("硬币", 158), ("游戏甲", 395), ("游戏乙", 620), ("合计", 820)]):
        p.text(x, 176, label, 29, SOFT)
        for j, row in enumerate((("正面", 2, 4, 6), ("反面", 0, 0, 0), ("平均", 1, 2, 3))):
            y = 223 + j*85
            if j == 2:
                p.box(x-79, y-34, 158, 68, ICE, 13)
            p.text(x, y+13, row[i], 35, TEAL if j == 2 else INK)
    p.text(508, 406, "+", 36)
    p.text(720, 406, "=", 31)
    return p


def weighted():
    p = Plate("晴天比雨天多，怎么算平均？",
              "假设晴天占四分之三。把每天两项读数相乘，再按天气算平均。",
              "每种天气都可能出现，概率就能用作内积的权重。")
    for x, w, label, detail, color in [(54, 639, "晴天   3 / 4", "2 × 4 = 8", TEAL),
                                       (693, 213, "雨天   1 / 4", "1 × 4 = 4", INK)]:
        p.box(x, 166, w, 151, color, 4)
        p.text(x+w/2, 220, label, 31, WHITE)
        p.text(x+w/2, 282, detail, 37, WHITE)
    p.text(480, 407, "8 × 3 / 4    +    4 × 1 / 4    =    7", 42)
    return p


def projection():
    p = Plate("从小屋到笔直的河岸，哪条路最短？",
              "在平地上可以沿直线走。比较斜着走和垂直走的距离。",
              "从小屋向岸边作垂线，落点就是最近的那个点。")
    p.box(45, 361, 870, 67, ICE, 8)
    p.line(45, 361, 915, 361, TEAL, 6)
    p.path("M150 361 L455 215 L806 361", LINE, 5)
    p.line(455, 215, 455, 361, RED, 7)
    p.path("M455 331 h30 v30", INK, 3)
    p.path("M421 174 L455 145 L489 174 V215 H421 Z", INK, 5, GOLD)
    p.text(524, 191, "小屋", 28)
    p.text(316, 239, "较远", 28, SOFT)
    p.text(663, 244, "较远", 28, SOFT)
    p.text(510, 304, "最近", 30, RED)
    p.text(455, 407, "河岸", 31, TEAL)
    return p


def right_triangle(shortcut):
    if shortcut:
        p = Plate("拐弯走 7 米，直线离得多远？",
                  "从甲地先向东走 4 米，再向北走 3 米，正好到乙地。",
                  "直线距离是 5 米。沿两条街走要 7 米。")
    else:
        p = Plate("斜撑要多长，才能把直角架撑住？",
                  "两条边相互垂直，分别长 3 米和 4 米。红色是要加的斜撑。",
                  "两条直角边的平方相加，刚好等于斜边的平方。")
    p.path("M105 384 H381 V177", INK, 7)
    p.path("M349 384 v-32 h32", INK, 3)
    p.line(105, 384, 381, 177, RED, 8)
    p.text(248, 429, "4 米", 32)
    p.text(440, 290, "3 米", 32)
    p.text(194, 259, "5 米", 34, RED)
    if shortcut:
        p.text(69, 393, "甲", 32)
        p.text(429, 187, "乙", 32)
    p.line(512, 168, 512, 412)
    p.text(726, 231, "沿街走" if shortcut else "直角边", 32, SOFT)
    p.text(726, 285, "4 + 3 = 7 米" if shortcut else "4² + 3² = 25", 40)
    p.text(726, 350, "走直线" if shortcut else "斜边", 32, SOFT)
    p.text(726, 408, "√(4² + 3²) = 5 米" if shortcut else "5² = 25", 39, RED)
    return p


def cauchy():
    p = Plate("同一根杆，朝哪个方向能投得最长？",
              "三根杆都长 5 米。光从正上方照下，比较地面上的影子。",
              "投影的长度不会超过杆长。平行时刚好相等。")
    for i, (dx, dy) in enumerate(((0, 175), (140, 105), (175, 0))):
        x = 157 + 307*i - dx/2
        p.line(41+i*307, 344, 278+i*307, 344, LINE, 3)
        for u in sorted({x, x+dx}):
            p.line(u, 153, u, 344, LINE, 2)
        p.line(x, 331, x+dx, 331-dy, INK, 11)
        p.line(x, 346, x+dx, 346, TEAL, 10)
        p.dot(x, 346, 6, TEAL)
        p.text(157+i*307, 413, f"影长 {(0,4,5)[i]} 米", 32, TEAL)
    return p


def reverse_triangle():
    p = Plate("两个人离车站不同远，至少相隔多远？",
              "小林离车站 2 公里，小周离车站 5 公里，只知道直线距离。",
              "即使不知道方向，两人也至少相隔 5 − 2 = 3 公里。")
    for y, opposite, label in ((225, False, "同侧相距 3 公里"), (368, True, "两侧相距 7 公里")):
        # 1 km = 75 px, with the station fixed at 205.
        a, b = (55 if opposite else 355), 580
        p.line(55, y, 580, y, LINE, 4)
        p.line(a, y, b, y, TEAL, 6)
        for x, name, color in [(205, "车站", INK), (a, "小林", TEAL), (b, "小周", TEAL)]:
            p.dot(x, y, 14, color)
            p.text(x, y-31, name, 27, color)
        p.text(784, y+11, label, 31)
        p.text((a+b)/2, y+53, "7 公里" if opposite else "3 公里", 28, TEAL)
    return p


PLATES = {
    "f_singleton": singleton,
    "f_empty_prob": lambda: die_example("empty"),
    "f_finite_add": lambda: die_example("add"),
    "f_complement": lambda: die_example("rest"),
    "f_linearity": linearity,
    "f_projection": projection,
    "f_pythagoras": lambda: right_triangle(False),
    "f_cauchy": cauchy,
    "f_weighted_inner": weighted,
    "f_reverse_triangle": reverse_triangle,
    "f_euclidean_distance": lambda: right_triangle(True),
}
