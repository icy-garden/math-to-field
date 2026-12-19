"""Animate a reading guide over the diagram for each catalogue entry and supplement."""
from functools import lru_cache
from PIL import Image, ImageDraw
from stage import Stage, BG, GOLD, INK, MINT, TEAL, RED, WHITE, LINE, SOFT
from picture import render, result, write
from voice import ROOT
import intro_math, intro_shapes, intro_examples, intro_more

MODULES = (intro_examples, intro_shapes, intro_math, intro_more)
BEATS = {k:v for m in MODULES for k,v in getattr(m, "BEATS", {}).items()}
HIDE = {k:v for m in MODULES for k,v in getattr(m, "HIDE", {}).items()}


@lru_cache(3)
def diagram(name):
    src=ROOT / ".local" / "plates" / (name+".png")
    with Image.open(src) as im:
        core=im.convert("RGB").crop((0,270,1920,900))
    stage=Image.new("RGB",(1200,420),BG)
    stage.paste(core.resize((1200,394),Image.Resampling.LANCZOS),(0,13))
    return stage


def scores(k,lead,spoken):
    # A concrete analogy precedes the actual two-path diagram in the topology lesson.
    c=Stage()
    c.text(273,62,"三人的得分",37,SOFT)
    for i,v in enumerate((0,1,2 if k<2 else 3)):
        x=113+159*i
        c.dot(x,212,70,TEAL if i<2 else INK)
        c.text(x,212,str(v),61,WHITE)
    c.line(547,36,547,373)
    c.text(857,98,"人数",38,SOFT)
    c.text(857,196,"3 人",70,TEAL)
    c.text(857,318,"总分是多少？" if k==0 else "0 + 1 + 2 = 3 分" if k==1 else "0 + 1 + 3 = 4 分",47,RED if k>=2 else INK)
    if k>=1:
        c.text(273,358,"人数和总分相同" if k==1 else "只改了最后一个分数",35)
    return {0:result(render(c.items[:-1])), lead+round(.5*spoken):result(render(c.items))}


def covered_diagram(name,step):
    """Keep answers covered through the end of a prediction, even between highlights."""
    original=diagram(name).copy()
    pen=ImageDraw.Draw(original)
    for first,last,(x,y,w,h) in HIDE.get(name,[]):
        if not first<=step<=last:
            continue
        a,b=max(0,int(1.25*x)),max(0,int(1.25*(y-135)+13))
        u,v=min(1199,int(1.25*(x+w)+1)),min(419,int(1.25*(y+h-135)+14))
        pen.rectangle((a,b,u,v),fill=BG)
        gap=2 if min(u-a,v-b)>32 else 0
        pen.rounded_rectangle((a+gap,b+gap,u-gap,v-gap),min(18,(v-b)//4),fill="#E8EEE9")
        size=min(54,round(.61*min(u-a,v-b)))
        if size>=16:
            write(pen,(a+u)/2,(b+v)/2,"?",size,TEAL)
    return original


def spotlight(name,region,k,lead,spoken):
    if name=="telescope" and k<4:
        return scores(k,lead,spoken)
    original=covered_diagram(name,k+1)
    if region is None:
        return {0:original}
    x,y,w,h=region
    a,b=max(4,round(x*1.25)-5),max(4,round((y-135)*1.25)+8)
    u,v=min(1195,round((x+w)*1.25)+5),min(415,round((y+h-135)*1.25)+18)
    dst=original.copy()
    p=ImageDraw.Draw(dst)
    p.rounded_rectangle((a,b,u,v),radius=13,outline=TEAL,width=3)
    p.rounded_rectangle((a,b,min(a+52,u),b+6),3,GOLD)
    p.rounded_rectangle((max(a,u-52),v-6,u,v),3,GOLD)
    mask=Image.new("L",original.size,0)
    ImageDraw.Draw(mask).rounded_rectangle((a,b,u,v),radius=13,fill=255)
    dim=Image.blend(original,Image.new("RGB",original.size,BG),.58)
    focus=Image.composite(dst,dim,mask)
    result_frames={0:original}
    for j in range(1,9):
        result_frames[lead+round(spoken*.10)+j]=Image.blend(original,focus,j/8)
        result_frames[lead+round(spoken*.84)+j]=Image.blend(focus,dst,j/8)
    return result_frames


EPISODES={key:(title,[(label,voice,region,i) for i,(label,voice,region) in enumerate(lines)],spotlight)
          for module in MODULES for key,(title,lines) in module.LESSONS.items()}
