"""Compile human-readable data into a single offline page and a Markdown index."""
import argparse
import json
from collections import Counter
from pathlib import Path
from network import load_graph

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
STATUS = ("待举例", "有设想", "有应用研究", "有采用记录")
MSC = "https://www.wcupa.edu/sciences-mathematics/mathematics/jMcLaughlin/documents/MSCclassifications2020hl.pdf"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_table(name, labels):
    records = []
    keys = labels.split()
    for n, line in enumerate((DATA / name).read_text(encoding="utf-8-sig").splitlines(), 1):
        values = line.split("|")
        require(len(values) == len(keys), f"{name}, line {n}: invalid number of fields")
        records.append(dict(zip(keys, values)))
    return records


def load():
    fields = read_table("fields.txt", "code name question")
    tasks = read_table("tasks.txt", "name question constraint metric")
    math = read_table("results.txt", "id year codes task stage name question fact limit ask author source near label")
    world = json.loads((DATA / "world.json").read_text(encoding="utf-8-sig"))
    codes = {f["code"] for f in fields}
    actions = {t["name"] for t in tasks}
    require(len(codes) == len(fields) == 63, "expected 63 MSC sections")
    require(len(actions) == len(tasks) == 12, "expected 12 actions")
    for m in math:
        m["codes"] = m["codes"].split()
        require(m["codes"] and set(m["codes"]) <= codes, m["name"])
        require(m["stage"] in STATUS, m["id"])
        require(bool(m["near"]) == bool(m["label"]), m["name"])
        require(not m["near"] or m["near"].startswith("https://"), m["id"])
        if m["stage"] in STATUS[2:]:
            require(m["near"], m["id"])
    for r in world:
        require(all(r[k] for k in "sector title who year constraint source baseline task".split()), str(r))
        r["id"] = "case-" + r["sector"]
    all_rows = math + world
    require(len({r["id"] for r in all_rows}) == len(all_rows), "duplicate ID")
    for r in all_rows:
        require(r["task"] in actions and r["source"].startswith("https://"), r["id"])
    return dict(fields=fields, tasks=tasks, math=math, world=world, stages=STATUS)


def markdown(data):
    fields, tasks, math, world = (data[k] for k in ("fields", "tasks", "math", "world"))
    counts = Counter(m["stage"] for m in math)
    lines = [
        "# 定理待业局 · 数学与现实分类清单",
        "",
        "[▶ 看中文讲解](videos/mp4/catalog.mp4?raw=true)　·　[全部视频](videos/README.md)",
        "",
        "![展板可以切开平分，五个苹果如果必须保留整颗就无法按数量平分。](research/catalog.svg)",
        "",
        "2026-12-17　｜　63 个数学大类　·　12 类现实任务　·　"
        f"{len(math)} 条数学成果　·　{len(world)} 个公开问题",
        "",
        "一条数学结论可以有很多用途，也可以暂时空着。这里把**数学领域、要做的事、现实约束**分开记录。"
        "同一行业会遇到不同任务，同一任务也会出现在不同行业。相同标签只能帮助发现线索。",
        "",
        "例如展板分区和水果装箱都叫分配。前者能切开，后者要求整颗、个数固定、几秒内决定去向。"
        "遇到这种差异，即使数学题目听起来相似，也值得留下一个不能直接套用的理由。",
        "",
        "[数学成果图解](#从具体结论出发) · [行业问题](#从真实现场出发) · [数学分支](#从数学分支出发) · "
        "[需求证据和同类网站](notes/需求与先例.md) · [离线交互目录](site/dist/index.html)",
        "",
        "## 从要做的事出发",
        "",
        "这十二类是本项目的编辑分类，可调整。指标是讨论起点，并非任何行业的统一考核标准。",
        "",
        "|任务|用日常话怎么问|先核对什么|可比较什么|",
        "|---|---|---|---|",
    ]
    lines += ["|{name}|{question}|{constraint}|{metric}|".format(**t) for t in tasks]
    lines += ["", "## 从具体结论出发", "",
              "　·　".join(f"{s} {counts[s]}" for s in STATUS), "",
              "年份采用所引成果的出版年或预印本首发年。陈述是便于理解的摘要，原文为准。"
              "“待举例”指本目录尚未收录外部用途。“有设想”是编辑的假设。已有相关技术不等于这个精确结论已被使用。"]
    for m in math:
        ref = f" · [{m['label']}]({m['near']})" if m["near"] else ""
        lines += ["", f"### {m['name']}　·　{m['stage']}", "",
                  f"[▶ 看中文讲解](videos/mp4/{m['id']}.mp4?raw=true)", "",
                  f"![{m['question']} {m['fact']}](illustrations/plates/{m['id']}.svg)", "",
                  f"**{m['question']}** {m['fact']}", "", f"**适用边界**　{m['limit']}", "",
                  f"**用途线索**　{m['ask']}", "",
                  f"MSC {' / '.join(m['codes'])}　·　{m['task']}　·　[{m['author']}，{m['year']}]({m['source']}){ref}"]
    lines += ["", "## 从真实现场出发", "",
              "来自牛津 MIIS 收录的历史报告。每条都保留了当时尝试的办法。"
              "这些记录不能当成当前悬赏，也没有默认匹配任何定理。"]
    for r in world:
        lines += ["", f"### {r['sector']}　·　{r['title']}", "",
                  r["constraint"], "", "**当时的做法**　" + r["baseline"], "",
                  f"{r['task']}　·　[{r['who']}，{r['year']}]({r['source']})"]
    lines += ["", "## 从数学分支出发", "",
              f"代码参照 [MSC 2020 首页]({MSC})。中文简称、问题和上面的选题归类由本项目编写。例问只代表一个入口。",
              "", "|代码|大类|它可以问什么|", "|---|---|---|"]
    lines += ["|{code}|{name}|{question}|".format(**f) for f in fields]
    lines += ["", "## 一条新记录需要什么", "",
              "1. 具体结论、作者、来源和成立前提。", "2. 谁遇到了什么问题，现在怎么处理，有哪些硬限制。",
              "3. 数学对象分别对应什么，哪条前提最可能不成立。",
              "4. 证据是想法、应用研究还是已有采用？证据不足就留空。", "5. 哪种观测会让这条连接被撤回？保留纠错来源、贡献者和日期。"]
    return "\n".join(lines) + "\n"


