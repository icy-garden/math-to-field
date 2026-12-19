"""Generate the offline player and catalogue, and verify them without media dependencies."""
import argparse
import hashlib
import json
from pathlib import Path
import re

if __package__:
    from .pacing import validate
else:
    from pacing import validate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
GROUPS = [
    ("研究讲堂", "bike-menus coverage fair-queries row-erasure spectre identifiability burst-starts"),
    ("跟着例子推一步", "plan projection ratio mixed boundary network-cut slashes"),
    ("数学家的发现", "hex prime sort dedekind schur kakeya telescope lines cube fair torus mobius cake hat match"),
    ("从基础学起", "f_singleton f_empty_prob f_finite_add f_complement f_linearity f_projection f_pythagoras f_cauchy f_weighted_inner f_reverse_triangle f_euclidean_distance"),
    ("读懂研究方法", "overview methods catalog evidence"),
]


def seconds(stamp):
    h,m,s=stamp.split(":")
    return round(3600*int(h)+60*int(m)+float(s.replace(",",".")),3)


def read_manifest():
    return json.loads((HERE/"index.json").read_text(encoding="utf8"))


def digest(path):
    data=path.read_bytes()
    if path.suffix == ".srt":
        data=data.replace(b"\r\n",b"\n")
    return hashlib.sha256(data).hexdigest()


def refresh():
    old={r["id"]:r for r in read_manifest()} if (HERE/"index.json").is_file() else {}
    rows=[]
    for group,keys in GROUPS:
        for key in keys.split():
            meta=ROOT/".local"/"movies"/(key+".json")
            if not meta.exists() and key in old:
                rows.append(old[key])
                continue
            record=json.loads(meta.read_text(encoding="utf8"))
            rows.append(dict(id=key,title=record["title"],group=group,seconds=record["seconds"],
                             beats=record["beats"],think=record["think"],
                             mp4=digest(HERE/"mp4"/(key+".mp4")),srt=digest(HERE/"subtitles"/(key+".srt")),
                             lines=[[seconds(c["start"]),c["text"]] for c in record["cues"]]))
    (HERE/"index.json").write_text(json.dumps(rows,ensure_ascii=False,indent=1)+"\n",encoding="utf8",newline="\n")


def duration(time):
    minute,second=divmod(round(time),60)
    return f"{minute}:{second:02}"


def build(check=False):
    rows=read_manifest()
    keys=[r["id"] for r in rows]
    if keys!=[k for _,names in GROUPS for k in names.split()] or len(set(keys))!=len(keys):
        raise ValueError("Update videos/index.json using playlist.py --refresh")
    for row in rows:
        beats,lines=row["beats"],row["lines"]
        validate(row["id"],beats,len(lines))
        if len(beats["ask"]) != len(row["think"]):
            raise ValueError(f"{row['id']}: missing prediction cue")
        for n,t in zip(beats["ask"],row["think"]):
            if not lines[n-1][1].endswith("？") or not lines[n-1][0] < t < lines[n][0]-1:
                raise ValueError(f"{row['id']}: check question {n} and pause")
    outputs={}
    for ext,folder in (("mp4","mp4"),("srt","subtitles")):
        if {p.stem for p in (HERE/folder).glob("*."+ext)}!=set(keys):
            raise ValueError("Check "+folder)
        for r in rows:
            path=HERE/folder/(r["id"]+"."+ext)
            if digest(path)!=r[ext]:
                raise ValueError(f"{path}: changed since render")
            if ext=="mp4":
                with path.open("rb") as f:
                    if f.read(8)[4:]!=b"ftyp":
                        raise ValueError(f"{path}: not an MP4")
            else:
                timings=re.findall(r"(\d\d:\d\d:\d\d,\d+) --> (\d\d:\d\d:\d\d,\d+)",path.read_text(encoding="utf8"))
                if not timings or abs(seconds(timings[-1][1])-r["seconds"])>.05:
                    raise ValueError(f"Check timing of {path}")
    compact=[{k:v for k,v in row.items() if k not in ("mp4","srt")} for row in rows]
    data=json.dumps(compact,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
    outputs["player.html"]=(HERE/"player.template.html").read_text(encoding="utf8").replace("__FILMS__",data)
    md=["# 数学小讲堂 · 中文讲解视频","",
        "从[共享单车](mp4/bike-menus.mp4?raw=true)开始。车队有 140 辆，十个站合计需要 128 辆。你敢签字保证每站都够吗？","",
        "所有视频都有中文合成旁白和画面字幕。下载整个仓库后可双击本目录下的 [player.html](player.html)，点任意一句重听。默认逐句显示，点「展开全文」可预览或跳读。开启「提问时暂停」会等你想好再继续。离线播放只需这个文件和同目录的 mp4 文件夹。",""]
    last=""
    for row in rows:
        if row["group"]!=last:
            last=row["group"]
            md+=["## "+last,"","| 从问题开始 | 时长 | 字幕 |","|---|---:|---|"]
        key=row["id"]
        md.append(f"| [{row['title']}](mp4/{key}.mp4?raw=true) | {duration(row['seconds'])} | [SRT](subtitles/{key}.srt) |")
        if row==rows[-1] or rows[rows.index(row)+1]["group"]!=last:
            md.append("")
    md+=["## 说明","",
         "研究讲堂使用逐步绘制的场景，短讲配合原图逐处强调。短片讲直觉、例子和成立条件。严格证明、来源、反例和程序见[研究目录](../research/README.md)、[分类清单](../分类清单.md)和[基础结论](../notes/基础结论.md)。","",
         "单车行程数据 © City Bike Finland，2021 年 6 月，经 [HSL](https://www.hsl.fi/en/opendata) 提供。已筛选、聚合和重算，数据沿用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。详见[回放方法](../research/bike-menus/README.md)。","",
         "语音由本地 [MeloTTS](https://github.com/myshell-ai/MeloTTS) 模型合成，使用 [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) 推理。制作与复核方法见[视频制作说明](PRODUCTION.md)。",""]
    outputs["README.md"]="\n".join(md)
    for name,text in outputs.items():
        if check:
            if (HERE/name).read_text(encoding="utf8")!=text:
                raise ValueError(f"Stale video file {name}")
        else:
            (HERE/name).write_text(text,encoding="utf8",newline="\n")
    print(len(rows),"videos and transcripts,",duration(sum(r["seconds"] for r in rows)), "total")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--refresh",action="store_true")
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    if args.refresh:
        refresh()
    build(args.check)
