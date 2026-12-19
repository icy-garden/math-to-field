"""Animate the lesson commands, align Mandarin audio, and mux portable H.264/AAC video."""
from fractions import Fraction
from pathlib import Path
import importlib
import json
import subprocess
import sys
import wave

import av
from PIL import Image, ImageChops, ImageDraw
from pacing import rhythm, validate
from picture import canvas, caption_parts, render, result, subtitle, write
from stage import Stage, GOLD, INK, TEAL, MINT, LINE, WHITE
from voice import phrase, RATE, ROOT

FPS = 24
HERE = Path(__file__).resolve().parent
WORK = ROOT / ".local" / "movies"
OUT = HERE / "mp4"
SUBS = HERE / "subtitles"


def stamp(frame):
    s, ms = divmod(round(frame*1000/FPS), 1000)
    return f"{s//3600:02}:{s//60%60:02}:{s%60:02},{ms:03}"


def align(lines, name, beats):
    pcm=bytearray()
    cues, subs = [], []
    for i,(_,text,_,_) in enumerate(lines):
        speech=phrase(text)
        start=round(len(pcm)/2/RATE*FPS)
        lead,pause=rhythm(beats,i+1,text)
        speaking=round(len(speech)/2/RATE*FPS)
        end=start+lead+speaking+pause
        pcm.extend(bytes(round(lead*RATE/FPS)*2))
        pcm.extend(speech)
        pcm.extend(bytes(2*round(RATE*end/FPS)-len(pcm)))
        parts=caption_parts(text)
        labels={0:parts[0]}
        if len(parts)>1:
            switch=lead+round(speaking*len(parts[0])/sum(map(len,parts)))
            labels[switch]=parts[1]
        ticks=list(labels)+[end-start]
        for a,b in zip(ticks,ticks[1:]):
            subs.append(f"{len(subs)+1}\n{stamp(start+a)} --> {stamp(start+b)}\n{labels[a]}\n")
        cues.append((start,end,lead,speaking,labels))
    with wave.open(str(WORK/(name+".wav")),"wb") as f:
        f.setparams((1,2,RATE,0,"NONE","NONE"))
        f.writeframes(bytes(pcm))
    (SUBS/(name+".srt")).write_text("\n".join(subs),encoding="utf8",newline="\n")
    return cues


class Track:
    def __init__(self,path):
        self.output=av.open(str(path),"w",format="mp4")
        self.stream=self.output.add_stream("libx264",rate=FPS)
        self.stream.width=1280
        self.stream.height=720
        self.stream.pix_fmt="yuv420p"
        self.stream.options={"crf":"19","preset":"veryfast","bf":"0","g":"96","threads":"3"}
        self.stream.codec_context.time_base=Fraction(1,FPS)
        self.last=-1

    def frame(self,image,tick):
        assert tick>self.last
        f=av.VideoFrame.from_image(image)
        f.pts=tick
        f.time_base=Fraction(1,FPS)
        for packet in self.stream.encode(f):
            self.output.mux(packet)
        self.last=tick

    def close(self):
        for packet in self.stream.encode():
            self.output.mux(packet)
        self.output.close()


def reveal(before,after,duration):
    # Animated reveals retain the parts of the diagram already explained.
    rect=ImageChops.difference(before,after).getbbox()
    if not rect or duration<2:
        return [(duration-1,after)]
    x,y,u,v=rect
    old=before.crop(rect)
    new=after.crop(rect)
    frames=[]
    for i in range(1,duration+1):
        if i==duration:
            frames.append((i-1,after))
            break
        t=1-(1-i/duration)**2
        im=before.copy()
        im.paste(Image.blend(old,new,t),(x,y))
        frames.append((i-1,im))
    return frames


