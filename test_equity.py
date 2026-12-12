import json
from pathlib import Path
import unittest


class EquityTests(unittest.TestCase):
    def test_coverage_and_integrity(self):
        features = json.loads(Path('census.geojson').read_text())['features']
        stats = [f['properties'] for f in features]
        points = json.loads(Path('equity.json').read_text())
        self.assertEqual(len(stats), 25)
        self.assertEqual(round(sum(p['population'] for p in stats)), 64458)
        self.assertEqual(set(points), {p['code'] for p in stats if p['population'] > 0})
        self.assertTrue(all(0 <= p['unemployed'] <= p['active'] for p in stats))
        self.assertEqual(sum(map(len, points.values())), 482)
        for cells in points.values():
            for sample in cells:
                for h in ('8', '12', '17'):
                    for k in ('school', 'supermarket', 'pharmacy'):
                        self.assertTrue(0 <= sample[h][k] <= sample['walk'][k])
