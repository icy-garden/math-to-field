"""Vault tests use only newly created temporary folders."""
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import obsidian


def links(text):
    return re.findall(r"\[\[([^|\]]+)\|[^\]]+\]\]", text)


class ObsidianChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def read(name):
            return json.loads((obsidian.ROOT / name).read_text(encoding="utf-8-sig"))
        cls.graph = read("data/network.json")
        cls.studies = read("research/index.json")
        cls.notes = obsidian.render(cls.graph, cls.studies)
        cls.path = {json.loads(re.search(r'^条目标识: (.+)$', text, re.M)[1]): key
                    for key, text in cls.notes.items()}

    def test_cli_exports_utf8_markdown_and_all_links_resolve(self):
        expected = (len(self.graph["nodes"]) + len(self.studies) + 1 +
                    sum(len(e["from"])>1 for e in self.graph["edges"]))
        self.assertEqual(len(self.notes), expected)
        self.assertEqual(len(self.path), expected)
        with tempfile.TemporaryDirectory() as work:
            target = Path(work) / "新建中文资料库 有空格"
            subprocess.run([sys.executable, "-B", str(obsidian.ROOT/"obsidian.py"),
                            str(target)], cwd=work, check=True, capture_output=True)
            files = {p.relative_to(target).as_posix()[:-3]:p.read_text(encoding="utf-8")
                     for p in target.rglob("*.md")}
            self.assertEqual(files, self.notes)
            for path, text in files.items():
                self.assertNotRegex(path.split("/")[-1], obsidian.INVALID)
                self.assertEqual(text.count("[["), len(links(text)))
                self.assertFalse(set(links(text)) - files.keys(), path)
            self.assertEqual(len({p.casefold() for p in files}), expected)

    def test_diagrams_are_local_and_survive_moving_the_vault(self):
        source = obsidian.ROOT / "research"
        home = ("overview", "mixed", "network-cut", "catalog", "methods", "evidence")
        expected = {"home": [source / (name + ".svg") for name in home]}
        for node in self.graph["nodes"]:
            if node["kind"] == "结论" or (node["kind"] == "工具" and node.get("ref")):
                expected[node["id"]] = [obsidian.ROOT / "illustrations/plates" / (node["id"] + ".svg")]
        for study in self.studies:
            key = study["id"]
            expected[key] = [source / key / "intro.svg"]
            expected[key].extend(sorted(p for p in (source / key).glob("*.svg") if p.name != "intro.svg"))

        with tempfile.TemporaryDirectory() as work:
            original = Path(work) / "导出"
            self.assertEqual(obsidian.export(original), len(self.notes))
            target = original.rename(Path(work) / "移动后的资料库").resolve()
            seen = set()
            for key, diagrams in expected.items():
                note = target / (self.path[key] + ".md")
                text = note.read_text(encoding="utf-8")
                matches = list(re.finditer(r"(!?)\[([^\]\n]*)\]\(([^)\s]+\.svg)\)", text))
                self.assertEqual(len(matches), len(diagrams), key)
                self.assertEqual(matches[0][1], "!")
                movies = list(re.finditer(r"(!?)\[中文讲解视频\]\(([^)]+\.mp4)\)", text))
                self.assertEqual(len(movies), len(diagrams))
                self.assertEqual(movies[0][1], "!")
                self.assertRegex(text[:movies[0].start()], r"\n# [^\n]+\n\n\Z")
                for movie, image in zip(movies, diagrams):
                    video = (note.parent / movie[2]).resolve()
                    self.assertTrue(video.is_relative_to(target))
                    name = image.parent.name if image.stem == "intro" else image.stem
                    self.assertEqual(video.name, name + ".mp4")
                    self.assertEqual(video.stat().st_size, (obsidian.ROOT / "videos/mp4" / video.name).stat().st_size)
                for match, image in zip(matches, diagrams):
                    self.assertRegex(match[2], r"[\u4e00-\u9fff]{2,}")
                    self.assertFalse(Path(match[3]).is_absolute())
                    copy = (note.parent / match[3]).resolve()
                    self.assertTrue(copy.is_relative_to(target))
                    self.assertEqual(copy.read_bytes(), image.read_bytes())
                    self.assertNotIn(copy, seen)
                    seen.add(copy)
            self.assertEqual(seen, set(target.rglob("*.svg")))

    def test_missing_overview_creates_no_partial_vault(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            (root / "data").mkdir()
            (root / "research").mkdir()
            (root / "data/network.json").write_text(json.dumps(self.graph), encoding="utf-8")
            (root / "research/index.json").write_text("[]", encoding="utf-8")
            (root / "research/README.md").write_text("# 研究\n\n![图解](overview.svg)", encoding="utf-8")
            target = root / "新库"
            with patch.object(obsidian, "ROOT", root), self.assertRaises(FileNotFoundError):
                obsidian.export(target)
            self.assertFalse(target.exists())

    def test_all_notes_are_reachable_from_entry(self):
        pending, visited = [obsidian.HOME], set()
        while pending:
            key = pending.pop()
            if key not in visited:
                visited.add(key)
                pending.extend(links(self.notes[key]))
        self.assertEqual(visited, set(self.notes))

    def test_joint_inputs_and_direct_links(self):
        for i, edge in enumerate(self.graph["edges"], 1):
            source = [self.path[k] for k in edge["from"]]
            dest = self.path[edge["to"]]
            if len(source)>1:
                path = self.path[f"edge-{i}"]
                text = self.notes[path]
                self.assertEqual(links(text), source+[dest])
                self.assertIn(" ＋ ", text)
                self.assertIn(" → [[", text)
                for member in source+[dest]:
                    self.assertIn(path, links(self.notes[member]))
            else:
                text = self.notes[source[0]]
                self.assertIn(f'**{edge["kind"]}** → [[{dest}|', text)
                self.assertIn(f'**{edge["kind"]}** ← [[{source[0]}|', self.notes[dest])
            self.assertIn(edge["text"], text)
            if edge["source"]:
                self.assertIn(edge["source"], text)
            else:
                self.assertIn(obsidian.evidence(edge), text)

    def test_studies_limits_and_sources(self):
        for study in self.studies:
            path = self.path[study["id"]]
            text = self.notes[path]
            self.assertIn(path, links(self.notes[obsidian.HOME]))
            self.assertIn(study["finding"], text)
            self.assertIn(study["limit"], text)
            self.assertIn(obsidian.REPO + study["id"], text)
            for key in study["nodes"]:
                self.assertIn(self.path[key], links(text))
                self.assertIn(path, links(self.notes[self.path[key]]))
        for node in self.graph["nodes"]:
            text = self.notes[self.path[node["id"]]]
            self.assertIn(node["text"], text)
            self.assertIn(obsidian.evidence(node), text)
            if node.get("limit"):
                self.assertIn(node["limit"], text)

    def test_bad_research_and_windows_names(self):
        with self.assertRaises(ValueError):
            obsidian.render(self.graph, [dict(self.studies[0], nodes=["unknown"])])
        with self.assertRaises(ValueError):
            obsidian.render(self.graph, [self.studies[0]]*2)
        graph = deepcopy(self.graph)
        names = ["a:b", "A/b", "con", "NUL.md", "x|y#[[z]]", "中文"*200, "中文"*200]
        for item, name in zip(graph["nodes"], names):
            item["name"] = name
        pages = obsidian.render(graph, self.studies)
        self.assertEqual(len(self.notes),len(pages))
        files = [p.split("/")[-1] for p in pages]
        self.assertEqual(len({s.casefold() for s in files}),len(pages))
        for name in files:
            self.assertLess(len(name),80)
            self.assertNotRegex(name, obsidian.INVALID)
            self.assertNotRegex(name, obsidian.DEVICE)
        for text in pages.values():
            self.assertFalse(set(links(text)) - pages.keys())

    def test_never_overwrite_or_nest(self):
        with tempfile.TemporaryDirectory() as work:
            vault = Path(work)
            marker = vault/"资料.md"
            marker.write_text("已存在",encoding="utf-8")
            for path in (vault, marker):
                with self.assertRaises(FileExistsError):
                    obsidian.export(path)
            (vault/".obsidian").mkdir()
            with self.assertRaises(ValueError):
                obsidian.export(vault/"子目录"/"新库")
            self.assertFalse((vault/"子目录").exists())
            self.assertEqual(marker.read_text(encoding="utf-8"),"已存在")


if __name__ == "__main__":
    unittest.main()
