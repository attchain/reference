"""Parameters (SPEC §2): the constants, and the network parameters with their check."""
from dataclasses import dataclass, fields

from .errors import Refused

# --- §1.4 bounds ---------------------------------------------------------------------------------------
AMOUNT_LIMIT = 1 << 63                  # every amount of CRED is below this, in atoms
COUNT_LIMIT = 1 << 32                   # heights fit in four bytes

# --- §2.1 constants --------------------------------------------------------------------------------------
PROTOCOL_VERSION = 1
WINDOW_LENGTH = 10                      # blocks
ATOMS_PER_CRED = 100_000_000
PRICE_ONE = 1 << 32                     # a price of x atoms is stored as x * PRICE_ONE
MAX_PRICE = 10**15 * PRICE_ONE
UNIT_BYTES = 256
BASE_UNITS = 4
MAX_BODY = 8_192                        # bytes
MAX_UNITS = BASE_UNITS + MAX_BODY // UNIT_BYTES
TRANCHE_OFFSETS = (144, 6, 2)           # windows ahead: day, hour, near term
WEIGHT_PER_LEDGER_BYTE = 8
MAX_BLOCK_WEIGHT = 4_194_304
SPACE_TARGET = 2_097_152

WINDOW_LIMIT = COUNT_LIMIT // WINDOW_LENGTH     # §1.4: every window, or number of windows, is below this
HEIGHT_LIMIT = WINDOW_LIMIT * WINDOW_LENGTH     # §1.4: every height, or number of blocks; every window is whole


def cred(n: int) -> int:
    """Whole CRED to atoms."""
    return n * ATOMS_PER_CRED


def price(atoms: int) -> int:
    """A price of this many atoms per unit, as stored (§1.5)."""
    return atoms * PRICE_ONE


# --- §2.2 network parameters --------------------------------------------------------------------------------

@dataclass(frozen=True)
class Params:
    """A network's parameters. A name not given takes its value from the table of §2.2, and every set is
    checked when it is made (§2.3). `from_names` takes a complete set by the names of the specification."""
    block_cred: int = cred(100)
    block_cred_maturity: int = 100
    collect_maturity: int = 6
    decay_halflife: int = 2_102_400
    min_channel_floor: int = price(10**6)
    space_fee_floor: int = price(25)
    channel_fee: int = cred(100)
    replay_windows: int = 1_008
    dust_limit: int = 20_000

    def __post_init__(self):
        check(self)

    @classmethod
    def from_names(cls, values: dict) -> "Params":
        """A set given by the names of the specification, e.g. {"BLOCK_CRED": ...}; every name is needed."""
        names = [f.name.upper() for f in fields(cls)]
        if set(values) != set(names):
            raise Refused("params-range", "a parameter is missing or unknown")
        return cls(**{name.lower(): values[name] for name in names})

    def names(self) -> dict:
        """The set by the names of the specification, in the order of the table."""
        return {f.name.upper(): getattr(self, f.name) for f in fields(self)}


# §2.2 "Allowed", in the order of the table: the range each parameter must lie in, inclusive.
ALLOWED = {
    "block_cred": (1, AMOUNT_LIMIT - 1),
    "block_cred_maturity": (0, HEIGHT_LIMIT - 1),
    "collect_maturity": (0, (TRANCHE_OFFSETS[-1] - 1) * WINDOW_LENGTH),    # = WINDOW_LENGTH, see §2.2
    "decay_halflife": (1, HEIGHT_LIMIT - 1),
    "min_channel_floor": (PRICE_ONE, MAX_PRICE),
    "space_fee_floor": (PRICE_ONE, MAX_PRICE),
    "channel_fee": (1, AMOUNT_LIMIT - 1),
    "replay_windows": (1, WINDOW_LIMIT - 1),
    "dust_limit": (1, AMOUNT_LIMIT - 1),
}


def check(p: Params) -> None:
    """§2.3: refuse a set of network parameters that breaks a rule; the first broken rule gives the code."""
    for f in fields(p):
        value = getattr(p, f.name)
        low, high = ALLOWED[f.name]
        if type(value) is not int or not low <= value <= high:      # bool and float are refused too
            raise Refused("params-range", f.name.upper())
    if p.block_cred * (3 * p.decay_halflife + 2) > 1 << 64:
        raise Refused("params-supply", "the value of all CRED could reach 2^63 atoms")
