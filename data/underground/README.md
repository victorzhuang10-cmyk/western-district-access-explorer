# Original GIS: underground and promenade rerun

This updates the original `static/map.html` application. Its 2D, 3D City and 3D Reach views are retained. The separate study page contains measured evidence; it does not replace the GIS viewer.

The design output is a **physical product** for older adults who generally walk independently, may use a cane, and struggle on slopes. The GIS identifies candidate contexts for that product. See [the design brief](design-brief.md) for the intended users, the author's informal observations, and the distinction between observed and modelled evidence.

## Repeat the analysis

From the repository root, with Node.js 22 or newer:

```sh
node data/underground/test_engine.mjs
node data/underground/rerun.mjs
node data/underground/facility_sensitivity.mjs
node data/underground/product_context.mjs
```

These use the actual browser engine and bundled data. A file-transport shim replaces HTTP; no routing service, Google account, API key or paid map data is used. Expected scenario results are in `output/a4/underground-rerun/promenade-results.json`.

Optional browser verification uses Playwright (`npm install --no-save playwright`, then `npx playwright install chromium`): `node data/underground/browser_check.mjs`. A system Chrome executable can instead be selected with `GIS_CHROME_EXECUTABLE`; an existing Playwright package with `GIS_PLAYWRIGHT_MODULE`.

Optional source rebuild and figures (Python 3.10+):

```sh
python3 -m venv .venv-study
.venv-study/bin/python -m pip install -r data/underground/requirements.txt
.venv-study/bin/python data/underground/build_network.py
node data/underground/rerun.mjs
MPLCONFIGDIR=/tmp/western-district-mpl .venv-study/bin/python data/underground/report.py
```

The cached indoor source, schema and acquisition manifest are included. `acquire.py` downloads only when the cache is absent. Keeping those files reproduces this snapshot; querying the live service can produce a different dataset.

## What changed

- Original outdoor topology retained; source XYZ restored to 0.0001 m storage precision. This is storage resolution, not survey accuracy. Canonical joins retain the original 0.01 m XY / 0.1 m Z keys.
- All 26 mapped subway features included. Added enabled subway-connected indoor features and official unpaid MTR indoor links, including their source IDs and stair/lift coding. All paid areas, trains, escalators and travelators excluded.
- Stairs can be excluded independently of grade. Types 12/20 are rejected even when their sampled grade is low. No tread geometry, stair width or handrail is inferred.
- Optional lifts use 45 seconds per continuous ride plus 1 m/s shaft travel. Walking grade does not treat the shaft as a ramp. Start-to-arrival net grade is applied at the arrival, allowing a route to descend to a tunnel and return to ground level.
- Physical origin connection is fixed before applying grade. Destination snapping uses physical outdoor links, not the nearest gentle or reached link. The centre connector is about 7.04 m and remains unverified.
- Target groups test every sampled vertex on the named WWFM and Belcher Bay promenade paths. Arrival is first source-path contact, not a surveyed entrance.

## Recorded result

At 12° or 15° local grade, 30° net grade and an assumed 1 m/s walking pace, the nearer tested WWFM promenade contact is **596.0269 m / 9.9338 min**, first 50 m budget tick **600 m**. The outdoor-only, unpaid-network, no-stairs and no-lifts cases agree. The selected route has no coded stairs, underground walking or lift movement.

At atan(1/12) ≈ 4.763642° and at 8°, neither tested promenade is reached within a 2,000-second budget. These caps are sensitivity tests. The 12°/15° cases are exploratory, not elderly-safe thresholds.

The former browser build rounded heights to 0.1 m. On source feature 1507 that increased a 1.13 m sample from 10.9176° to 14.8616°. Restoring the source heights permits a shorter model route (596 m rather than 656 m). The reduction must not be attributed to an underground shortcut.

## Outward and return product context

