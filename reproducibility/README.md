# Reproducibility Capsule — original GIS product

This capsule contains the **same public Western District access explorer**, not a redesigned replay. Its 27 original application files are restored byte-for-byte from public commit `889ca6cb7f8ef2127ec81d0ead542a67e9aba40c`. That includes `map.html`, `app.js`, `styles.css`, the worker, routing engine, data and local map libraries. No interface or application logic is changed.

- [Original public website](https://victorzhuang10-cmyk.github.io/western-district-access-explorer/map.html?v=local-network-20261125)
- [Download the capsule](https://victorzhuang10-cmyk.github.io/western-district-access-explorer/A4_Reproducibility_Capsule.zip)
- [Original file hashes and source commit](product/manifest.json)

## Open the original product locally

Unzip the capsule, open a terminal in its folder, and run:

```sh
python3 launch_product.py
```

On Windows, use `python launch_product.py` or `py launch_product.py`. **Only Python 3.9+ is needed to launch the original product.** No GIS package installation or Node is needed for this command. The launcher verifies/unpacks the original files and opens `http://127.0.0.1:8000/map.html`. Use `--port 8001` if port 8000 is occupied, or `--no-browser` to open the printed URL yourself. Ctrl+C stops the local server.

The ZIP's `site/` folder also contains the unchanged original files for inspection. Open the application through the launcher, because the original HTML redirects file:// visits to the public site and its worker/data requests require HTTP. The launcher serves the same no-key configuration used by the public GitHub Pages version.

You should see **Everyday within reach.**, the original sidebar, three sliders, destinations, 2D City / 3D City / 3D Reach, both original styles, and the elevation profile. The original opening settings remain **300 m, 30° overall, 15° local**, with the colored 2D map. Set the controls to **800 m, 80° overall, 8° local** to reproduce the supplied screenshot's **717 m of paths**. The original budget range is 100–2,000 m; overall grade goes to 80°, local grade to 60°.

The original interface still requests its online street-map tiles, fonts and optional Cesium library. These are the same dependencies as the published product. Its core walking calculation uses the bundled frozen network and needs no Google key. An internet connection is needed for the same colored background/font rendering; without those resources, the original local street/building fallback remains. This package does not claim to archive historical third-party imagery or enable detailed 3D tiles that were never configured on the public site.

## Reproduce and verify the analysis as well

For the complete A4 calculations and checks, install **Python 3.9–3.12, Node.js 18+**, then:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_all.py --serve
```

Windows activation is `.venv\Scripts\activate`. Omit `--serve` for a non-interactive verification run. `python verify_offline.py` verifies all calculations while Python/Node outbound connections are blocked; it does not launch a browser or claim that external basemap tiles are offline.

The runner prepares 64 destinations, runs the ten controlled A4 scenarios and three LD/LE diagnostics, replays six archived service responses, executes nine buffer comparisons, regenerates web inputs, restores the original product, executes **that actual product's unchanged routing engine**, checks four walking budgets and the screenshot preset, exports scientific figures/GeoJSON, and checks finer subdivisions. `outputs/product/` is the original application; `outputs/a4/` and `outputs/figures/` are supporting analysis, not replacement interfaces.

## Expected results and model identity

At 600 m, the controlled A4 experiment reports:

| Local cap | Reached paths, m | Candidates |
|---|---:|---:|
| 4.57392° / 8% | 276.6 | 0 |
| 4.76364° / 1:12 | 276.6 | 0 |
| 8° | 820.5 | 1 |
| 15° | 10,652.1 | 3 |
| 30° | 14,872.9 | 3 |

These controlled values do not replace the product's settings or engine. A4 holds snaps fixed; the original product chooses eligible links at the current cap. At its original 30° / 15° settings, the product reports 456 / 2,697 / 10,785 / 58,281 m of branching paths at 100 / 300 / 600 / 2,000 m budgets. The 800 / 80° / 8° screenshot preset returns 717 m. Branch totals are not individual journey distances.

`product/manifest.json` pins the original commit, archive hash and every application file. `outputs/product-provenance.json` verifies identity. `outputs/product-engine-checks.json` records actual-engine budget tests. `outputs/verification.json` records all checks. `data/` preserves raw sources/responses; `expected/` holds comparison baselines. `analysis/a4_sensitivity.py`, `data/parameter-dictionary.json`, `SOURCES.md`, `DATA_DICTIONARY.md`, `AI_PROMPT_LOG.md` and the notebook preserve the A4 workflow. Optional live refresh is `python analysis/refresh_routes.py --allow-network`, writing separately under `outputs/live_routes/`.

Grades use variable published XYZ vertices (X/Y rounded to 0.01 m, Z to 0.1 m). Envelope densification is drawing, not extra measured heights. The 2.5 m / 1.25 m subdivision checks preserve the 1:12 results, but do not test measurement error. Stairs are retained and screened by grade. Entrances, barriers, hours and member walking pace remain unverified; no timed field walk was undertaken. The 1:12 ramp rule remains a diagnostic benchmark within its source scope.

The previous separate A4 replay viewer was a packaging mistake and is superseded here. The product itself has not been redesigned or revised by this correction.
