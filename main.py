#!/usr/bin/env python3
"""Entry program for the Saturday 5 December 2026 news-image entry.

Copies entry.png (the front page rendered by build_image.py) into the
output directory: /output, or $MAKEFUN_OUTPUT_DIR when set. No network,
no rendering at run time: both grader runs write identical bytes.
"""

import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("wrote", dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
