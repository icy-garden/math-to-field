"""One guided replay, computed from the repository's frozen June dataset."""
import json
from itertools import combinations
from pathlib import Path
from runpy import run_path
from stage import BG, INK, TEAL, RED, GOLD, MINT, PALE, WHITE, LINE, SOFT

DIR = Path(__file__).resolve().parents[1] / "research" / "bike-menus"
data = json.loads((DIR / "june.json").read_text(encoding="utf8"))
days = data["needs"]
study = run_path(str(DIR / "menus.py"))
cost, masks = study["best_two"](days[7:14])
A, B = study["layouts"](days[7:14], masks[0])
total = sum(study["envelope"](days[7:14]))
good = [i for i, day in enumerate(days[14:],15) if any(study["fits"](day,u) for u in (A,B))]
j = data["stations"].index(123)
assert (total,cost,sum(A),sum(B),good) == (166,140,126,140,[25,27,28])
assert (sum(days[14]),days[14][j],A[j],B[j]) == (128,34,29,14)

# What is the cheapest fixed top-up that rescues k of the previously missed days?
misses = [day for n,day in enumerate(days[14:],15) if n not in good]
rescue = {k:min(sum(study["envelope"]([A,*subset])) for subset in combinations(misses,k))
          for k in (4,5)}
assert rescue == {4:140, 5:144}

STORY = [
    ("多出 12 辆，你敢签字吗？","你有一百四十辆车，十个站只要一百二十八辆。敢保证每站都够吗？","hook",0),
    ("小区门口，早上八点","早上八点，你和邻居同时出门，都想在家门口借辆车。","station",0),
    ("一共两辆，正好两个人","这条街有两辆车。一辆停在小区门口，一辆停在地铁站。","station",1),
    ("慢了一步","邻居先骑走了小区那辆。另一辆在地铁站，离你还有两公里。","station",2),
    ("要是两辆都放在家门口呢？","如果早上就把两辆都放在小区门口，你们就都能骑上车。","station",3),
    ("第二天，麻烦又来了","可明天，偏偏是两个人下了地铁，都要从地铁站借车。","station",4),
    ("每天摆在相同的位置","每天只有两人借车。可要是每天都得照同一张图摆，最少得备几辆？","choice",0),
    ("每天才两人，却要备四辆","小区要留两辆，地铁站也要留两辆。加起来要准备四辆。","choice",1),
    ("如果每天可以二选一？","换个规则。提前画好两张图，每天早上只用其中一张。","choice",2),
    ("选对了，就能省一半","如果能提前知道今天哪边忙，把两辆都摆在那边就行。","choice",3),
    ("好，给你一次预知未来的机会","现在让你提前看答案。每天都能选对图，还会有人借不到吗？","choice",4),
    ("看看芬兰的十个站","我们用芬兰的共享单车记录试了一次，选出十个繁忙的站。","month",0),
    ("先挑摆法，再换两周来试","先用六月八号到十四号的记录设计方案。后两周留着考试。","month",1),
    ("一个站，早上要摆几辆？","先弄懂一个站怎么算。假设六点有人借走一辆，接着又借走一辆。","timing",0),
    ("第三个人还回来一辆","后来有人还了一辆。虽然最后只少一辆，起初却得有两辆。","timing",1),
    ("看最缺车的那一刻","因为第二次借车时，归还还没发生。每个站每天都这样算一次。","timing",2),
    ("先算每天摆法相同的情况","先算七天共用一张图。每站都顾到最忙的那天，要一百六十六辆。","layout",0),
    ("把这七天分成两组","再把七天分成两组，每组单独画一张图。所有分法都试一遍。","layout",1),
    ("两套摆法，只有一支车队","选出来的两张图，一张用一百二十六辆，一张用一百四十辆。","layout",2),
    ("省了 26 辆，值得高兴吗？","每天只用一张，按用车多的那张备车就够了。看起来能少准备二十六辆。","layout",3),
    ("回到开头，现在轮到你选","六月十五号，只需要一百二十八辆。给你两张原图，选哪一张？","hook",1),
    ("先查一个站","看一百二十三号站。这一天，光这里就需要三十四辆。","test",2),
    ("连车多的那张也不行","第一张只摆了二十九辆。第二张更少，只有十四辆。两张都不行。","test",3),
    ("两周里有几天够用？","往后看满十四天。每天都让你选最合适的图，猜有几天够用？","calendar",-1),
    ("数数有几个勾","只有二十五号、二十七号和二十八号，十个站都够。","calendar",1),
    ("等等，还有 14 辆没用上","第一张图还剩十四辆。要是把它们也分好，以后都照着摆呢？","repair",0),
    ("先看完全部记录，再改一次","让你提前看完每天的需求，再补这十四辆。能让超过一半的日子够用吗？","repair",1),
    ("要过半，得再救回 5 天","原先够三天。要超过七天，得从没过关的十一天里再挑出五天。","repair",2),
    ("补车得留在同一个地方","先挑四天，算出每站要补几辆。所有选法里，最省的刚好补十四辆。","rescue",0),
    ("第五天，多贵？","可想多救五天，最省也得补十八辆。你手里，偏偏只剩十四辆。","rescue",1),
    ("连答案都给你，也只能保住一半","所以，就算提前看过答案，也最多保住七天。刚好一半。","rescue",2),
    ("签字前，先问车在哪儿","记录里只有成功的借还。回到开头，我会先查每站最缺车的那一刻。","close",0),
]

