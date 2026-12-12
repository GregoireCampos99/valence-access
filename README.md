# Valence Access

Explore estimated walking time to pharmacies, schools and supermarkets in Valence, Drôme. Select a service and a 5, 10, 15 or 30 minute threshold. Hover over a residential sample to see its estimated time.

The bundled snapshot contains 109 residential origins and 122 mapped service records. At 15 minutes, 31 origins reach a pharmacy, 54 reach a school and 23 reach a supermarket. These are counts of sample points. A small residential polygon and an entire neighbourhood each contribute one point. Do not interpret the results as population coverage.

## Method

Each closed OSM residential way contributes a representative interior point. Facilities come from nodes and closed ways. The script excludes private and no-access features, relations, destinations beyond the commune and points farther than 300 m from the walking graph. A reverse multi-source shortest-path search finds the minimum network distance including the straight-line gaps at both ends. Walking speed is fixed at 80 m/min. Coordinates in data.json are latitude then longitude. The threshold uses minutes rounded to two decimals.

The bundled city.graphml.gz comes from [Valence Fresh](https://github.com/GregoireCampos99/shade-walks/tree/088b48f). See its build_city.py for graph refresh. Use matching dates for the graph and facilities. Entrances, barriers, service capacity and opening hours require validation. Future work includes neighbouring communes, population weighting and Citéa timetables.

## Run

Run `python -m http.server 8101 --bind 127.0.0.1` from this checkout and open http://127.0.0.1:8101/.

The static dashboard uses Leaflet from unpkg and CARTO basemap tiles, so the browser needs internet. No paid API or LLM is required. Serve only index.html and data.json if hosting publicly.

## Rebuild and test

Use Python 3.12. Download the [Drôme extract](https://download.openstreetmap.fr/extracts/europe/france/rhone_alpes/drome-latest.osm.pbf) outside the repository. The latest file changes over time. Review new counts and tests before replacing the snapshot.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python build.py /path/to/drome.osm.pbf
python -m unittest -v
```

Data prepared 12 December 2026. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [French government commune boundary, INSEE 26362](https://geo.api.gouv.fr/communes/26362?format=geojson&geometry=contour). Independent prototype.
