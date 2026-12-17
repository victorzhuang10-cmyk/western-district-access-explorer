# Rerunner correction

The reproducible product must be the original GIS application. A standalone redesigned viewer does not satisfy that requirement, even when some outputs match.

The capsule now restores 27 unchanged original public application files from commit 889ca6cb7f8ef2127ec81d0ead542a67e9aba40c. `python launch_product.py` launches its original interface, controls, three map modes, styles, worker and data. Every product file is hash-checked. `python run_all.py --serve` additionally regenerates/verifies the A4 analysis before launching that same product.

The original product's actual routing engine is tested directly at four walking budgets and the screenshot settings. A4's controlled fixed-snap results remain analytical evidence, not a replacement application. The separate viewer from the earlier repair is retired. Online tiles/fonts retain the original dependency model; no imagery is invented or substituted as an exact archive.

AI assistance implemented packaging, scripts, computational checks and documentation. No field observations or interviews were performed. Other methodological and design critiques remain separate from this packaging correction.
