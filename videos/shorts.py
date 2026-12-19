"""Animate a reading guide over the diagram for each catalogue entry and supplement."""
from functools import lru_cache
from PIL import Image, ImageDraw
from stage import Stage, BG, GOLD, INK, MINT, TEAL, RED, WHITE, LINE, SOFT
from picture import render, result
from voice import ROOT
from intro_math import LESSONS as basics
from intro_shapes import LESSONS as shapes
from intro_examples import LESSONS as examples
from intro_more import LESSONS as extras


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


def spotlight(name,region,k,lead,spoken):
    if name=="telescope" and k<4:
        return scores(k,lead,spoken)
    original=diagram(name)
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
          for group in [examples,shapes,basics,extras] for key,(title,lines) in group.items()}
