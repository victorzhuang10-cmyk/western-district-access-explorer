# A4 Reproducibility Capsule · v2

**Revision: 17 December 2026.** Western District Elderly Community Centre, Hill Court, 28 Hill Road, Hong Kong.

This fixes the Rerunner's central objection: a single runner rebuilds the GIS map as well as the charts, and the A4 code and evidence have public links. The frozen browser replay returns **717 m** at the screenshot's **800 m / 80° overall / 8° local** settings. The controlled A4 map returns **276.6 / 820.5 / 10,652.1 / 14,872.9 m** at 600 m under the four main caps. The viewer labels the two models separately.

- [Open the reproduced 2D / 3D GIS map](https://victorzhuang10-cmyk.github.io/western-district-access-explorer/a4-replay/)
- [Download the runnable ZIP](https://victorzhuang10-cmyk.github.io/western-district-access-explorer/A4_Reproducibility_Capsule_v2.zip)
- [Sensitivity code](analysis/a4_sensitivity.py), [recorded sensitivity](expected/a4-sensitivity.json), [external route results](expected/external-routes.json), [parameter dictionary](data/parameter-dictionary.json).

## Rebuild from a ZIP or clone

Prerequisites: **Python 3.9–3.12 and Node.js 18+**. Node runs the same pinned JavaScript engine as the public prototype; no npm install is required. Python dependencies are pinned in `requirements.txt`. The recorded Python environment is in `environment/`.

From this folder (the repository's `reproducibility/`, or the extracted ZIP root):

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_all.py
```

Windows activation: `.venv\Scripts\activate`. Check `node --version` in the same terminal. The runner fails early with instructions if Node is missing.

After dependency installation, **the complete default run is offline, with no API key or map-service charges**. It restores and hashes frozen data, prepares 64 points, runs 10 controlled scenarios and 3 LD/LE diagnostics, replays six raw service responses, executes the 9 A/B/C buffer experiments, regenerates the browser network/context, runs the frozen browser engine, exports maps/charts, checks finer subdivisions, and verifies the outputs. Allow a few minutes.

Open **`outputs/maps/index.html`**. All scripts, buildings and streets are local; no remote tiles, fonts or routing services are used. A 2D SVG fallback handles browsers without WebGL; 3D requires WebGL. If local files are restricted by your browser:

```sh
python -m http.server 8000 --directory outputs/maps
```

Open `http://localhost:8000`. The downloadable ZIP also contains a prebuilt `preview/` for immediate inspection. The runner always creates a new `outputs/maps/` rather than reading that preview.

## Expected map results

Initial preset: **717 m reached paths, 1 candidate (Hill Road Rest Garden), 800 m budget, 80° overall, 8° local**. Select **Controlled A4 analysis**, then 600 m:

| Local cap | Reached network, m | Candidate points |
|---|---:|---:|
| 4.57392° / 8% | 276.6 | 0 |
| 4.76364° / 1:12 | 276.6 | 0 |
| 8° | 820.5 | 1 |
| 15° | 10,652.1 | 3 |
| 30° | 14,872.9 | 3 |

The 300 m scenarios are selectable too. Totals sum branches, while each journey has its own budget. Zero candidates does not mean zero reached paths.

The prototype displays its original concaveman envelope, clipped to land and expanded to whole edge buildings. The controlled map displays the screened paths and candidate routes exported by the same computation as the table. It does not claim whole-block accessibility.

## Inspectable files

- `analysis/a4_sensitivity.py`: rounding, directions, stair rule, fixed snaps, caps and GIS export. Baseline constants: `XY_DECIMALS=2`, `Z_DECIMALS=1`, `STAIRS_EXCLUDED=False`, `MAX_SEGMENT_M=0`.
- `web/prototype-network.js`: frozen public engine, with only an in-memory input adapter. `expected/map-baseline.json` identifies the original Git blob and exact browser-input / replay-geometry hashes.
- `outputs/a4/sensitivity.json`, `external-routes.json`, `sampling-check.json`, `map-scenarios.json`, `reachability.geojson`: newly computed evidence. GeoJSON is WGS84; distances are measured in EPSG:2326.
- `outputs/maps/prototype-{buffer,network,buildings}.geojson`: regenerated prototype GIS layers. The viewer also exports the selected map.
- `outputs/maps/build.json`, `outputs/verification.json`, `outputs/run-environment.json`: build identity, checks and provenance.
- `data/`: frozen source ZIP, source hashes, raw points and all six route responses. `expected/`: comparison baselines, not inputs to the sensitivity or map calculation.
- `notebooks/a4_reproduction.ipynb`: notebook interface to the same runner.
- `AI_PROMPT_LOG.md`, `SOURCES.md`, `DATA_DICTIONARY.md`, `VERIFICATION.md`: assistance, provenance, assumptions and test evidence.
- `reference/`: original slideshow. `figures/sources/`: original screenshot.

Optional flags: `--skip-buffer-comparison` skips the older A/B/C study; `--skip-sampling-check` skips the additional subdivision runs. The default executes both. Optional live requests use `python analysis/refresh_routes.py --allow-network` and write to `outputs/live_routes/`, preserving the archived baseline.

## Sampling and limits

The baseline uses consecutive **published vertices with variable spacing**, rounding X/Y to 0.01 m and Z to 0.1 m. There is no fixed 5 m A4 height-measurement interval. The prototype samples its envelope at up to 5 m for drawing; that does not create measured heights. Supplementary 2.5 m and 1.25 m runs linearly subdivide rounded source segments without re-rounding them. Both preserve 276.6 m and zero candidates at 1:12 for both budgets. This tests numerical subdivision, not height measurement accuracy or ±0.1–0.2 m elevation errors.

The A4 model holds centre/destination snaps fixed across caps. The prototype chooses eligible links at the current cap. Thus 717 m at 800 m / 8° and 820.5 m at 600 m / 8° belong to different experiments. Stairs remain in the graph, screened by grade. Connections, entrances, kerbs, closures, opening hours and step-free access are unverified.

The contract is matching frozen GIS geometry and numbers (coordinates within approximately 1 cm across platforms). Historical detailed Google / LandsD tiles and the screenshot's raster basemap were not archived. The replay uses a local diagram and OSM 3D massing with estimated heights on a flat base. Pixels can vary by GPU/browser/fonts. Numeric checks remain required; PNG hashes are required only in the recorded rendering environment.

The 1:12 ramp rule is a screening benchmark within its source scope. No timed field walk or participant observation was performed. Remaining design and field-validation critiques require separate work; this revision addresses reproducibility.
