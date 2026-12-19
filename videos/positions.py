"""Two narrated, data-backed lessons on location from partial views."""
import csv
from functools import lru_cache
from math import sqrt
from pathlib import Path
from runpy import run_path

from stage import BG, GOLD, INK, LINE, MINT, PALE, RED, SOFT, TEAL, WHITE


ROOT = Path(__file__).resolve().parents[1] / "research"

ROWS = [
    ("小车拍了两张照片", "两张照片只差一格。你猜，仓库小车会把它们当成同一个地方吗？", "flip", -1),
    ("照片只有 16 格", "每张照片有四行四列。我们要找出照片的左上角在哪儿。", "map", 1),
    ("每个格子都能当起点", "假设地面图案有六十四行、八列，上下左右都能接起来。", "size", 0),
    ("每个格子都能当起点", "六十四乘以八，照片就有五百一十二个可能的起点。", "size", 1),
    ("偏偏中间被挡住了", "现在，一条污渍挡住了第三行。剩下十二格，够用吗？", "shade", 0),
    ("先试原来的地面图案", "先看老图案上的两个地方。你来找找，哪一行能分清它们？", "pair", 0),
    ("找找两张照片哪里不同", "前两行和最后一行都一样，只有第三行能看出区别。", "pair", 1),
    ("盖住第三行", "盖住第三行，左右两边剩下的每一行就都一样了。", "pair", 2),
    ("问题出在地面图案上", "如果同一张照片能在两处拍到，猜哪边都可能错。", "pair", 3),
    ("换一种铺法", "能不能改一改地面呢？每一行都用这样一条八格纸带。", "strip", 0),
    ("有两格可以自由涂色", "两个问号可以各自涂成黑色或白色，用来记录额外信息。", "strip", 1),
    ("把纸带向左挪", "铺下一行时把纸带向左挪，挪出去的格子从右边补回来。", "strip", 2),
    ("改变每一行挪动的步数", "我们重新安排了每一行挪几步。再看刚才那两个地方。", "pair", 4),
    ("只看第一格就能分开了", "现在即使挡住第三行，左上角也能分出一白一黑。", "pair", 5),
    ("轮到你来找位置", "换一张照片试试。最开始，五百一十二个位置都有可能。", "filter", 0),
    ("先比第一行", "先把第一行跟各处对一遍。只有六十四处和它一样。", "filter", 1),
    ("再比第二行", "接着比第二行。这六十四处里面，只剩下八处符合。", "filter", 2),
    ("跳过挡住的那行", "第三行被挡住了，直接比最后一行。八处里只剩一处。", "filter", 3),
    ("找到照片的左上角", "行号和列号都从零开始数。答案是行号九，列号一。", "map", 2),
    ("换种涂法还行吗？", "看得见的三行，各有一格能自由涂色，合起来有八种涂法。", "test", 0),
    ("每一种情况都试", "每个位置都试这八种涂法，再轮流挡住四行中的一行。", "test", 1),
    ("全都能找回起点", "一万六千三百八十四种情况，每次都能找回正确位置。", "test", 2),
    ("回到开头的两张照片", "再看开头这两张照片。差别就在左上角，一白一黑。", "flip", 0),
    ("认得出自己看错了吗？", "小车把白格看成了黑格。你猜它会发现错误，还是认错地方？", "flip", 3),
    ("它会认成另一个地点", "它根本发现不了！这张错的照片，正好对应行号八、列号七。", "flip", 1),
    ("什么时候能放心用？", "所以得知道挡住了哪一行，方向也要对，剩下的格子得看准。", "flip", 2),
    ("目前验证到哪一步？", "小车只是个例子。方格已经全部核对过，真相机还得实测。", "map", 3),
]

