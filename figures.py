"""Rebuild the opening diagrams with Python 3.10+ and the study data, offline."""
import argparse
import csv
import json
from math import cos, sin, pi, sqrt
from pathlib import Path
from runpy import run_path

from illustrations import (BLUSH, GOLD, ICE, INK, LINE, MINT, RED, SOFT, TEAL, WHITE,
                           Plate, bike, lamp, ring, basics, counting, shapes, uses)

ROOT = Path(__file__).resolve().parent / "research"
def overview():
    p = Plate("手里的线索，够不够做决定？",
              "同一份清单能有两种答案。同一个转盘，换个问法就得多装读头。",
              "前两项是数学模型。单车用真实借还记录回放。")
    for x in (320, 634):
        p.line(x, 163, x, 425)
    lamp(p, 166, 307, 1.28)
    ring(p, 476, 253, 73, [TEAL if i < 15 else GOLD for i in range(30)], 25)
    bike(p, 794, 263, 1.05)
    for x, label, answer in [
            (163, "清单里有 144 盏", "总数可能是"),
            (476, "转盘换个问法", "读头用量从"),
            (795, "单车少摆 26 辆", "沿用到后两周")]:
        p.text(x, 164, label, 29)
        p.text(x, 364, answer, 28, SOFT, 400)
    for x, label in [(163, "300 或 372 盏"), (476, "3 个变成 45 个"), (795, "只够用 3 天")]:
        p.text(x, 416, label, 34, TEAL)
    return p


def identify():
    p = Plate("同一个转盘，为什么有时要装 15 倍的读头？",
              "30 个槽里放一个零件。读头看半圈，可重复装，允许一个读错。",
              "这里问奇偶要分清每一对邻槽，读头就多了。")
    for x, alternate, label, count in [(245, False, "在哪一半？", 3), (715, True, "槽号是奇数还是偶数？", 45)]:
        p.text(x, 173, label, 32)
        colors = [TEAL if (i % 2 if alternate else i < 15) else GOLD for i in range(30)]
        ring(p, x, 295, 105, colors, 30)
        p.text(x, 302, count, 57)
        p.text(x, 342, "个读头", 25, SOFT)
        p.text(x, 436, "30 处换色" if alternate else "2 处换色", 30, TEAL)
    p.line(480, 160, 480, 424)
    return p


def lights():
    p = Plate("两张清单都看完了，还要多排一班吗？",
              "两队各记了 84 盏灯，有 24 盏重复。算上漏掉的，满 345 盏就加班。",
              "两种情况看到的记录相同，排班决定却相反。")
    lamp(p, 105, 265, .94)
    p.text(104, 320, "看得见", 30)
    p.text(104, 372, "144 盏", 37, TEAL)
    for y, missed, verdict, color in [(206, 156, "不用加班", TEAL), (354, 228, "需要加班", RED)]:
        x = 217
        p.box(x, y, 144, 46, TEAL, 4)
        p.box(x+144, y, missed, 46, GOLD, 4)
        p.text(x+72, y+33, 144, 31, WHITE)
        p.text(x+144+missed/2, y+33, f"漏 {missed}", 28)
        p.text(704, y+36, f"{144+missed} 盏", 34)
        p.text(855, y+36, verdict, 30, color)
    for y in [157, 173, 189, 205, 221, 237, 253, 269, 285, 301, 317, 333, 349, 365, 381, 397]:
        p.line(562, y, 562, y+7, INK, 3)
    p.text(562, 441, "345 盏", 27, SOFT)
    p.text(218, 186, "情况一", 27, SOFT, 400, "start")
    p.text(218, 334, "情况二", 27, SOFT, 400, "start")
    return p


