# Verification · v2, 17 December 2026

The revised runner was executed against frozen sources. It reproduced all 10 controlled scenarios, 3 LD/LE diagnostics, 3 archived service pairs, 9 buffer-method scenarios, map geometry and charts. All 28 current checks passed. The regenerated browser inputs match the public prototype byte-for-byte; the frozen JavaScript engine returned 717 m at 800 m / 80° / 8°.

The generated viewer was checked in the in-app browser over a loopback HTTP server: the 2D plan and 3D building massing rendered, model selection worked, and all five 600 m A4 presets displayed 276.6, 276.6, 820.5, 10,652.1 and 14,872.9 m with candidate counts 0, 0, 1, 3, 3. Browser policy prevented direct file:// automation; local-file opening is supported by the fetch-free viewer but was not directly browser-tested.

The 1:12 subdivision diagnostic returns 276.6 m and 0 candidates at 300 and 600 m for both 2.5 m and 1.25 m maximum linear segment lengths. No new measured elevations or re-rounding were introduced. This does not establish elevation accuracy or actual step-free accessibility.

`verify_offline.py` runs the full workflow with Python and Node outbound connections blocked. The local complete offline run passed with zero connection attempts. A fresh-extraction check is recorded with the release. Dependency installation needs a network and is separate from offline execution. Original dependency versions are reused for the local test; a clean runner test uses GitHub Actions where available.

Numeric A4 comparisons use absolute tolerance 1e-8 on rounded stored results. Exported path lengths must agree within 0.2 m after the WGS84 round trip. Prototype geometry and generated web-input hashes are exact in the recorded runtime. Cross-platform comparisons allow 1e-7 in stored coordinate units (about 1 cm for WGS84 degrees) and report byte identity separately. PNG hash tests are required only when the recorded rendering environment matches; otherwise numbers remain mandatory. Browser pixels are not an exact-output contract.

No timed field walks or user observations were performed. External routes are archived model estimates. Google / detailed LandsD tiles and the screenshot raster basemap were not archived and are not required for the local map. The map replays frozen geometry in a stable diagram and OSM massing style.
