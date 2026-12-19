"""Two lessons on what the lamps of a wheel can and cannot reveal."""
from math import cos, pi, sin

from stage import INK, TEAL, RED, GOLD, MINT, PALE, WHITE, LINE, SOFT, BG


def ball(c, x, y, r=25, delay=0):
    c.dot(x, y, r, RED, WHITE, 3, delay=delay)
    c.dot(x-r*.25, y-r*.32, r*.21, PALE, delay=delay)


def bulb(c, x, y, bright, r=35, delay=0):
    c.dot(x, y, r, GOLD if bright else INK, INK, 3, delay=delay)
    c.text(x, y, "亮" if bright else "灭", min(r, 33), INK if bright else WHITE, delay=delay)


def wheel(c, x, n, colors, label="", token=None, cuts=(), marked=(), sweep=0):
    """The first slot begins at noon. A cut is a diameter through two gaps."""
    def pt(i, radius):
        t = 2*pi*i/n
        return x+radius*sin(t), 210-radius*cos(t)

    for j in range(n):
        delay = sweep*j/n
        # Short strips approximate an annular sector without needing a path renderer.
        outer = [pt(j+.04+.92*k/6, 191) for k in range(7)]
        inner = [pt(j+.04+.92*k/6, 115) for k in range(6, -1, -1)]
        c.poly(outer+inner, colors[j], delay=delay)
        if n <= 16 and j != token:
            c.text(*pt(j+.5, 153), str(j), 34 if n == 8 else 29,
                   WHITE if colors[j] in (TEAL, RED, INK) else INK, delay=delay)
    if token is not None:
        ball(c, *pt(token+.5, 153), 30, delay=.32)
    if label:
        c.text(x, 210, label, 40)
    for k, j in enumerate(cuts):
        t = .25+.47*k/len(cuts)
        c.line(*pt(j, 196), *pt(j+n/2, 196), RED if k == 0 else TEAL,
               6 if k == 0 else 3, delay=t)
    for j in marked:
        c.dot(*pt(j+.5, 155), 13, GOLD, INK, 3, delay=.28)


def tag(c, x, y, w, caption, delay=.36, color=TEAL, size=42):
    c.box(x-w/2, y-45, w, 90, MINT if color == TEAL else PALE, 19, delay=delay)
    c.text(x, y, caption, size, color, delay=delay)


def intro(c, step):
    if step == 0:
        wheel(c, 236, 30, [MINT]*30, "30 格", token=2)
        for j, question in enumerate(("甲   前半圈还是后半圈？", "乙   单号格还是双号格？")):
            y, t = 88+127*j, .19+.23*j
            c.box(510, y-51, 630, 102, WHITE, 23, LINE, delay=t)
            c.text(825, y, question, 39, delay=t)
        c.text(825, 348, "哪一题要装更多灯？", 48, TEAL, delay=.63)
        return
    token = 2 if step in (2, 4) else 6 if step == 3 else None
    wheel(c, 235, 8, [TEAL]*4+[LINE]*4, "转盘", token=token)
    c.text(799, 64, "读头只看绿色的半圈", 41)
    for i in range(8):
        d = .23+.09*i if step == 1 and i < 4 else 0
        c.box(502+76*i, 130, 69, 74, TEAL if i < 4 else LINE, 10, delay=d)
        c.text(537+76*i, 167, str(i), 37, WHITE if i < 4 else INK, delay=d)
    if step == 1:
        c.line(511, 230, 792, 230, TEAL, 7, delay=.55)
        c.text(654, 293, "前半圈", 40, TEAL, delay=.55)
        c.text(958, 293, "后半圈", 40, SOFT, delay=.62)
    else:
        ball(c, 537+76*token, 167, 26, delay=.32)
        c.text(633, 311, f"球在 {token} 号", 39)
        c.arrow(765, 311, 840, 311)
        bulb(c, 934, 311, step != 3, 53, .45 if step < 4 else 0)
        if step == 4:
            c.arrow(1004, 311, 1050, 311, RED, delay=.43)
            bulb(c, 1119, 311, False, 51, .53)
            c.text(1106, 395, "报反了", 27, RED, delay=.53)