TILES = [
    ("24 张贴纸，400 个地点", "给你二十四张贴纸，能让扫地机器人认出四百个地方吗？", "board", 0),
    ("只许停在 400 个点", "我们在一块拼花地板上，选了四百个地方让它停。", "board", 1),
    ("放大脚下这块地方", "每次停下，只看正下方这一小块。灰点代表每块砖的中心。", "board", 2),
    ("两张照片，能分清吗？", "看这两处，砖的位置和朝向都一样。单靠花纹分不清。", "views", 0),
    ("给地板贴上红色贴纸", "那就在乙地贴一张红贴纸，甲地什么都不贴。", "toy", 1),
    ("万一相机没看见呢？", "可是，万一相机把这张贴纸漏掉了，两张照片就都空了。", "toy", 2),
    ("贴两张，够不够？", "相机可能漏看，也可能多看一张。你觉得乙地贴两张够吗？", "toy", 3),
    ("看错有两种可能", "在甲地，地上有个污点，相机可能把它当成贴纸。", "toy", 4),
    ("看错有两种可能", "在乙地，又可能看漏右边那张。两次拍到的还是一样。", "toy", 5),
    ("关键在于三处不同", "怎么才能保证分得清？要让两个地方至少有三处不同。", "views", 1),
    ("把三处单独拿出来", "看圈出来的三处。甲地只有一张，乙地在另两处各有一张。", "views", 2),
    ("相机说一张也没有", "如果这三处都没拍到贴纸，你猜机器人现在在哪儿？", "decode", 0),
    ("哪边只要看错一次？", "如果在甲地，漏看一张就说得通。在乙地得漏看两张。", "decode", 1),
    ("只允许看错一处", "相机最多看错一处，所以在这两个地方里，只能选甲。", "decode", 2),
    ("为什么三处就够？", "两边各看错一处，最多掩盖两处差别，至少还剩一处。", "why", 0),
    ("如果能重做地板呢？", "如果可以重新铺地板，还能试试方格。每格画一条斜线。", "slashes", 0),
    ("斜线也能帮忙认路", "这块板上，只看五行五列，读错一笔也能辨认位置和朝向。", "slashes", 1),
    ("回到整块地板", "四百个地点里，有一百六十九个，光看砖的排法就能认出。", "board", 3),
    ("一共有多少对会认错？", "把照片两两比较，有一百五十四对花纹相同，要靠贴纸区分。", "board", 4),
    ("一张贴纸能帮好几次忙", "附近拍的照片有重叠，一张贴纸可以出现在好几张照片里。", "board", 5),
    ("只能在原地板上贴", "回到这块地板。用好每处重叠，你觉得二十四张够不够？", "budget", 0),
    ("怎么算都逃不开的要求", "我们挑出六十组难分的照片，算出每组至少要看到几张贴纸。", "score", 0),
    ("用打分来避免重复计算", "给这些组分别打分，设计成每张贴纸总共最多贡献十万分。", "score", 1),
    ("24 张过不了这条线", "二十四张最多拿二百四十万分，离最低要求还差三万多。", "score", 2),
    ("只差这一张", "二十四张怎么贴都不够。可只要多一张，贴在这二十五处就行！", "board", 6),
    ("把每一种看错都试一遍", "每个位置都试过了。看漏一张，或多看出一张，都能定位。", "board", 7),
    ("地板模型的适用条件", "两种办法都得看清格子或砖缝。实际机器人的表现还要测。", "slashes", 2),
]


BEATS = {
    "row-erasure": {"ask": [1, 6, 24], "turn": [8, 14, 18, 22], "peak": 25, "close": 27},
    "spectre": {"ask": [7, 12, 21], "turn": [9, 14, 17, 20, 24], "peak": 25, "close": 27},
}

