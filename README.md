# Valence Access

Explore estimated walking time to pharmacies, schools and supermarkets in Valence, Drôme. Select a service and a 5, 10, 15 or 30 minute threshold. Hover over a residential sample to see its estimated time.

The bundled snapshot contains 109 residential origins and 122 mapped service records. At 15 minutes, 31 origins reach a pharmacy, 54 reach a school and 23 reach a supermarket. These are counts of sample points. A small residential polygon and an entire neighbourhood each contribute one point. Do not interpret the results as population coverage.

## Method

Each closed OSM residential way contributes a representative interior point. Facilities come from nodes and closed ways. The script excludes private and no-access features, relations, destinations beyond the commune and points farther than 300 m from the walking graph. A reverse multi-source shortest-path search finds the minimum network distance including the straight-line gaps at both ends. Walking speed is fixed at 80 m/min. Coordinates in data.json are latitude then longitude. The threshold uses minutes rounded to two decimals.

The bundled city.graphml.gz comes from [Valence Fresh](https://github.com/GregoireCampos99/shade-walks/tree/088b48f). See its build_city.py for graph refresh. Use matching dates for the graph and facilities. Entrances, barriers, service capacity and opening hours require validation. Future work includes neighbouring communes, population weighting and Citéa timetables.

## Run

Run `python -m http.server 8101 --bind 127.0.0.1` from this checkout and open http://127.0.0.1:8101/.

The static dashboard uses Leaflet from unpkg and CARTO basemap tiles, so the browser needs internet. No paid API or LLM is required. Serve only index.html, transit.json and data.json if hosting publicly.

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

## Scheduled Citéa accessibility

The default view compares walking alone with walking plus a direct urban bus. Select 08:00, 12:00 or 17:00 on Monday 14 December 2026, Paris time. Purple points meet the chosen threshold only with transit. The tooltip gives the best eligible direct line and boarding and alighting stops. At noon, 74 of 109 samples reach a supermarket in 30 minutes compared with 68 walking alone. The bus is faster at 24 points, including six that cross the threshold.

[Valence Romans Mobilités, Citéa GTFS](https://transport.data.gouv.fr/datasets/ce-jeu-de-donnees-contient-la-liste-des-arrets-des-horaires-et-des-parcours-theoriques-du-reseau-de-transport-urbain-et-interurbain-de-vrm), Licence Ouverte 2.0, retrieved 12 December 2026. The feed covers 26 November 2026 through 27 June 2027. Snapshot SHA-256 is 40d24489199aa1de1c28b65b66b5286dd72ab174f49292a04ff84b9e9826b775.

After rebuilding data.json run the following commands from the checkout.

```sh
curl -fL https://www.data.gouv.fr/api/1/datasets/r/46bf6b5c-68c1-4198-a982-caeee88540a3 -o /tmp/citea.zip
python transit.py /tmp/citea.zip
python -m unittest -v
```

The feed changes over time. For a new service day update DATE, the interface date and regression expectations together. The builder applies service exceptions and selects URB.Val bus trips, excluding dedicated school routes. It uses stops within 100 m of a graph node. Each walking leg includes straight-line offsets and is limited to 1,200 m. Boarding must follow arrival at the stop, with no extra boarding buffer. The result includes initial walking, waiting, riding and the final walk to the nearest service of each type. The minimum with walking alone determines coverage. No transfers, live delays, hours of operation at destinations or capacity constraints are modelled. This is a scheduled comparison, not live journey advice.
