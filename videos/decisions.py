"""Animated, worked examples for the two-list audit and adaptive book queries."""
from itertools import combinations

from stage import BG, GOLD, INK, LINE, MINT, PALE, RED, SOFT, TEAL, WHITE


LIGHTS = [
    ("今晚，要不要多排一班？", "满三百四十五盏灯就得加班。如果地址全查清，你敢排班吗？", "shift", 0),
    ("从一条小街开始", "先看一条小街。维修队记下了一号、二号、三号灯。", "street", 1),
    ("两队各记了三盏", "巡查队记下了三号、四号、五号。你数到几盏？", "street", 2),
    ("同一盏灯只算一次", "三号出现了两次。把它合在一起，清单上共有五盏。", "street", 3),
    ("再往街角看一眼", "一拐弯，还有六号灯。两队都没记，刚才数的五盏就少了一盏。", "street", 4),
    ("把街道换成全区", "现在看全区。两队各记了八十四盏，其中二十四盏一样。", "lists", 0),
    ("去掉重复的二十四盏", "把两份相加，再扣掉重复的，一共见过一百四十四盏。", "lists", 1),
    ("有六十盏缺了地址", "巡查队独自记下的六十盏，没写清在主路还是支路。", "lists", 2),
    ("地址为什么重要？", "看维修册里的主路灯。巡查队记了十二盏，也漏了十二盏。", "ratio", 1),
    ("支路漏得更多", "支路上，两队都记的有十二盏，只有维修队记的却有四十八盏。", "ratio", 2),
    ("先加一个假设", "假设在维修册外，巡查队记到和漏掉的比例，也跟册内一样。", "ratio", 3),
    ("只在巡查单上的灯", "这样，巡查队每单独记一盏主路灯，就对应一盏两队都漏的灯。", "ratio", 4),
    ("同样一条记录，分量不同", "换成支路，四十八除以十二，每记一盏就对应漏掉四盏。", "ratio", 5),
    ("试填第一种地址", "假如六十盏里，二十八盏在主路，三十二盏在支路。", "fill_a", 1),
    ("先算漏了多少", "主路漏二十八盏，支路漏一百二十八盏，加起来漏一百五十六盏。", "fill_a", 2),
    ("第一种情况，不用加班", "加上见过的一百四十四盏，刚好三百盏，没到加班线。", "fill_a", 3),
    ("只改看不见的地址", "换成主路四盏，支路五十六盏。你猜，这回要加班吗？", "fill_b", 1),
    ("第二种情况，要加班", "两队都漏的变成二百二十八盏，总共三百七十二盏。", "fill_b", 2),
    ("同一份记录，两种决定", "两个例子里的清单完全一样，排班的答案却反了过来。", "compare", 0),
    ("能少查几条地址吗？", "再假设至少一半在支路。把六十条打乱，一次抽出二十二条。", "sample", 0),
    ("先数抽到了几条支路", "支路最多十四条，就不加班。至少二十条，就加班。", "sample", 1),
    ("留出犹豫的余地", "中间的先不决定。把抽法都算进去，判错的机会不到百分之五。", "sample", 2),
    ("要是比例没那么准呢？", "现在允许每类路漏掉的灯，比推算的上下浮动一成。", "slack", 0),
    ("现在，地址全查清了", "你查完了全部六十条，五十三条在支路。今晚能确定排班了吗？", "audit", 0),
    ("先算一种可能", "主路漏七盏，支路漏一百九十一盏，合计三百四十二盏，不加班。", "slack", 1),
    ("地址一条没变，排班却反了", "支路也可能漏二百一十二盏。地址全查清，照样能排错班！", "slack", 2),
    ("下一步该查什么？", "回到这条小街，挨盏清点。只有走到街角，才能看见漏掉的灯。", "end", 0),
]


def _tag(c, x, y, w, label, fill=MINT, color=TEAL, size=34, delay=0):
    c.box(x-w/2, y-37, w, 74, fill, 16, delay=delay)
    c.text(x, y, label, size, color, delay=delay)


