"""Estimate walking access from one interior point per mapped residential area."""
import json
import sys
from pathlib import Path

import networkx as nx
import osmium as osm
from pyproj import Transformer
from scipy.spatial import cKDTree
from shapely.geometry import Point, Polygon, shape

PROJECT = Transformer.from_crs(4326, 2154, always_xy=True)
CATEGORIES = ("pharmacy", "school", "supermarket")


def places(source):
    city = shape(json.loads(Path("valence.geojson").read_text())["geometry"])
    objects = osm.FileProcessor(source).with_locations()
    for obj in objects.with_filter(osm.filter.KeyFilter("landuse", "amenity", "shop")):
        if obj.tags.get("access") in ("no", "private"):
            continue
        kind = obj.tags.get("amenity")
        if obj.tags.get("shop") == "supermarket":
            kind = "supermarket"
        if obj.tags.get("landuse") == "residential" and obj.is_way():
            kind = "origin"
        if kind not in (*CATEGORIES, "origin"):
            continue
        if obj.is_node():
            pt = Point(obj.lon, obj.lat)
        elif obj.is_way() and obj.is_closed() and len(obj.nodes) >= 4 and all(n.location.valid() for n in obj.nodes):
            pt = Polygon([(n.lon, n.lat) for n in obj.nodes]).buffer(0).representative_point()
        else:
            continue
        if city.contains(pt):
            yield kind, [pt.y, pt.x], obj.tags.get("name", ""), obj.id


def nearest(graph, targets):
    # Reverse paths so travel runs from the residence toward each facility.
    reverse = graph.reverse(copy=False)
    augmented = nx.DiGraph(reverse)
    for node, gap in targets.items():
        augmented.add_edge("source", node, length=gap)
    return nx.single_source_dijkstra_path_length(augmented, "source", weight="length")


def build(source):
    graph = nx.read_graphml("city.graphml.gz")
    graph = nx.DiGraph(graph)
    for _, _, edge in graph.edges(data=True):
        edge["length"] = float(edge["length"])
    nodes = list(graph)
    tree = cKDTree([(float(d["x"]), float(d["y"])) for _, d in graph.nodes(data=True)])
    origins, facilities = [], []
    targets = {k: {} for k in CATEGORIES}
    for kind, coords, name, oid in places(source):
        gap, idx = tree.query(PROJECT.transform(*coords[::-1]))
        if gap > 300:
            continue
        node = nodes[idx]
        if kind == "origin":
            origins.append((node, gap, coords, name or f"Zone OSM {oid}"))
        else:
            targets[kind][node] = min(gap, targets[kind].get(node, float("inf")))
            facilities.append([kind, coords, name])
    costs = {key: nearest(graph, dest) for key, dest in targets.items()}
    rows = []
    for node, gap, coords, name in origins:
        minutes = {key: round((gap + dist[node]) / 80, 2) if node in dist else None
                   for key, dist in costs.items()}
        rows.append([coords, name, minutes])
    return {"origins": rows, "facilities": facilities}


if __name__ == "__main__":
    data = build(sys.argv[1])
    Path("data.json").write_text(json.dumps(data, ensure_ascii=False))
