"""Spatially balanced street samples within each populated census area."""
import json
import sys
from collections import defaultdict
from pathlib import Path
from shapely.geometry import Point, shape
from shapely.strtree import STRtree

from build import PROJECT, CATEGORIES
from transit import build as routes


def origins(graph, features):
    tree = STRtree([shape(f['geometry']) for f in features])
    cells = defaultdict(dict)
    for node, attrs in graph.nodes(data=True):
        if not any(e.get('highway') in ('residential', 'living_street', 'pedestrian')
                   for e in graph[node].values()):
            continue
        x, y = float(attrs['x']), float(attrs['y'])
        lon, lat = PROJECT.transform(x, y, direction='INVERSE')
        for i in tree.query(Point(lon, lat), predicate='within'):
            area = features[i]['properties']
            if area['population'] <= 0:
                continue
            bucket = cells[area['code']]
            cell = (int(x//200), int(y//200))
            distance = (x%200-100)**2 + (y%200-100)**2
            if cell not in bucket or distance < bucket[cell][0]:
                bucket[cell] = (distance, [lat, lon])
    return [(pt, code, {}) for code, items in cells.items() for _, pt in items.values()]


def build(feed):
    features = json.loads(Path('census.geojson').read_text())['features']
    samples = []

    def collect(graph):
        samples.extend(origins(graph, features))
        return samples

    options = routes(feed, collect)['options']
    output = defaultdict(list)
    for pt, code, walking in samples:
        sample = dict(walk=walking)
        for hour, records in options.items():
            trips = records[','.join(map(str, pt))]
            sample[hour] = {k: min(walking[k], trips[k][0]) if k in trips else walking[k]
                            for k in CATEGORIES}
        output[code].append(sample)
    return output


if __name__ == '__main__':
    data = build(sys.argv[1])
    print({code:len(rows) for code,rows in data.items()})
    Path('equity.json').write_text(json.dumps(data, separators=(',', ':')))
