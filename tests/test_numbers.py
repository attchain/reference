"""SPEC §1: each rule holds, and breaking it is refused."""
import unittest

from attn.numbers import ceil_div, cost, first_height, last_height, units, window
from attn.params import (HEIGHT_LIMIT, MAX_BODY, MAX_PRICE, MAX_UNITS, PRICE_ONE, WINDOW_LENGTH, WINDOW_LIMIT,
                         price)

FUNCTIONS = {ceil_div: (1, 1), units: (1,), cost: (1, 1), window: (1,), first_height: (1,), last_height: (1,)}


class IntegersOnly(unittest.TestCase):
    """§1.2: every function takes non-negative integers only."""

    def test_holds(self):
        for f, args in FUNCTIONS.items():
            with self.subTest(f=f.__name__):
                f(*args)

    def test_refuses_negative_and_non_integers(self):
        for f, args in FUNCTIONS.items():
            for bad in (-1, 1.0, True, "1", None):
                with self.subTest(f=f.__name__, bad=bad):
                    with self.assertRaises(ValueError):
                        f(bad, *args[1:])


class Division(unittest.TestCase):
    """§1.3: ceil_div rounds up, for 0 <= a < 2^128 and 0 < b < 2^128."""

    def test_rounds_up(self):
        self.assertEqual([ceil_div(a, 4) for a in range(9)], [0, 1, 1, 1, 1, 2, 2, 2, 2])

    def test_exact_at_128_bits(self):
        big = (1 << 128) - 1
        self.assertEqual(ceil_div(big, 1 << 32), 1 << 96)
        self.assertEqual(ceil_div(big, big), 1)
        self.assertEqual(ceil_div(big - 1, big), 1)

    def test_refuses_outside_its_domain(self):
        for a, b in ((1, 0), (1 << 128, 1), (1, 1 << 128)):
            with self.subTest(a=a, b=b):
                with self.assertRaises(ValueError):
                    ceil_div(a, b)


class Units(unittest.TestCase):
    """§1.5: units(b) = BASE_UNITS + ceil_div(b, UNIT_BYTES), for 0 <= b <= MAX_BODY."""

    def test_costs(self):
        self.assertEqual([units(b) for b in (0, 1, 256, 257, MAX_BODY)], [4, 5, 5, 6, 36])
        self.assertEqual(units(MAX_BODY), MAX_UNITS)

    def test_refuses_longer_than_max_body(self):
        with self.assertRaises(ValueError):
            units(MAX_BODY + 1)


class Cost(unittest.TestCase):
    """§1.5 and §1.3: cost(n, p) = ceil_div(n * p, PRICE_ONE), for n < 2^46 and 1 <= p <= MAX_PRICE."""

    def test_whole_prices(self):
        self.assertEqual(cost(5, price(10**6)), 5 * 10**6)
        self.assertEqual(cost(0, price(7)), 0)

    def test_rounds_against_the_payer(self):
        self.assertEqual(cost(1, 1), 1)                       # a tiny fraction of an atom costs a whole atom
        self.assertEqual(cost(1, PRICE_ONE + 1), 2)
        self.assertEqual(cost(3, PRICE_ONE // 3), 1)

    def test_splitting_never_pays_less(self):
        p = PRICE_ONE // 3 + 1                                 # a third of an atom, and a little more
        self.assertLessEqual(cost(30, p), sum(cost(1, p) for _ in range(30)))

    def test_exact_at_its_bounds(self):
        n = (1 << 46) - 1
        self.assertLess(n * MAX_PRICE, 1 << 128)
        self.assertEqual(cost(n, MAX_PRICE), n * 10**15)

    def test_refuses_outside_its_bounds(self):
        for n, p in ((1 << 46, 1), (1, 0), (1, MAX_PRICE + 1)):
            with self.subTest(n=n, p=p):
                with self.assertRaises(ValueError):
                    cost(n, p)


class Windows(unittest.TestCase):
    """§1.6: window(h) = h / WINDOW_LENGTH, and each window's first and last heights."""

    def test_windows(self):
        self.assertEqual([window(h) for h in (0, 9, 10, 19, 20)], [0, 0, 1, 1, 2])
        self.assertEqual((first_height(3), last_height(3)), (30, 39))

    def test_every_height_lies_in_its_window(self):
        for h in range(0, 5 * WINDOW_LENGTH):
            w = window(h)
            self.assertTrue(first_height(w) <= h <= last_height(w))
            self.assertEqual(last_height(w) + 1, first_height(w + 1))

    def test_limits(self):
        """§1.4: heights stop short of 2^32 so that the last window is whole."""
        self.assertEqual((WINDOW_LIMIT, HEIGHT_LIMIT), (429_496_729, 4_294_967_290))
        last = WINDOW_LIMIT - 1
        self.assertEqual(window(HEIGHT_LIMIT - 1), last)
        self.assertEqual(last_height(last), HEIGHT_LIMIT - 1)
        self.assertLess(HEIGHT_LIMIT, 1 << 32)
        self.assertGreater(HEIGHT_LIMIT + WINDOW_LENGTH, 1 << 32)

    def test_refuses_beyond_the_limits(self):
        for f, bad in ((window, HEIGHT_LIMIT), (first_height, WINDOW_LIMIT), (last_height, WINDOW_LIMIT)):
            with self.subTest(f=f.__name__):
                with self.assertRaises(ValueError):
                    f(bad)


if __name__ == "__main__":
    unittest.main()