def marker():
    p = Plate("图案被挡住一行，相机还能定位吗？",
              "镜头每次只看 4 行 4 列。方向已知，也知道哪一行被挡住。",
              "剩下 12 格仍能定位，但再读错一格就可能认错。")
    study = run_path(str(ROOT/"row-erasure"/"verify.py"))
    rows = study["make_array"](study["ALTERNATE"])
    fixed = iter("1011")
    sample = ["".join(next(fixed) if v == "?" else v for v in row[1:5]) for row in rows[9:13]]
    live = "".join(sample[i] for i in (0, 1, 3))
    if study["direct_lookup"](rows, (0, 1, 3))[live] != [(9, 1)]:
        raise ValueError("The illustrated view is not unique")
    for x, hidden in [(54, False), (380, True)]:
        p.box(x-6, 157, 216, 216, WHITE, 10, LINE, 2)
        for j, row in enumerate(sample):
            for i, v in enumerate(row):
                p.box(x+i*52, 163+j*52, 48, 48, INK if v == "1" else "#e1e9e8", 3)
        if hidden:
            p.box(x-15, 265, 234, 52, GOLD, 4)
            p.text(x+102, 301, "第 3 行被挡", 28)
        p.text(x+102, 423, "镜头原图" if not hidden else "实际读到", 31)
    p.arrow(282, 269, 345)
    p.arrow(615, 269, 673)
    p.text(798, 210, "512 个位置", 34)
    p.text(798, 261, "只有一处匹配", 29, TEAL)
    p.box(694, 297, 208, 76, ICE, 14)
    p.text(798, 349, "行 9   列 1", 35, TEAL)
    p.text(798, 420, "从 0 编号", 26, SOFT, 400)
    return p


def floor():
    p = Plate("地板看起来一样，机器人怎么认路？",
              "两处砖心排列相同。灰点是砖心，实心红点是贴上的标记。",
              "看清拼缝和朝向，贴 25 个点就能分清 400 个位置。")
    study = run_path(str(ROOT/"spectre"/"verify.py"))
    with (ROOT/"spectre"/"panel.csv").open(encoding="ascii") as f:
        reader = csv.reader(f)
        next(reader)
        tile = {i: (q, r) for i, *q, r in (map(int, line) for line in reader)}
    views = []
    for origin in (21231, 21506):
        view = {}
        for j, (q, r) in tile.items():
            delta = tuple(a-b for a, b in zip(q, tile[origin][0]))
            if study["inside"](delta, 5, 2):
                view[delta, r] = j in study["DOTS"]
        views.append(view)
    if (views[0].keys() != views[1].keys() or len(views[0]) != 25
            or len(study["DOTS"]) != 25 or sum(views[0][k] != views[1][k] for k in views[0]) != 3):
        raise ValueError("Unmatched tile views")
    for cx, view, label in zip((162, 467), views, ("位置甲", "位置乙")):
        p.box(cx-119, 152, 238, 238, WHITE, 12, LINE, 2)
        for key, marked in view.items():
            (a, b, c, d), _ = key
            scale = 42/(28*sqrt(3+3*sqrt(3)))
            x, y = cx+scale*(2*a+c+b*sqrt(3)), 271-scale*(2*d+b+c*sqrt(3))
            if views[0][key] != views[1][key]:
                p.dot(x, y, 15, BLUSH if marked else WHITE, RED, 2)
            p.dot(x, y, 11 if marked else 6, RED if marked else "#779098")
        p.text(cx, 432, f"{label} · {sum(view.values())} 个标记", 29)
    p.text(777, 212, "圈出的三处", 33)
    p.text(777, 260, "标记都不同", 33, RED)
    p.line(661, 291, 893, 291)
    p.text(777, 341, "即使看错一处", 29, SOFT, 400)
    p.text(777, 389, "也能认出是哪边", 29, TEAL)
    return p


