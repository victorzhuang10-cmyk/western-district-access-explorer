# Crit-sheet technical checks, 22 December 2026

The original GIS remains the product. These checks use its browser engine, frozen source-precision graph and original topology. They support a physical-product brief for independent older walkers who may use canes and find slopes difficult.

## Completed computational checks

| Crit issue | Executed check | Result / interpretation |
| --- | --- | --- |
| Where does strict access fail? | Complete outgoing frontier of the stair-excluded origin component at atan(1/12), 600 s | 15 vertices, eight rejected links, 178.733 m reachable source branches. This collective cut is not eight individually essential barriers. |
| Zero-to-one cap | Bisection using fixed physical connections and 2,000 s | Rest Garden first appears at 5.3104°. Whitty, Sai On and WWFM appear at 10.9176°. |
| Height error | Six coherent per-vertex scenarios at ±0.1/0.2 m, plus edgewise stress bounds | The six scenarios retain zero facilities at 600 s. Optimistic local-screening bounds permit 1 / 3 facilities respectively, but are not consistent terrains or probability estimates. |
| Can consistent height changes flip zero? | Exact interval propagation on one fixed full-edge Rest Garden path, then rerun actual engine with shared vertex heights | ±0.004884 m per vertex suffices. This is path-specific and does not estimate actual source accuracy or a global minimum over routes. The strict zero is fragile. |
| Sampling | Original source vertices, then linear subdivisions to at most 2.5 / 1.25 m with private interior IDs | After repairing duplicate origin-edge counting, the same three facility points and route times persist. Branch totals differ by less than 2e-10 m. Interpolation adds no measured heights. |
| Per-route stairs | Independent stair exclusion at four local caps for three facilities and WWFM | At 15°, Whitty includes 2.33 m of coded stair 1308. Excluding it changes 286.78 m to 287.17 m. Rest Garden, Sai On and WWFM have zero coded stairs on their selected paths. |
| Where are the old 16.5 m? | Rebuilt archived rounded outdoor LD/LE diagnostic, exported source IDs, chainages and plan/section | The historical direct Whitty route is 285.8 m, with 16.5485 m difficult length across six source features, including one coded stair. It is not one stair flight or the current source-precision result. |
| External validation scope | Decoded and overlaid six saved response geometries, reported distance and time separately | Distance differs 10.6–21.3%, time 61.9–103.4%. Saved LandsD seconds equal metres at 1 m/s. Provider predictions are not observed times. |
| Same reproducible product | Same original map, exact parameters, cached inputs and scripts in capsule | The current 596.03 m promenade route persists. Underpasses and unpaid MTR passages are included, but the chosen path uses no underground or lift links. |

## Strict frontier: exact source samples

Signed rise follows the source u-to-v orientation, not necessarily outward travel. Chainage is the shortest mapped walking distance to a reachable end, including the unsurveyed centre connector.

| Source ID | Street / name | Horizontal m | Signed rise m | Grade ° | Reachable-end chainage m | Rejection |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 1482 | South Lane | 0.680999 | -0.780700 | 48.902051 | 9.179 | sample grade |
| 1526 | Hill Road | 1.015602 | +0.094400 | 5.310371 | 66.609 | sample grade |
| 1553 | South Lane | 0.854437 | +0.085900 | 5.740883 | 73.662 | sample grade |
| 1563 | Woo Hop Street | 0.902633 | +0.177200 | 11.106756 | 66.854 | sample grade |
| 1801 | Woo Hop Street | 5.821232 | +1.235000 | 11.977953 | 105.787 | sample grade |
| 1817 | South Lane | 2.360298 | +0.249200 | 6.026954 | 47.171 | sample grade |
| 1841 | Staircase | 1.084914 | +0.003600 | 0.190120 | 15.754 | coded stairs |
| 1843 | Footway | 2.428062 | +0.332000 | 7.786029 | 69.821 | sample grade |

Source 1526 is 1.015602 m horizontally with a 0.0944 m source rise. At 1:12 the allowed rise is approximately 0.084634 m. Reducing the differential by about 0.009767 m, shared across both vertex heights, explains the 0.004884 m fixed-path witness. For that sample, the local grade bounds under ±0.1 m per endpoint span 0.00–16.17°, and under ±0.2 m span 0.00–25.96°. Both can pass above 8°. These are local bounds, not a measured terrain model. A source code and short sample do not establish a surveyed physical barrier.

## Changed branch totals

The previous current engine counted an overlapping part of the origin link twice. The repair unions seed and endpoint intervals before counting. With coded stairs retained, strict branch length changes from 252.49 m to 227.48 m. With stairs excluded it is 178.73 m. These policies must be named. Historical 276.6 m belongs to the older rounded outdoor baseline. Route distances and facility counts do not change because of the interval merge.

## Reproduce

From the extracted capsule root:

```sh
python3 launch_product.py --check
node data/underground/test_engine.mjs
node data/underground/rerun.mjs
node data/underground/facility_sensitivity.mjs
node data/underground/product_context.mjs
node data/underground/technical_checks.mjs
```

For the maps and historical diagnostic, install the pinned `data/underground/requirements.txt` environment and run `python data/underground/technical_figures.py`. Raw external responses live in `data/underground/external`. Exact settings are in `parameters.json`. The original interface also opens with Python's standard library only.

## Remaining human evidence

No systematic route visit, participant walking times, entrance audit, stair dimensions, lift availability test, playground suitability check, physical prototype or product benefit has been recorded. The author's informal slope observations remain qualitative and unlocated. Product mechanism and centre decision-maker remain unconfirmed. The author owns the provisional proposal. The Reflection Note now records the author’s studio account and its unresolved access and product questions.

A restrictive net-grade cap may omit longer alternatives because the engine retains one best-time label per vertex and lift state. The polygon and whole highlighted buildings remain an estimated study envelope. No interior access, safe grade, clinical outcome or probability of access is certified.
