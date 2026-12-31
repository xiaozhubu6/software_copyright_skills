#!/usr/bin/env python3
"""Create a working directory for one generation run."""

from __future__ import annotations

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare output directory")
    parser.add_argument("output_dir")
    args = parser.parse_args()
    out = Path(args.output_dir)
    (out / "screenshots").mkdir(parents=True, exist_ok=True)
    (out / "work").mkdir(parents=True, exist_ok=True)
    print(str(out.resolve()))


if __name__ == "__main__":
    main()