def votes(c, step):
    # Rows are separate possible worlds, each with at most one incorrect lamp.
    if step == 0:
        c.text(601, 48, "两盏灯都看前半圈", 43)
        bulb(c, 473, 206, True, 79, .22)
        bulb(c, 727, 206, False, 79, .42)
        c.text(600, 360, "前半圈，还是后半圈？", 46, TEAL, delay=.62)
        return
    count = 2 if step < 4 else 3
    c.text(143, 41, "球在哪", 33, SOFT)
    c.text(433, 41, "正常时", 33, SOFT)
    c.text(893, 41, "错一盏后", 33, SOFT)
    for row, name in enumerate(("前半圈", "后半圈")):
        if row == 1 and step in (1, 4):
            continue
        y = 132+row*126
        c.box(17, y-50, 1166, 100, WHITE, 19)
        c.text(143, y, name, 39, TEAL if row == 0 else INK)
        c.arrow(622, y, 703, y, SOFT)
        for j in range(count):
            dx = (j-(count-1)/2)*100
            bulb(c, 433+dx, y, row == 0)
            bad = j == (count-1 if row == 0 else 0)
            delay = .38 if step in (1, 4) or (row == 1 and step in (2, 5)) else 0
            if bad:
                c.box(893+dx-44, y-44, 88, 88, RED, 44, delay=delay)
            bulb(c, 893+dx, y, (row == 0) != bad, delay=delay)
    msg = {1:"第二盏把亮报成灭", 2:"第一盏把灭报成亮",
           3:"同一个结果，可能来自两边", 4:"3 盏里至少有 2 盏说真话",
           5:"两亮一灭，球一定在前半圈", 6:"原本差 3 处，各错 1 处，还差 1 处"}[step]
    if step in (3, 6):
        if step == 3:
            c.box(781, 77, 224, 237, None, 21, RED, 5, delay=.27)
        else:
            c.box(836, 77, 114, 237, None, 21, TEAL, 5, delay=.27)
    tag(c, 600, 363, 920, msg, .54, RED if step < 4 else TEAL, 38)


def answer(c, step):
    halves = [TEAL]*15+[GOLD]*15
    parity = [TEAL, GOLD]*15
    if step in (0, 1, 10):
        for j, colors in enumerate((halves, parity)):
            x = 319+562*j
            if step == 0 and j == 1:
                c.text(881, 131, "3 个读头", 69, TEAL, delay=.28)
                for k in range(3):
                    bulb(c, 776+105*k, 266, k != 2, 38, .39+.09*k)
                break
            question = "问单双" if j else "问前后"
            wheel(c, x, 30, colors, question if step < 10 else "",
                  sweep=.52 if step == 1 and j else 0)
            if step == 10:
                c.text(x, 173, question, 35, SOFT)
                c.text(x, 245, "45 个" if j else "3 个", 48, TEAL, delay=.15+.32*j)
        if step == 10:
            c.text(600, 210, "15 倍", 42, RED, delay=.54)
        return
    if step in (2, 3):
        wheel(c, 234, 30, halves, "看半圈" if step == 2 else "", cuts=(0,) if step == 3 else ())
        c.text(798, 65, "一个读头看 0 到 14 号", 41)
        if step == 2:
            ball(c, 583, 193, 40)
            c.arrow(662, 193, 950, 193, delay=.22)
            bulb(c, 1022, 193, True, 42, .33)
            c.text(804, 334, "绕一圈，亮灭切换几次？", 42, TEAL, delay=.46)
            return
        for k, (num, bright) in enumerate(((29, False), (0, True), (1, True), (14, True), (15, False))):
            x = 537+135*k
            c.text(x, 154, str(num), 34, SOFT)
            bulb(c, x, 230, bright, 39, .11*k)
        for x in (605, 1010):
            c.line(x, 124, x, 291, RED, 6, delay=.35)
        c.text(804, 348, "只有进入和离开时才变灯", 40, RED, delay=.46)
        return
    if step in (4, 5):
        wheel(c, 234, 30, parity, "30 道缝")
        c.text(807, 67, "每道缝两侧的答案都不同", 37)
        c.text(807, 161, "30 道缝   ×   3 盏灯", 46, TEAL)
        c.text(807, 236, "至少要变 90 次", 44, delay=.4 if step == 4 else 0)
        if step == 5:
            tag(c, 807, 344, 651, "每盏灯最多管两道缝", .42, size=38)
        return
    if step in (6, 7, 8, 9, 11):
        wheel(c, 237, 30, halves if step == 6 else [LINE]*30,
              cuts=(0,) if step < 8 else tuple(range(15)), marked=(3, 22) if step == 9 else ())
        if step <= 7:
            c.text(811, 72, "一刀穿过圆心", 47)
            c.text(811, 151, "两端各对准一道缝", 38, SOFT, delay=.37 if step == 6 else 0)
            if step == 6:
                tag(c, 811, 306, 602, "一刀分出两个半圈", .63)
            else:
                for k in range(3):
                    bulb(c, 690+121*k, 261, True, 43, .2+.11*k)
                c.text(811, 365, "3 个读头看同一侧", 42, TEAL, delay=.55)
        elif step in (8, 11):
            c.text(811, 78, "30 道缝，两两相对", 43)
            c.text(811, 186, "一共 15 刀", 53, TEAL, delay=.32)
            if step == 11:
                tag(c, 811, 329, 664, "15 刀 × 每刀 3 个 = ？", .51)
            else:
                tag(c, 811, 329, 664, "15 × 3 = 45 个读头", .3)
        else:
            c.text(811, 74, "黄点是球的两个可能位置", 39)
            c.text(811, 145, "红线把它们分在两侧", 36, RED, delay=.29)
            for j in range(3):
                bulb(c, 678+133*j, 247, True, 38, .4)
                bulb(c, 678+133*j, 350, False, 38, .53)
            c.text(543, 247, "右边", 31)
            c.text(543, 350, "左边", 31)