BEATS = {"bike-menus": {"ask":[7,21,24,27],"turn":[4,8,10,20,23,25],"peak":31,"close":32}}


def hook(c,k):
    c.box(10,13,1180,394,INK,26)
    c.text(78,72,"6 月 15 日    /    早高峰",30,MINT,anchor="lm")
    bike(c,1090,90,.77)
    for i,(name,n) in enumerate([("车队",140),("十站需求",128)]):
        y=161+i*100
        c.text(78,y,name,39,WHITE,anchor="lm")
        c.box(286,y-34,618,68,SOFT,10)
        t=.12+i*.21 if not k else 0
        c.box(286,y-34,n*4.4,68,GOLD if i==0 else MINT,10,delay=t)
        c.text(936,y,str(n)+" 辆",49,WHITE,anchor="lm",delay=t)
    c.text(600,348,"还多 12 辆，够不够？" if not k else "图一摆 126 辆    /    图二摆 140 辆",41,GOLD,delay=.55)


def rescue_scene(c,k):
    if k<2:
        c.text(599,47,"图一还能补 14 辆，补好后不再移动",36,SOFT)
        for n in range(4,5+k):
            y=161+126*(n-4)
            t=.17 if n==5 else 0
            c.text(168,y,f"多救 {n} 天",43,delay=t)
            for i in range(rescue[n]-sum(A)):
                c.box(324+34*i,y-31,27,62,TEAL if i<14 else RED,6,delay=t+.017*i)
            c.text(1053,y,f"补 {rescue[n]-sum(A)} 辆",41,TEAL if n==4 else RED,delay=t+.35)
        c.line(796,90,796,347,INK,3)
        c.text(793,383,"14 辆的上限",29)
    else:
        c.box(10,13,1180,394,INK,26)
        c.text(600,71,"14 天里，十个站都够用的天数",38,WHITE)
        for i in range(14):
            x=82+75*i
            c.box(x,134,62,74,MINT if i<3 else GOLD if i<7 else SOFT,11,delay=.03*i)
        c.text(600,269,"原来 3 天    +    救回 4 天",40,WHITE,delay=.42)
        c.text(600,354,"最多 7 天",63,GOLD,delay=.62)