`product_context.mjs` computes both directions independently at 12° local / 30° net grade with coded stairs excluded. In the current model, both routes are approximately 596.03 m. Source-sample cumulative walking ascent is 2.30 m outward and 5.83 m on return. These figures describe mapped environmental exposure, not user effort or surveyed height accuracy. The generally descending outward journey alone cannot establish a climb-support product need.

The author's observation that progress on slopes can become very slow is qualitative. It does not calibrate a walking speed, delay multiplier, safe slope, diagnosis or product benefit. Fixed-path examples at 1.0, 0.7 and 0.5 m/s are labelled hypothetical and exclude pauses.

## Field and model limits

The maps prioritise field checks; they do not certify accessibility. Verify entrances, actual steps/kerbs, surface condition, lift access/hours and walking effort. Time outward and return walks with centre members. Confirm promenade exercise equipment in the field; the official project brief establishes design scope only.

Some station source nodes remain isolated (HKU 14, Kennedy Town 25; Sai Ying Pun 0). They are retained without invented joins. Geometric connectivity does not establish public opening hours. Source dates differ: outdoor network and OSM frozen 16 Nov 2026; additional indoor network retrieved 21 Dec 2026.

The engine retains one best-time label per vertex and lift state. At a restrictive net-grade cap it may omit a longer alternative whose horizontal distance would satisfy the final net-grade condition. Missing source links, elevation errors and estimated entrance connectors can change reach. Filled polygons and highlighted whole buildings are study envelopes; they do not prove every interior location or entrance is reached.

## Crit-sheet computational follow-up, 22 December 2026

Run `node data/underground/technical_checks.mjs`, then `python data/underground/technical_figures.py` in the pinned GIS environment. The first command tests the actual original browser engine with local files only. The second overlays frozen external responses and reconstructs the archived rounded Whitty diagnostic, with source IDs and chainages. It does not request new routes.

Read `technical-checks.md` and `parameters.json`. All uncertainty and stair-audit scenarios use 600 seconds unless a row explicitly states the 2,000-second threshold search. Eight frontier links collectively cut the strict, stair-excluded origin component. The Rest Garden first appears near 5.31°. A coherent bounded-height witness of ±0.004884 m on a fixed path flips the strict zero, so source accuracy and the entrance require verification. ±0.1/0.2 m scenarios are deterministic stress tests, not confidence intervals. The witness is path-specific, not a global minimum across all routes.

The overlap repair merges partial origin-edge reach with endpoint-based reach before adding geometry. Previously, the same portion contributed twice to branch totals. The corrected strict totals are 227.48 m with coded stairs retained and 178.73 m with them excluded. Source-precision route distances and accepted destinations remain unchanged. 2.5 m and 1.25 m linear subdivisions preserve the corrected total and route times to numerical tolerance, without new measured elevations or joins at crossings.

Raw external responses are in `data/underground/external`. The original rounded 285.8 m direct Whitty route contains 16.5485 m classified difficult. That is several slope samples plus stair 1308, not one continuous stair flight. Keep it separate from the current browser-engine inventory.

## Source links

- Indoor network: https://data.gov.hk/en-data/dataset/hk-landsd-openmap-3d-indoor-network
- Indoor service: https://portal.csdi.gov.hk/server/rest/services/common/landsd_rcd_1742809197336_78665/MapServer/0
- Outdoor service: https://portal.csdi.gov.hk/server/rest/services/common/landsd_rcd_1637222018065_52265/MapServer/0
- Official MTR coverage release: https://www.info.gov.hk/gia/general/202510/09/P2025100900165p.htm
- HKU unpaid/paid station layout: https://www.mtr.com.hk/archive/ch/services/layouts/hku.pdf
- Sai Ying Pun layout: https://www.mtr.com.hk/archive/ch/services/layouts/syp.pdf
- Promenade elderly fitness area in project design: https://www.archsd.gov.hk/en/exhibition/8250_Central_and_Western_District_Promenade_Western_Wholesale_Food_Market_Section.html
- Context: © OpenStreetMap contributors, https://www.openstreetmap.org/copyright