def mixed(c, step):
    if step == 0:
        wheel(c, 254, 15, [MINT]*15, "15 格", token=6)
        c.text(823, 111, "目标变了", 42, SOFT)
        c.text(823, 212, "找出准确格号", 60, TEAL, delay=.29)
        c.text(823, 319, "仍允许 1 盏灯报反", 39, delay=.6)
        return
    if step in (1, 2):
        for j, (label, n, d) in enumerate((("全看 3 格", 24, .14), ("全看 5 格", 25, .5),
                                           ("两种混用", 23, .29))):
            if j == 2 and step == 1:
                break
            y = 65+114*j
            t = d if step == 1 or j == 2 else 0
            c.text(132, y, label, 37)
            for i in range(n):
                color = (GOLD if i == 22 else TEAL) if j == 2 else SOFT
                c.box(273+i*29, y-28, 22, 56, color, 5, delay=t)
            c.text(1091, y, f"{n} 个", 45, TEAL if j == 2 else INK, delay=t)
        c.text(600, 385, "每条竖线是一个读头，允许重复安装" if step == 1
               else "22 个看 3 格，最后 1 个看 5 格", 34, TEAL if step == 2 else SOFT, delay=.57)
    elif step == 3:
        c.text(600, 66, "每个位置，有 24 种可能的读数", 46)
        c.box(105, 142, 358, 100, MINT)
        c.text(284, 192, "全对  1 种", 43, TEAL)
        c.text(511, 192, "+", 53)
        c.box(559, 142, 536, 100, PALE)
        c.text(827, 192, "任意一盏错  23 种", 42, RED)
        tag(c, 600, 351, 909, "15 × 24 = 360 种，全能定位", .4)
    else:
        c.text(600, 63, "这次我们只放 1 颗球", 47)
        ball(c, 290, 209, 51)
        c.text(477, 209, "+", 63)
        for j in range(3):
            bulb(c, 651+119*j, 209, j < 2, 46, .12*j)
        c.text(775, 296, "最多错一盏", 34, SOFT)
        c.text(600, 377, "如果几盏灯一起出错，就要重新算", 43, RED, delay=.54)


def draw_single(c, scene, step):
    {"intro": intro, "votes": votes, "answer": answer, "mixed": mixed}[scene](c, step)


