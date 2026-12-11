"""Render all current data-eng Markdown articles through the real app UI.

Uses the shared English-track Playwright renderer with API reads intercepted
from the current data-eng files. It performs GET-only browser requests and
does not write to D1.
"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
helper = HERE.parents[1] / "en/practice/check_library_render.py"
spec = importlib.util.spec_from_file_location("shared_library_audit", helper)
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)

engine.ROOT = HERE.parent
base_article = engine.article


def article(path):
    item = base_article(path)
    item["id"] = "data-eng/" + path.stem
    item["track_id"] = "data-eng"
    item["track_name"] = "Data Engineering"
    return item


engine.article = article

if __name__ == "__main__":
    engine.main()
