"""Offline verification from a checkout, Python 3.10+ standard library."""
import json
from pathlib import Path
import re
import subprocess
import sys
from xml.etree import ElementTree

import build
import obsidian

ROOT = Path(__file__).resolve().parent


def check(ok, message):
    if not ok:
        raise ValueError(message)


def run(*args):
    print("+ python", *args, flush=True)
    subprocess.run([sys.executable, "-X", "utf8", "-B", *args], cwd=ROOT, check=True)


def repository():
    build.build(check=True)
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
    for doc in [ROOT / "README.md", ROOT / "CONTRIBUTING.md", *directory.rglob("*.md")]:
        for target in re.findall(r'\]\(([^)\s]+)\)', doc.read_text(encoding="utf-8")):
            if target.startswith(("https://", "http://", "#")):
                continue
            path = (doc.parent / target.split("#")[0]).resolve()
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
