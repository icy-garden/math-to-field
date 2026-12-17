"""Assemble typed claims. A claim keeps all its inputs and its own evidence."""
import json
from collections import defaultdict, deque
from pathlib import Path
from urllib.parse import urlparse

DATA = Path(__file__).resolve().parent / "data"
KINDS = ("公理", "概念", "结论", "工具", "现实", "构想")
LINKS = ("定义", "推导", "依赖", "应用研究", "实际采用", "构想", "条件不符")
OBSERVED = ("应用研究", "实际采用")
DISPUTABLE = ("构想", "条件不符")


def check(ok, name):
    if not ok:
        raise ValueError("Invalid network entry: " + str(name))


def load_graph(catalog):
    nodes, edges = [], []
    for filename in ("foundations", "signals", "world_graph"):
        part = json.loads((DATA / (filename + ".json")).read_text(encoding="utf-8-sig"))
        nodes.extend(part["nodes"])
        edges.extend(part["edges"])

    results = {x["id"]: x for x in catalog["math"]}
    for item in results.values():
        nodes.append(dict(id=item["id"], name=item["name"], kind="工具" if item["id"] in
                          ("match", "torus", "cake") else "结论", text=item["fact"],
                          limit=item["limit"], source=item["source"], ref=item["id"],
                          tags=[item["author"], item["task"], item["year"], *item["codes"]]))
    for item in catalog["world"]:
        nodes.append(dict(id=item["id"], name=item["sector"], kind="现实",
                          text=item["title"] + item["constraint"], source=item["source"],
                          ref=item["id"], tags=[item["task"], item["who"], str(item["year"])]))

    # Keep applications distinct from both the theorem and the paper reporting it.
    for mid, name, relation in [
        ("cube", "展品模式切换", "构想"), ("fair", "展板分区", "构想"),
        ("torus", "可改写的定位标签", "构想"), ("mobius", "纸艺尺寸预警", "构想"),
        ("cake", "展映时间分配", "构想"), ("hat", "地震阵列采样", "应用研究"),
        ("match", "纽约高中招生", "实际采用"),
    ]:
        m = results[mid]
        source = m["near"] if relation in OBSERVED else ""
        nodes.append(dict(id="use_" + mid, name=name, kind="现实" if source else "构想",
                          text=m["ask"], source=source))
        edges.append({"from": [mid], "to": "use_" + mid, "kind": relation,
                      "text": m["ask"], "source": source})
    bridge = json.loads((DATA / "bridges.json").read_text(encoding="utf-8-sig"))
    nodes.extend(bridge["nodes"])
    sources = {node["id"]: node["source"] for node in nodes}
    for inputs, target, kind, note, reference in bridge["claims"]:
        source = sources.get(reference, reference) if reference else ""
        edges.append({"from": inputs.split(), "to": target, "kind": kind, "text": note, "source": source})
    graph = {"nodes": nodes, "edges": edges}
    validate(graph)
    return graph


def validate(graph):
    nodes = {n["id"]: n for n in graph["nodes"]}
    check(len(nodes) == len(graph["nodes"]), "duplicate node ID")
    def url(s):
        return urlparse(s).scheme == "https" and urlparse(s).netloc

    for name, n in nodes.items():
        check(name and n["kind"] in KINDS and n["name"] and n["text"], name)
        check(url(n["source"]) if n["kind"] != "构想" else not n["source"], name)
    touched, seen = set(), set()
    for e in graph["edges"]:
        src, dest, kind = e["from"], e["to"], e["kind"]
        check(isinstance(src, list) and src and len(src) == len(set(src)), e)
        check(set(src) <= nodes.keys() and dest in nodes and dest not in src, e)
        signature = (tuple(sorted(src)), dest, kind)
        check(signature not in seen and kind in LINKS and e["text"], e)
        seen.add(signature)
        touched.update(src + [dest])
        check(url(e["source"]) if kind not in DISPUTABLE else not e["source"], e)
        if kind in OBSERVED:
            check(nodes[dest]["kind"] == "现实", e)
        if kind == "构想":
            check(nodes[dest]["kind"] in ("构想", "现实"), e)
        if kind not in DISPUTABLE:
            check(all(nodes[s]["kind"] != "构想" for s in src), e)
    check(touched == nodes.keys(), set(nodes) - touched)


def closure(graph, seeds, include_ideas=False):
    """Structural coverage: visit a target only after ALL listed inputs are present.
    This counts catalog coverage, never truth or logical entailment.
    """
    reached = set(seeds)
    remaining, incident = {}, defaultdict(list)
    queue = deque(reached)
    for i, e in enumerate(graph["edges"]):
        if e["kind"] == "条件不符" or (e["kind"] == "构想" and not include_ideas):
            continue
        remaining[i] = len(e["from"])
        for part in e["from"]:
            incident[part].append(i)
    while queue:
        for idx in incident[queue.popleft()]:
            remaining[idx] -= 1
            dest = graph["edges"][idx]["to"]
            if not remaining[idx] and dest not in reached:
                reached.add(dest)
                queue.append(dest)
    return reached
