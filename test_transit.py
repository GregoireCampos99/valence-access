import io
import json
import unittest
from pathlib import Path
from zipfile import ZipFile

from transit import active, direct, seconds


class TransitTests(unittest.TestCase):
    def test_exceptions_and_extended_clock(self):
        with ZipFile(io.BytesIO(), 'w') as feed:
            feed.writestr('calendar.txt', 'service_id,monday,start_date,end_date\nA,1,20261201,20261231\n')
            feed.writestr('calendar_dates.txt', 'service_id,date,exception_type\nA,20261214,2\nB,20261214,1\n')
            self.assertEqual(active(feed, '20261214'), {'B'})
        self.assertEqual(seconds('25:01:10'), 90070)

    def test_wait_walk_and_missed_trip(self):
        trips = [('A', [(1,'x',100,110), (2,'y',200,210)])]
        walk = {'x': {'school': 2}, 'y': {'school': 30}}
        self.assertEqual(direct(trips, {'x':10}, walk, 100), {'school':(130,'A','x','y')})
        self.assertEqual(direct(trips, {'x':11}, walk, 100), {})
        self.assertEqual(direct(trips, {'y':0}, walk, 100), {})

    def test_snapshot(self):
        origins = json.loads(Path('data.json').read_text())['origins']
        data = json.loads(Path('transit.json').read_text())
        for hour, expected in [('8',72),('12',74),('17',71)]:
            counts = 0
            for pt, _, walking in origins:
                options = data['options'][hour][','.join(map(str,pt))]
                bus = options.get('supermarket', [float('inf')])[0]
                self.assertGreaterEqual(bus, 0)
                counts += min(bus, walking['supermarket']) <= 30
            self.assertEqual(counts, expected)
