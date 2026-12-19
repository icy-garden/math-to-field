"""Offline verification from a checkout, Python 3.10+ standard library."""
import json
from pathlib import Path
import re
import subprocess
import sys
from xml.etree import ElementTree

import build
import figures
import obsidian
from videos import playlist

ROOT = Path(__file__).resolve().parent


def check(ok, message):
    if not ok:
        raise ValueError(message)


def run(*args):
    print("+ python", *args, flush=True)
    subprocess.run([sys.executable, "-X", "utf8", "-B", *args], cwd=ROOT, check=True)


def opening_diagrams():
    """A film and its local illustration precede the body of every lesson."""
    folder = ROOT / "research"
    docs = [ROOT / "README.md", ROOT / "分类清单.md", *(ROOT / "notes").glob("*.md"),
            *folder.rglob("*.md")]
    for doc in docs:
        body = doc.read_text(encoding="utf-8-sig")
        film = re.match(r"# [^\n]+\n\s*\[▶ 看中文讲解\]\(([^)\s]+\.mp4)\?raw=true\)[^\n]*\n\s*", body)
        check(film, f"{doc}: 标题下需要中文视频")
        first = re.match(r"!\[([^\]\n]+)\]\(([^)\s]+\.svg)\)", body[film.end():])
        check(first and re.search(r"[\u4e00-\u9fff]", first[1]), f"{doc}: 标题下需要中文图解")
        if doc.is_relative_to(folder):
            if doc == folder / "README.md":
                expected = "overview.svg"
            elif doc.name == "README.md":
                expected = "intro.svg"
            else:
                expected = doc.stem + ".svg"
            check(first[2] == expected, f"{doc}: 首图应为 {expected}")
        path = (doc.parent / first[2]).resolve()
        check(path.is_relative_to(ROOT) and path.is_file(), f"{doc}: 首图不可用 {first[2]}")
        video = (doc.parent / film[1]).resolve()
        key = path.parent.name if path.stem == "intro" else path.stem
        check(video == ROOT / "videos" / "mp4" / (key + ".mp4") and video.is_file(),
              f"{doc}: 查找匹配的视频 {key}")
        svg = ElementTree.parse(path).getroot()
        check(svg.tag == "{http://www.w3.org/2000/svg}svg" and svg.get("viewBox")
              and svg.findtext("{*}title"), f"{path}: SVG 需要画幅和标题")
    print(f"{len(docs)} illustrated introductions checked.", flush=True)


def repository():
    build.build(check=True)
    playlist.build(check=True)
    opening_diagrams()
    figures.build(check=True)
    graph = json.loads((ROOT / "data/network.json").read_text(encoding="utf-8"))
    studies = json.loads((ROOT / "research/index.json").read_text(encoding="utf-8"))
    pages = obsidian.render(graph, studies)
    figure = ElementTree.parse(ROOT / "graph.svg")
    ids = [e.attrib["id"] for e in figure.iter() if "id" in e.attrib]
    check(len(ids) == len(set(ids)), "Duplicate SVG id")
    check({i[5:] for i in ids if i.startswith("node-")} ==
          {n["id"] for n in graph["nodes"]}, "Regenerate graph.svg with python preview.py")
    check(sum(i.startswith("joint-") for i in ids) ==
          sum(len(e["from"]) > 1 for e in graph["edges"]), "Missing joint nodes")
    directory = ROOT / "research"
    check({p.parent.name for p in directory.glob("*/verify.py")} ==
          {study["id"] for study in studies}, "Check research/index.json")
    for study in studies:
        doc = directory / study["id"] / "README.md"
        check(doc.is_file() and doc.stat().st_size, f"Missing study {doc}")
    for doc in [ROOT / "README.md", ROOT / "CONTRIBUTING.md", ROOT / "分类清单.md",
                ROOT / "videos/README.md",
                *(ROOT / "notes").glob("*.md"), *directory.rglob("*.md")]:
        for target in re.findall(r'\]\(([^)\s]+)\)', doc.read_text(encoding="utf-8")):
            if target.startswith(("https://", "http://", "#")):
                continue
            path = (doc.parent / target.split("#")[0].removesuffix("?raw=true")).resolve()
            check(path.is_relative_to(ROOT) and path.exists(), f"{doc}: bad link to {target}")
    print(f"{len(pages)} linked notes, {len(studies)} registered studies.", flush=True)
    return studies


if __name__ == "__main__":
    entries = repository()
    run("-m", "unittest", "discover", "-s", "tests")
    for entry in entries:
        run("research/" + entry["id"] + "/verify.py")
    run("research/identifiability/widths.py")
    run("research/distinct.py")
    print("All offline checks passed.")
