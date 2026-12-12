"""Compute scheduled direct bus options from the bundled walking samples."""
import csv
import io
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

import networkx as nx
from scipy.spatial import cKDTree
from build import PROJECT, CATEGORIES, nearest

DATE = '20261214'
HOURS = (8, 12, 17)
SPEED = 80 / 60  # metres per second


def rows(feed, table):
    with feed.open(table + '.txt') as raw:
        yield from csv.DictReader(io.TextIOWrapper(raw, encoding='utf-8-sig'))


def seconds(value):
    h, m, s = map(int, value.split(':'))
    return h * 3600 + m * 60 + s


def active(feed, date):
    day = datetime.strptime(date, '%Y%m%d').strftime('%A').lower()
    services = set()
    if 'calendar.txt' in feed.namelist():
        services = {r['service_id'] for r in rows(feed, 'calendar')
                    if r['start_date'] <= date <= r['end_date'] and r[day] == '1'}
    for r in rows(feed, 'calendar_dates'):
        if r['date'] == date:
            if r['exception_type'] == '1':
                services.add(r['service_id'])
            else:
                services.discard(r['service_id'])
    return services


def timetable(feed, snap):
    services = active(feed, DATE)
    lines = {r['route_id']: r['route_short_name'] for r in rows(feed, 'routes')
             if r['agency_id'] == 'URB.Val' and r['route_type'] == '3'}
    trips = {r['trip_id']: lines[r['route_id']] for r in rows(feed, 'trips')
             if r['service_id'] in services and r['route_id'] in lines}
    stops = {}
    for r in rows(feed, 'stops'):
        node, gap = snap([float(r['stop_lat']), float(r['stop_lon'])])
        if gap <= 100:
            stops[r['stop_id']] = (node, gap, r['stop_name'])
    journeys = defaultdict(list)
    for r in rows(feed, 'stop_times'):
        trip, stop = r['trip_id'], r['stop_id']
        if trip in trips and stop in stops:
            journeys[trip].append((int(r['stop_sequence']), stop, seconds(r['arrival_time']),
                                   seconds(r['departure_time'])))
    if not journeys:
        raise ValueError("No urban bus service for selected day")
    return stops, [(trips[t], sorted(seq)) for t, seq in journeys.items()]


def direct(journeys, access, egress, start):
    """Board only after walking to the stop. Alight later on the same trip."""
    best = {}
    for line, seq in journeys:
        board = None
        for _, stop, arrival, departure in seq:
            if board is not None:
                for kind, walk in egress[stop].items():
                    total = arrival - start + walk
                    if kind not in best or total < best[kind][0]:
                        best[kind] = (total, line, board, stop)
            elif stop in access and start + access[stop] <= departure:
                board = stop
    return best


def build(path, sample=None):
    data = json.loads(Path('data.json').read_text())
    graph = nx.DiGraph(nx.read_graphml('city.graphml.gz'))
    for _, _, edge in graph.edges(data=True):
        edge['length'] = float(edge['length'])
    nodes = list(graph)
    tree = cKDTree([(float(d['x']), float(d['y'])) for _, d in graph.nodes(data=True)])

    def snap(coords):
        gap, idx = tree.query(PROJECT.transform(*coords[::-1]))
        return nodes[idx], gap

    if sample:
        data['origins'] = sample(graph)
    with ZipFile(path) as feed:
        stops, journeys = timetable(feed, snap)
    egress = defaultdict(dict)
    for kind in CATEGORIES:
        targets = {}
        for category, pt, _ in data['facilities']:
            if category == kind:
                n, gap = snap(pt)
                targets[n] = min(gap, targets.get(n, float('inf')))
        dist = nearest(graph, targets)
        if sample:
            for pt, _, walking in data['origins']:
                n, gap = snap(pt)
                walking[kind] = round((dist[n] + gap) / 80, 2)
        for sid, (n, gap, _) in stops.items():
            if n in dist and dist[n] + gap <= 1200:
                egress[sid][kind] = (dist[n] + gap) / SPEED
    options = {h: {} for h in HOURS}
    for pt, name, _ in data['origins']:
        origin, offset = snap(pt)
        dist = nx.single_source_dijkstra_path_length(graph, origin, cutoff=1200, weight='length')
        access = {sid: (offset + dist[n] + gap) / SPEED for sid, (n, gap, _) in stops.items()
                  if n in dist and offset + dist[n] + gap <= 1200}
        for h in HOURS:
            key = ','.join(map(str, pt))
            best = direct(journeys, access, egress, h * 3600)
            options[h][key] = {k: [round(t/60, 2), line, stops[a][2], stops[b][2]]
                               for k, (t, line, a, b) in best.items()}
    return dict(date=DATE, options=options, trips=len(journeys))


if __name__ == '__main__':
    Path('transit.json').write_text(json.dumps(build(sys.argv[1]), ensure_ascii=False))
