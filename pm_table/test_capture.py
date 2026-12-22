import io
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import capture


class ShortChunks(io.BytesIO):
    def read(self, size):
        return super().read(min(size, 23))


class Capture(unittest.TestCase):
    def test_both(self):
        for version, size in [(0x64020C, 4136), (0x64020E, 4168)]:
            data = bytes(i % 251 for i in range(size))
            packet = struct.pack('<II', version, size) + data
            self.assertEqual(capture.read_table(ShortChunks(packet)), (version, data))
            self.assertEqual(capture.read_table(io.BytesIO(data), version), (version, data))
            self.assertIsNone(capture.report('test', version, data)['segment_lengths'])

    def test_rejections(self):
        for v, n in [(0x64020E, 4136), (0x64020C, 4168), (1, 4168),
                     (0x64020C, 3664), (0x64020E, 0)]:
            with self.assertRaises(ValueError):
                capture.read_table(io.BytesIO(struct.pack('<II', v, n)))
        for data in [b'', bytes(4136), b'X' * 4168, b'ab' * 1832, b'ab' * 2069]:
            with self.assertRaises(ValueError):
                capture.read_table(io.BytesIO(data), 0x64020C)

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'raw'
            capture.save(p, b'first')
            self.assertEqual(p.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                capture.save(p, b'second')
            self.assertEqual(p.read_bytes(), b'first')

    def test_conflict(self):
        with patch.object(capture, 'HALO', Path('.')), patch.object(capture, 'RT2', Path('.')):
            with self.assertRaisesRegex(ValueError, 'conflicting'):
                capture.live()
