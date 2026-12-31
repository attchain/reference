"""Write the test vectors in vectors/ from the code, or check that the files match it.

    python3 tools/make_vectors.py            write the files
    python3 tools/make_vectors.py --check    exit 1 if a file differs from what the code gives

Every integer in the vectors is a decimal string (digits only: no sign, no spaces, no leading zeros), because
many JSON parsers keep only 53 bits of a number.
The output depends on nothing but the code: no dates, no machine, no randomness.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from attn import numbers, params                                    # noqa: E402
from attn.errors import Refused                                     # noqa: E402
from attn.params import AMOUNT_LIMIT, HEIGHT_LIMIT, MAX_PRICE, PRICE_ONE, Params   # noqa: E402


def s(n: int) -> str:
    return str(n)


def numbers_vectors() -> dict:
    ceil_cases = [(0, 1), (1, 1), (7, 2), (8, 2), (9, 2), (1, 3), (255, 256), (256, 256), (257, 256),
                  ((1 << 128) - 1, 1 << 32), ((1 << 128) - 1, (1 << 128) - 1), (1 << 127, 3)]
    unit_cases = [0, 1, 255, 256, 257, 512, 513, 8_191, 8_192]
    cost_cases = [(0, 1), (1, 1), (1, PRICE_ONE - 1), (1, PRICE_ONE), (1, PRICE_ONE + 1), (5, 10**6 * PRICE_ONE),
                  (3, PRICE_ONE // 3), (800, 25 * PRICE_ONE), ((1 << 46) - 1, MAX_PRICE), (7, 3 * PRICE_ONE + 1)]
    heights = [0, 1, 9, 10, 11, 19, 20, 1_439, 1_440, HEIGHT_LIMIT - 1]
    return {
        "about": "SPEC §1: ceil_div (§1.3), units and cost (§1.5), windows (§1.6). Integers are decimal strings "
                 "(digits only, no leading zeros).",
        "ceil_div": [{"a": s(a), "b": s(b), "result": s(numbers.ceil_div(a, b))} for a, b in ceil_cases],
        "units": [{"body_size": s(b), "result": s(numbers.units(b))} for b in unit_cases],
        "cost": [{"n": s(n), "price": s(p), "result": s(numbers.cost(n, p))} for n, p in cost_cases],
        "windows": [{"height": s(h), "window": s(numbers.window(h)),
                     "first_height": s(numbers.first_height(numbers.window(h))),
                     "last_height": s(numbers.last_height(numbers.window(h)))} for h in heights],
    }


def outcome(values: dict) -> str:
    try:
        Params.from_names(values)
    except Refused as r:
        return r.code
    return "ok"


def params_vectors() -> dict:
    default = Params().names()
    cases = [("the values of §2.2", {}, [])]
    for name, (low, high) in params.ALLOWED.items():
        name = name.upper()
        cases.append((f"{name} at its lowest", {name: low}, []))
        if name in ("BLOCK_CRED", "DECAY_HALFLIFE"):
            cases.append((f"{name} at its highest: in range, but refused by the supply check", {name: high}, []))
        else:
            cases.append((f"{name} at its highest", {name: high}, []))
        if low > 0:
            cases.append((f"{name} below its range", {name: low - 1}, []))
        cases.append((f"{name} above its range", {name: high + 1}, []))
    cases += [
        ("the highest DECAY_HALFLIFE with BLOCK_CRED of one atom", {"DECAY_HALFLIFE": HEIGHT_LIMIT - 1, "BLOCK_CRED": 1}, []),
        ("supply exactly at the limit: 2^61 x (3 x 2 + 2) = 2^64", {"BLOCK_CRED": 1 << 61, "DECAY_HALFLIFE": 2}, []),
        ("supply one atom per block over the limit", {"BLOCK_CRED": (1 << 61) + 1, "DECAY_HALFLIFE": 2}, []),
        ("supply at the limit with a half-life of one block: 2^64 / 5, rounded down",
         {"BLOCK_CRED": (1 << 64) // 5, "DECAY_HALFLIFE": 1}, []),
        ("supply over the limit with a half-life of one block", {"BLOCK_CRED": (1 << 64) // 5 + 1, "DECAY_HALFLIFE": 1}, []),
        ("a range is checked before the supply", {"BLOCK_CRED": AMOUNT_LIMIT - 1, "DUST_LIMIT": 0}, []),
        ("a missing parameter", {}, ["DUST_LIMIT"]),
        ("an unknown parameter", {"EXTRA": 1}, []),
        ("a constant is not a network parameter", {"WINDOW_LENGTH": 10}, []),
    ]
    out = []
    for about, change, remove in cases:
        values = {**{k: v for k, v in default.items() if k not in remove}, **change}
        out.append({"about": about, "set": {k: s(v) for k, v in change.items()}, "remove": remove,
                    "result": outcome(values)})
    constants = {name: s(getattr(params, name)) for name in (
        "PROTOCOL_VERSION", "WINDOW_LENGTH", "ATOMS_PER_CRED", "PRICE_ONE", "MAX_PRICE", "UNIT_BYTES",
        "BASE_UNITS", "MAX_BODY", "MAX_UNITS", "WEIGHT_PER_LEDGER_BYTE", "MAX_BLOCK_WEIGHT", "SPACE_TARGET",
        "WINDOW_LIMIT", "HEIGHT_LIMIT")}
    constants["TRANCHE_OFFSETS"] = [s(n) for n in params.TRANCHE_OFFSETS]
    return {
        "about": "SPEC §2: the constants, the default network parameters, and sets that are accepted or refused "
                 "(§2.3). Each case starts from the default set, takes out the names in `remove`, then gives the "
                 "names in `set` their values. Amounts are in atoms; prices are as stored, multiplied by "
                 "PRICE_ONE = 2^32. Integers are decimal strings (digits only, no leading zeros), so a value "
                 "that is not an integer cannot be written here; implementations test that with their own input "
                 "format. The cases test the two checks of §2.3; step 8 adds a third, under which some cases "
                 "accepted here will be refused.",
        "constants": constants,
        "default": {k: s(v) for k, v in default.items()},
        "cases": out,
    }


FILES = {"numbers.json": numbers_vectors, "params.json": params_vectors}


def render(make) -> str:
    return json.dumps(make(), indent=1, ensure_ascii=False) + "\n"


def main(argv: list[str]) -> int:
    check = argv[1:] == ["--check"]
    if argv[1:] not in ([], ["--check"]):
        print(__doc__)
        return 2
    differ = []
    for name, make in FILES.items():
        path = ROOT / "vectors" / name
        data = render(make).encode("utf-8")          # bytes: no newline translation on any system
        if check:
            if not path.exists() or path.read_bytes() != data:
                differ.append(name)
        else:
            path.write_bytes(data)
    if differ:
        print("differ from the code:", ", ".join(differ))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
