"""Compatibility entry for the A4 slide citation.

Canonical implementation and explicit rounding/stair constants:
reproducibility/analysis/a4_sensitivity.py
Install reproducibility/requirements.txt and Node.js 18+, then run this file
or, from the repository root, python reproducibility/run_all.py.
"""
from pathlib import Path
import runpy,sys
runner=Path(__file__).resolve().parents[3]/'reproducibility/run_all.py'
sys.argv[0]=str(runner)
runpy.run_path(str(runner),run_name='__main__')
