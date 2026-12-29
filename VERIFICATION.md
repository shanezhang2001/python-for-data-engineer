# Verification — 2026-12-29

- Chapter scripts: **27/27 pass** (`python3 chNN_slug.py`, exit 0; ch24/ch27
  contain no standalone code blocks and say so).
- Notebooks: **28/28 files pass** executed cell-by-cell top to bottom
  (7 unique notebooks: Parts 1–6 + pandas_dataframe_basics, copied into
  chapter folders). Note: Part 3 contains a `from __future__ import
  annotations` cell mid-notebook — valid per-cell in Jupyter/Colab, it would
  only fail if all cells were concatenated into one .py file.