SINGLE = [
    ("同一颗红球，两道选择题", "三十格里藏一颗球。问前后，问单双，哪题要装更多灯？", "intro", 0),
    ("读头能看多远？", "先拿八个格子试一试。一个读头只看连着的四格。", "intro", 1),
    ("看见球，灯就亮", "绿色的四格叫前半圈。球在二号，读头看得见，灯就亮。", "intro", 2),
    ("看不见，灯就灭", "把球放到六号，它就在后半圈，灯也就灭了。", "intro", 3),
    ("有一盏灯可能报反", "麻烦来了。有一盏灯可能报反，该亮的时候偏偏灭了。", "intro", 4),
    ("两盏灯够吗？", "装两盏灯都看前半圈。一亮一灭，你猜球在哪边？", "votes", 0),
    ("第一种可能", "球在前半圈，两盏本来都该亮，第二盏报反了。", "votes", 1),
    ("第二种可能", "球也可能在后半圈，本来都该灭，第一盏报反了。", "votes", 2),
    ("同样的灯，两种答案", "看右边，两行一模一样。光凭这两盏灯，没法保证答对。", "votes", 3),
    ("第三盏灯有什么用？", "换成三个独立读头，都看前半圈。至少两盏灯说真话。", "votes", 4),
    ("看哪种灯更多", "所以只要两盏灯亮，球就一定在前半圈。后半圈最多亮一盏。", "votes", 5),
    ("为什么要差三处？", "原本差三处，哪怕两种情况各错一盏，还会留下一处差别。", "votes", 6),
    ("转盘放大到 30 格", "换成三十格。每个读头看半圈，问前后，三个照样够。", "answer", 0),
    ("换个小盘，能省灯吗？", "先打个小赌。换成十五格找准球的位置，读头看得越远越省吗？", "mixed", 0),
    ("读头能看三格或五格", "只用看三格的，最少装二十四个。只用看五格的，要二十五个。", "mixed", 1),
    ("混着装能更省", "把二十二个看三格的，配上一个看五格的，二十三个就够了。", "mixed", 2),
    ("怎么核对？", "每格试一次全对，再轮流让一盏灯报反。三百六十次都找对了。", "mixed", 3),
    ("回到三十格，每盏看半圈", "回到开头的三十格。看右边，改问单双，球每挪一格，答案都变。", "answer", 1),
    ("跟着一盏灯看", "现在只盯住看零到十四号的灯。你猜球绕一圈，灯会变几次？", "answer", 2),
    ("每圈只变两次", "绕一圈，只在进来和出去时变灯。一个读头只管两道缝。", "answer", 3),
    ("每道缝要有三盏灯变", "记得刚才的三盏灯吗？三十道缝，每道至少变三盏，合计至少九十次。", "answer", 4),
    ("能不能一次管好两道缝？", "一个读头只贡献两次。必须把两道缝配成一对，才能刚好用足。", "answer", 5),
    ("借一把披萨刀", "把转盘想成披萨。从一道缝穿过圆心，切到对面那道缝。", "answer", 6),
    ("一刀，两道缝", "每切一刀，装三个读头看同一侧。两头的缝就都管到了。", "answer", 7),
    ("现在轮到你来算", "三十道缝能切十五刀，每刀三个读头。你算算，总共得装几个？", "answer", 11),
    ("一盏也没浪费", "四十五个！每个管两道缝，正好九十次变化。少一个就不够。", "answer", 8),
    ("隔得远的格子呢？", "随便挑两个格子，总有一刀把它们隔开。那三盏灯就都不同。", "answer", 9),
    ("两道题到底差多少？", "问单双，用灯数是问前后的十五倍。没想到连格号也能读准。", "answer", 10),
    ("先说清楚什么会出错", "这些数字只算一颗球，最多一盏灯报反。几盏一起坏就得重算。", "mixed", 4),
]