def _lamp(c, x, y, lit=True, delay=0):
    """Draw the pole at (x-38, y), with light falling to the right."""
    if lit:
        c.poly([(x-13, y-83), (x+13, y-83), (x+60, y-1), (x-35, y-1)],
               "#FFE6AD", delay=delay)
    col = INK if lit else SOFT
    c.line(x-37, y, x-37, y-100, col, 8, delay=delay)
    c.line(x-37, y-100, x, y-100, col, 8, delay=delay)
    c.line(x-51, y, x-23, y, col, 7, delay=delay)
    c.dot(x, y-80, 12, GOLD if lit else LINE, col, 3, delay=delay)
    c.poly([(x-24, y-80), (x-12, y-100), (x+12, y-100), (x+24, y-80)],
           TEAL if lit else SOFT, delay=delay)


def _street(c, step):
    if step < 3:
        _lamp(c, 150, 147)
        c.text(659, 68, "每盏灯只有一个编号", 40)
        c.text(659, 148, "先读维修队的清单" if step == 1 else "合起来有几盏不同的灯？",
               43, TEAL, delay=.37)
    else:
        c.line(146, 150, 1135, 150, LINE, 4)
        for i in range(1, 7 if step == 4 else 6):
            x = 74+i*161
            d = .27 if i == 6 else (.06*i if step == 3 else 0)
            _lamp(c, x, 139, delay=d)
            c.text(x, 181, f"{i} 号", 30, RED if i == 6 else SOFT, delay=d)
    for row, name, numbers in [(1, "维修", (1, 2, 3)), (2, "巡查", (3, 4, 5))]:
        if step < row:
            continue
        y = 172+row*85
        c.text(79, y, name, 35)
        for i in numbers:
            d = .25+.12*(i-numbers[0]) if row == step else 0
            x = 74+i*161 if step >= 3 else 360+(i-numbers[0])*251
            c.box(x-64, y-32, 128, 64, TEAL if row == 1 else INK, 13, delay=d)
            c.text(x, y, i, 38, WHITE, delay=d)
    if step == 3:
        c.box(480, 214, 154, 170, None, 19, RED, 6, delay=.2)
        c.text(1050, 258, "3 + 3 − 1", 39, RED, delay=.38)
        c.text(1050, 339, "= 5 盏", 46, TEAL, delay=.61)
    elif step == 4:
        c.box(970, 216, 143, 168, PALE, 20, delay=.41)
        for y in (257, 342):
            c.text(1041, y, "漏记", 35, RED, delay=.49)


def _lists(c, step):
    # Equal-width scale for 60 / 24 / 60, with the middle range counted twice.
    for y, x, w, name, color in [(85, 119, 560, "维修队   84 盏", TEAL),
                                 (195, 519, 560, "巡查队   84 盏", INK)]:
        d = .16 if step == 0 and y == 195 else 0
        c.box(x, y-40, w, 80, color, 13, delay=d)
        label = "仅巡查记到  60 盏" if step == 2 and y == 195 else name
        c.text(x+w/2+(-80 if y == 85 else 80), y, label, 35, WHITE, delay=d)
    c.box(519, 31, 160, 218, GOLD, 14, delay=.48 if step == 0 else 0)
    c.text(599, 109, "重复", 34, delay=.48 if step == 0 else 0)
    c.text(599, 167, "24 盏", 39, delay=.54 if step == 0 else 0)
    if step == 1:
        c.text(428, 333, "84 + 84 − 24", 55)
        c.text(846, 333, "= 144 盏", 55, TEAL, delay=.45)
    elif step == 2:
        c.box(692, 144, 400, 102, None, 18, RED, 6, delay=.12)
        c.text(320, 326, "84 − 24 = 60 盏", 46, RED, delay=.24)
        c.arrow(566, 326, 660, 326, delay=.37)
        _tag(c, 888, 326, 387, "主路？  支路？", PALE, RED, 38, .47)


