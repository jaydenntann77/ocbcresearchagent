"""Shared test setup.

`python run.py` creates data/ when it starts, and the orchestrator may only create its own folder inside
it. Create data/ here too, so the tests also pass in a fresh copy where the app has never been started.
"""
from pathlib import Path

(Path(__file__).resolve().parents[1] / "data").mkdir(exist_ok=True)