DOUBLE = [
    ("看远一点，还是看近一点？", "用六十个读头找一颗球。让一半读头少看一格，反而能找得更准吗？", "sites", 0),
    ("靠灯找球", "每个读头都管一段格子。能看见球，灯就亮，看不见就灭。", "sites", 5),
    ("先把这段转盘展开", "从二十四号开始，顺着走。走完二十九号，下一格又是零号。", "sites", 1),
    ("每个起点装两个读头", "三十格，每格装两个读头。一个看五格，一个看六格，都算起点。", "sites", 2),
    ("一次故障能影响四盏灯", "一次故障可能连累相邻两个起点，四盏灯都可能乱报。", "sites", 3),
    ("只有灯号，没有故障提示", "你不知道故障出在哪儿。要是球在二十九号或零号，能分清吗？", "sites", 4),
    ("先找出有用的灯", "从二十四号看六格，刚好看到二十九号，看不到零号。", "span", 0),
    ("还有谁能分清？", "从二十五号看五格，也正好停在二十九号这里。", "span", 1),
    ("从零号出发呢？", "零号的两个读头恰好相反。它们看得见零号，看不见二十九号。", "span", 2),
    ("只需盯住三个起点", "其他读头要么两格都看见，要么都看不见。所以只比较这三处。", "span", 3),
    ("每对灯，左短右长", "先看第一行。球在二十九号时，二十四号只有看六格的灯亮。", "lamps", 0),
    ("换个位置比较", "球在零号，第二组只有右边亮，最后一组两盏都亮。", "lamps", 1),
    ("第一种可能", "假如球在二十九号，前两组一起出故障，改成第二行的样子。", "lamps", 2),
    ("第二种可能", "假如球在零号，这次故障在零号和一号。只让零号两盏都灭。", "lamps", 3),
    ("谁也猜不准", "看看两行灯，完全一样。每一行都只需要发生一次故障。", "lamps", 4),
    ("少看一格会发生什么？", "把五格改成四格。要让它看到二十九号就停，你会从几号开始？", "span", 4),
    ("起点挪了一格", "同样要看到二十九号就停，短读头得从二十六号开始。", "span", 5),
    ("三个起点不再相邻", "这下，能分清两格的三个起点，是二十四、二十六和零。", "spread", 0),
    ("试着盖住差别", "一次故障只影响相邻两个起点，最多盖住其中一处差别。", "spread", 1),
    ("两段故障也盖不全", "两种可能各放一个框，最多盖住两处。总有一处能分辨。", "spread", 2),
    ("只检查邻居就够了吗？", "再看一块十六格的转盘。我们故意把三十四个读头排得不均匀。", "trap", 0),
    ("十六对邻居，全部通过", "每一对相邻格子都能分清。你觉得这就可以放心了吗？", "trap", 1),
    ("试试三号和十五号", "挑出三号和十五号。能区分它们的灯全挤在最后四个起点。", "trap", 2),
    ("相同的灯，又出现了", "一种可能坏在十二、十三号。另一种坏在十四、十五号。", "trap", 3),
    ("完整检查才发现这一对", "两段刚好盖住全部差别。这个盘唯一会混淆的就是这两个位置。", "trap", 4),
    ("再查最初的三十格", "回到最初的转盘。每个位置都试三十种故障起点，四盏灯随意报。", "check", 0),
    ("全部试一遍", "四盏灯共有十六种对错组合。每套方案都试了一万四千四百次。", "check", 1),
    ("少看一格，结果揭晓", "五格配六格，三十对位置可能认错。四格配六格，一对也没有。", "check", 2),
    ("别只数装了多少盏灯", "先问哪些灯可能一起坏，再把重要的线索分开放。", "check", 3),
]


def _slot(i):
    return 161 + ((i - 24) % 30) * 86


def strip(c, indices, y=68, sweep=0):
    for j in range(12):
        i = (24+j) % 30
        x = _slot(i)
        t = sweep*j/12
        c.box(x-38, y-36, 76, 72, GOLD if i in indices else LINE, 10, delay=t)
        c.text(x, y, str(i), 34, delay=t)


def band(c, start, length, y, delay=0, color=TEAL):
    x = _slot(start)-37
    w = length*86-12
    c.box(x, y-28, w, 56, color, 12, delay=delay)
    c.text(x+w/2, y, f"从 {start} 看 {length} 格", 32, WHITE, delay=delay)