def _ratios(c, step):
    if step <= 3:
        c.text(147, 49, "维修册内", 32, SOFT)
        c.text(437, 49, "巡查也记了", 32, TEAL)
        c.text(718, 49, "巡查漏了", 32, RED)
        c.text(1011, 49, "记到和漏掉", 32, SOFT)
        for j, (name, count, ratio) in enumerate([("主路", 12, 1), ("支路", 48, 4)]):
            if step < j+1:
                continue
            y = 142+j*102
            d = .27 if step == j+1 else 0
            c.text(147, y, name, 39)
            _tag(c, 437, y, 220, "12 盏", delay=d)
            _tag(c, 718, y, 220, f"{count} 盏", PALE, RED, 36, d+.19 if d else 0)
            c.text(1011, y, f"1 比 {ratio}", 39, delay=d+.29 if d else 0)
        if step == 3:
            _tag(c, 600, 359, 966, "假设每类路在维修册外也保持这个比例", GOLD, INK, 35, .37)
        return
    n = 1 if step == 4 else 4
    c.text(204, 52, "只有巡查队记到", 37, TEAL)
    c.text(842, 52, "两队都漏了", 37, RED)
    _lamp(c, 206, 228)
    c.arrow(341, 181, 494, 181, delay=.2)
    for i in range(n):
        _lamp(c, 842 + (i-(n-1)/2)*150, 228, False, .36+.07*i)
    _tag(c, 204, 328, 320, ("主路" if n == 1 else "支路")+"   1 盏")
    _tag(c, 842, 328, 520, f"{12*n} ÷ 12 = {n} 盏", PALE, RED, 39, .59)


def _fill(c, case, step):
    main, side = (28, 32) if case == "fill_a" else (4, 56)
    missed = main + 4*side
    done = step == (3 if case == "fill_a" else 2)
    c.text(282, 45, "60 盏待补地址", 34, SOFT)
    c.text(840, 45, "推算两队都漏掉的灯", 34, SOFT)
    for j, (road, n, m) in enumerate([("主路", main, 1), ("支路", side, 4)]):
        y = 135 + 92*j
        _tag(c, 282, y, 384, f"{road}   {n} 盏", size=38,
             delay=.15+j*.27 if step == 1 else 0)
        c.arrow(502, y, 578, y, SOFT, 5)
        if step == 1:
            c.text(840, y, f"每盏对应 {m} 盏", 36, SOFT)
        else:
            c.text(840, y, f"{n} × {m} = {n*m} 盏", 42, INK,
                   delay=.07+j*.18 if step == 2 else 0)
    if step == 2 and not done:
        _tag(c, 600, 347, 880, f"共漏   {main} + {4*side} = {missed} 盏", PALE, RED, 43, .53)
    if case == "fill_b" and step == 1:
        _tag(c, 600, 347, 948, "已见 144 盏，算上漏掉的，够 345 盏吗？", GOLD, INK, 37, .54)
    if done:
        color, fill = (TEAL, MINT) if missed < 201 else (RED, PALE)
        c.text(353, 344, f"144 + {missed} = {144+missed} 盏", 49, color, delay=.34)
        _tag(c, 914, 344, 403, "不足 345 盏" if missed < 201 else "超过 345 盏",
             fill, color, 37, .63)


def _compare(c):
    x, scale = 45, 2.25
    limit = x + 345*scale
    c.text(limit, 43, "345 盏加班线", 35, INK)
    for j, (n, verdict, color) in enumerate([(156, "不加班", TEAL), (228, "加班", RED)]):
        y = 148+j*138
        c.box(x, y-43, 144*scale, 86, TEAL, 8)
        c.text(x+72*scale, y, "看得见 144", 35, WHITE)
        d = .23 + j*.2
        c.box(x+144*scale, y-43, n*scale, 86, GOLD, 8, delay=d)
        c.text(x+(144+n/2)*scale, y, f"漏 {n}", 37, INK, delay=d)
        c.text(1033, y-20, f"{144+n} 盏", 38, color, delay=d+.1)
        c.text(1033, y+30, verdict, 35, color, delay=d+.13)
    c.line(limit, 77, limit, 366, INK, 5)


