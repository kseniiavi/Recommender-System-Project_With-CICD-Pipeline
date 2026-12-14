"""
conftest.py
───────────
Shared pytest setup. pytest imports this file BEFORE it collects any test module.

That ordering matters here. step4_recommender.py loads its CSV files at import
time, and test modules import it at the top of the file, so the setup below must
already be finished by the time test collection starts. A fixture would run too
late, which is why this is written as plain top-level code instead.

What it does:
  1. Moves to the project root, because the engine and the Streamlit app read
     their CSV files using paths relative to the working directory.
  2. Generates disease_profiles.csv, specialty_map_clean.csv and
     weight_lookup.txt by running step3_preprocess.py if they are missing.
     These files are build outputs, so a fresh CI checkout will not have them.
  3. Puts the project root on sys.path so "import resolver" works inside tests/.
"""

import os
import subprocess
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
GENERATED_FILES = ["disease_profiles.csv", "specialty_map_clean.csv", "weight_lookup.txt"]

os.chdir(PROJECT_ROOT)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

if any(not os.path.exists(f) for f in GENERATED_FILES):
    subprocess.run(
        [sys.executable, "step3_preprocess.py"],
        cwd=PROJECT_ROOT,
        check=True,
        capture_output=True,
    )