def sites(c, step):
    if step == 0:
        wheel(c, 249, 30, [MINT]*30, "30 格", token=12)
        c.text(822, 66, "两套方案，都是 60 个读头", 39)
        for j, width in enumerate((5, 4)):
            y = 168+99*j
            c.text(587, y, "甲乙"[j], 37, TEAL)
            for k in range(width):
                c.box(652+72*k, y-29, 63, 58, TEAL, 9, delay=.12+.3*j)
            c.text(1084, y, f"{width} 格", 37, delay=.12+.3*j)
        c.text(826, 367, "另外 30 个都看 6 格", 35, SOFT, delay=.61)
        return
    if step == 5:
        for j, y in enumerate((112, 306)):
            c.text(115, y, "能看见" if not j else "看不见", 35, SOFT)
            for i in range(8):
                c.box(230+84*i, y-40, 76, 80, TEAL if i < 5 else LINE, 10)
            ball(c, 268+84*(2 if not j else 6), y, 29)
            c.arrow(932, y, 1003, y)
            bulb(c, 1097, y, not j, 58, .35+.21*j)
        return
    strip(c, (29, 0), sweep=.6 if step == 1 else 0)
    if step == 1:
        c.line(591, 127, 591, 183, SOFT, 5, delay=.4)
        c.arrow(591, 183, 677, 183, delay=.49)
        c.text(600, 280, "29 号和 0 号紧挨着", 53, TEAL, delay=.61)
        c.text(600, 367, "这里只画了转盘的一小段", 32, SOFT)
    if step == 2:
        band(c, 24, 5, 174, .28)
        band(c, 24, 6, 270, .51, INK)
        c.text(865, 174, "短的看 5 格", 39, TEAL, delay=.28)
        c.text(865, 270, "长的看 6 格", 39, delay=.51)
        c.text(600, 371, "30 个起点 × 2 = 60 个读头", 40, SOFT, delay=.65)
    if step == 3:
        c.text(63, 172, "短", 32, SOFT)
        c.text(63, 253, "长", 32, SOFT)
        for j in range(12):
            x = 161+j*86
            for y in (172, 253):
                c.dot(x, y, 26, WHITE, LINE, 4)
                if j < 2:
                    c.dot(x, y, 26, RED, delay=.36)
                    c.text(x, y, "？", 34, WHITE, delay=.36)
        c.box(122, 124, 164, 177, None, 17, RED, 5, delay=.3)
        tag(c, 600, 364, 844, "例如，24 号和 25 号同时出故障", .47, RED, 37)
    if step == 4:
        for i, x in enumerate((330, 875)):
            c.box(x-182, 164, 364, 183, WHITE)
            ball(c, x-94, 254, 44, .26+.15*i)
            c.text(x+40, 254, "0 号" if i else "29 号", 50, delay=.26+.15*i)
        c.text(600, 250, "或", 45, SOFT)


def span(c, step):
    strip(c, (29, 0))
    if step == 2:
        band(c, 0, 5, 178, .24)
        band(c, 0, 6, 258, .34, INK)
        c.text(332, 226, "两条都从 0 开始", 37)
        tag(c, 600, 362, 784, "只看得见 0 号", .48)
    elif step == 3:
        for k, i in enumerate((24, 25, 0)):
            c.arrow(_slot(i), 218, _slot(i), 126, TEAL, 6, delay=.22+.13*k)
        tag(c, 600, 315, 891, "比较 24、25、0 这三个起点", .53)
    else:
        band(c, 24, 6, 171, .22 if step == 0 else 0, INK)
        if step == 0:
            c.line(634, 115, 634, 244, RED, 5, delay=.44)
            tag(c, 600, 330, 824, "看得到 29，看不到 0", .52)
        elif step in (1, 4):
            band(c, 25, 5, 253, .24 if step == 1 else 0)
            if step == 1:
                c.line(634, 115, 634, 298, RED, 5, delay=.44)
                c.text(600, 362, "两条都在 29 号结束", 46, TEAL, delay=.5)
            else:
                c.text(891, 171, "6 格不变", 40)
                c.text(891, 253, "5 格改成 4 格", 40, RED, delay=.39)
                band(c, 25, 4, 345, .41, RED)
                c.text(891, 345, "只能看到 28 号为止", 34, RED, delay=.49)
        else:
            band(c, 26, 4, 253, .35)
            c.line(634, 115, 634, 298, RED, 5, delay=.48)
            c.text(600, 362, "起点从 25 号挪到 26 号", 43, TEAL, delay=.54)


