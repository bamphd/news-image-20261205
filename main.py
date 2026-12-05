"""Entrypoint for the 5 December 2026 news-image bounty.

Contract: write the day's one-image summary to entry.png inside
the grader output folder ($MAKEFUN_OUTPUT_DIR, default /output).

Strategy, in order:
  1. When Pillow is importable, render the poster fresh through
     render.poster() - fixed strings, bundled fonts, no clock or
     randomness - so every run emits the same bytes.
  2. When Pillow is missing or rendering raises, fall back to the
     pre-rendered entry.png shipped next to this file, copied
     byte for byte.

Either path exits 0.
"""

import os
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
FALLBACK = os.path.join(ROOT, "entry.png")


def destination():
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, "entry.png")


def render_fresh(target):
    sys.path.insert(0, ROOT)
    import render

    picture = render.poster()
    picture.save(target, format="PNG")


def run():
    target = destination()
    try:
        render_fresh(target)
    except Exception:
        shutil.copyfile(FALLBACK, target)
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