def _tag(c, x, y, w, label, size=36, color=TEAL, delay=0):
    c.box(x-w//2, y-38, w, 76, MINT if color == TEAL else PALE, r=20, delay=delay)
    c.text(x, y, label, size, color, delay=delay)


def _camera(c, x, y):
    """A small top view of the hypothetical cart and downward camera."""
    for h in (-59, 41):
        for v in (-48, 15):
            c.box(x+h, y+v, 18, 33, INK, r=6)
    c.box(x-47, y-58, 94, 116, TEAL, r=18, outline=INK, width=3)
    c.dot(x, y, 32, WHITE)
    c.dot(x, y, 22, INK)
    c.dot(x+6, y-6, 7, MINT)
    c.box(x-20, y-52, 40, 8, GOLD, r=4)


@lru_cache(maxsize=1)
def _rows():
    model = run_path(str(ROOT / "row-erasure" / "verify.py"))
    old, new = [model["make_array"](model[key]) for key in ("PAPER", "ALTERNATE")]

    def assign(rows, start, col, bits):
        values = iter(bits)
        return ["".join(next(values) if z == "?" else z for z in r[col:col+4])
                for r in rows[start:start+4]]

    old_pair = [assign(old, i, j, "0000") for i, j in ((0, 0), (13, 4))]
    new_pair = [assign(new, i, j, "0000") for i, j in ((0, 0), (13, 4))]
    photo = assign(new, 9, 1, "1011")
    visible = (0, 1, 3)
    table = model["direct_lookup"](new, visible)
    word = "".join(photo[i] for i in visible)
    survivors = [{origin for key, origins in table.items() if key[:n] == word[:n]
                  for origin in origins} for n in range(0, 13, 4)]
    if (list(map(len, survivors)) != [512, 64, 8, 1] or survivors[-1] != {(9, 1)}
            or table[model["flip"](word, 0)] != [(8, 7)]
            or not all(old_pair[0][i] == old_pair[1][i] for i in visible)
            or new_pair[0][0][0] == new_pair[1][0][0]):
        raise ValueError("Recheck photo comparison in positions.py")
    return old_pair, new_pair, new, photo, survivors


def _tile(c, x, y, pitch, bit, edge=None, delay=0):
    color = {"1": INK, "0": WHITE, "?": GOLD}[bit]
    c.box(x+2, y+2, pitch-4, pitch-4, color, r=6,
          outline=edge or LINE, width=5 if edge else 2, delay=delay)
    if bit == "?":
        c.text(x+pitch//2, y+pitch//2, "?", pitch//2, INK, delay=delay)


def _photo(c, x, y, pitch, cells, cover=False, when=0, focus=-1, corner=None):
    for j, row in enumerate(cells):
        if j == 2 and cover and when == 0:
            continue
        for i, bit in enumerate(row):
            edge = corner if i == j == 0 else (TEAL if j == focus else None)
            _tile(c, x+pitch*i, y+pitch*j, pitch, bit, edge)
    if cover:
        c.box(x-6, y+2*pitch, 4*pitch+12, pitch, GOLD, r=9, delay=when)
        c.text(x+2*pitch, y+2.5*pitch, "第 3 行被挡", 30, INK, delay=when)


def draw_rows(c, scene, step):
    before, after, new, photo, survivors = _rows()
    if scene == "map":
        # A true 8 by 8 crop with the same four filled free cells as the cover.
        for j, row in enumerate(new[7:15]):
            for i, bit in enumerate(row):
                if 2 <= j <= 5 and 1 <= i <= 4:
                    bit = photo[j-2][i-1]
                _tile(c, 125+i*43, 39+j*43, 43, bit.replace("?", "0"))
        c.box(164, 121, 180, 180, WHITE, r=8, outline=TEAL, width=5)
        for j, row in enumerate(photo):
            for i, bit in enumerate(row):
                _tile(c, 168+i*43, 125+j*43, 43, bit)
        c.text(298, 16, "地面的一部分", 27, SOFT)
        if step in (0, 3):
            _camera(c, 254, 211)
        if step in (1, 2):
            c.dot(189, 146, 11, RED, delay=.35)
            if step == 2:
                c.text(76, 146, "9", 36, RED, delay=.35)
                c.text(191, 400, "1", 30, RED, delay=.35)
        c.arrow(508, 213, 650, 213)
        if step == 3:
            c.text(906, 79, "已验证", 34, TEAL)
            c.text(906, 139, "所有方格的读数", 43)
            c.line(711, 213, 1101, 213)
            c.text(906, 275, "还没验证", 34, RED, delay=.45)
            c.text(906, 335, "真实相机的表现", 43, delay=.45)
        else:
            _photo(c, 738, 24, 76, photo, cover=step == 2)
            if step == 1:
                c.dot(776, 62, 15, RED, delay=.35)
            text = ("相机拍到的花纹", "红点是要找的起点", "行号 9    列号 1")[step]
            c.text(890, 377, text, 39, RED if step == 1 else TEAL, delay=.4)
    elif scene == "size":
        for col in range(8):
            for row in range(64):
                # Every possible top-left location, folded into four adjacent panels.
                x = 40+col*16+153*(row//16)
                y = 65+19*(row%16)
                c.box(x, y, 13, 15, TEAL if step or col == 0 else LINE, r=3)
        c.text(335, 28, "每块 16 行，拼起来共 64 行", 28, SOFT)
        c.text(335, 395, "1 个小方格代表 1 个起点", 30, SOFT)
        c.text(917, 115, "64 行 × 8 列", 54)
        if step == 0:
            c.text(917, 227, "最右边接回最左边", 33, TEAL, delay=.35)
            c.text(917, 301, "最下边接回最上边", 33, TEAL, delay=.58)
        else:
            _tag(c, 917, 255, 418, "512 个可能起点", 44, delay=.45)
    elif scene == "shade":
        _photo(c, 154, 29, 76, photo)
        _photo(c, 742, 29, 76, photo, True, .32)
        c.arrow(521, 189, 667, 189)
        c.text(306, 379, "原来有 16 格", 38)
        c.text(894, 379, "只剩 12 格", 38, RED, delay=.55)
    elif scene == "pair":
        for side, x in enumerate((146, 758)):
            p = before[side] if step < 4 else after[side]
            _photo(c, x, 62, 70, p, step >= 2, .32 if step == 2 else 0)
            c.text(x+140, 26, ("甲地", "乙地")[side], 35)
            c.text(x+140, 386, ("行号 0    列号 0", "行号 13    列号 4")[side], 29, SOFT)
            if step == 1:
                _tile(c, x+70, 202, 70, p[2][1], RED, .4)
            if step == 5:
                _tile(c, x, 62, 70, p[0][0], TEAL, .35)
        label = ["哪里不同？", "只有第 3 行", "完全相同", "可能是两处", "换过铺法后", "第一格不同"][step]
        symbol = ["?", "≠", "=", "?", "?", "≠"][step]
        color = RED if step in (1, 2, 3) else TEAL
        c.text(592, 163, symbol, 86, color, delay=.42)
        c.text(592, 269, label, 35, color, delay=.53)
    elif scene == "strip":
        seed = "001?110?"
        c.text(189, 103, "纸带", 39)
        for i, token in enumerate(seed):
            _tile(c, 326+94*i, 56, 94, token, None, i*.06 if step == 0 else 0)
        if step == 0:
            c.text(690, 267, "8 格是一整行", 47, TEAL, delay=.58)
        elif step == 1:
            for n, i in enumerate((3, 7)):
                c.arrow(373+94*i, 168, 373+94*i, 226)
                _tile(c, 326+94*i, 246, 94, str(n), TEAL, .3+n*.19)
            c.text(315, 293, "这里举一种填法", 32, SOFT)
        else:
            c.text(189, 307, "下一行", 39)
            c.arrow(897, 205, 567, 205)
            c.text(379, 205, "左移 2 格", 32, TEAL)
            for i, v in enumerate(seed[2:]+seed[:2]):
                _tile(c, 326+i*94, 260, 94, v, RED if i > 5 else None, .25 if i < 6 else .56)
            for i in (0, 1):
                _tile(c, 326+i*94, 56, 94, seed[i], RED, .45)
    elif scene == "filter":
        focus = (-1, 0, 1, 3)[step]
        _photo(c, 89, 31, 75, photo, True)
        if step:
            for col, bit in enumerate(photo[focus]):
                _tile(c, 89+col*75, 31+focus*75, 75, bit, TEAL, .14)
        c.text(239, 379, "相机拍到的照片", 31, SOFT)
        c.arrow(432, 184, 511, 184)
        for r in range(64):
            for j in range(8):
                pos = r, j
                x = 568+19*j+161*(r//16)
                y = 28+19*(r % 16)
                if step and pos in survivors[step-1]:
                    c.dot(x, y, 7, TEAL)
                live = pos in survivors[step]
                c.dot(x, y, 7, TEAL if live else LINE, delay=.4 if step else 0)
                if step == 3 and live:
                    c.dot(x, y, 12, GOLD, TEAL, 4, delay=.51)
        c.text(872, 376, f"还剩 {len(survivors[step])} 个位置", 40, TEAL, delay=.54)
    elif scene == "test":
        if step == 0:
            _photo(c, 109, 37, 76, [row[1:5] for row in new[9:13]], True)
            c.text(261, 386, "3 个问号", 34, TEAL)
            c.arrow(482, 199, 583, 199)
            for n in range(8):
                for i, bit in enumerate(f"{n:03b}"):
                    _tile(c, 624+147*(n%4)+42*i, 109+118*(n//4), 42, bit, None, .08*n)
            c.text(901, 335, "一共 8 种", 42, TEAL, delay=.64)
        else:
            for i, (number, label) in enumerate(((512, "个起点"), (8, "种涂法"), (4, "种遮挡位置"))):
                x = 232+365*i
                delay = .23*i if step == 1 else 0
                c.box(x-139, 30, 278, 183, WHITE, 18, LINE, delay=delay)
                c.text(x, 98, str(number), 71, TEAL, delay=delay)
                c.text(x, 169, label, 33, SOFT, delay=delay)
                if i < 2:
                    c.text(x+182, 119, "×", 49, INK, delay=delay)
            if step == 1:
                c.text(600, 320, "哪怕只撞上一次，都要重新设计", 43, SOFT, delay=.6)
            else:
                c.text(600, 277, "16,384 次核对", 48)
                _tag(c, 600, 365, 530, "每次都找对位置", 42, delay=.54)
    elif scene == "flip":
        if step == -1:
            _photo(c, 143, 31, 74, photo, True)
            _photo(c, 757, 31, 74, ["1"+photo[0][1:], *photo[1:]], True)
            c.text(291, 377, "照片甲", 37)
            c.text(905, 377, "照片乙", 37)
            c.text(598, 176, "?", 91, TEAL, delay=.3)
            c.text(598, 265, "只差 1 格", 37, SOFT, delay=.4)
        elif step == 2:
            for i, (label, detail) in enumerate((("遮挡", "知道哪一行被挡"), ("方向", "知道照片哪边朝上"),
                                                ("读数", "剩下 12 格没有看错"))):
                y = 74+131*i
                delay = .25*i
                c.dot(197, y, 41, TEAL, delay=delay)
                c.text(197, y, str(i+1), 40, WHITE, delay=delay)
                c.text(351, y, label, 38, TEAL, delay=delay)
                c.text(527, y, detail, 43, INK, anchor="lm", delay=delay)
        else:
            _photo(c, 143, 31, 74, photo, True, corner=TEAL)
            other = ["1"+photo[0][1:], *photo[1:]]
            _photo(c, 757, 31, 74, other, True)
            _tile(c, 757, 31, 74, "1", RED, .36 if step == 0 else 0)
            c.text(291, 377, "照片甲" if step == 0 else "行号 9    列号 1", 37, TEAL)
            c.arrow(511, 189, 685, 189, RED, delay=.32 if step == 0 else 0)
            c.text(598, 126, "左上角" if step == 0 else "读反 1 格", 32, RED)
            label = {0: "照片乙", 1: "行号 8    列号 7", 3: "报错，还是认错？"}[step]
            c.text(905, 377, label, 37, RED, delay=.44)
    else:
        raise ValueError(scene)


def _xy(q):
    a, b, c, d = q
    scale = 1 / (28 * sqrt(3 + 3*sqrt(3)))
    return (2*a+c+b*sqrt(3))*scale, -(2*d+b+c*sqrt(3))*scale


@lru_cache(maxsize=1)
def _floor():
    model = run_path(str(ROOT / "spectre" / "verify.py"))
    with (ROOT / "spectre" / "panel.csv").open(encoding="ascii") as src:
        rows = csv.reader(src)
        next(rows)
        raw = {i: (q, r) for i, *q, r in (map(int, row) for row in rows)}
    dots = model["DOTS"]
    board, views = {}, {}
    for i, (q, _) in raw.items():
        cq = model["centred"](q)
        x, y = _xy(cq)
        board[i] = x/model["N"], y/model["N"]
        if model["inside"](cq, 501, 50, model["N"]):
            view = {}
            for j, (other, angle) in raw.items():
                relative = tuple(a-b for a, b in zip(other, q))
                if model["inside"](relative, 5, 2):
                    view[relative, angle] = j
            views[i] = view
    left, right = views[21231], views[21506]
    important = [p for p in left if (left[p] in dots) != (right[p] in dots)]
    labels = {21230: "1", 21506: "2", 21508: "3"}
    if left.keys() != right.keys() or len(important) != 3:
        raise ValueError("Check the two patch views")
    markers = {p: labels[left[p] if left[p] in dots else right[p]] for p in important}
    signatures = {i: frozenset(v) for i, v in views.items()}
    from collections import Counter
    counts = Counter(signatures.values())
    unique = {i for i, sig in signatures.items() if counts[sig] == 1}
    if len(views) != 400 or len(unique) != 169 or len(dots) != 25:
        raise ValueError("Check the tile placement and unique views")
    words = list(model["slash"](249))
    slashes = words[19*4], words[(5*20+11)*4]
    if (slashes[0] ^ slashes[1]).bit_count() != 3:
        raise ValueError("Check the two slash views")
    return board, views, dots, markers, unique, slashes


def _patch(c, x, y, origin, mode=0):
    _, views, dots, labels, _, _ = _floor()
    c.box(x-154, y-154, 308, 308, WHITE, 18, LINE)
    for key, j in views[origin].items():
        u, v = _xy(key[0])
        a, b = round(x+54*u), round(y+54*v)
        c.dot(a, b, 9, SOFT)
        if mode and key in labels:
            d = .13*int(labels[key]) if mode == 1 else 0
            c.dot(a, b, 21, MINT, TEAL, 3, delay=d)
            if mode == 2:
                c.dot(a, b, 20, RED if j in dots else MINT, delay=.3)
                c.text(a, b, labels[key], 26, WHITE if j in dots else TEAL, delay=.3)


def _board(c, step):
    board, views, dots, _, unique, _ = _floor()
    def pos(i):
        x, y = board[i]
        return round(266+14*x), round(210+14*y)
    c.box(67, 11, 398, 398, WHITE, 18, LINE)
    for i in board:
        c.dot(*pos(i), 3, LINE)
    if step == 0:
        _camera(c, 265, 213)
    if step == 1:
        for i in views:
            c.dot(*pos(i), 5, TEAL, delay=.33)
    if step in (2, 4, 5):
        for i, j in enumerate({2: [21231], 4: [21231, 21506], 5: [21231, 21230]}[step]):
            x, y = pos(j)
            c.box(x-35, y-35, 70, 70, None, 3, RED if i else TEAL, 4, delay=.45*i)
        if step == 5:
            c.dot(*pos(21230), 7, RED, delay=.6)
    if step == 3:
        for i in unique:
            c.dot(*pos(i), 5, TEAL, delay=.35)
    if step in (6, 7):
        for j, i in enumerate(sorted(dots)):
            c.dot(*pos(i), 7, RED, delay=.03*j if step == 6 else 0)
    if step == 2:
        c.arrow(514, 209, 670, 209, delay=.25)
        _patch(c, 913, 173, 21231)
        c.text(913, 377, "一块砖，一个灰点", 37, TEAL, delay=.4)
    elif step == 5:
        for x, color in ((710, TEAL), (831, RED)):
            c.box(x-116, 75, 258, 234, None, 14, color, 6,
                  delay=.45 if color == RED else 0)
        c.dot(786, 192, 24, RED, delay=.6)
        c.text(790, 358, "两张照片里都有它", 38, TEAL, delay=.63)
    else:
        label, number, note = {
            0: ("相机只看脚下", "24 张贴纸", "能认出 400 个地方吗？"),
            1: ("这块地板上", "400 个停靠点", "每次停在一块砖的中心"),
            3: ("在 400 个位置中", "169 处", "只看砖的排法就能认出"),
            4: ("两两比较", "154 对", "要用贴纸帮忙分辨"),
            6: ("红点代表贴纸", "25 张", "同一张可以反复入镜"),
            7: ("400 个位置逐一检验", "10,289 种读数", "全对、漏一张、多一张都能分清"),
        }[step]
        c.text(826, 88, label, 37, SOFT)
        c.text(826, 204, number, 64, TEAL, delay=.31)
        c.text(826, 321, note, 37, delay=.56)


def _slots(c, x, y, bits, pitch, when=0):
    for j, bit in enumerate(bits):
        a = x+j*pitch
        c.box(a-43, y-43, 86, 86, WHITE, 15, LINE, 3, delay=when)
        if bit:
            c.dot(a, y, 30, RED, delay=when)


def draw_tiles(c, scene, step):
    if scene == "board":
        _board(c, step)
    elif scene == "budget":
        c.text(260, 50, "你手里的 24 张贴纸", 38)
        for i in range(24):
            c.dot(91+68*(i%6), 129+64*(i//6), 23, RED, delay=.018*i)
        c.arrow(519, 221, 676, 221)
        c.text(907, 124, "154 对相同花纹", 40)
        c.text(907, 217, "每对至少 3 处不同", 37)
        _tag(c, 907, 331, 368, "够，还是不够？", 37, delay=.52)
    elif scene == "views":
        for x, i, label in [(244, 21231, "甲地"), (954, 21506, "乙地")]:
            _patch(c, x, 174, i, step)
            c.text(x, 375, label, 37)
        if step == 0:
            c.text(600, 156, "=", 82, TEAL, delay=.28)
            c.text(600, 249, "排法相同", 40, TEAL, delay=.47)
        elif step == 1:
            c.text(600, 150, "找出 3 处", 48, TEAL, delay=.29)
            c.text(600, 234, "让贴法相反", 37, delay=.49)
        else:
            c.text(600, 101, "红色代表有贴纸", 32, RED)
            c.text(600, 202, "甲贴在 1", 37, delay=.32)
            c.text(600, 280, "乙贴在 2 和 3", 37, delay=.55)
    elif scene == "toy":
        c.text(346, 42, "地板上", 38)
        c.text(884, 42, "相机看到的", 38)
        for side, y in enumerate((141, 274)):
            c.text(104, y, ("甲地", "乙地")[side], 35)
            actual = (0, 0) if side == 0 else (1, int(step >= 3))
            _slots(c, 280, y, actual, 132)
            if step == 3 or (step == 4 and side == 1):
                c.text(884, y, "?", 69, TEAL, delay=.34)
            else:
                seen = (0, 0) if step == 2 else ((1, 0) if step >= 4 else actual)
                delay = .42 if (step == 4 and side == 0) or side == 1 else 0
                c.arrow(528, y, 683, y, delay=delay/2)
                _slots(c, 818, y, seen, 132, delay)
        label = ["", "看得准，一张就够", "漏看一张，照片就一样", "乙地贴两张，能放心了吗？",
                 "甲地多看出一张", "乙地漏一张，结果又一样"][step]
        c.text(600, 382, label, 39, TEAL if step in (1, 3) else RED, delay=.61)
    elif scene == "decode":
        for j in range(3):
            c.text(363+123*j, 24, str(j+1), 30, SOFT)
        for label, y, bits in [("甲地", 102, (1,0,0)), ("拍到的", 225, (0,0,0)),
                               ("乙地", 348, (0,1,1))]:
            c.text(174, y, label, 37, TEAL if y == 225 else INK)
            _slots(c, 363, y, bits, 123, .21 if step == 0 and y == 225 else 0)
        if step == 0:
            c.text(930, 191, "都没拍到", 44)
            c.text(930, 273, "甲地还是乙地？", 38, TEAL, delay=.5)
        else:
            _tag(c, 923, 102, 338, "漏看 1 张", 36, TEAL, .18 if step == 1 else 0)
            _tag(c, 923, 348, 338, "漏看 2 张", 36, RED, .51 if step == 1 else 0)
            if step == 2:
                c.text(923, 225, "只能是甲地", 42, TEAL, delay=.51)
    elif scene == "why":
        for i, label in enumerate(("甲地看错一处", "乙地看错一处", "这处仍然不同")):
            x = 216+384*i
            c.text(x, 53, f"第 {i+1} 处", 36)
            _slots(c, x, 144, (int(i == 0),), 0)
            _slots(c, x, 261, (int(i != 0),), 0)
            if i < 2:
                c.box(x-43, 101, 86, 203, GOLD, 18, delay=.17+i*.17)
                c.text(x, 203, "?", 55, delay=.17+i*.17)
            c.text(x, 366, label, 36, RED if i < 2 else TEAL, delay=.17+i*.23)
        c.text(76, 144, "甲", 33, SOFT)
        c.text(76, 261, "乙", 33, SOFT)
    elif scene == "score":
        if step == 0:
            c.text(256, 57, "一组里有 2 处", 37)
            _slots(c, 126, 154, (1,0,0), 130)
            _slots(c, 126, 279, (0,1,1), 130)
            c.text(256, 374, "至少看到 3 张贴纸", 36, TEAL)
            c.arrow(515, 214, 675, 214)
            c.text(912, 146, "选出 60 组", 50, TEAL, delay=.28)
            c.text(912, 251, "逐组算最低要求", 38, delay=.48)
        elif step == 1:
            c.dot(145, 211, 39, RED)
            c.text(145, 316, "同一张", 32, SOFT)
            for j, label in enumerate(("这组计分", "那组也计分", "其他组")):
                y = 76+135*j
                c.arrow(209, 209, 386, y, delay=.12*j)
                c.box(404, y-45, 259, 90, WHITE, 17, LINE, delay=.12*j)
                c.text(533, y, label, 33, delay=.12*j)
            c.text(939, 150, "各组加起来", 40, delay=.33)
            _tag(c, 939, 251, 395, "最多 10 万分", 42, delay=.53)
        else:
            c.text(110, 66, "24 张的总分上限", 34, INK, anchor="lm")
            c.text(1090, 66, "2,400,000", 44, RED, anchor="rm")
            c.box(110, 105, 968, 43, RED, 7)
            c.text(110, 205, "60 组的最低总分", 34, INK, anchor="lm")
            c.text(1090, 205, "2,432,809", 44, TEAL, anchor="rm")
            c.box(110, 244, 981, 43, TEAL, 7)
            if step == 2:
                _tag(c, 600, 366, 588, "还缺 32,809 分", 41, RED, .46)
            else:
                _tag(c, 344, 366, 428, "24 张一定不够", 39, RED)
                _tag(c, 857, 366, 428, "25 张已经够用", 39, TEAL, .45)
    elif scene == "slashes":
        left, right = _floor()[-1]
        for x, word, label in ((61, left, "甲"), (443, right, "乙")):
            for j in range(25):
                a, b = x+65*(j%5), 27+65*(j//5)
                highlight = bool((left ^ right) >> j & 1) and step == 1
                color = RED if highlight else INK
                shade = GOLD if highlight else MINT
                delay = .35 if highlight else .082*(j//5) if step == 0 else 0
                c.box(a, b, 59, 59, shade, 8, delay=delay)
                z = 46 if (word >> j) & 1 else 13
                c.line(a+13, b+z, a+46, b+59-z, color, 6, delay=delay)
            c.text(x+160, 387, f"窗口{label}", 33)
        if step == 0:
            c.text(991, 103, "24 行 × 24 列", 39)
            c.text(991, 212, "576 条斜线", 43, TEAL, delay=.35)
            c.text(991, 317, "每次看 5 行 5 列", 34, SOFT, delay=.55)
        elif step == 1:
            c.text(991, 98, "至少三笔不同", 41, RED, delay=.35)
            c.text(991, 200, "400 个位置", 44, TEAL, delay=.48)
            c.text(991, 301, "4 种朝向", 44, TEAL, delay=.59)
        else:
            c.text(991, 107, "看清砖缝", 43)
            c.text(991, 195, "看清格线", 43)
            _tag(c, 991, 317, 356, "实机还要测", 39, RED, .55)
    else:
        raise ValueError(scene)


EPISODES = {
    "row-erasure": ("小车只看到十二格，怎么认路？", ROWS, draw_rows),
    "spectre": ("给地板贴几个点才能认路？", TILES, draw_tiles),
}