def observed(pos, station, size):
    return (pos-station) % 30 < size


def lamps(c, step):
    c.text(110, 44, "球的位置", 32, SOFT)
    for x, station in zip((393, 705, 1017), (24, 25, 0)):
        c.text(x, 44, f"起点 {station}", 34)
    for row, pos in enumerate((29, 0)):
        if row and step == 0:
            break
        y = 139+row*138
        c.text(110, y, f"{pos} 号", 45, TEAL if row else INK)
        for j, station in enumerate((24, 25, 0)):
            x = 393+312*j
            bad = (not row and j < 2 and step >= 2) or (row and j == 2 and step >= 3)
            t = .36 if (bad and step == 2+row) else 0
            c.box(x-139, y-57, 278, 114, WHITE)
            for z, size in enumerate((5, 6)):
                normal = observed(pos, station, size)
                other = observed(29-pos, station, size)
                start = .22+.1*j if step == row else 0
                a = x+112*z-56
                if not bad or normal == other or t:
                    bulb(c, a, y, normal, 38, start)
                if bad and normal != other:
                    bulb(c, a, y, other, 38, t+.04 if t else 0)
        if not row and step >= 2:
            c.box(255, y-57, 590, 114, None, 17, RED, 6, delay=.32 if step == 2 else 0)
        if row and step >= 3:
            c.box(878, y-57, 278, 114, None, 17, RED, 6, delay=.32 if step == 3 else 0)
    caption = ["每组左灯看 5 格，右灯看 6 格", "先看没有故障时的两行灯",
               "上排红框里的灯可以报反", "下排只让 0 号报反，1 号照常",
               "同一组灯号，两个位置都说得通"][step]
    c.text(600, 384, caption, 38, RED if step >= 2 else TEAL, delay=.48)


def spread(c, step):
    # A frame covers two consecutive starting stations. At most one of 24, 26, 0 fits.
    strip(c, (), 64)
    for j in range(12):
        i = (24+j) % 30
        x = _slot(i)
        if i in (24, 26, 0):
            t = (.25+.14*(24,26,0).index(i)) if step == 0 else 0
            c.box(x-36, 145, 72, 81, TEAL, 12, delay=t)
            c.text(x, 186, str(i), 36, WHITE, delay=t)
        else:
            c.dot(x, 186, 9, LINE)
    if step >= 1:
        c.box(119, 131, 170, 108, None, 20, RED, 7, delay=.27 if step == 1 else 0)
        c.text(204, 278, "第一种", 31, RED, delay=.32 if step == 1 else 0)
    if step >= 2:
        c.box(635, 131, 170, 108, None, 20, RED, 7, delay=.26)
        c.text(720, 278, "第二种", 31, RED, delay=.32)
        c.arrow(472, 273, 372, 219, TEAL, 6, delay=.49)
    text = ("绿色起点能分清 29 号和 0 号", "一个框最多盖住 1 个绿色起点",
            "怎么放这两个框，至少都漏 1 处")[step]
    tag(c, 600, 363, 973, text, .61, size=39)


