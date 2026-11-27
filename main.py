"""news-image-20261127 entrypoint.

Copies the pre-rendered summary image of Friday 27 November 2026's
world news (entry.png, shipped in this repository) to the harness
output directory. Standard library only, no network access, and fully
deterministic: every run writes the same bytes.
"""

import os
import shutil
import sys

IMAGE = "entry.png"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main() -> int:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, IMAGE)
    with open(src, "rb") as fh:
        magic = fh.read(len(PNG_MAGIC))
    if magic != PNG_MAGIC:
        print(f"{IMAGE} is not a PNG file", file=sys.stderr)
        return 1
    if os.path.getsize(src) > 1048576:
        print(f"{IMAGE} exceeds the 1 MiB limit", file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print(f"wrote {dst} ({os.path.getsize(dst)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
