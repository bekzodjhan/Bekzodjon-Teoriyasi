import unittest

from bzt3 import bench, ring


class RingTests(unittest.TestCase):
    def test_ring_index(self):
        self.assertEqual(ring.decompose(0.95)[2], 1)
        self.assertEqual(ring.decompose(0.999)[2], 2)
        self.assertEqual(ring.decompose(0.9997)[2], 3)

    def test_body_mode(self):
        n, mode, k, _y = ring.decompose(3.25)
        self.assertEqual((n, mode, k), (3, ring.BODY, 0))

    def test_exact_simple_values(self):
        for x in (0.9, 0.99, 0.999, 0.9999, 1.5, 2.0):
            self.assertAlmostEqual(ring.decode(ring.encode(x)), x, places=12)

    def test_error_bound(self):
        for k in range(0, 9):
            x = 1.0 - 3.0 * (10.0 ** -(k + 1))
            code = ring.encode(x)
            self.assertLessEqual(abs(ring.decode(code) - x), ring.max_abs_error(code) * 1.001)

    def test_transition_to_new_nucleus(self):
        code = ring.encode(1.0)
        self.assertEqual(code[0], 1)
        self.assertEqual(code[1], ring.BODY)
        self.assertLessEqual(ring.encode(0.9999999999999999)[2], ring.MAX_RING)

    def test_order_matches_value(self):
        self.assertGreaterEqual(bench.ordering_check(n=3000), 0.999)

    def test_ring_bits_shrink(self):
        shallow = ring.encode(0.95)
        deep = ring.encode(0.9999999)
        self.assertLessEqual(ring.bits(deep), ring.bits(shallow))

    def test_no_nan(self):
        code = ring.encode(1e-12)
        value = ring.decode(code)
        self.assertEqual(value, value)


if __name__ == "__main__":
    unittest.main()
