# Valence Access

Compare estimated walking and direct bus access to pharmacies, schools and supermarkets in Valence, Drôme. Select a service and a 5, 10, 15 or 30 minute threshold. Hover over a residential sample to see its estimated time.

The bundled snapshot contains 109 residential origins and 122 mapped service records. At 15 minutes, 31 origins reach a pharmacy, 54 reach a school and 23 reach a supermarket. These are counts of sample points. A small residential polygon and an entire neighbourhood each contribute one point. Do not interpret the results as population coverage.

## Method

Each closed OSM residential way contributes a representative interior point. Facilities come from nodes and closed ways. The script excludes private and no-access features, relations, destinations beyond the commune and points farther than 300 m from the walking graph. A reverse multi-source shortest-path search finds the minimum network distance including the straight-line gaps at both ends. Walking speed is fixed at 80 m/min. Coordinates in data.json are latitude then longitude. The threshold uses minutes rounded to two decimals.

The bundled city.graphml.gz comes from [Valence Fresh](https://github.com/GregoireCampos99/shade-walks/tree/088b48f). See its build_city.py for graph refresh. Use matching dates for the graph and facilities. Entrances, barriers, service capacity and opening hours require validation. Services outside the commune remain excluded.

## Run

Run `python -m http.server 8101 --bind 127.0.0.1` from this checkout and open http://127.0.0.1:8101/.

The static dashboard uses Leaflet from unpkg and OpenStreetMap basemap tiles, so the browser needs internet. No paid API or LLM is required. Serve only index.html, valence.geojson, live.js, tracking.js, buses.js, districts.js, data.json, census.geojson, equity.json and transit.json if hosting publicly.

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

## Neighbourhood rankings and socioeconomic comparison

Select **Quartiers · population INSEE**, **Supermarché**, 15 minutes and the noon bus option. Click any ranked area to zoom. The list shows the lowest estimated coverage first, breaking ties by longer average journey time. The map and social comparison respond to every filter.

| Supermarket within 15 minutes | Estimated coverage |
|---|---:|
| Citywide, walking | 86.0% |
| Citywide, walking or direct bus at noon | 88.7% |
| Noon, areas at or above the municipal unemployment rate | 79.2% |
| Noon, areas below that rate | 95.9% |

The estimated gap is −16.7 percentage points. This compares areas. It cannot establish individual outcomes or the causes of unequal access.

### Data and interpretation

- [INSEE population](https://www.data.gouv.fr/api/1/datasets/6ad16a7506eea90157a47a35/) and [employment](https://www.data.gouv.fr/api/1/datasets/6ad16a6e06eea90157a47a2d/) come from the 2023 census via Melodi. [Huwise IRIS boundaries](https://public.opendatasoft.com/explore/dataset/georef-france-iris/) use the 2026 edition. Retrieved 12 December 2026, Licence Ouverte 2.0. The join matches all 25 statistical codes from the local boundary file to 2025 census geography. Boundaries may have evolved. IRIS units need not match informal neighbourhoods.
- The census totals 64,458 residents across 24 populated IRIS. Préfecture has zero recorded population and stays blank. The census unemployment indicator divides unemployed residents aged 15–64 by economically active residents of the same age (EMPSTA_ENQ 2 / 1T2). The municipal benchmark is 15.29%, calculated from unrounded counts.
- This analysis uses its own 482 street samples, separate from the original 109 OSM polygons. For each occupied 200 m Lambert-93 grid cell in each IRIS, choose the graph node closest to the cell centre among residential, living street or pedestrian nodes. Apply the same walking and Citéa model to those points.
- Area coverage equals the fraction of sampled points within the limit. City and group estimates weight each area's fraction by census population. The model assumes equal population per sampled cell within an area. Apartment density, unmapped paths, excluded streets and cross-boundary services can substantially affect estimates. A result of 100% means every sample passed.
- Areas with fewer than five samples stay in the city estimate but are grey and excluded from ranking. The social comparison also excludes areas with fewer than 100 active residents. These are project screening rules. Les Auréats has two points, leaving 23 ranked areas.

### Refresh

After generating the walking and transit inputs, run from the repository root with curl, the Python environment above and Node.js 18+ for the JavaScript tests.

```sh
python census.py
python equity.py /tmp/citea.zip
python -m unittest
node test_districts.js
```

The census builder checks observation status, uniqueness and code coverage. The equity builder reuses transit.py with new origins. Deploy the matching snapshot files together. Review counts, calendar validity and changes to the reference results before accepting an update.

## Live Citéa buses

Open `/#live` or choose the live bus view. Search for a line or bus and select a result to centre the map. [Valence Romans Mobilités vehicle positions](https://proxy.transport.data.gouv.fr/resource/citea-valence-gtfs-rt-vehicle-position) are read as GTFS Realtime in the browser. The total counts reported positions within the city less than three minutes old, using the feed timestamp when a vehicle timestamp is missing. Zero means no qualifying reports. The scheduled travel estimates remain independent.

The live view checks every 30 seconds while visible. Times use Europe/Paris. On a failed refresh, the last recent feed is flagged until it expires. A dash indicates unavailable data.
