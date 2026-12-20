import unittest
from pathlib import Path
from collect import extract


class CaptureTest(unittest.TestCase):
    def test_snapshot(self):
        raw = Path(__file__).with_name("dpmclocks.bin").read_bytes()
        pci = "0000:c4:00.0"
        lines = [f"amdgpu {pci}: DPM14RAW {i} {raw[i:i+16].hex()}"
                 for i in range(0, len(raw), 16)]
        self.assertEqual(extract(lines, pci), raw)
        self.assertEqual(extract(lines[:4] + lines, pci), raw)
        for bad in (lines[:-1], lines[:2] + lines[3:], lines[::-1]):
            with self.assertRaises(ValueError):
                extract(bad, pci)
        with self.assertRaises(ValueError):
            extract(lines, "0000:c5:00.0")