def check(c, step):
    if step <= 1:
        c.text(194, 64, "球的位置", 37, SOFT)
        c.text(581, 64, "故障起点", 37, SOFT)
        c.text(998, 64, "4 盏灯的对错组合", 34, SOFT)
        for j, x in enumerate((194, 581, 998)):
            if j == 2 and step == 0:
                for i in range(4):
                    c.dot(x+80*i-120, 185, 33, PALE, delay=.48+.04*i)
                    c.text(x+80*i-120, 185, "？", 37, RED, delay=.48+.04*i)
            else:
                d = (.12+j*.16 if step == 0 else 0) if j < 2 else .23
                c.text(x, 184, "30" if j < 2 else "16", 86, TEAL, delay=d)
        for x in (386, 773):
            c.text(x, 184, "×", 62)
        if step == 1:
            tag(c, 600, 336, 730, "每种设计各试 14,400 次", .49)
        else:
            c.text(600, 338, "一盏灯只有两种可能，报对或报反", 39, delay=.55)
    elif step == 2:
        for i, (x, label, result, color) in enumerate(((294, "每处看 5 格和 6 格", "30 对会混淆", RED),
                                                       (906, "每处看 4 格和 6 格", "0 对会混淆", TEAL))):
            c.text(x, 61, label, 37)
            c.text(x, 148, "60 个读头", 48, SOFT)
            tag(c, x, 256, 506, result, .21+.29*i, color, 52)
        c.text(600, 375, "仅限这套转盘和故障规则", 33, SOFT, delay=.64)
    else:
        for j, (y, marks) in enumerate(((99, (0, 1, 6)), (235, (0, 2, 6)))):
            c.text(199, y, "挨着容易混淆" if j == 0 else "分开留住线索", 37, RED if not j else TEAL)
            for k, n in enumerate((24, 25, 26, 27, 28, 29, 0)):
                x = 438+105*k
                t = .37 if j else 0
                c.box(x-44, y-44, 88, 88, (TEAL if j else RED) if k in marks else LINE, 13, delay=t)
                c.text(x, y, str(n), 39, WHITE if k in marks else INK, delay=t)
        c.text(600, 366, "故障最多影响相邻的两个起点", 38, SOFT, delay=.62)


def trap(c, step):
    colors = [TEAL if step == 1 else MINT]*16
    if step >= 2:
        colors[3] = colors[15] = RED
    wheel(c, 230, 16, colors, "16 格", sweep=.55 if step == 1 else 0)
    if step == 0:
        c.text(804, 65, "各处读头数量不同", 42)
        for j in range(16):
            x = 477+j*43
            count = (1, 0, 2, 2, 2, 2, 4, 4)[j//2]
            for i in range(count):
                c.dot(x, 276-44*i, 17, TEAL, delay=.05+.03*j)
            c.text(x, 330, str(j), 26, SOFT)
        c.text(807, 393, "34 个读头，分布示意", 28, SOFT, delay=.53)
    elif step == 1:
        c.text(804, 109, "只检查相邻格", 42, SOFT)
        c.text(804, 218, "16 对全通过", 65, TEAL, delay=.32)
        c.text(804, 328, "隔得远的呢？", 43, delay=.59)
    else:
        c.text(808, 65, "3 号和 15 号的差别只在", 40)
        for j in range(4):
            x = 583+150*j
            delay = .24+.07*j if step == 2 else 0
            c.box(x-59, 136, 118, 100, TEAL, 13, delay=delay)
            c.text(x, 186, str(12+j), 49, WHITE, delay=delay)
        if step > 2:
            for j in (0, 1):
                delay = .19+.27*j if step == 3 else 0
                c.box(513+300*j, 124, 290, 124, None, 18, RED, 6, delay=delay)
                c.text(658+300*j, 295, "球在 3 号时" if not j else "球在 15 号时", 31, RED, delay=delay)
        if step == 4:
            c.text(807, 377, "只有这一对可能认错", 41, RED, delay=.48)
        elif step == 2:
            c.text(807, 329, "最后 4 个起点", 47, TEAL, delay=.57)


def draw_group(c, scene, step):
    {"sites": sites, "span": span, "lamps": lamps, "spread": spread,
     "check": check, "trap": trap}[scene](c, step)


EPISODES = {
    "identifiability": ("换个问法，要多装几盏灯？", SINGLE, draw_single),
    "burst-starts": ("少看一格，能找得更准吗？", DOUBLE, draw_group),
}


BEATS = {
    "identifiability": {"ask": [6, 14, 19, 25], "turn": [9, 12, 16, 20], "peak": 28, "close": 29},
    "burst-starts": {"ask": [6, 16, 22], "turn": [15, 20, 25], "peak": 28, "close": 29},
}
