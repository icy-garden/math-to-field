"""Export a new, plug-in-free Obsidian vault. Never update an existing folder."""
import argparse
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

import network

ROOT = Path(__file__).resolve().parent
REPO = "https://github.com/icy-garden/math-to-field/tree/main/research/"
HOME = "00 从这里开始"
# Relative diagrams within each study are portable. Skip cross-study embeds in the log.
DIAGRAM = re.compile(r"!\[([^\]\n]+)\]\((?:\./)?([a-z0-9-]+\.svg)\)")
# Windows reserved punctuation plus Obsidian link delimiters.
# https://help.obsidian.md/links
INVALID = re.compile(r'[\\/:*?"<>|#^%\[\]\x00-\x1f]')
DEVICE = re.compile(r"^(CON|AUX|PRN|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(?:\.|$)", re.I)


def safe_name(title):
    name = INVALID.sub(" ", unicodedata.normalize("NFC", title))
    name = " ".join(name.split())[:60].strip(". ") or "笔记"
    return "条目 " + name if DEVICE.match(name) else name


def note(title, kind, key, sections):
    # JSON-quoted strings are valid YAML scalars, including punctuation in ids.
    fields = {"类别": kind, "条目标识": key}
    front = [f"{k}: {json.dumps(v, ensure_ascii=False)}" for k,v in fields.items()]
    return "\n".join(["---", *front, "---", ""]) + "\n\n".join(
        [f"# {title}", *filter(None, sections)]) + "\n"


def section(title, items):
    return f"## {title}\n\n" + "\n".join("- " + item for item in items) if items else ""


def evidence(item):
    if item["kind"] == "构想":
        return "待验证的设想，暂无直接应用证据。"
    if item["kind"] == "条件不符":
        return "适用性分析，不能直接沿用原保证。"
    return f'[查阅原始资料](<{item["source"]}>)'


def render(graph, research):
    """Return Markdown keyed by vault-relative paths without an extension."""
    return _render(graph, research)[0]


