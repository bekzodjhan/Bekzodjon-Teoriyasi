"""BZT 5-nashr yadro modullari uchun testlar.

    python -m unittest discover -s bzt5/tests -v
"""

import struct
import unittest

import numpy as np

from core import frame, ring


class RingCodec(unittest.TestCase):
    def test_domain_is_enforced(self):
        for bad in (-1e-9, 1.0, 2.0, float("nan")):
            with self.assertRaises(ValueError):
                ring.encode(bad)

    def test_roundtrip_bound(self):
        rng = np.random.default_rng(1)
        for x in rng.random(50_000):
            x = float(x)
            abs_err, rel_dist, _ = ring.roundtrip_error(x)
            self.assertLessEqual(abs_err, 2.0 ** -24 * ring.split(x)[1] + 1e-300)
            self.assertLessEqual(rel_dist, 2.0 ** -24)

    def test_lower_half_matches_float32(self):
        rng = np.random.default_rng(2)
        for x in rng.random(20_000) * 0.5:
            self.assertEqual(ring.decode(ring.encode(float(x))), float(np.float32(x)))

    def test_exact_near_boundary(self):
        # x = 1 - d built in binary64 leaves a residual that fits in 24 bits
        for k in range(1, 400):
            d = k * 2.0 ** -53
            if d >= 2.0 ** -29:
                continue
            x = 1.0 - d
            self.assertEqual(ring.decode(ring.encode(x)), x)

    def test_order_key_is_monotone(self):
        rng = np.random.default_rng(3)
        vals = sorted(float(v) for v in rng.random(20_000))
        keys = [ring.order_key64(v) for v in vals]
        self.assertEqual(keys, sorted(keys))
        self.assertEqual(len(set(keys)), len(keys))

    def test_key_separates_what_float64_cannot(self):
        ds = [2.0 ** -50 + k * 2.0 ** -64 for k in range(16)]
        self.assertEqual(len({1.0 - d for d in ds}), 1)
        self.assertEqual(len({ring.key_from_pair(1, d) for d in ds}), 16)

    def test_code_is_32_bit(self):
        for x in (0.0, 0.25, 0.5, 0.75, 0.9999999999):
            code = ring.encode(x)
            self.assertTrue(0 <= code < 2 ** 32)
            self.assertEqual(struct.unpack("<I", struct.pack("<I", code))[0], code)


class FrameCodec(unittest.TestCase):
    def test_global_roundtrip(self):
        vals = [10 ** 9 + i * 7 for i in range(1000)]
        blob = frame.pack(vals)
        self.assertEqual(frame.unpack(blob), vals)
        self.assertLess(len(blob), 1000 * 4)

    def test_block_roundtrip(self):
        rng = np.random.default_rng(4)
        vals = [int(v) for v in rng.integers(0, 10 ** 9, 5000)]
        blob = frame.pack(vals, block=256)
        self.assertEqual(frame.unpack(blob), vals)

    def test_crc_rejects_corruption(self):
        blob = bytearray(frame.pack([1, 2, 3, 4, 5]))
        blob[-6] ^= 0xFF
        with self.assertRaises(ValueError):
            frame.unpack(bytes(blob))

    def test_truncation_is_rejected(self):
        blob = frame.pack(list(range(100)))
        with self.assertRaises(ValueError):
            frame.unpack(blob[:10])

    def test_width_follows_range(self):
        self.assertEqual(frame.bits_for(10 ** 9), 30)
        self.assertEqual(frame.bits_for(2 ** 30), 30)
        self.assertEqual(frame.bits_for(1), 1)
        self.assertEqual(frame.bits_for(256), 8)

    def test_empty_is_rejected(self):
        with self.assertRaises(ValueError):
            frame.pack([])


if __name__ == "__main__":
    unittest.main()
