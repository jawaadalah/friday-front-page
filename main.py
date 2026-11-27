#!/usr/bin/env python3
"""news-image-20261127 entry: place the rendered front page at /output/entry.png.

render_news.py draws entry.png before submission; this entrypoint only
copies those exact bytes, so the two graded runs produce the same file.
Standard library only; no network.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run():
    import os
    import shutil
    target = Path(os.environ.get("MAKEFUN_OUTPUT_DIR")
                  or os.environ.get("OUTPUT_DIR") or "/output")
    target.mkdir(parents=True, exist_ok=True)
    src = HERE / "entry.png"
    shutil.copyfile(src, target / "entry.png")
    print("wrote entry.png", src.stat().st_size, "bytes")


if __name__ == "__main__":
    run()