def bike(c,x,y,s=1,t=0):
    def line(a,b,u,v,color=INK,w=7):
        c.line(x+s*a,y+s*b,x+s*u,y+s*v,color,w*s,delay=t)
    for k in (-52,52):
        c.dot(x+k*s,y,31*s,WHITE,INK,6*s,delay=t)
    for a,b,u,v in [(-52,0,-19,-43),(-19,-43,0,0),(0,0,-52,0),(0,0,29,-40),
                    (29,-40,-19,-40),(52,0,21,-59),(21,-59,39,-59)]:
        line(a,b,u,v,TEAL)
    line(-19,-43,-24,-53)
    line(-36,-53,-12,-53)
    c.dot(x,y,8*s,GOLD,INK,3*s,delay=t)
    c.box(x+42*s,y-49*s,26*s,18*s,GOLD,4,INK,2,delay=t)


def rider(c,x,y,t):
    c.dot(x,y-19,15,INK,delay=t)
    c.box(x-22,y+1,44,32,INK,14,delay=t)


def station(c,k):
    home = k < 4
    for side,x in enumerate((290,910)):
        busy = home == (side==0)
        c.box(x-257,16,514,378,MINT if busy else WHITE,28)
        c.text(x,68,["小区门口","地铁站"][side],42)
        if busy:
            rider(c,x-37,137,.12)
            rider(c,x+37,137,.18)
        if k == 0:
            c.text(x,270,"？",104,TEAL if busy else LINE,delay=.4)
            continue
        count = [[0,0],[1,1],[0,1],[2,0],[2,0]][k][side]
        if k==2 and side==0:
            c.arrow(189,229,365,229,RED,7,delay=.2)
            c.text(x,283,"被骑走了",31,RED,delay=.24)
        for i in range(count):
            bike(c,x+(2*i-count+1)*107,257,1.06,.21+.16*i if k!=4 else 0)
        text = [["",""],["1 辆车","1 辆车"],["你还缺 1 辆","离家 2 公里"],
                ["两个人都有车","今天没人借"],["2 辆没人借","这里缺 2 辆"]][k][side]
        c.text(x,350,text,36,RED if "缺" in text else TEAL,delay=.55)


def choice(c,k):
    for i,x in enumerate((391,712)):
        c.text(x,45,["小区门口","地铁站"][i],36,SOFT)
    c.text(1030,45,"共用车",36,SOFT)
    c.line(25,90,1175,90)
    rows = [("每天",2,2)] if k<2 else [("摆法一",2,0),("摆法二",0,2)]
    for n,(label,a,b) in enumerate(rows):
        y=197 if k<2 else 160+135*n
        c.text(145,y,label,40)
        for j,(x,num) in enumerate(((391,a),(712,b))):
            c.box(x-142,y-56,284,112,WHITE,16)
            if k==0:
                c.text(x,y,"？",52,TEAL,delay=.35)
            elif num:
                for i in range(num):
                    bike(c,x-60+i*120,y+10,.66,.15+j*.12+i*.09 if k<3 else 0)
            else:
                c.text(x,y,"0",38,SOFT,delay=.25)
        if k>0:
            c.text(1030,y,f"{a+b} 辆",55,TEAL,delay=.48)
    c.text(600,388,["两种早晨都不能缺车","2 + 2 = 4 辆","每天只选一张","同一批 2 辆车，摆放位置不同","每天都让你选对，还有什么问题？"][k],37,RED if k==4 else INK,delay=.6)


def month(c,k):
    c.text(600,46,"2021 年 6 月  ·  早上 6 点到 10 点",42)
    for j,(a,b) in enumerate([("1—7 日","选出十个站"),("8—14 日","设计摆法"),("15—21 日","检验一"),("22—28 日","检验二")]):
        x=25+291*j
        d=0 if j==0 else .12*j
        c.box(x,110,275,199,TEAL if j<2 else INK,20,delay=d)
        c.text(x+137,171,a,38,WHITE,delay=d)
        c.text(x+137,254,b,36,GOLD if k and j==1 else WHITE,delay=d)
    c.text(600,379,"按第一周的出发次数选站" if not k else "先定好摆法，再看后面 14 天",39,TEAL,delay=.55)


