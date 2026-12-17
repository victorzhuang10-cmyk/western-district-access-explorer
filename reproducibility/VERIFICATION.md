# Verification of the original product capsule

Correction on 17 December 2026: the prior capsule incorrectly presented a separate viewer. This capsule restores the original public application from commit 889ca6cb7f8ef2127ec81d0ead542a67e9aba40c. All 27 original product files are checked against SHA-256 hashes; UI, styles, worker, routing code, defaults and data are unchanged.

The actual restored application was launched over loopback HTTP. Its colored 2D map loaded in the original Fieldnotes interface. The original sliders were set to 800 m / 80° overall / 8° local, and the application recalculated 717 m. All six original map/style combinations were selected, including the carved 3D reach display. Detailed 3D uses the same original no-key building fallback. This test uses external tiles/fonts exactly as the original does; it is not an offline imagery claim.

The headless check executes outputs/product/network-reach.js unchanged, loading that product's own data and vendor libraries through a file-only transport shim. No routing algorithm is patched. It runs 100, 300, 600 and 2,000 m budget cases at the original grade settings, plus the 717 m screenshot case. Source identity and different recalculated buffers are required checks.

The controlled A4 sensitivity, archived service replay, buffer comparisons, figure data and sampling tests remain supporting evidence. Their existing numeric baselines are preserved. A complete fresh-extraction run and clean Linux dependency installation are recorded with the release. Python/Node connections are blocked during computational verification; browser visual resources remain the original online dependencies.

Coordinate comparisons allow 1e-7 in stored units across platforms; exported A4 lengths agree within 0.2 m. Original product source-file hashes are exact. Browser pixels can vary with GPU, fonts and current basemap tiles. No field accessibility validation is claimed.