def books():
    p = Plate("六本书平分，怎么少问一次？",
              "两本热门书，事先只知道可能的组合。每间阅览室要分到一本。",
              "看答案再问，最多 2 次。提前列好清单要 3 次。")
    for i in range(6):
        x, h = 44+i*48, [145, 174, 159, 143, 169, 149][i]
        c = [INK, TEAL, RED, INK, TEAL, INK][i]
        p.box(x, 347-h, 43, h, c, 6)
        p.line(x+6, 359-h, x+37, 359-h, MINT if i % 2 else GOLD, 4)
        p.line(x+6, 333, x+37, 333, WHITE, 2)
        p.text(x+21, 298, i, 32, WHITE)
    p.box(33, 349, 308, 11, "#b88859", 4)
    p.text(187, 412, "每屋分 3 本", 32)
    p.box(372, 238, 188, 88, ICE, 12)
    p.text(466, 293, "1 号热门吗", 30, TEAL)
    for y, answer, number in [(191, "是", 0), (371, "否", 2)]:
        p.path(f"M560 282 H603 V{y} H622", INK, 4)
        p.text(652, y+11, answer, 29)
        p.arrow(684, y, 720)
        p.box(742, y-39, 180, 78, WHITE, 12, LINE, 2)
        p.text(832, y+11, f"再问 {number} 号", 30)
    return p


def burst():
    p = Plate("同样 60 条通道，为什么一套会认错？",
              "一次故障会波及相邻两处。深色格能分辨 29 号和 0 号槽。",
              "把覆盖 5 格改成 4 格，30 对混淆就全消失了。")
    for y, width in [(180, 5), (341, 4)]:
        p.text(120, y+30, f"宽 {width} 和 6", 31)
        for j, site in enumerate([24, 25, 26, 27, 28, 29, 0, 1]):
            x = 234+j*69
            active = site in (0, 24, 30-width)
            p.box(x, y-16, 61, 66, (RED if width == 5 else TEAL) if active else "#e1e9e8", 7)
            p.text(x+30, y+28, site, 30, WHITE if active else SOFT)
        for offset in (0, 6):
            p.box(227+69*offset, y-23, 144, 80, "none", 11, INK, 3)
        p.stamp(864, y+16, width == 4, 26)
    p.text(506, 280, "两个框代表两种可能的故障，合起来能盖住所有差异", 29, RED)
    p.text(506, 439, "三个起点隔开了，两个框怎么放都盖不全", 28, TEAL)
    return p


def boundary():
    p = Plate("每对邻居都分得清，为什么还会认错？",
              "16 个槽，34 条通道。一次可能坏掉相邻两处，故障位置未知。",
              "检查相邻的 16 对都合格，3 号和 15 号仍会混淆。")
    ring(p, 207, 292, 150, [RED if i in (3, 15) else "#d5e6e1" for i in range(16)], 46, .055)
    for i in range(16):
        a = 2*pi*(i+.5)/16 - pi/2
        p.text(207+127*cos(a), 301+127*sin(a), i, 26, WHITE if i in (3, 15) else INK)
    p.text(207, 283, "相邻都", 30)
    p.text(207, 323, "分得清", 30, TEAL)
    p.text(668, 181, "两处位置只在这四个起点有差异", 28)
    for i in range(4):
        x = 460 + i*102 + (21 if i > 1 else 0)
        p.box(x, 216, 93, 78, BLUSH if i < 2 else ICE, 9)
        p.text(x+46, 269, i+12, 36, RED if i < 2 else TEAL)
    p.text(554, 341, "槽 3 的故障区", 27, RED)
    p.text(782, 341, "槽 15 的故障区", 27, TEAL)
    p.path("M556 358 v14 h227 v-14 M668 372 v17", SOFT, 3)
    p.text(668, 430, "可能读到同一串数", 33)
    return p


def bike_intro():
    p = Plate("上周够用的车，这周还够吗？",
              "用十个站一周的借还记录，算出两套摆车方案。接下来两周不改。",
              "每天都能选更合适的一套，14 天里也只够用 3 天。")
    bike(p, 178, 247, 1.03)
    p.text(178, 354, "166 → 140 辆", 39)
    p.text(178, 412, "从一套改为两套", 30, TEAL)
    p.line(331, 169, 331, 422)
    with (ROOT/"bike-menus"/"june.json").open(encoding="utf8") as f:
        days = json.load(f)["needs"]
    study = run_path(str(ROOT/"bike-menus"/"menus.py"))
    cost, masks = study["best_two"](days[7:14])
    pair = study["layouts"](days[7:14], masks[0])
    ok = [i for i, day in enumerate(days[14:], 15) if any(study["fits"](day, u) for u in pair)]
    if (sum(study["envelope"](days[7:14])), cost, ok) != (166, 140, [25, 27, 28]):
        raise ValueError("Recheck bike replay")
    p.text(647, 176, "6 月 15 日至 28 日 · 早高峰回放", 28)
    for i in range(14):
        x, y = 374+i%7*79, 199+i//7*98
        good = i+15 in ok
        p.box(x, y, 71, 89, ICE if good else BLUSH, 7)
        p.text(x+35, y+34, i+15, 29)
        p.stamp(x+35, y+61, good)
    for x, good, label in [(450, True, "够用"), (651, False, "有站缺车")]:
        p.stamp(x, 421, good)
        p.text(x+29, 431, label, 28, INK, 400, "start")
    return p