def timing(c,k):
    for j,lab in enumerate(("借走 1 辆","借走 1 辆","还回 1 辆")):
        x=220+380*j
        if not k and j==2:
            continue
        t=.13*j if k==0 else (.23 if j==2 and k==1 else 0)
        c.text(x,64,lab,38,TEAL if j==2 else INK,delay=t)
        c.dot(x,140,14,TEAL,delay=t)
        if j:
            c.arrow(x-356,140,x-25,140,SOFT,5,delay=t)
        if k==2 and j==1:
            c.box(x-164,183,328,97,PALE,16,delay=.2)
        c.text(x,231,["少 1 辆","少 2 辆","少 1 辆"][j],48,RED if j==1 and k else INK,delay=t+.11)
    c.text(600,365,["起初至少要有几辆？","最后少 1 辆，途中最多少 2 辆","最低要准备 2 辆"][k],47,TEAL,delay=.55)


def layout(c,k):
    c.box(35,18,390,380,WHITE,24)
    c.text(230,76,"全周同一套",38)
    bike(c,230,221,1.25,.14 if k==0 else 0)
    c.text(230,329,f"{total} 辆",60,INK,delay=.53 if not k else 0)
    if not k:
        c.text(812,190,"每个站都按",49,SOFT,delay=.25)
        c.text(812,269,"自己最忙的那天备车",45,TEAL,delay=.43)
        return
    for row in (0,1):
        y=57+row*155
        c.text(562,y,["图一","图二"][row],36)
        for i in range(7):
            on=(masks[0]>>i & 1)==(1-row)
            x=673+57*i
            d=.04*i+.13*row if k==1 else 0
            c.box(x-25,y-26,50,55,TEAL if on else WHITE,9,delay=d)
            c.text(x,y,str(8+i),28,WHITE if on else SOFT,delay=d)
        if k>=2:
            c.text(803,y+73,f"{sum((A,B)[row])} 辆",48,TEAL,delay=(.17+.36*row) if k==2 else 0)
    c.text(800,367,["","绿格是这组的日期","每天用其中一套","166 − 140 = 26 辆"][k],43,INK,delay=.56)


def trial(c,k):
    if k<=1:
        c.box(44,26,364,365,WHITE,24)
        c.box(44,26,364,86,TEAL,17)
        c.text(226,71,"6 月",38,WHITE)
        c.text(226,220,"15",125)
        c.text(226,340,"第一天检验",34,TEAL)
        c.text(801,124,"车队有 140 辆",52)
        c.text(801,228,["沿用之前两张图","十站只需 128 辆"][k],49,TEAL,delay=.35)
        c.text(801,335,["不许临时改位置","还多 12 辆，够吗？"][k],43,RED,delay=.67)
    else:
        for i,(s,n) in enumerate([("123 号站需要",34),("图一摆了",29),("图二摆了",14)]):
            if k==2 and i>0:continue
            y=75+i*132
            d=.17*i if k==3 else .28
            c.text(185,y,s,36,delay=d)
            c.box(365,y-38,612,76,WHITE,12)
            c.box(365,y-38,n*18,76,TEAL if i==0 else GOLD,12,delay=d)
            c.text(403,y,f"{n} 辆",39,WHITE if not i else INK,anchor="lm",delay=d)
            if i:c.text(1080,y,f"缺 {34-n} 辆",34,RED,delay=d+.23)
        if k==2:
            c.text(600,277,"两张图里，有没有一张摆够了？",46,TEAL,delay=.5)


