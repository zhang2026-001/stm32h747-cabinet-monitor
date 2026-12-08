#!/usr/bin/env python3
"""Generate the CM7 Intel HEX image used by the Makefile pack-ab target."""

import argparse
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from check_images import SLOTS, encode_hex, validate_image


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bl", type=Path, required=True)
    parser.add_argument("--app-a", type=Path, required=True)
    parser.add_argument("--app-b", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True, help="output directory")
    args = parser.parse_args()

    images = {}
    for name, path in {"cm7-boot": args.bl, "cm7-a": args.app_a, "cm7-b": args.app_b}.items():
        slot = SLOTS[name]
        try:
            with path.open("rb") as source:
                data = source.read(slot.capacity + 1)
            validate_image(slot, data)
        except (OSError, ValueError) as error:
            parser.error(f"{name}: {error}")
        images[name] = data

    args.out.mkdir(parents=True, exist_ok=True)
    destination = args.out / "cm7-ab.hex"
    with NamedTemporaryFile(mode="w", encoding="ascii", newline="\n", dir=args.out, delete=False) as output:
        temporary = Path(output.name)
        try:
            output.write(encode_hex(images))
        except BaseException:
            output.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)
    print(destination)


if __name__ == "__main__":
    main()
