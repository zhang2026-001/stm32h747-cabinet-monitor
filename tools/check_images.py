#!/usr/bin/env python3
"""Validate STM32H747 cabinet monitor BINs and optionally combine them as Intel HEX."""

import argparse
from dataclasses import dataclass
from pathlib import Path
from struct import unpack_from


@dataclass(frozen=True)
class Slot:
    base: int
    capacity: int


SLOTS = {
    "cm7-boot": Slot(0x08000000, 128 * 1024),
    "cm7-a": Slot(0x08020000, 384 * 1024),
    "cm7-b": Slot(0x080A0000, 384 * 1024),
    "cm4-stub": Slot(0x08100000, 128 * 1024),
    "cm4-a": Slot(0x08120000, 384 * 1024),
    "cm4-b": Slot(0x081A0000, 384 * 1024),
}
REQUIRED_FOR_BUNDLE = {"cm7-boot", "cm7-a", "cm4-stub", "cm4-a"}


def validate_image(slot: Slot, data: bytes) -> tuple[int, int]:
    if not 8 <= len(data) <= slot.capacity:
        raise ValueError(f"image size must be between 8 and {slot.capacity} bytes")
    stack, reset = unpack_from("<II", data)
    if stack % 8 or not 0x10000000 <= stack < 0x40000000:
        raise ValueError(f"invalid initial stack pointer 0x{stack:08X}")
    reset_address = reset & ~1
    if not reset & 1 or not slot.base + 8 <= reset_address < slot.base + len(data):
        raise ValueError(f"Thumb reset handler 0x{reset:08X} falls outside this image")
    return stack, reset


def hex_record(offset: int, kind: int, payload: bytes) -> str:
    record = bytes((len(payload),)) + offset.to_bytes(2, "big") + bytes((kind,)) + payload
    checksum = (-sum(record)) & 0xFF
    return ":" + (record + bytes((checksum,))).hex().upper()


def encode_hex(images: dict[str, bytes]) -> str:
    records = []
    previous_segment = None
    for name, slot in SLOTS.items():
        if name not in images:
            continue
        data = images[name]
        for index in range(0, len(data), 16):
            address = slot.base + index
            segment, offset = divmod(address, 0x10000)
            if segment != previous_segment:
                records.append(hex_record(0, 4, segment.to_bytes(2, "big")))
                previous_segment = segment
            records.append(hex_record(offset, 0, data[index : index + 16]))
    records.append(hex_record(0, 1, b""))
    return "\n".join(records) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", nargs="+", metavar="SLOT=BIN", help="slots: " + ", ".join(SLOTS))
    parser.add_argument("--output", type=Path, metavar="HEX", help="create a new combined Intel HEX")
    args = parser.parse_args()

    images = {}
    for entry in args.image:
        name, separator, path = entry.partition("=")
        if not separator or not path or name not in SLOTS:
            parser.error(f"expected a named slot and BIN path, got {entry!r}")
        if name in images:
            parser.error(f"duplicate slot {name}")
        slot = SLOTS[name]
        try:
            with Path(path).open("rb") as source:
                data = source.read(slot.capacity + 1)
            stack, reset = validate_image(slot, data)
        except (OSError, ValueError) as error:
            parser.error(f"{name}: {error}")
        images[name] = data
        print(f"{name:8} 0x{slot.base:08X}  {len(data):6}/{slot.capacity} B  SP=0x{stack:08X}  Reset=0x{reset:08X}")

    if args.output:
        missing = REQUIRED_FOR_BUNDLE - images.keys()
        if missing:
            parser.error("a combined image requires " + ", ".join(sorted(missing)))
        try:
            with args.output.open("x", encoding="ascii", newline="\n") as output:
                output.write(encode_hex(images))
        except OSError as error:
            parser.error(str(error))
        print(f"Combined Intel HEX: {args.output}")


if __name__ == "__main__":
    main()