def calendar(c,k):
    for i in range(14):
        day=i+15
        yes=day in good
        x=30+i%7*164
        y=9+i//7*152
        t=.041*i if k>=0 else 0
        if k<0:
            c.box(x,y,148,137,WHITE,17)
            c.text(x+74,y+40,day,36)
            c.text(x+74,y+96,"？",39,TEAL)
            continue
        c.box(x,y,148,137,MINT if yes else PALE,17,delay=t)
        c.text(x+74,y+40,day,36,delay=t)
        if yes:
            c.line(x+49,y+93,x+67,y+109,TEAL,9,delay=t+.05)
            c.line(x+67,y+109,x+99,y+74,TEAL,9,delay=t+.05)
            if k:c.box(x,y,148,137,None,17,TEAL,5,delay=.60+.05*good.index(day))
        else:
            c.line(x+60,y+78,x+88,y+108,RED,8,delay=t+.05)
            c.line(x+60,y+108,x+88,y+78,RED,8,delay=t+.05)
    c.text(600,366,"每天任选一套，能过几天？" if k<0 else "14 天中，只有 3 天每个站都够",44,TEAL,delay=.63)


def draw(c,scene,k):
    if scene in ("station","choice","timing","month","layout","calendar","test"):
        {"station":station,"choice":choice,"timing":timing,"month":month,
         "layout":layout,"calendar":calendar,"test":trial}[scene](c,k)
    elif scene=="repair":
        c.text(600,46,"图一用了 126 辆，图二用了 140 辆",41)
        c.text(600,151,"图一还能再放 14 辆",56,TEAL,delay=.24 if not k else 0)
        for j in range(14):
            x=54+84*j
            c.dot(x,266,31,TEAL if j<3 else GOLD if k==2 and j<8 else LINE,delay=.21+j*.023)
        c.text(600,368,["只有 3 天够用","能不能超过 7 天？","3 + 5 = 8 天，才能过半"][k],42,delay=.53)
    elif scene=="hook":
        hook(c,k)
    elif scene=="rescue":
        rescue_scene(c,k)
    elif scene=="close":
        bike(c,204,166,1.66)
        c.text(728,88,"当时的 123 号站",38,SOFT)
        c.text(728,175,"需要 34 辆，最多摆了 29 辆",43,RED,delay=.17)
        c.text(600,290,"总数有余，也要查每个站最缺车的时刻。",44,TEAL,delay=.49)
        c.text(600,380,"2021 年 6 月已完成的行程   ·   © City Bike Finland / HSL   ·   CC BY 4.0",27,SOFT,False)
    else:
        raise ValueError(scene)


EPISODES = {"bike-menus": ("为什么有车却借不到", STORY, draw)}

def moving(k,spoken,lead):
    """Ride off in the first timeline; move the spare bicycle before the morning in the second."""
    from math import pi, sin, cos
    from picture import render, result
    from stage import Stage
    previous=Stage()
    station(previous,1)
    frame0=result(render(previous.items))
    final=Stage()
    station(final,k)
    stage=Stage()
    # The counterfactual starts over with one bicycle at each stop.
    stage.items=[e for e in previous.items if e[0]<.2]

    frames={0:frame0}
    duration=min(45,int(spoken*.47))
    for i in range(duration+1):
        t=i/duration
        advance=t*t*(3-2*t)
        c=Stage()
        for origin,dest in ([(290,-132),(910,910)] if k==2 else [(290,183),(910,397)]):
            x=origin+(dest-origin)*advance
            y=257+(68*sin(pi*t) if k==2 and dest!=origin else 0)
            bike(c,x,y,1.06)
            angle=(x-origin)/32.86
            for side in (-1,1):
                for j in range(4):
                    a=angle+pi*j/2
                    cx=x+side*55.12
                    c.line(cx,y,cx+26*cos(a),y+26*sin(a),SOFT,1.9)
                c.dot(cx,y,4,INK)
        frames[lead+round(spoken*.13)+i]=result(render(stage.items+c.items))
    frames[lead+round(spoken*.13)+duration+2]=result(render(final.items))
    return frames