def plan():
    p = Plate("哪几天用来想办法，哪几天用来考试？",
              "把 2021 年 6 月的前 28 天分成四周，用同样的十个站作比较。",
              "先选好站点，再看后两周重新摆车能否各省一成。")
    for i, (days, verb) in enumerate([("1—7 日", "选十个站"), ("8—14 日", "挑两套摆法"),
                                      ("15—21 日", "第一次检验"), ("22—28 日", "第二次检验")]):
        x = 36 + 227*i
        c = INK if i < 2 else TEAL
        p.box(x, 182, 207, 168, WHITE, 13, LINE, 2)
        p.box(x, 182, 207, 53, c, 10)
        p.box(x, 217, 207, 17, c)
        for pos in (39, 168):
            p.line(x+pos, 168, x+pos, 195, GOLD, 11)
        p.text(x+103, 222, f"第 {i+1} 周", 30, WHITE)
        p.text(x+103, 307, days, 34)
        p.text(x+103, 411, verb, 32, c)
    return p


def projection():
    p = Plate("三个站都要车，以前的两套摆法够吗？",
              "假设每天有两个站各借一辆车。两套摆法能应付下面三天。",
              "有一套得管两天，三个站就都必须放车。")
    p.text(242, 182, "三天的借车记录", 31)
    for i, letters in enumerate(("AB", "AC", "BC")):
        y = 236 + i*77
        p.text(116, y+11, f"第 {i+1} 天", 28, SOFT)
        for j, site in enumerate("ABC"):
            x = 229+j*80
            p.dot(x, y, 31, TEAL if site in letters else WHITE, LINE, 1)
            p.text(x, y+11, site if site in letters else "–", 32, WHITE if site in letters else SOFT)
    p.path("M440 236 H464 V313 H440", INK, 4)
    p.arrow(464, 274, 523)
    p.text(730, 183, "假如前两天用同一套", 29)
    for j, site in enumerate("ABC"):
        x = 596+132*j
        bike(p, x, 279, .55)
        p.text(x, 348, site, 32, TEAL)
    p.text(730, 417, "三个站同时借也够", 32)
    return p


def ratio():
    p = Plate("只看两天的借车记录，会少备几辆？",
              "六天换六个站，每天只在一个站借一辆。车要提前摆好。",
              "只看两天要 2 辆，六天都要够用就得备 3 辆。")
    for i, label in enumerate(("只看任意两天", "用两套摆法覆盖六天")):
        p.text(239+468*i, 181, label, 32)
    p.line(460, 157, 460, 427)
    for x, site in [(151, "A"), (314, "B")]:
        bike(p, x, 273, .72)
        p.text(x, 350, site, 32, TEAL)
    p.text(232, 417, "一套，各放 1 辆", 29)
    for j, group in enumerate(("ABC", "DEF")):
        y = 250 + j*87
        p.text(565, y+10, f"方案{'甲乙'[j]}", 29, SOFT)
        for i, site in enumerate(group):
            p.dot(678+i*89, y, 34, TEAL if j == 0 else INK)
            p.text(678+i*89, y+11, site, 32, WHITE)
    p.text(705, 422, "每天只用其中一套", 29)
    return p


