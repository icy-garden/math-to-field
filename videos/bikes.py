"""One guided replay, computed from the repository's frozen June dataset."""
import json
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

STORY = [
    ("明明有车，为什么借不到？","早上八点，你和邻居同时出门，都想在家门口借辆车。","station",0),
    ("一共两辆，正好两个人","这条街有两辆车。一辆停在小区门口，一辆停在地铁站。","station",1),
    ("第二个人，借不到了","邻居先骑走了小区那辆。另一辆在地铁站，离你还有两公里。","station",2),
    ("把车摆到需要的地方","如果早上就把两辆都放在小区门口，你们就都能骑上车。","station",3),
    ("明天，情况正好反过来","可明天，偏偏是两个人下了地铁，都要从地铁站借车。","station",4),
    ("每天都照同一张图摆车","假如每天都要照同一张图摆车，两种早晨都得照顾到。","choice",0),
    ("小区放两辆，地铁也放两辆","小区要留两辆，地铁站也要留两辆。加起来要准备四辆。","choice",1),
    ("手里有两张摆车图呢？","换个规则。提前画好两张图，每天早上只用其中一张。","choice",2),
    ("选对了，只需要两辆","如果能提前知道今天哪边忙，把两辆都摆在那边就行。","choice",3),
    ("藏在这里的条件","省下两辆有个条件。摆车之前，你得知道今天该选哪张图。","choice",4),
    ("换成真实的借还记录","我们用芬兰的共享单车记录试了一次，选出十个繁忙的站。","month",0),
    ("先看一周，后面两周留着","先用六月八号到十四号的记录设计方案。后两周留着考试。","month",1),
    ("一个站，早上要摆几辆？","先弄懂一个站怎么算。假设六点有人借走一辆，接着又借走一辆。","timing",0),
    ("第三个人又还回来一辆","后来有人还了一辆。虽然最后只少一辆，起初却得有两辆。","timing",1),
    ("找出最缺车的那一刻","因为第二次借车时，归还还没发生。每个站每天都这样算一次。","timing",2),
    ("同样的七天，怎样摆最省？","先算七天共用一张图。每站都顾到最忙的那天，要一百六十六辆。","layout",0),
    ("把这七天分成两组","再把七天分成两组，每组单独画一张图。所有分法都试一遍。","layout",1),
    ("两套摆法，只有一支车队","选出来的两张图，一张用一百二十六辆，一张用一百四十辆。","layout",2),
    ("能少准备 26 辆吗？","每天只用一张，按用车多的那张备车就够了。看起来能少准备二十六辆。","layout",3),
    ("先别下结论，试试下一天","把这两张图原样留下。先拿六月十五号的借还记录来试。","test",0),
    ("十个站加起来，车够不够？","这天十个站加起来只要一百二十八辆。我们有一百四十辆，够吗？","test",1),
    ("单看 123 号站","看一百二十三号站。这一天，光这里就需要三十四辆。","test",2),
    ("哪张图都差了几辆","第一张只摆了二十九辆。第二张更少，只有十四辆。两张都不行。","test",3),
    ("每天都给两张图一次机会","后面十四天，每天都把两张图各试一次。只要有一张够用就打勾。","calendar",0),
    ("数数有几个勾","只有二十五号、二十七号和二十八号，十个站都够。","calendar",1),
    ("有剩余的车，能补上吗？","第一张图还剩十四辆。要是把它们也分好，以后都照着摆呢？","repair",0),
    ("知道答案再改，也有上限","即使提前看完考题，再把这十四辆分到各站，最多也就够七天。","repair",1),
    ("这项实验能说明什么？","我们回放的是已经发生的借还。没借到车就走的人，记录里看不见。","lesson",0),
    ("省了车，还是少算了困难？","所以，先看车放在哪里，再看换一周还够不够。只看总数会被骗。","lesson",1),
]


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
    c.text(600,388,["两种早晨都不能缺车","2 + 2 = 4 辆","每天只选一张","同一批 2 辆车，摆放位置不同","选错一张，两个人都借不到"][k],37,RED if k==4 else INK,delay=.6)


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
        t=.045*i if k==0 else 0
        c.box(x,y,148,137,MINT if yes else PALE,17,delay=t)
        c.text(x+74,y+40,day,36,delay=t)
        if yes:
            c.line(x+49,y+93,x+67,y+109,TEAL,9,delay=t+.05)
            c.line(x+67,y+109,x+99,y+74,TEAL,9,delay=t+.05)
            if k:c.box(x,y,148,137,None,17,TEAL,5,delay=.16+.17*good.index(day))
        else:
            c.line(x+60,y+78,x+88,y+108,RED,8,delay=t+.05)
            c.line(x+60,y+108,x+88,y+78,RED,8,delay=t+.05)
    c.text(600,366,"打叉的日子，至少有一站缺车" if not k else "14 天中，只有 3 天每个站都够",44,TEAL,delay=.63)


def draw(c,scene,k):
    if scene in ("station","choice","timing","month","layout","calendar","test"):
        {"station":station,"choice":choice,"timing":timing,"month":month,
         "layout":layout,"calendar":calendar,"test":trial}[scene](c,k)
    elif scene=="repair":
        c.text(600,46,"图一用了 126 辆，图二用了 140 辆",41)
        c.text(600,151,"图一还能再放 14 辆",56,TEAL,delay=.24 if not k else 0)
        for j in range(14):
            x=54+84*j
            c.dot(x,266,31,TEAL if j<3 else GOLD if k and j<7 else LINE,delay=.21+j*.023)
        c.text(600,368,"原来够用 3 天" if not k else "原来 3 天  +  最多增加 4 天  =  7 天",43,delay=.57)
    else:
        if not k:
            c.text(600,71,"行程记录里有什么？",48)
            for i,(label,value) in enumerate([("成功借走的车","看得到"),("没车可借的人","看不到")]):
                x=316+i*566
                c.box(x-274,134,548,170,MINT if not i else PALE,20,delay=.15+.29*i)
                c.text(x,184,label,38,delay=.15+.29*i)
                c.text(x,259,value,43,TEAL if not i else RED,delay=.26+.29*i)
        else:
            for i,(label,result) in enumerate([("十个站的总数","140 辆"),("123 号站","还缺 5 辆或 20 辆"),("后两周","只够 3 天")]):
                x=204+396*i
                c.box(x-189,43,378,235,MINT if not i else PALE,24,delay=.21*i)
                c.text(x,114,label,38,delay=.21*i)
                c.text(x,209,result,40,TEAL if not i else RED,delay=.21*i+.12)
        c.text(600,380,"2021 年 6 月行程回放   ·   © City Bike Finland / HSL   ·   CC BY 4.0",27,SOFT,False)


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
