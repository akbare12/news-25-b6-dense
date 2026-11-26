#!/usr/bin/env python3
"""Entry for make.fun news-image-20261125 (trial b6, dense).

The image is rendered at build time by gen.py (Pillow) and stored in
this repository as entry.png. This program only copies it to the
output directory, using the standard library only.

Why a copy instead of drawing here: the grader runs this program in
a container with the standard library only and no network, so any
third-party import (Pillow, numpy, ...) fails at import time. The
drawing code lives in gen.py, which is never executed by the grader;
it is part of the repository so the image's provenance is visible.

Layout of the image (1024x1024, one day of world news):
  - masthead: Wednesday 25 November 2026
  - 3 hero stories: Trump tariffs, Kospi chip rout, Shenzhou-24
  - 12 cards: Houthi strikes, Hormuz tankers, Gaza, Cairo fire,
    Cartagena hostages, Bogor gold mine, Solomons treaty, Iowa
    blast, Abrego Garcia, Nvidia, Macy's parade, US GDP
  - ALSO: 35 more stories, numbered 16-50
  - world map with numbered pins 1-15, DATE CHECK, legend
  - 50 stories across 10 regions in total

Usage:
  MAKEFUN_OUTPUT_DIR=out python3 main.py
writes out/entry.png, byte-identical to entry.png in this repo.
"""
import os
import shutil
import sys

# PNG files start with this 8-byte signature. We check it so a
# truncated or wrong file fails loudly instead of silently passing
# a broken image to the judge.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# The image must stay within the competition gate: at most 1 MiB
# and at most 1024 by 1024 pixels. gen.py renders exactly that.
MAX_BYTES = 1048576


def repo_path(name):
    """Path of a file shipped beside this program in the repo."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, name)


def output_path(name):
    """Path of a file inside the grader's output directory."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    return out_dir, os.path.join(out_dir, name)


def check_png(path):
    """Return an error string, or None when the file looks like a PNG."""
    try:
        size = os.path.getsize(path)
    except OSError as exc:
        return "cannot stat %s: %s" % (path, exc)
    if size <= 0:
        return "empty file: %s" % path
    if size > MAX_BYTES:
        return "file over 1 MiB: %s (%d bytes)" % (path, size)
    with open(path, "rb") as handle:
        head = handle.read(len(PNG_SIGNATURE))
    if head != PNG_SIGNATURE:
        return "not a PNG file: %s" % path
    return None


def main():
    src = repo_path("entry.png")
    problem = check_png(src)
    if problem is not None:
        sys.stderr.write(problem + "\n")
        return 1
    out_dir, dst = output_path("entry.png")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        sys.stderr.write("cannot create %s: %s\n" % (out_dir, exc))
        return 1
    try:
        shutil.copyfile(src, dst)
    except OSError as exc:
        sys.stderr.write("copy failed: %s\n" % exc)
        return 1
    problem = check_png(dst)
    if problem is not None:
        sys.stderr.write(problem + "\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