def mixed():
    p = Plate("两种读头搭配，能少装几个？",
              "转盘有 15 个槽，每个读头看连续几格，允许一个读错。",
              "混搭只要 23 个，同一段也不用装两遍。")
    for j, (label, total) in enumerate((("每个看 3 格", 24), ("每个看 5 格", 25), ("3 格和 5 格混搭", 23))):
        y = 183 + j*93
        p.text(37, y+22, label, 29, INK, 700, "start")
        for i in range(total):
            p.box(283+i*21, y-13, 16, 45, TEAL if j == 2 else "#6b8088", 3)
        p.text(858, y+22, f"{total} 个", 33, TEAL if j == 2 else INK)
    p.text(480, 437, "前两行允许在同一段重复安装。每一竖条代表一个读头。", 26, SOFT, 400)
    return p


def network():
    p = Plate("每一小段都有备用线，整张网就稳了吗？",
              "同一个 16 站环网。橙色是选中的站，数一数有几条线连向外面。",
              "只查连续的一段，会漏掉分成两段的薄弱处。")
    for cx, split in [(248, False), (712, True)]:
        def pos(i):
            return cx+102*cos(i*pi/8-7*pi/16), 280+102*sin(i*pi/8-7*pi/16)
        def inside(i):
            return (i % 8 if split else i) < 4
        edges = [(i, (i+1) % 16) for i in range(16)]
        edges += [(a+i, a+8+j) for a in (0, 4) for i in range(4) for j in range(4) if i != j]
        crossing = 0
        for strong in (False, True):
            for i, j in edges:
                if (inside(i) != inside(j)) == strong:
                    crossing += strong
                    p.line(*pos(i), *pos(j), RED if strong else LINE, 4 if strong else 2)
        for i in range(16):
            p.dot(*pos(i), 12, GOLD if inside(i) else INK, WHITE, 2)
        p.text(cx, 153, "两段一起看" if split else "只看一段", 29)
        p.text(cx, 435, f"{crossing} 条通向外面", 32, RED)
    return p


def methods():
    p = Plate("同一段海温记录，能问出两种问题",
              "这条示意曲线先平缓，后来波动变大。两种算法各看什么？",
              "同一份数据可以有多种用途，关键是先想清要问什么。")
    p.line(54, 218, 906, 218)
    pts = [(54+i*2, 218-((15 if i < 210 else 59)*sin(i*pi/35))) for i in range(421)]
    p.path("M"+" L".join(f"{x} {y:.2f}" for x, y in pts), TEAL, 6)
    p.path("M89 253 v12 h140 v-12", RED, 4)
    p.path("M477 287 v11 H897 v-11", RED, 4)
    p.line(471, 320, 471, 423)
    for x, question, label in [(240, "多久重复一回？", "傅里叶分析"),
                               (708, "哪段时间波动更强？", "小波分析")]:
        p.text(x, 358, question, 32)
        p.text(x, 419, label, 33, TEAL)
    return p


def evidence():
    p = Plate("有人来看，能说明有人会长期参与吗？",
              "一次征集请大家举例，说说数学在现实里有什么用。",
              "浏览量能看出关注度，推不出长期投稿人数。")
    for x, value, label in [(166, "约 8.1 万", "浏览次数"), (480, "30", "回答条数"),
                             (794, "？", "长期投稿人数")]:
        p.text(x, 349, value, 52, RED if x == 794 else INK)
        p.text(x, 410, label, 31, SOFT)
    p.path("M90 211 Q166 126 242 211 Q166 296 90 211 Z", TEAL, 6, ICE)
    p.dot(166, 211, 30, TEAL)
    p.dot(175, 202, 9, WHITE)
    p.path("M422 166 H538 Q551 166 551 180 V228 Q551 242 538 242 H490 L447 266 V242 H422 "
           "Q410 242 410 228 V180 Q410 166 422 166Z", TEAL, 6, ICE)
    for x in (450, 480, 510):
        p.dot(x, 204, 7, TEAL)
    for x in (749, 839, 794):
        dy = 19 if x == 794 else 0
        p.dot(x, 182+dy, 19, BLUSH, RED, 5)
        p.path(f"M{x-32} {242+dy} q1 -36 32 -36 q31 0 32 36 Z", RED, 5, BLUSH)
    return p


