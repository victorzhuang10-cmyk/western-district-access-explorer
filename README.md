# Western District Age-Friendly Access Explorer

## A4: reproduce the original GIS product

[Original website](https://victorzhuang10-cmyk.github.io/western-district-access-explorer/map.html?v=crit-check-v2) · [Bottleneck / stair / route study](https://victorzhuang10-cmyk.github.io/western-district-access-explorer/route-study/) · [Download the current capsule](https://victorzhuang10-cmyk.github.io/western-district-access-explorer/A4_Reproducibility_Capsule.zip) · [Current instructions](data/underground/README.md)

The design goal is a **physical product** for older adults who generally walk independently, may use a cane, and struggle on slopes. The GIS supplies environmental evidence for that brief. The author's informal observations are qualitative and do not establish a measured speed, safe grade or product benefit. [Physical product brief](data/underground/design-brief.md) · [AI assistance and checks](reproducibility/AI_PROMPT_LOG.md).

The current capsule packages the **same original Fieldnotes application**, now updated in place with unpaid underground links, a separate stair exclusion, optional time-based lifts, source-height precision and a measured route plan/section. Unzip and run `python3 launch_product.py` from the capsule folder; only Python's standard library is needed to open the application. It retains the three map modes, their styles and the three sliders. The default controls remain 300 m / 30° / 15°. The capsule opens the recorded 600 m / 30° / 12° scenario with coded stairs excluded. Background tiles and detailed rendering retain online dependencies; network analysis and local street/building context are bundled.

The nearer tested WWFM promenade contact is 596.0269 m / 9.9338 minutes at 1 m/s, with first 50 m budget tick 600 m. Adding unpaid passages or excluding coded stairs does not change that chosen surface route. Neither tested promenade is reached within 2,000 seconds at exact atan(1/12) or 8°. These are exploratory desktop screening results, not accessibility certification. The former 656 m / 700 m-tick result and the supplied 717 m-network screenshot belong to the earlier rounded-height build and are retained as historical evidence.

For the current promenade and facility-sensitivity calculations, use Node.js 22+: `node data/underground/test_engine.mjs`, `node data/underground/rerun.mjs`, and `node data/underground/facility_sensitivity.mjs`. All 40 promenade rows reproduce from a clean capsule extraction using the actual updated browser engine. Optional Python source-rebuild and figure instructions are in [data/underground/README.md](data/underground/README.md).

`node data/underground/product_context.mjs` independently computes the selected outward and return journeys. Source walking ascent is about 2.30 m outward and 5.83 m on return. Its slower-pace examples follow a fixed path without pauses and are not observed participant times or newly computed reachable areas. The capsule includes the current product brief and updated AI prompt log.

The earlier A4 experiment, original 889ca6c file manifest, external route-service comparison and 2 December evidence remain archived under `reproducibility/` and `output/a4/evidence/`. Their rounded-height/outdoor-only calculations are historical baselines rather than the current map's results. [Original file manifest](reproducibility/product/manifest.json) · [Earlier A4 sensitivity code](reproducibility/analysis/a4_sensitivity.py) · [External-route evidence](output/a4/evidence/external-routes.json) · [AI disclosure](reproducibility/AI_PROMPT_LOG.md).

The separate replay viewer from the previous repair is retired. Its old URL redirects to the original website.

## Workflow artifact for submission

**Selected artifact:** GIS project output and supporting files.

**Live website:** [Open the Western District Age-Friendly Access Explorer](https://victorzhuang10-cmyk.github.io/western-district-access-explorer/map.html?v=crit-check-v2). This public GitHub Pages map runs without a private API key.

**Re-run the GIS data preparation:** The archived inputs are `data/source/public-open-space.geojson` and `data/source/outdoor-fitness-equipment.geojson`. The runnable workflow is `notebooks/prepare_access_data.ipynb`; its main output is `static/data/access-points.geojson`. From the project root, install Python 3.10 or later and the GIS dependencies with `python3 -m pip install -r requirements-gis.txt`, then launch Jupyter with `jupyter lab` and run the notebook from top to bottom. It uses GeoPandas 1.0 or later, JupyterLab 4.2 or later, and Requests 2.32 or later. The notebook reuses the included source snapshots when present; if they are missing, it downloads current source data from the CSDI endpoints recorded in the notebook. It projects point data to Hong Kong 1980 Grid (EPSG:2326), clips candidate destinations to a 4 km seed extent around the verified centre, and exports WGS84 GeoJSON. An optional final step creates `static/data/reachable-access-points.geojson` if you save a route-screened contour from `POST /api/isochrone` to `data/source/walking_isochrone.json`; that step requires the configured Google Routes and Elevation APIs. Without the optional contour, the notebook still completes and creates the main destination layer. The live map separately calculates walking routes and reach; the seed extent is not the walking catchment.

The supporting archive consists of the source snapshots and their attribution notes in `data/source/`, the preparation notebook and its requirements file, the exported web layer in `static/data/`, the application source and static site files, and the project output in `output/`. The public website is a running preview; reproducing the optional Google-backed FastAPI service requires the credentials described below.

An interactive 3D walking-accessibility prototype for public green space and outdoor fitness facilities around the Western District Elderly Community Centre in Hong Kong.

## Executed buffer comparison and reliable public calculation

The public map calculates walking reach locally from the frozen 16 November 2026 outdoor network, extended with all 26 mapped subway features and enabled unpaid MTR links from the official indoor network retrieved on 21 December 2026. Paid areas, train travel and escalators are excluded. Stairs can be excluded independently. Optional lifts estimate 45 seconds per continuous ride plus 1 m/s shaft travel. Source XYZ storage precision is retained; this does not establish survey accuracy. The walking budget is elapsed seconds, displayed as 100–2,000 equivalent metres at 1 m/s. Estimated source/destination connector lengths consume the budget. A worker computes routes, a concave network envelope, coastline clipping and whole edge-building union. Local street/building context remains available if basemap services are slow.

[Compare A/B/C in the published experiment](https://victorzhuang10-cmyk.github.io/western-district-access-explorer/buffer-lab/). Three methods were executed at 300, 600 and 1,200 m. At 300 m, repaired 24-route A covers 26.2% of reachable paths, dense-network B covers 100%, and whole-block C covers 100% but includes 9,374 m of unreached paths, compared with B's 734 m. All nine saved candidates pass the available geometry checks. The executed notebook, frozen source archive, settings, limitations, and reproduction instructions are in `experiments/buffer-comparison/`.

The main map follows B's full-network approach using concaveman in the browser; the controlled notebook uses Shapely's concave hull, so exact contours differ. The saved comparison is a fixed set of scenarios, while the main map recalculates for slider changes. Filled envelopes can contain unreached paths, highlighted buildings do not verify entrances, and restrictive overall grade screening can omit longer alternative routes.

## Open the site

- Public map: <https://victorzhuang10-cmyk.github.io/western-district-access-explorer/map.html?v=crit-check-v2>
- Public source repository: <https://github.com/victorzhuang10-cmyk/western-district-access-explorer>

The map opens at Hill Court, 28 Hill Road, Sai Ying Pun. 2D City offers a coloured map and simplified diagram; 3D City offers detailed styling and building massing; 3D Reach highlights whole building footprints touched by the network envelope, using one extrusion layer. The filled area is a study envelope, not proof that every interior path or building entrance is accessible. The public application uses bundled pedestrian data and local graph routing. Optional Google / official LandsD detailed tiles still require a configured backend; the public map falls back to OSM-based buildings. The three sliders set a 100–2,000 equivalent-metre time budget at 1 m/s, a 3–80° start-to-arrival net-grade cap, and a 0–60° local walking-grade cap. Local grade is derived between source XYZ samples, not individual footsteps. The new route conditions control unpaid passages, coded stairs and lifts. Purple lines locate unpaid passages; red links identify rejections next to reached nodes.

If you open a checked-out HTML file directly from Finder, it redirects to the public preview. The map needs a web server because browsers restrict its public data requests from `file://` pages.

## Run the full app locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Add GOOGLE_MAPS_API_KEY to .env, then:
uvicorn app:app --reload
```

Open <http://127.0.0.1:8000>. The FastAPI service keeps the Google key on the server and can provide Google Routes walking directions, route elevation samples, a sampled walking-time contour, and Google Photorealistic 3D Tiles. Enable the Map Tiles API, Routes API, and Elevation API in the Google Cloud project and configure billing and key restrictions. Never commit `.env`.

GitHub Pages hosts only the static preview; it does not run FastAPI or provide server secrets. Google Photorealistic 3D Tiles and Google Routes are available only on a deployment with the backend and a configured key. The current Pages application routes locally using bundled official network geometry and source elevations. To use the official tiled 3D Visualisation Map, request a free API key from Lands Department at 3dmap@landsd.gov.hk and set `LANDSD_3D_MAP_API_KEY` in the Render service environment; the backend keeps that key out of browser code and proxies tile requests. Without this key, the 3D building massing view remains available.

## Google Maps Platform cost

Google Maps Platform is pay-as-you-go. You can stay within the monthly free usage caps at low usage, but Google requires billing to be enabled for these APIs. Current global USD pricing lists these per-SKU monthly free caps and first paid tier:

| API / SKU used by the Google-backed map | Free monthly billable events | First paid tier |
| --- | ---: | ---: |
| Photorealistic 3D Tiles | 1,000 returned 3D tile requests | $6 per 1,000 |
| Compute Routes Essentials | 10,000 successful requests | $5 per 1,000 |
| Compute Route Matrix Essentials | 10,000 returned matrix elements | $5 per 1,000 |
| Elevation | 5,000 successful requests | $5 per 1,000 |

These are separate SKU allowances; tile usage is counted per returned tile, not per map view, so the number of tiles and eventual charge depends on how visitors pan, zoom, and load the 3D scene. At the default 300 m reach setting, the current contour calculation can use about 120 matrix elements plus up to 24 route and 24 elevation calls for the contour, with additional route/elevation calls for destination labels. Retries and the number of nearby places change the total. Set daily API quotas in Google Cloud and check the live [Google Maps Platform price list](https://developers.google.com/maps/billing-and-pricing/pricing) and [Routes billing rules](https://developers.google.com/maps/documentation/routes/usage-and-billing) before opening the key to public traffic. These are current global rates; account region and applicable SKU features can change billing.

## Deploy the Google-enabled app

The repository includes `render.yaml` for a same-origin FastAPI deployment. Use this button to create the free Render service from the public repository:

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/victorzhuang10-cmyk/western-district-access-explorer)

Render will prompt for `GOOGLE_MAPS_API_KEY`; enter it in Render and keep it out of GitHub. Enable the Maps Tiles, Routes, and Elevation APIs in the matching Google Cloud project. The resulting `onrender.com` URL serves the interactive site and its `/api` endpoints together. GitHub Pages remains the no-key Lands Department preview. To enable the optional official Lands Department detailed 3D tiles, add `LANDSD_3D_MAP_API_KEY` to the Render service environment separately.

## Data workflow

`notebooks/prepare_access_data.ipynb` downloads the official Lands Department Public Open Space and LCSD Outdoor Fitness Equipment layers, uses GeoPandas to project them to Hong Kong 1980 Grid (EPSG:2326), buffers the verified centre to form a 4 km destination seed extent, and exports the candidate point records. An optional final notebook step clips those points to a saved routed walking contour. The checked-in `static/data/access-points.geojson` contains 64 current CSDI destination points within that candidate extent, refreshed on 15 November 2026. The 4 km seed extent supplies destinations for a 2 km walking-time setting; routed time and slope determine the displayed reach. Distances are recomputed from the verified Hill Court pin so precomputed values from the earlier approximate origin do not affect route selection. The current CSDI open-space and outdoor-fitness layers provide point locations, not park parcel boundaries or facility entrance geometry.

Install the optional notebook tools with `pip install -r requirements-gis.txt`. The main GIS preparation does not require Google API credentials. To generate the optional route-screened subset, configure the local app, request and save a walking contour, and then rerun the notebook's final cells.

## How the access screening works

The public graph uses metre-based Hong Kong coordinates and matching 3D source vertices; a plan crossing does not connect a street to a tunnel. The physical centre connection is fixed before grade screening. Local walking grade is atan(abs(delta Z) / horizontal segment length). Lifts are time-based vertical transport, not walking ramps. Start-to-arrival net grade is checked at the arrival rather than every underground transit vertex. One best-time label per vertex and lift state can still omit a longer alternative at a restrictive net cap. Promenade groups test all vertices on named paths. Their earliest mapped contact is not a surveyed public entrance. The current engine uses the full accepted network, not the retired 24-bearing boundary. Variable sample spacing, source elevation errors, uncoded steps, kerbs, closures, public hours and participant fatigue require field checks.

The route section plots the same route geometry and source network elevations against horizontal distance; it does not infer terrain or stair treads. The detailed 3D tile modes need either the configured Google key or LandsD 3D Visualisation API key; the static GitHub Pages preview does not include server secrets. Treat every result as exploratory, not as an accessibility certification. Lands Department routes require the map-face logo and copyright attribution shown in the interface. Google map data must retain required attribution and be used under the applicable Maps Platform terms.

## Sources

- Hong Kong GeoData Store / CSDI: <https://portal.csdi.gov.hk/>
- Lands Department 3D Pedestrian Route API: <https://portal.csdi.gov.hk/csdi-webpage/apidoc/3d-pedestrian-route-search>
- Lands Department 3D Pedestrian Network: <https://data.gov.hk/en-data/dataset/hk-landsd-openmap-3d-pedestrian-network>
- AMap routes documentation (overseas Web Service access requires prior authorization): <https://lbs.amap.com/api/web-service/guide/routes>
- DATA.GOV.HK outdoor fitness equipment: <https://data.gov.hk/en-data/dataset/hk-lcsd-facility-facility-ofe>
- Lands Department public open space: <https://data.gov.hk/en-data/dataset/hk-landsd-openmap-public-open-space>

## Verified centre location

Google Maps lists the Western District Elderly Community Centre at Hill Court, 28 Hill Road, Shek Tong Tsui, with map pin 22.2855625, 114.1347709. The operator and Hong Kong Social Welfare Department also list Shop A–E, G/F, Hill Court, 28 Hill Road.

- [Google Maps listing](https://www.google.com/maps/place/Western+District+Elderly+Community+Centre/@22.2855625,114.1347709,17z/)
- [Operator address](https://www.skhwc.org.hk/en/services/elderly/)
- [Social Welfare Department service directory](https://www.swd.gov.hk/en/pubsvc/district/cwsi/infobook2/)
- [Lands Department 3D Visualisation Map API](https://portal.csdi.gov.hk/csdi-webpage/apidoc/3d-visualisation-map-api)

### Crit-sheet audit, 22 December 2026

The [completed technical audit](data/underground/technical-checks.md) locates the strict frontier, tests elevation and sampling, inventories stairs and overlays frozen external routes. The strict zero is sensitive to a coherent height adjustment of only 4.9 mm on a fixed path. A duplicate origin-edge branch-counting issue is repaired. Read the [exact parameters](data/underground/parameters.json). The original GIS and 596 m promenade route remain. Field times, entrance verification and physical-product evaluation remain unmeasured.
