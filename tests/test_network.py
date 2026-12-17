import json
import unittest
from copy import deepcopy

import build
import network


class NetworkChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = build.load()
        cls.g = network.load_graph(cls.catalog)
        cls.nodes = {n["id"]: n for n in cls.g["nodes"]}

    def test_all_catalog_items_are_integrated(self):
        for m in self.catalog["math"] + self.catalog["world"]:
            self.assertEqual(self.nodes[m["id"]]["ref"], m["id"])
            self.assertTrue(any(e["to"] == m["id"] for e in self.g["edges"]))

    def test_multi_input_rule_cannot_fire_partially(self):
        sub = {"edges": [e for e in self.g["edges"] if e["to"] == "f_weighted_inner"]}
        inputs = sub["edges"][0]["from"]
        self.assertGreater(len(inputs), 1)
        for i in range(len(inputs)):
            reached = network.closure(sub, inputs[:i] + inputs[i+1:])
            self.assertNotIn("f_weighted_inner", reached)
        self.assertIn("f_weighted_inner", network.closure(sub, inputs))

    def test_alternative_routes(self):
        for source in ["sig_wavelet", "sig_fourier"]:
            reached = network.closure(self.g, [source])
            self.assertTrue({"sig_enso", "sig_tsunami"} <= reached)
        self.assertNotIn("sig_mars", network.closure(self.g, ["sig_fourier"]))

    def test_speculation_and_objections(self):
        self.assertNotIn("use_fair", network.closure(self.g, ["fair"]))
        from_fair = network.closure(self.g, ["fair"], True)
        self.assertIn("use_fair", from_fair)
        self.assertNotIn("case-水果分选", from_fair)
        self.assertNotIn("use_stage", from_fair)
        self.assertIn("use_stage", network.closure(self.g, ["fair", "cake"], True))

    def test_no_circular_dependencies(self):
        # Even when another route exists, check every incoming dependency.
        pending = {name: set() for name in self.nodes}
        for e in self.g["edges"]:
            if e["kind"] not in network.DISPUTABLE:
                pending[e["to"]].update(e["from"])
        while pending:
            ready = {k for k, deps in pending.items() if not deps}
            self.assertTrue(ready, pending)
            pending = {k: deps - ready for k, deps in pending.items() if k not in ready}

    def test_boundaries(self):
        base = {n for n, x in self.nodes.items() if x["kind"] == "公理"}
        reached = network.closure(self.g, base, True)
        self.assertNotIn("telescope", reached)
        self.assertNotIn("sat", reached)
        self.assertIn("sig_mars", reached)
        self.assertIn("case-客流统计", reached)

    def test_rejects_missing_inputs_and_unsourced_uses(self):
        for key, value in [("from", ["missing"]), ("source", ""), ("kind", "unreviewed")]:
            graph = deepcopy(self.g)
            claim = next(e for e in graph["edges"] if e["kind"] == "实际采用")
            claim[key] = value
            with self.assertRaises(ValueError):
                network.validate(graph)

    def test_export_matches_sources(self):
        exported = json.loads((build.DATA / "network.json").read_text(encoding="utf-8"))
        self.assertEqual(exported, self.g)


if __name__ == "__main__":
    unittest.main()
