"""Render the editable stage at twice final resolution; use real glyph bounds for layout."""
from functools import lru_cache
import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from stage import Stage, BG, WHITE, INK, TEAL, GOLD, MINT, SOFT, RED, LINE

S = 2
FONT = os.getenv("MTF_FONT", "C:/Windows/Fonts/msyh.ttc")
BOLD = os.getenv("MTF_BOLD", "C:/Windows/Fonts/msyhbd.ttc")


@lru_cache(128)
def font(size, bold=True):
    return ImageFont.truetype(BOLD if bold else FONT, int(round(size)))


def write(p, x, y, text, size=36, color=INK, bold=True, anchor="mm", scale=1):
    f = font(round(size*scale),bold)
    a,b,r,t = f.getbbox(str(text))
    left = round(x*scale - {"l":a, "r":r, "m":(a+r)/2}[anchor[0]])
    top = round(y*scale-(b+t)/2)
    p.text((left,top),str(text),fill=color,font=f)
    return ((left+a)/scale,(top+b)/scale,(left+r)/scale,(top+t)/scale)


def render(items, source=None, audit=None):
    im = source.copy() if source is not None else Image.new("RGB",(1200*S,420*S),BG)
    p=ImageDraw.Draw(im)
    blocks = []
    for _, kind, *args in items:
        if kind=="text":
            a,b,r,t = write(p,*args,scale=S)
            if audit:
                if a < -1 or r > 1201 or b < -1 or t>421:
                    print("Text outside",audit,args[2],(a,b,r,t))
                for x,y,u,v,msg in blocks:
                    if min(r,u)-max(x,a)>4 and min(t,v)-max(b,y)>4:
                        print("Check overlap",audit,msg,args[2])
                blocks.append((a,b,r,t,args[2]))
        elif kind=="box":
            x,y,w,h,fill,r,stroke,width=args
            p.rounded_rectangle((S*x,S*y,S*(x+w),S*(y+h)),radius=S*r,fill=fill,
                                outline=stroke,width=max(1,round(width*S)))
        elif kind=="dot":
            x,y,r,fill,stroke,width=args
            p.ellipse((S*(x-r),S*(y-r),S*(x+r),S*(y+r)),fill,stroke,max(1,round(width*S)))
        elif kind=="poly":
            pts,color=args
            p.polygon([(S*x,S*y) for x,y in pts],color)
        elif kind in ("line","arrow"):
            x,y,u,v,color,width=args
            w=max(1,round(width*S))
            end=(S*u,S*v)
            p.line((S*x,S*y,*end),color,w)
            for x0,y0 in ((x,y),(u,v)):
                p.ellipse((x0*S-w/2,y0*S-w/2,x0*S+w/2,y0*S+w/2),color)
            if kind=="arrow":
                d=math.atan2(v-y,u-x)
                for a in [d+.68,d-.68]:
                    p.line((*end,S*u-3.5*w*math.cos(a),S*v-3.5*w*math.sin(a)),color,w)
        else:
            raise ValueError(kind)
    return im


def canvas(title, index, label, step, count, tutorial=False):
    im=Image.new("RGB",(1280,720),BG)
    p=ImageDraw.Draw(im)
    p.rounded_rectangle((40,22,235,64),12,TEAL)
    write(p,137,43,"数学小讲堂" if not tutorial else "一图一课",25,WHITE)
    write(p,260,43,title,27,SOFT,True,"lm")
    write(p,1238,43,f"{step+1:02}   /   {count:02}",26,SOFT,True,"rm")
    write(p,39,110,label,52,INK,True,"lm")
    p.rounded_rectangle((40,150,1240,154),2,LINE)
    p.rounded_rectangle((40,149,40+1200*(step+1)/count,155),3,TEAL)
    p.rectangle((0,600,1279,719),INK)
    p.rounded_rectangle((30,636,37,682),3,GOLD)
    return im


def caption_parts(text):
    # Place punctuation at natural pauses. Split long captions into two timed phrases.
    trimmed = text.rstrip("。，")
    if len(trimmed)<=23:
        return [trimmed]
    cuts=[j+1 for j,s in enumerate(trimmed) if s in "，。？！、" and 6<j<len(trimmed)-7]
    cut=min(cuts,key=lambda j:abs(j-len(trimmed)*.5)) if cuts else len(trimmed)//2
    return [trimmed[:cut].rstrip("。，"),trimmed[cut:]]


def subtitle(frame,label):
    p=ImageDraw.Draw(frame)
    p.rectangle((44,601,1279,719),INK)
    size=46
    while font(size).getlength(label)>1160:
        size-=1
    write(p,650,659,label,size,WHITE)


def result(im):
    return im.resize((1200,420), Image.Resampling.LANCZOS)


def snapshots(key, lesson, destination):
    title,cues,draw=lesson
    contact=Image.new("RGB",(4*400,math.ceil(len(cues)/4)*234),"#c8d1d0")
    destination.mkdir(exist_ok=True,parents=True)
    for i,(label,text,scene,k) in enumerate(cues):
        c=Stage()
        draw(c,scene,k)
        frame=canvas(title,key,label,i,len(cues))
        frame.paste(result(render(c.items,audit=(key,i+1))),(40,167))
        subtitle(frame,caption_parts(text)[-1])
        contact.paste(frame.resize((397,223),Image.Resampling.LANCZOS),(400*(i%4),234*(i//4)))
        if key=="bike-menus" and i in (1,3,5,8,22):
            frame.save(destination/f"bike{i}.png")
    contact.save(destination/(key+".jpg"),quality=91)


if __name__=="__main__":
    import importlib,sys
    for name in sys.argv[1:]:
        for key,lesson in importlib.import_module(name).EPISODES.items():
            snapshots(key,lesson,Path(__file__).resolve().parents[1]/".local"/"frames")