def _render(graph, research):
    """Build notes and their local figure manifest together."""
    network.validate(graph)
    nodes = {n["id"]: n for n in graph["nodes"]}
    studies = set()
    for row in research:
        key = row["id"]
        related = row["nodes"]
        if (key in studies or not re.fullmatch(r"[a-z0-9-]+", key)
                or not isinstance(related, list) or not related
                or len(set(related)) != len(related) or not set(related) <= nodes.keys()
                or not all(row[k].strip() for k in ("title","finding","limit"))):
            raise ValueError(f"研究索引中的条目无效 {key}")
        studies.add(key)

    used = {HOME.casefold()}

    def allocate(folder, title):
        base = name = safe_name(title)
        number = 1
        while name.casefold() in used:
            number += 1
            name = f"{base}（{number}）"
        used.add(name.casefold())
        return f"{folder}/{name}"

    def link(path):
        return f'[[{path}|{path.split("/")[-1]}]]'

    figures = {}

    def diagrams(key):
        folder = ROOT / "research" / key
        docs = [folder / "README.md", *sorted(p for p in folder.glob("*.md") if p.name != "README.md")]
        prefix = "../" if key else ""
        images = {}
        for doc in docs:
            for alt, name in DIAGRAM.findall(doc.read_text(encoding="utf-8-sig")):
                dest = f"图解/{key}.{name}" if key else f"图解/{name}"
                figures[dest] = folder / name
                images.setdefault(name, f"[{alt}]({prefix}{dest})")
        first = "intro.svg" if key else "overview.svg"
        if first not in images:
            raise ValueError(f"{folder / 'README.md'} 缺少开篇图解 {first}")
        cover = "!" + images.pop(first)
        return cover, section("延伸图解", list(images.values()))

    paths = {k: allocate(n["kind"], n["name"]) for k,n in nodes.items()}
    pages, incoming, outgoing, related = {}, defaultdict(list), defaultdict(list), defaultdict(list)
    for i, edge in enumerate(graph["edges"], 1):
        src, dest, kind = edge["from"], edge["to"], edge["kind"]
        target = link(paths[dest])
        if len(src) == 1:
            # Include direction even when navigating from the receiving note.
            left = src[0]
            details = f'{edge["text"]} {evidence(edge)}'
            outgoing[left].append(f"**{kind}** → {target}。{details}")
            incoming[dest].append(f"**{kind}** ← {link(paths[left])}。{details}")
        else:
            inputs = "＋".join(nodes[s]["name"] for s in src)
            title = f"{kind} · {inputs} → {nodes[dest]['name']}"
            path = allocate("联合关系", title)
            pages[path] = note(title, "联合关系", f"edge-{i}", [
                f"**{kind}** · 这条关系需要一起考虑以下 {len(src)} 项。",
                " ＋ ".join(link(paths[s]) for s in src) + " → " + target,
                edge["text"], evidence(edge)])
            for s in src:
                outgoing[s].append(f"**{kind}** → {link(path)}（共 {len(src)} 项输入）")
            incoming[dest].append(f"**{kind}** ← {link(path)}（共 {len(src)} 项输入）")

    featured = []
    for row in research:
        key, title = row["id"], row["title"]
        path = allocate("本仓库研究", title)
        featured.append(f'{link(path)}　{row["finding"]}')
        cover, extras = diagrams(key)
        pages[path] = note(title, "本仓库研究", key, [
            cover,
            row["finding"], "## 适用边界\n\n" + row["limit"],
            section("相关条目", [link(paths[s]) for s in row["nodes"]]),
            f"[研究说明与复核材料]({REPO}{key})",
            extras])
        for s in row["nodes"]:
            related[s].append(link(path))

    for key, n in nodes.items():
        metadata = " · ".join(map(str, n.get("tags", ())))
        cover = ""
        if n["kind"] == "结论" or (n["kind"] == "工具" and n.get("ref")):
            if not re.fullmatch(r"[a-z0-9_-]+", key):
                raise ValueError(f"图解编号无效 {key}")
            image = f"图解/{key}.svg"
            figures[image] = ROOT / "illustrations" / "plates" / (key + ".svg")
            alt = n["text"].replace("[", "［").replace("]", "］")
            cover = f"![{alt}](../{image})"
        pages[paths[key]] = note(n["name"], n["kind"], key, [
            cover, metadata, n["text"], "适用边界　" + n["limit"] if n.get("limit") else "",
            evidence(n), section("从哪里来", incoming[key]),
            section("通向哪里", outgoing[key]), section("本仓库研究", related[key])])

    topics = [
        ("case-客流统计", "人工复核也有误差，两种统计模型分别假设了什么？"),
        ("case-水果分选", "为什么把几何等分用在整颗水果上会碰壁？"),
        ("sig_fourier", "从录音到测浪，哪些做法已经投入使用？"),
        ("f_singleton", "为什么证明唯一性时还需要另一条公理？"),
        ("telescope", "这个拓扑学反例为什么不能直接拿来解释光学？"),
        ("use_camera", "方向未知时，定位保证还能成立吗？")]
    cover, extras = diagrams("")
    # The other entry-point diagrams are not in the study log.
    guides = []
    for name, label in [("catalog", "怎么分展板和苹果"), ("methods", "同一段海温记录能问什么"),
                        ("evidence", "浏览量能推算长期投稿人数吗")]:
        image = f"图解/{name}.svg"
        figures[image] = ROOT / "research" / (name + ".svg")
        guides.append(f"[{label}]({image})")
    pages[HOME] = note("定理待业局", "入口", "home", [
        cover,
        "同一个问题可能有多种做法，同一个工具也可能服务于不同问题。",
        section("从一个问题开始", [f"{link(paths[k])}　{q}" for k,q in topics if k in paths]),
        section("本仓库研究", featured), extras, section("读图入门", guides),
        section("从公理开始", [link(paths[k]) for k,n in nodes.items() if n["kind"]=="公理"]),
        "## 怎样读这些关系\n\n箭头从输入指向目标。带有加号的联合关系需要同时查看各项输入。"
        "不同关系分开记录，方向以笔记正文为准。\n\n"
        "“应用研究”有公开研究记录，“实际采用”另有使用记录。“构想”仍待验证。"
        "“条件不符”指出直接套用的障碍。数学反例有单独的陈述和来源。本仓库研究的结果和假设单独列出。"])
    # Portable embedded lessons. Keep the original diagram as a quick reference.
    def video_link(match):
        embedded, prefix, diagram = match.groups()
        source = figures[diagram]
        key = source.parent.name if source.stem == "intro" else source.stem
        movie = f"视频/{key}.mp4"
        figures[movie] = ROOT / "videos" / "mp4" / (key + ".mp4")
        video = f"{embedded}[中文讲解视频]({prefix}{movie})"
        return (video + "\n\n" + match[0]) if embedded else (match[0] + " · " + video)

    pattern = r"(!?)\[[^\]\n]+\]\(((?:\.\./)?)(图解/[^)\n]+\.svg)\)"
    for key, body in pages.items():
        pages[key] = re.sub(pattern, video_link, body)
    return pages, figures


def export(destination):
    target = Path(destination).expanduser().absolute()
    if target.exists() or target.is_symlink():
        raise FileExistsError(f"目标已存在，请指定新文件夹 {target}")
    parent = target.parent.resolve()
    if any((p / ".obsidian").exists() for p in (parent, *parent.parents)):
        raise ValueError("目标位于已有 Obsidian 库内，请使用库外的新文件夹。")
    graph = json.loads((ROOT/"data/network.json").read_text(encoding="utf-8-sig"))
    research = json.loads((ROOT/"research/index.json").read_text(encoding="utf-8-sig"))
    pages, figures = _render(graph, research)
    # Validate and render everything before creating the destination.
    attachments = {name: source.read_bytes() for name, source in figures.items()}
    target.mkdir(parents=True, exist_ok=False)
    (target / "图解").mkdir()
    (target / "视频").mkdir()
    for name, data in attachments.items():
        with (target / name).open("xb") as out:
            out.write(data)
    for path, contents in pages.items():
        file = target / (path + ".md")
        file.parent.mkdir(exist_ok=True)
        with file.open("x", encoding="utf-8", newline="\n") as out:
            out.write(contents)
    return len(pages)


def main():
    parser = argparse.ArgumentParser(description="将数学关系网导出到全新的 Obsidian 文件夹")
    parser.add_argument("target", type=Path, help="尚不存在的目标文件夹")
    args = parser.parse_args()
    try:
        count = export(args.target)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(f"已生成 {count} 篇笔记，入口为 {HOME}.md")


if __name__ == "__main__":
    main()