def catalog():
    p = Plate("同样是平分，能用同一个办法吗？",
              "两个人分东西，谁都想分得一样多。能不能切开，决定了结果。",
              "先看现实中允许做什么，再决定用哪种数学工具。")
    p.line(480, 165, 480, 430)
    p.text(242, 186, "一块展板", 31)
    p.text(717, 186, "五个完整的苹果", 31)
    p.box(86, 225, 147, 118, ICE, 3, TEAL, 3)
    p.box(250, 225, 147, 118, MINT, 3, TEAL, 3)
    for x in (86, 250):
        p.text(x+74, 295, "一半", 31, TEAL)
    for x in [572, 636, 719, 804, 868]:
        p.path(f"M{x} 260 q-36 -18 -25 24 q10 43 25 30 q15 13 25 -30 q11 -42 -25 -24Z",
               RED, 3, GOLD if x == 719 else BLUSH)
        p.path(f"M{x} 254 q0 -16 16 -20", TEAL, 5)
    p.text(719, 356, "多一个", 26, RED)
    p.text(242, 418, "能切开，各分一半", 31, TEAL)
    p.text(717, 418, "不能切，数量分不平", 31, RED)
    return p


def slashes():
    p = Plate("只看地板上的斜线，能认出自己在哪吗？",
              "两个地方的 5 × 5 窗口只差三笔。橙色格里，斜线的方向相反。",
              "这块特制方格板上，错一笔也能认出位置与朝向。")
    words = list(run_path(str(ROOT/"spectre"/"verify.py"))["slash"](249))
    pair = (words[19*4], words[(5*20+11)*4])
    if (pair[0] ^ pair[1]).bit_count() != 3:
        raise ValueError("Illustrated slash windows changed")
    for x, value, label in zip((65, 389), pair, ("第一处", "第二处")):
        for j in range(25):
            a, b = x + j%5*47, 148 + j//5*47
            diff = (pair[0] ^ pair[1]) >> j & 1
            p.box(a, b, 44, 44, GOLD if diff else ICE, 3)
            left, right = (36, 8) if value >> j & 1 else (8, 36)
            p.line(a+8, b+left, a+36, b+right, RED if diff else INK, 5)
        p.text(x+115, 426, label, 31)
    p.text(786, 214, "400 个位置", 34, TEAL)
    p.text(786, 275, "4 种朝向", 34, TEAL)
    p.line(662, 315, 905, 315)
    p.text(786, 372, "每格一条斜线", 29, SOFT)
    p.text(786, 413, "共画 576 条", 29, SOFT)
    return p


PLATES = {
    "methods": methods,
    "evidence": evidence,
    "catalog": catalog,
    "spectre/slashes": slashes,
    "overview": overview,
    "row-erasure/intro": marker,
    "spectre/intro": floor,
    "coverage/intro": lights,
    "identifiability/intro": identify,
    "fair-queries/intro": books,
    "burst-starts/intro": burst,
    "burst-starts/boundary": boundary,
    "bike-menus/intro": bike_intro,
    "bike-menus/plan": plan,
    "bike-menus/projection": projection,
    "bike-menus/ratio": ratio,
    "mixed": mixed,
    "network-cut": network,
}


def build(check=False):
    targets = {ROOT / (name + ".svg"): draw for name, draw in PLATES.items()}
    for module in (basics, counting, shapes, uses):
        for name, draw in module.PLATES.items():
            target = ROOT.parent / "illustrations" / "plates" / (name + ".svg")
            if target in targets:
                raise ValueError(f"Duplicate figure: {name}")
            targets[target] = draw
    for target, draw in targets.items():
        svg = draw().finish()
        if check:
            if target.read_text(encoding="utf8") != svg:
                raise ValueError(f"Regenerate {target.name} with python figures.py")
        else:
            target.parent.mkdir(exist_ok=True)
            target.write_text(svg, encoding="utf8", newline="\n")
    print(f"{len(targets)} diagrams {'checked' if check else 'written'}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    build(parser.parse_args().check)
