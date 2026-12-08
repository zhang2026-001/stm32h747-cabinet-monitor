import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.check_images import SLOTS, encode_hex, validate_image


def image(name, size=48, thumb=True):
    reset = (SLOTS[name].base + 8) | int(thumb)
    return struct.pack("<II", 0x20020000, reset) + b"\x42" * (size - 8)


def decode_hex(text):
    memory = {}
    segment = 0
    for line in text.splitlines():
        record = bytes.fromhex(line[1:])
        if sum(record) % 256:
            raise ValueError("bad record checksum")
        count, offset, kind = struct.unpack_from(">BHB", record)
        payload = record[4:-1]
        if len(payload) != count:
            raise ValueError("incorrect data length")
        if kind == 4:
            segment = int.from_bytes(payload, "big") << 16
        elif kind == 0:
            for index, byte in enumerate(payload):
                memory[segment + offset + index] = byte
    return memory


class ImageTests(unittest.TestCase):
    def test_valid_image(self):
        self.assertEqual(validate_image(SLOTS["cm7-a"], image("cm7-a")), (0x20020000, 0x08020009))

    def test_wrong_slot_and_missing_thumb_bit(self):
        for data in (image("cm7-b"), image("cm7-a", thumb=False)):
            with self.subTest(data=data[:8]), self.assertRaises(ValueError):
                validate_image(SLOTS["cm7-a"], data)

    def test_invalid_size(self):
        for data in (b"", image("cm7-a", SLOTS["cm7-a"].capacity + 1)):
            with self.subTest(size=len(data)), self.assertRaises(ValueError):
                validate_image(SLOTS["cm7-a"], data)

    def test_hex_preserves_addresses_across_a_64_kib_boundary(self):
        images = {"cm7-a": image("cm7-a", 64 * 1024 + 17), "cm4-b": image("cm4-b")}
        encoded = encode_hex(images)
        self.assertTrue(encoded.endswith(":00000001FF\n"))
        decoded = decode_hex(encoded)
        self.assertEqual(len(decoded), sum(map(len, images.values())))
        for name, data in images.items():
            base = SLOTS[name].base
            self.assertEqual(bytes(decoded[base + offset] for offset in range(len(data))), data)

    def test_makefile_packaging_arguments(self):
        script = Path(__file__).resolve().parents[1] / "OTA/pack_ab_firmware.py"
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            arguments = []
            for option, name in (("--bl", "cm7-boot"), ("--app-a", "cm7-a"), ("--app-b", "cm7-b")):
                path = root / f"{name}.bin"
                path.write_bytes(image(name))
                arguments.extend((option, str(path)))
            command = [sys.executable, str(script), *arguments, "--out", str(root / "build")]
            subprocess.run(command, check=True, capture_output=True)
            subprocess.run(command, check=True, capture_output=True)
            hex_data = (root / "build/cm7-ab.hex").read_text(encoding="ascii")
            self.assertEqual(len(decode_hex(hex_data)), 3 * 48)


if __name__ == "__main__":
    unittest.main()