def deductions(graph):
    """Show the same short deductions and inputs as the graph, next to their diagrams."""
    names = {n["id"]: n["name"] for n in graph["nodes"]}
    lines = ["# 基础结论图解 · 从一个集合到两点之间的距离", ""]
    for node in graph["nodes"]:
        if node["kind"] != "结论" or node.get("ref"):
            continue
        key = node["id"]
        if len(lines) > 2:
            lines.extend([f"## {node['name']}", ""])
        alt = node["text"].replace("[", "［").replace("]", "］")
        lines += [f"[▶ 看中文讲解](../videos/mp4/{key}.mp4?raw=true)", "",
                  f"![{alt}](../illustrations/plates/{key}.svg)", "",
                  f"**{node['name']}**　{node['text']}", ""]
        for edge in graph["edges"]:
            if edge["to"] == key and edge["kind"] == "推导":
                steps = "、".join(names[k] for k in edge["from"])
                lines += [f"从{steps}出发。{edge['text']}", ""]
        lines += [f"[查看来源]({node['source']})", ""]
    return "\n".join(lines)


def build(check=False):
    data = load()
    data["graph"] = load_graph(data)
    template = (ROOT / "site" / "page.html").read_text(encoding="utf-8")
    for ext in ("css", "html", "js"):
        token = "__NETWORK_" + ext.upper() + "__"
        require(template.count(token) == 1, token)
        template = template.replace(token, (ROOT / "site" / ("network." + ext)).read_text(encoding="utf-8"))
    require(template.count("__CATALOG__") == 1, "missing placeholder")
    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    outputs = {"site/dist/index.html": template.replace("__CATALOG__", encoded),
               "data/network.json": json.dumps(data["graph"], ensure_ascii=False, indent=2) + "\n",
                 "分类清单.md": markdown(data),
                 "notes/基础结论.md": deductions(data["graph"])}
    for filename, body in outputs.items():
        target = ROOT / filename
        if check:
            require(target.read_text(encoding="utf-8") == body, f"Stale output: {filename}")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(body, encoding="utf-8", newline="\n")
    print({k: len(v) for k, v in {**data, **data["graph"]}.items() if k != "graph"})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    build(parser.parse_args().check)
