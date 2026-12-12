import json
import unittest
from pathlib import Path
import networkx as nx
from build import nearest, CATEGORIES


class AccessTests(unittest.TestCase):
    def test_direction_and_offset(self):
        graph = nx.DiGraph()
        graph.add_edge(1, 2, length=40)
        graph.add_edge(2, 3, length=10)
        result = nearest(graph, {2: 15})
        self.assertEqual(result[1], 55)
        self.assertNotIn(3, result)

    def test_snapshot(self):
        data = json.loads(Path("data.json").read_text())
        self.assertEqual(len(data["origins"]), 109)
        for category in CATEGORIES:
            times = [row[2][category] for row in data["origins"]]
            self.assertTrue(all(t is not None and t >= 0 for t in times))
            self.assertLess(min(times), 15)
            self.assertGreater(max(times), 15)
