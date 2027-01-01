#!/usr/bin/env python3
"""Offline receipt reader.

Reads entry.txt, checks it against the 400-character limit, copies it
to /output/entry.txt, and prints the receipt. No network is used.
"""

import shutil
from pathlib import Path

LIMIT = 400
DESTINATION = Path("/output/entry.txt")


def main() -> None:
    beside_script = Path(__file__).resolve().with_name("entry.txt")
    source = beside_script if beside_script.exists() else Path("entry.txt")
    receipt = source.read_text(encoding="utf-8").strip()
    if not receipt:
        raise SystemExit("entry.txt is empty")
    if len(receipt) > LIMIT:
        raise SystemExit(
            f"entry.txt is {len(receipt)} characters; limit is {LIMIT}"
        )
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, DESTINATION)
    print(receipt)


if __name__ == "__main__":
    main()