def _sample(c, step):
    if step == 0:
        c.text(306, 57, "60 条地址待查", 37)
        c.text(887, 57, "至少 30 条在支路", 37)
        for i in range(60):
            chosen = (i*17+3) % 60 < 22
            x, y = 115+43*(i%10), 119+40*(i//10)
            c.dot(x, y, 14, LINE)
            if chosen:
                c.dot(x, y, 14, TEAL, delay=.37+i*.005)
        c.arrow(568, 212, 688, 212, delay=.37)
        c.text(899, 181, "随机抽 22 条", 46, TEAL, delay=.46)
        c.text(899, 255, "一次抽完，不重复", 34, SOFT, delay=.58)
        c.text(600, 384, "每个圆点代表一条记录", 29, SOFT)
        return
    c.text(600, 51, "抽到的 22 条里，有几条在支路？", 40)
    for i, (span, label, fill, color) in enumerate([
            ("0 到 14 条", "不加班", MINT, TEAL),
            ("15 到 19 条", "暂缓决定", GOLD, INK),
            ("20 到 22 条", "加班", PALE, RED)]):
        x = 224+376*i
        if i == 1 and step == 1:
            c.text(x, 203, "？", 64, SOFT, delay=.71)
            continue
        d = (.16+.17*i if step == 1 else (.12 if i == 1 else 0))
        c.box(x-167, 118, 334, 172, fill, 23, delay=d)
        c.text(x, 170, span, 37, color, delay=d)
        c.text(x, 238, label, 43, color, delay=d)
    if step == 2:
        c.text(600, 360, "按原假设，最坏误判率为 4.35%（暂缓另算）", 34, INK, delay=.46)


def _slack(c, step):
    if step == 0:
        c.text(600, 54, "如果按比例推算出漏了 100 盏", 40)
        c.line(163, 220, 1037, 220, LINE, 9)
        marks = [(90, "少一成", RED), (100, "原先推算", TEAL), (110, "多一成", RED)]
        for j, (n, label, color) in enumerate(marks):
            x, d = 165+j*435, (.46 if j == 0 else (.29 if j == 2 else 0))
            c.dot(x, 220, 16, color, delay=d)
            c.text(x, 153, f"{n} 盏", 43, color, delay=d)
            c.text(x, 286, label, 35, color, delay=d)
        c.text(600, 381, "这里的偏差是假设，用来检验规则是否可靠", 30, SOFT, delay=.61)
        return
    c.text(600, 47, "补齐地址    主路 7 盏，支路 53 盏", 39)
    c.text(600, 119, "支路原先推算漏了 53 × 4 = 212 盏", 33, SOFT)
    for i, (n, label, fill, color) in enumerate([
            (191, "不加班", MINT, TEAL), (212, "加班", PALE, RED)]):
        if step < i+1:
            break
        y = 216+i*102
        d = .31 if step == i+1 else 0
        c.text(205, y, f"支路漏 {n}", 38, color, delay=d)
        c.text(594, y, f"144 + 7 + {n} = {151+n}", 37, delay=d)
        _tag(c, 1026, y, 235, label, fill, color, 34, min(d*2, .65))
    c.text(600, 391, "主路都漏 7 盏，满 345 盏就加班", 29, SOFT)


def draw_lights(c, scene, step):
    if scene == "shift":
        for i in range(4):
            _lamp(c, 91+i*142, 225, delay=.07*i)
        c.line(29, 227, 561, 227, LINE, 4)
        c.text(290, 301, "假想街区", 36, SOFT)
        c.text(868, 103, "满 345 盏就加班", 52, delay=.13)
        _tag(c, 868, 219, 455, "查清每个地址", GOLD, INK, 43, .39)
        c.text(868, 327, "能决定吗？", 48, TEAL, delay=.61)
    elif scene == "street":
        _street(c, step)
    elif scene == "lists":
        _lists(c, step)
    elif scene == "ratio":
        _ratios(c, step)
    elif scene in ("fill_a", "fill_b"):
        _fill(c, scene, step)
    elif scene == "compare":
        _compare(c)
    elif scene == "sample":
        _sample(c, step)
    elif scene == "audit":
        c.text(600, 51, "60 条地址，全部核对完毕", 44)
        for i in range(60):
            c.dot(89+(i%20)*54, 119+(i//20)*43, 15, INK if i < 7 else TEAL,
                  delay=.13+i*.005)
        c.text(298, 262, "主路 7 盏", 36, INK, delay=.34)
        c.text(887, 262, "支路 53 盏", 36, TEAL, delay=.43)
        _tag(c, 600, 353, 959, "加班、不加班，还是不能确定？", GOLD, INK, 41, .57)
    elif scene == "slack":
        _slack(c, step)
    elif scene == "end":
        for i in range(6):
            x = 116+i*193
            _lamp(c, x, 158, i != 5)
            c.text(x, 213, f"{i+1} 号", 34, SOFT)
            c.dot(x, 274, 17, RED if i == 5 else TEAL, delay=.25+.08*i)
        c.text(600, 363, "沿街数到第 6 盏，才发现两队都漏了它", 39, RED, delay=.68)
    else:
        raise ValueError(scene)


BOOKS = [
    ("只准问两次，你怎么分？", "六本书里藏着两本热门书。只问两次，能让两间阅览室各拿一本吗？", "shelves", 0),
    ("麻烦在这两本", "可其中有两本特别抢手。全给左边，右边的读者可不干。", "shelves", 1),
    ("让两边各有一本热门书", "把一本热门书换到右边，两边就都有得看了。", "shelves", 2),
    ("现在，遮住热门标记", "真正分书时，我们看不到标记。每次只能问一本书热不热门。", "hide", 0),
    ("有一条很重要的线索", "管理员给了一张单子，列出可能同时热门的十种搭配。", "pairs", 0),
    ("怎么读这张单子？", "比如一号能和三号一起热门，却不能和二号一起热门。", "pairs", 1),
    ("第一问，选一号", "试着只问两次。先问管理员，一号书热门吗？", "choose", 0),
    ("假如一号热门", "只留下含一号的搭配。另一本可能是零号、三号、四号或五号。", "choose", 1),
    ("四本书，只有三个位置", "想让它们都去一号的对面，可对面只有三个位置。", "seats", 0),
    ("第二问，零号热门吗？", "那就再问零号。如果它也热门，把一号和零号分开就好。", "split", 0),
    ("如果零号不热门", "剩下的三号、四号、五号里，肯定有一本热门。", "candidates", 1),
    ("另一本到底是哪本？", "不用猜。把这三本全给对面，谁热门都不怕。", "split", 1),
    ("倒回第一问", "假如一号不热门，就把所有带一号的搭配划掉。", "choose", 2),
    ("第二问，改问二号", "这次问二号。它要是热门，你能从表里找出所有可能的搭档吗？", "choose", 3),
    ("沿着单子找答案", "能配二号的只有零号、三号和四号，正好三本。", "candidates", 2),
    ("二号热门，怎么分？", "把这三本都放左边，二号放右边，还是每边一本热门书。", "split", 2),
    ("两次都答不热门呢？", "把一号和二号都划掉。你看，剩下的搭配全都带零号。", "choose", 4),
    ("零号一定热门", "让零号跟一号、二号在一起，另一本热门书就一定在对面。", "split", 3),
    ("两次就能分好", "关键在第二问。一号热门就问零号，不热门就改问二号。", "tree", 0),
    ("能提前把两问都写好吗？", "换个规矩。你要提前交出两个号码，选一号和二号，能保证成功吗？", "fixed", 0),
    ("遇到这一组回答，就卡住了", "一号热门，二号不热门。可二号本来就不可能跟一号配对。", "fixed", 1),
    ("又回到四本抢三个位置", "四个可能的搭档，一个也没排除。总有一本放不到对面。", "seats", 1),
    ("给你十五次机会", "如果让你重新挑，十五种问法里，能找到一种永远管用的吗？", "exhaust", 0),
    ("把每种问法都试一遍", "六本书里选两本，有十五种问法。逐一试过，每种都会卡住。", "exhaust", 1),
    ("固定问三本就够", "固定问零号、一号、二号。每种搭配里，至少有一本会被问到。", "fixed3", 0),
    ("只问出一本，也够了", "只问出一本热门书，就把没问的三本都放对面。问出两本就分开。", "fixed3", 1),
    ("两问和三问，差在先听答案", "同样的六本书，听完再问，两次就够。提前写死，至少三次！", "cost", 0),
    ("差距还能更大", "另一组十四本书的例子里，追问只需四次，固定问要七次。", "cost", 1),
    ("什么时候可以少问？", "这里假定回答全准，只算提问次数。要是得等回信，省时就难说了。", "cost", 2),
]


_PAIRS = tuple((0, j) for j in range(1, 6)) + ((1, 3), (1, 4), (1, 5), (2, 3), (2, 4))
_ALL = set(range(6))
_LEAVES = (
    # First answer, follow-up answer, one permissible left-hand selection.
    (True, True, (0, 2, 3)),
    (True, False, (0, 1, 2)),
    (False, True, (0, 3, 4)),
    (False, False, (0, 1, 2)),
)


def _book(c, x, y, number, state="plain", delay=0, width=85):
    # Gold = known popular. A light green book can still be its partner.
    bg, fg = {
        "hot": (GOLD, INK), "no": (LINE, INK), "possible": (MINT, TEAL),
        "plain": (INK, WHITE), "ask": (TEAL, WHITE), "extra": (PALE, RED)
    }[state]
    h = width*1.49
    c.box(x-width/2, y-h/2, width, h, bg, 9, delay=delay)
    for sign in (-1, 1):
        c.line(x-width*.35, y+h*.35*sign, x+width*.35, y+h*.35*sign,
               fg, 3, delay=delay)
    c.text(x, y, str(number), int(width*.55), fg, delay=delay)


def _shelves(c, order, hot, choices, d=0):
    for j, room in enumerate(("甲阅览室", "乙阅览室")):
        x = 302+596*j
        c.text(x, 52, room, 40)
        c.box(x-240, 282, 480, 15, SOFT, 5)
        for i, number in enumerate(order[3*j:3*j+3]):
            state = "hot" if number in hot else ("possible" if number in choices else "plain")
            _book(c, x+138*(i-1), 191, number, state,
                  d if state == "plain" else min(.68, d+.08*i), 110)
    c.line(600, 32, 600, 302, LINE, 3)


def _pairs(c, show, mark=None, d=.3):
    """Leave the 5 by 2 pair grid fixed across successive eliminations."""
    for j, pair in enumerate(_PAIRS):
        x, y = 126+(j%5)*237, 133+j//5*103
        live = pair in show
        delay = d if not live else 0
        c.box(x-94, y-43, 188, 86, MINT if live else LINE, 16, delay=delay)
        for i, number in enumerate(pair):
            hot = (number == mark and live) or (mark == "first" and i == 0)
            if hot:
                c.dot(x-45+90*i, y, 32, GOLD, delay=d)
            c.text(x-45+90*i, y, str(number), 42, INK if live else SOFT, delay=d if hot else delay)
        c.text(x, y, "和", 26, TEAL if live else SOFT, delay=delay)
        if not live:
            c.line(x-88, y+28, x+88, y-28, RED, 5, delay=d+.1)


def _choose(c, step):
    labels = ["第一问    1 号热门吗？", "第一问    1 号热门", "第一问    1 号不热门",
              "1 号不热门，再问 2 号", "1 号和 2 号都不热门"]
    if step == 0:
        show = _PAIRS
    elif step == 1:
        show = [pair for pair in _PAIRS if 1 in pair]
    elif step in (2, 3):
        show = [pair for pair in _PAIRS if 1 not in pair]
    else:
        show = [pair for pair in _PAIRS if not {1, 2}.intersection(pair)]
    c.text(600, 37, labels[step], 38)
    _pairs(c, show, (None, 1, None, None, 0)[step], .21)
    label = ["只问 2 次，能分好吗？", "可能的搭档    0、3、4、5", "还剩 6 种搭配",
             "如果 2 号热门，谁能跟它搭档？", "每一对里都有 0 号"][step]
    _tag(c, 600, 353, 814, label, MINT, TEAL, 38, .48)


def _seat_puzzle(c, fixed):
    c.text(211, 46, "已知热门", 36)
    _book(c, 211, 178, 1, "hot", 0, 102)
    c.text(211, 338, "放在左边", 35, SOFT)
    c.arrow(372, 168, 466, 168, SOFT)
    c.text(842, 46, "另一本热门书要在右边", 37)
    for i, n in enumerate((0, 3, 4, 5)):
        x = 587 + i*166
        _book(c, x, 166, n, "possible" if i < 3 else "extra", .09*i)
        if i < 3:
            c.box(x-63, 244, 126, 56, MINT, 10, delay=.32)
            c.text(x, 272, "位置", 29, TEAL, delay=.33)
        else:
            c.text(x, 272, "放不下", 32, RED, delay=.5)
    c.text(833, 370, "问了 2 号也没排除任何一本" if fixed else "4 本候选，只有 3 个位置",
           36, RED, delay=.53)


def _split(c, step):
    a, b, left = _LEAVES[step]
    right = tuple(sorted(_ALL.difference(left)))
    possible = [p for p in _PAIRS if (1 in p) == a and ((0 if a else 2) in p) == b]
    hot = set.intersection(*(set(p) for p in possible))
    candidates = set.union(*(set(p) for p in possible)) - hot
    _shelves(c, right+left if step == 0 else left+right, hot, candidates, .18)
    message = ("两本都找到了，分开放", "右边三本里，恰好一本热门",
               "左边三本里，恰好一本热门", "左边 0 号热门，另一热门在右边")[step]
    _tag(c, 600, 361, 931, message, MINT, TEAL, 37, .5)


def _candidates(c, step):
    c.text(218, 61, "已知热门", 36)
    _book(c, 218, 205, step, "hot", width=110)
    c.arrow(398, 202, 514, 202, SOFT)
    c.text(831, 61, "另一本就在这三本里", 36)
    for i, number in enumerate((3, 4, 5) if step == 1 else (0, 3, 4)):
        _book(c, 643+187*i, 205, number, "possible", .16+.15*i, 110)
    _tag(c, 600, 365, 728, "0 号不热门" if step == 1 else "1 号不热门，2 号热门",
         WHITE, SOFT, 36, .55)


def _tree(c):
    _tag(c, 188, 209, 297, "1 号热门吗？", INK, WHITE, 38)
    c.line(335, 209, 399, 209, INK)
    c.line(399, 91, 399, 327, INK)
    for i, text in enumerate(("热门", "不热门")):
        y, d = 91+236*i, .24+.24*i
        c.line(399, y, 455, y, INK, delay=d)
        c.text(551, y, text, 39, TEAL if not i else RED, delay=d)
        c.arrow(655, y, 728, y, delay=d)
        _tag(c, 946, y, 371, f"再问 {i*2} 号", MINT, TEAL, 48, d+.09)


def _fixed(c, step):
    c.text(600, 44, "提前写好两问", 39)
    _tag(c, 313, 145, 416, "1 号热门吗？", WHITE, INK, 40, .16 if step == 0 else 0)
    _tag(c, 887, 145, 416, "2 号热门吗？", WHITE, INK, 40, .39 if step == 0 else 0)
    if step:
        for i, (text, color) in enumerate([("热门", TEAL), ("不热门", RED)]):
            c.text(313+i*574, 244, text, 44, color, delay=.08+.14*i)
        _tag(c, 600, 352, 891, "搭配表里，本来就没有 1 号和 2 号", PALE, RED, 38, .5)
    else:
        c.text(600, 295, "拿到回答以后，不能改问别的书", 42, RED, delay=.54)


def _fixed_three(c, step):
    if step == 0:
        c.text(600, 37, "一次问完   0 号、1 号、2 号", 39)
        _pairs(c, _PAIRS, "first", .32)
        c.text(600, 355, "每一对都问到了至少一本", 42, TEAL, delay=.59)
    else:
        c.text(600, 40, "固定问   0 号、1 号、2 号", 37)
        _tag(c, 255, 158, 410, "问到 1 本热门书", MINT, TEAL, 35)
        _tag(c, 255, 313, 410, "问到 2 本热门书", MINT, TEAL, 35, .54)
        c.arrow(490, 158, 575, 158, delay=.24)
        c.arrow(490, 313, 575, 313, delay=.58)
        c.text(868, 158, "3、4、5 号全放对面", 37, delay=.29)
        c.text(868, 313, "把两本热门书分开", 37, delay=.61)


def _exhaust(c, reveal):
    c.text(600, 39, "每格是提前选好的两个编号", 34, SOFT)
    for i, (a, b) in enumerate(combinations(range(6), 2)):
        x, y = 146+(i % 5)*226, 117+(i//5)*84
        d = .18+.028*i
        c.box(x-95, y-33, 190, 66, PALE if reveal else WHITE, 12, delay=d)
        c.text(x-29 if reveal else x, y, f"{a}、{b}", 35, delay=d)
        if reveal:
            c.text(x+58, y, "×", 48, RED, delay=d+.1)
    c.text(600, 379, "没有一份两问清单能保证成功" if reveal else "哪一组能应付全部十种搭配？",
           37, RED if reveal else TEAL, delay=.71)


def _cost(c, step):
    if step == 0:
        c.text(600, 48, "同一组 6 本书", 44)
        for i, (label, count, color) in enumerate([("先听答案再问", 2, TEAL), ("提前写好清单", 3, INK)]):
            y = 147+105*i
            c.text(286, y, label, 43, color)
            for j in range(count):
                c.dot(551+j*89, y, 30, color, delay=.13+.32*i+.05*j)
            c.text(916, y, f"最少 {count} 问", 47, color, delay=.24+.33*i)
        _tag(c, 600, 362, 852, "听完第一问，才知道第二问选谁", GOLD, INK, 38, .65)
        return
    for i, (name, adaptive, fixed) in enumerate([("这 6 本书", 2, 3), ("另一个 14 本的例子", 4, 7)]):
        x = 304+i*592
        d = .18 if i and step == 1 else 0
        c.text(x, 56, name, 35, delay=d)
        for row, (label, count, color) in enumerate([("追问", adaptive, TEAL), ("固定", fixed, INK)]):
            y = 156+row*93
            d = .22+.23*row if i and step == 1 else 0
            c.text(x-186, y, label, 33, color, delay=d)
            for j in range(count):
                c.dot(x-102+38*j, y, 15, color, delay=d+.024*j if d else 0)
            c.text(x+205, y, f"{count} 次", 34, color, delay=d+.16 if d else 0)
    c.line(600, 36, 600, 281, LINE, 3)
    _tag(c, 600, 359, 1035, "只数提问次数，不计算等回信的时间" if step == 2 else "换一组书，能从少问 1 次变成少问 3 次",
         GOLD if step == 2 else MINT, INK, 36, .38 if step == 2 else .7)


def draw_books(c, scene, step):
    if scene == "shelves":
        order = (0, 1, 4, 2, 3, 5) if step < 2 else (0, 1, 2, 4, 3, 5)
        _shelves(c, order, (1, 4) if step else (), (), .12)
        c.text(600, 360, ("每间 3 本，热门书各 1 本，怎么分？", "黄色两本最热门，都在左边", "交换 4 号和 2 号，每边一本热门书")[step],
               38, RED if step == 1 else TEAL, delay=.45)
    elif scene == "hide":
        for i in range(6):
            _book(c, 150+i*180, 137, i, "plain", .034*i, 106)
        _tag(c, 600, 323, 826, "每次只问一本，回答是或否", GOLD, INK, 39, .38)
    elif scene == "pairs":
        c.text(600, 38, "每一格是一种可能的搭配", 36)
        _pairs(c, _PAIRS)
        if step:
            c.box(32, 193, 188, 86, None, 16, TEAL, 6, delay=.17)
            _tag(c, 301, 350, 487, "1 和 3    有可能", MINT, TEAL, 36, .23)
            _tag(c, 899, 350, 487, "1 和 2    不可能", PALE, RED, 36, .49)
        else:
            c.text(600, 354, "只有其中一对是真的", 40, TEAL, delay=.47)
    elif scene == "choose":
        _choose(c, step)
    elif scene == "seats":
        _seat_puzzle(c, step)
    elif scene == "split":
        _split(c, step)
    elif scene == "candidates":
        _candidates(c, step)
    elif scene == "tree":
        _tree(c)
    elif scene == "fixed":
        _fixed(c, step)
    elif scene == "fixed3":
        _fixed_three(c, step)
    elif scene == "exhaust":
        _exhaust(c, step)
    elif scene == "cost":
        _cost(c, step)
    else:
        raise ValueError(scene)


EPISODES = {
    "coverage": ("两队数路灯，到底漏了几盏？", LIGHTS, draw_lights),
    "fair-queries": ("六本书，两次提问够吗？", BOOKS, draw_books),
}


BEATS = {
    "coverage": {"ask": [3, 17, 24], "turn": [5, 13, 18], "peak": 26, "close": 27},
    "fair-queries": {"ask": [14, 20, 23], "turn": [12, 18, 22, 24], "peak": 27, "close": 29},
}
