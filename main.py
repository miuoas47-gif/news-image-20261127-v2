"""Entry for make.fun news-image-20261127.

Copies the poster image (poster.png, shipped beside this file) to the
output directory as both entry.png (the name the competition rules
require) and output.png. Standard library only, no network, no arguments.
"""
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "poster.png"


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    data = SOURCE.read_bytes()
    (out_dir / "entry.png").write_bytes(data)
    (out_dir / "output.png").write_bytes(data)


if __name__ == "__main__":
    main()