def animate(c,lead,spoken,source=None):
    if source is not None:
        return source
    # Keep z order intact even when a new layer is behind the previous text.
    events={0}
    def tick(item):
        return lead+round(item[0]*spoken/3)*3 if item[0]>0 else 0
    events.update(map(tick,c.items))
    events=sorted(events)
    pixels={}
    previous=None
    for j,t in enumerate(events):
        visible=[item for item in c.items if tick(item)<=t]
        current=result(render(visible))
        if not j:
            pixels[t]=current
        else:
            duration=min(8,events[j+1]-t) if j+1<len(events) else 8
            for offset,im in reveal(previous,current,duration):
                pixels[t+offset]=im
        previous=current
    return pixels


def mark(frame, beats, n, waited=None):
    # Keep questions on screen while the viewer thinks. No score or deadline.
    p=ImageDraw.Draw(frame)
    if n in beats["ask"]:
        p.rounded_rectangle((874,20,1081,66),20,INK)
        write(p,942,43,"想一想",24,WHITE)
        for i in range(3):
            x=1005+24*i
            fill=GOLD if waited is not None and i<=waited else LINE
            p.ellipse((x-6,37,x+6,49),fill=fill)
    elif n==beats["peak"]:
        p.rounded_rectangle((40,22,235,64),12,GOLD)
        write(p,137,43,"揭晓答案",25,INK)
    elif n in beats["turn"]:
        p.rounded_rectangle((40,148,40+1200*n/beats["close"],155),3,TEAL)
        p.ellipse((34+1200*n/beats["close"],145,46+1200*n/beats["close"],157),GOLD)


def make(name,episode,illustrated=False):
    for path in (WORK,OUT,SUBS):
        path.mkdir(exist_ok=True,parents=True)
    title,lines,draw=episode
    beats=importlib.import_module(draw.__module__).BEATS[name]
    validate(name,beats,len(lines))
    cues=align(lines,name,beats)
    video=WORK/(name+".mp4")
    track=Track(video)
    for i,((label,text,scene,k),(start,end,lead,spoken,labels)) in enumerate(zip(lines,cues)):
        frame=canvas(title,name,label,i,len(lines),illustrated)
        mark(frame,beats,i+1)
        c=Stage()
        if illustrated:
            pixels=draw(name,scene,k,lead,spoken)
        else:
            draw(c,scene,k)
            if name=="bike-menus" and scene=="station" and k in (2,3):
                from bikes import moving
                pixels=moving(k,spoken,lead)
            else:
                pixels=animate(c,lead,spoken)
        holds={}
        if i+1 in beats["ask"]:
            rest=end-start-lead-spoken
            holds={lead+spoken+round(n*rest/3):n for n in range(3)}
        for time in sorted(set(pixels)|set(labels)|set(holds)):
            if time in holds:
                mark(frame,beats,i+1,holds[time])
            if time in labels:
                subtitle(frame,labels[time])
            if time in pixels:
                frame.paste(pixels[time],(40,167))
            track.frame(frame,start+time)
        if i==len(lines)-1:
            track.frame(frame,end-1)
    track.close()
    destination=OUT/(name+".mp4")
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",str(video),"-i",str(WORK/(name+".wav")),
                    "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-ar","44100","-b:a","96k",
                    "-af","alimiter=limit=0.94:level=0:latency=1","-movflags","+faststart",
                    "-metadata","title="+title,"-metadata","artist=Math to Field",str(destination)],check=True)
    info=dict(title=title,beats=beats,
              think=[round((a+lead+spoken)/FPS,3)
                     for i,(a,_,lead,spoken,_) in enumerate(cues,1) if i in beats["ask"]],
              frames=cues[-1][1],seconds=round(cues[-1][1]/FPS,2),
              cues=[{"start":stamp(a),"title":line[0],"text":line[1]} for line,(a,*_) in zip(lines,cues)])
    (WORK/(name+".json")).write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding="utf8")
    print(f"{name}   {len(lines)} steps   {info['seconds']}s  {destination.stat().st_size//1024} KiB",flush=True)


if __name__=="__main__":
    for part in sys.argv[1:]:
        source,_,single=part.partition(":")
        for name,lesson in importlib.import_module(source).EPISODES.items():
            if not single or single==name:
                make(name,lesson,source=="shorts")
