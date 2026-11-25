# Western District buffer experiments

Three methods were executed with the same frozen inputs at 300, 600 and 1,200 m. The assumed pace is 1 m/s; the local grade limit is 15° and the overall net route-grade limit is 30°. The source-to-network snap distance (7.03 m) is deducted from the budget. Each eligible segment is at most 15°, so every net route grade is also at most 15°; the overall threshold is therefore satisfied in these controlled scenarios.

| Method | Construction | 300 m reachable-path coverage | Unreached paths included at 300 m |
| --- | --- | ---: | ---: |
| A | 24 targets, exact distance trim, actual endpoint-angle order, land clip, whole edge buildings | 26.2% | 1,043 m |
| B | Every reachable link, 5 m samples, concave hull ratio 0.12, land clip, whole edge buildings | 100% | 734 m |
| C | Whole cells enclosed by ground-level street centrelines, selected by reachable frontage | 100% | 9,374 m |

All nine saved candidates have valid geometry, zero sea overlap against the supplied coastline, and zero cuts through the supplied building ways above 0.1 m². Six recorded checks pass. These metrics apply to the available snapshot geometry; OSM building multipolygon relations and inland water are not included.

B is the best starting point for walking reach in these scenarios. C deliberately expands to complete blocks, including large campuses, and overstates the area that is within the distance budget. An area outline is still a study envelope: even B encloses some unreached paths.

## Reproduce

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r experiments/buffer-comparison/requirements.txt
.venv/bin/python experiments/buffer-comparison/download.py
.venv/bin/python experiments/buffer-comparison/run.py
.venv/bin/python experiments/buffer-comparison/export_web.py
```

`comparison.ipynb` has been executed and saved with its outputs. Run it from this folder or the project root. `download.py` restores the frozen inputs from `source/snapshots.zip` and verifies `source/manifest.json`; it fetches source data only when no cached file or archive is available. `run.py` writes the comparison page's data and measurements into `static/buffer-lab/`. `export_web.py` writes the browser network/context into `static/data/`.

The main public map uses this full-network approach with a bundled browser concave-hull implementation (concaveman, concavity 2 and 15 m minimum edge refinement), rather than the Shapely/GEOS concave hull used in the controlled B experiment. Its exact outline and path totals can differ. The browser preserves XYZ separation at bridges, checks local and cumulative net grade, calculates shortest accepted labels, and draws the footprint union. With restrictive overall grades it can miss longer alternative routes. Both origins and destination connection segments are unverified straight snaps; the distances are debited. The browser calculations run in a worker so the controls stay responsive.

## Source snapshots

Retrieved 16 November 2026:

- Lands Department 3D Pedestrian Network: https://data.gov.hk/en-data/dataset/hk-landsd-openmap-3d-pedestrian-network
- CSDI service: https://portal.csdi.gov.hk/server/rest/services/common/landsd_rcd_1637222018065_52265/MapServer/0
- OpenStreetMap streets, closed building ways and coastline, via the Overpass queries recorded in `download.py`: © OpenStreetMap contributors, ODbL, https://www.openstreetmap.org/copyright

Disabled, indoor, paid and mechanical links are excluded. Opening hours and wheelchair barriers are not screened. Staircases are grade screened, not prohibited. Street cells describe the OSM street topology; they are not cadastral parcels or verified public entrances. The screenshot did not show its slider settings, so this is a controlled comparison rather than an exact replay.
