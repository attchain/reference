"""SPEC §2: the constants, the network parameters, and the check of §2.3."""
import dataclasses
import math
import unittest

from attn import params
from attn.errors import Refused
from attn.params import (AMOUNT_LIMIT, HEIGHT_LIMIT, MAX_BLOCK_WEIGHT, MAX_PRICE, PRICE_ONE, SPACE_TARGET,
                         TRANCHE_OFFSETS, WINDOW_LENGTH, WINDOW_LIMIT, Params, cred, price)


def refusal(**change) -> str:
    try:
        Params(**change)
    except Refused as r:
        return r.code
    return "ok"


def refusal_by_names(values: dict) -> str:
    try:
        Params.from_names(values)
    except Refused as r:
        return r.code
    return "ok"


class Constants(unittest.TestCase):
    """§2.1 and §1.4: the constants and limits, as literal values."""

    def test_values(self):
        self.assertEqual(params.PROTOCOL_VERSION, 1)
        self.assertEqual(WINDOW_LENGTH, 10)
        self.assertEqual(params.ATOMS_PER_CRED, 100_000_000)
        self.assertEqual(PRICE_ONE, 1 << 32)
        self.assertEqual(MAX_PRICE, 10**15 << 32)
        self.assertLess(MAX_PRICE, 1 << 82)
        self.assertEqual((params.UNIT_BYTES, params.BASE_UNITS, params.MAX_BODY, params.MAX_UNITS),
                         (256, 4, 8_192, 36))
        self.assertEqual(params.WEIGHT_PER_LEDGER_BYTE, 8)
        self.assertEqual((MAX_BLOCK_WEIGHT, SPACE_TARGET), (4_194_304, 2_097_152))
        self.assertEqual(MAX_BLOCK_WEIGHT // params.WEIGHT_PER_LEDGER_BYTE, 512 * 1024)
        self.assertEqual((AMOUNT_LIMIT, WINDOW_LIMIT, HEIGHT_LIMIT), (1 << 63, 429_496_729, 4_294_967_290))

    def test_tranches(self):
        """Three tranches, issued ever closer to their window; the last at least 2 windows ahead, which the
        range of COLLECT_MATURITY relies on (§2.2)."""
        self.assertEqual(TRANCHE_OFFSETS, (144, 6, 2))
        self.assertEqual(list(TRANCHE_OFFSETS), sorted(set(TRANCHE_OFFSETS), reverse=True))
        self.assertGreaterEqual(TRANCHE_OFFSETS[-1], 2)
        self.assertEqual(params.ALLOWED["collect_maturity"], (0, WINDOW_LENGTH))


class Defaults(unittest.TestCase):
    """§2.2: the values of the table, and what the table says about them."""

    def test_values(self):
        self.assertEqual(Params().names(), {
            "BLOCK_CRED": cred(100), "BLOCK_CRED_MATURITY": 100, "COLLECT_MATURITY": 6,
            "DECAY_HALFLIFE": 2_102_400, "MIN_CHANNEL_FLOOR": price(10**6), "SPACE_FEE_FLOOR": price(25),
            "CHANNEL_FEE": cred(100), "REPLAY_WINDOWS": 1_008, "DUST_LIMIT": 20_000})

    def test_what_the_table_says(self):
        from attn.numbers import cost, units
        p = Params()
        years = p.decay_halflife / (365 * 24 * 60)
        self.assertAlmostEqual(years, 4.0, places=2)                              # about four years
        self.assertAlmostEqual(1 - 0.5 ** (1 / years), 0.16, places=2)             # about 16 % a year
        self.assertEqual(p.replay_windows * WINDOW_LENGTH, 7 * 24 * 60)             # a week of blocks
        self.assertEqual(cost(units(1), p.min_channel_floor), cred(5) // 100)       # 1 byte: 0.05 CRED
        self.assertEqual(cost(units(256), p.min_channel_floor), cred(5) // 100)     # 256 bytes: 0.05 CRED
        self.assertEqual(cost(units(0), p.min_channel_floor), cred(4) // 100)       # no text: 0.04 CRED
        self.assertEqual(cost(500 * 8, p.space_fee_floor), cred(1) // 1000)         # 500 ledger bytes: 0.001
        self.assertEqual(cost(100 * 8, p.space_fee_floor), p.dust_limit)           # 100 ledger bytes: dust
        supply = p.block_cred * p.decay_halflife / math.log(2)
        self.assertAlmostEqual(supply / 1e16, 3.0, places=1)                        # §2.3: about 3 x 10^16

    def test_cannot_be_changed(self):
        with self.assertRaises(dataclasses.FrozenInstanceError):
            Params().block_cred = 0


class Ranges(unittest.TestCase):
    """§2.3 rule 1: exactly the parameters of §2.2, each an integer in its allowed range."""

    def test_edges_hold(self):
        for name, (low, high) in params.ALLOWED.items():
            for value in (low, high):
                change = {name: value}
                if (name, value) == ("decay_halflife", high):
                    change["block_cred"] = 1               # otherwise §2.3 rule 2 refuses it
                if (name, value) == ("block_cred", high):
                    continue                               # in range, but see the next test
                with self.subTest(change=change):
                    self.assertEqual(refusal(**change), "ok")

    def test_the_highest_block_cred_never_passes_the_supply_check(self):
        self.assertEqual(refusal(block_cred=AMOUNT_LIMIT - 1, decay_halflife=1), "params-supply")

    def test_outside_is_refused(self):
        for name, (low, high) in params.ALLOWED.items():
            for value in (low - 1, high + 1):
                with self.subTest(name=name, value=value):
                    self.assertEqual(refusal(**{name: value}), "params-range")

    def test_named_ranges(self):
        self.assertEqual(params.ALLOWED, {
            "block_cred": (1, (1 << 63) - 1), "block_cred_maturity": (0, 4_294_967_289),
            "collect_maturity": (0, 10), "decay_halflife": (1, 4_294_967_289),
            "min_channel_floor": (1 << 32, 10**15 << 32), "space_fee_floor": (1 << 32, 10**15 << 32),
            "channel_fee": (1, (1 << 63) - 1), "replay_windows": (1, 429_496_728),
            "dust_limit": (1, (1 << 63) - 1)})

    def test_non_integers_are_refused(self):
        for bad in (1.0, True, "1", None):
            with self.subTest(bad=bad):
                self.assertEqual(refusal(replay_windows=bad), "params-range")

    def test_names_must_match_the_table(self):
        names = Params().names()
        self.assertEqual(Params.from_names(names), Params())
        self.assertEqual(refusal_by_names({k: v for k, v in names.items() if k != "DUST_LIMIT"}), "params-range")
        self.assertEqual(refusal_by_names({**names, "EXTRA": 1}), "params-range")
        self.assertEqual(refusal_by_names({**names, "WINDOW_LENGTH": 10}), "params-range")

    def test_a_range_is_checked_before_the_supply(self):
        self.assertEqual(refusal(block_cred=AMOUNT_LIMIT - 1), "params-supply")
        self.assertEqual(refusal(block_cred=AMOUNT_LIMIT - 1, dust_limit=0), "params-range")


class Supply(unittest.TestCase):
    """§2.3 rule 2: BLOCK_CRED x (3 x DECAY_HALFLIFE + 2) <= 2^64."""

    def test_boundary(self):
        self.assertEqual(refusal(block_cred=1 << 61, decay_halflife=2), "ok")
        self.assertEqual(refusal(block_cred=(1 << 61) + 1, decay_halflife=2), "params-supply")
        self.assertEqual(refusal(block_cred=(1 << 64) // 5, decay_halflife=1), "ok")
        self.assertEqual(refusal(block_cred=(1 << 64) // 5 + 1, decay_halflife=1), "params-supply")

    def test_the_bound_is_safe(self):
        """For sets on both sides of the limit, the most all CRED could be worth (the sum of a geometric
        series of BLOCK_CRED with ratio 2^(-1/H)) stays below 2^63 whenever the set is accepted. Floating
        point is fine here: this checks the argument of §2.3, not a rule."""
        for h in (1, 2, 3, 1_000, 2_102_400, HEIGHT_LIMIT - 1):
            limit = (1 << 64) // (3 * h + 2)
            for block_cred in (limit, limit + 1):
                worth = block_cred / (1 - 2 ** (-1 / h))
                accepted = refusal(block_cred=block_cred, decay_halflife=h) == "ok"
                with self.subTest(h=h, block_cred=block_cred):
                    self.assertEqual(accepted, block_cred == limit)
                    if accepted:
                        self.assertLess(worth, 2.0 ** 63)


if __name__ == "__main__":
    unittest.main()
