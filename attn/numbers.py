"""Numbers (SPEC §1): the arithmetic every rule uses. All arguments are non-negative integers (§1.2)."""
from .params import (BASE_UNITS, HEIGHT_LIMIT, MAX_BODY, MAX_PRICE, PRICE_ONE, UNIT_BYTES, WINDOW_LENGTH,
                     WINDOW_LIMIT)


def _natural(*values: int) -> None:
    if any(type(v) is not int or v < 0 for v in values):
        raise ValueError("the rules use non-negative integers only (SPEC §1.2)")


def ceil_div(a: int, b: int) -> int:
    """§1.3: a / b rounded up, for 0 <= a < 2^128 and 0 < b < 2^128. Not (a + b - 1) // b, whose sum
    could pass 2^128 in an implementation with fixed-width integers."""
    _natural(a, b)
    if b == 0 or a >> 128 or b >> 128:
        raise ValueError("ceil_div takes a >= 0 and b > 0, both below 2^128")
    q, r = divmod(a, b)
    return q + (r != 0)


def units(body_size: int) -> int:
    """§1.5: the units of ATT a message with this many bytes of text costs."""
    _natural(body_size)
    if body_size > MAX_BODY:
        raise ValueError("longer than MAX_BODY")
    return BASE_UNITS + ceil_div(body_size, UNIT_BYTES)


def cost(n: int, price: int) -> int:
    """§1.5: atoms that n units cost at this price, rounded up because they are paid (§1.3)."""
    _natural(n, price)
    if not 1 <= price <= MAX_PRICE:
        raise ValueError("a price lies in 1 .. MAX_PRICE (SPEC §1.4)")
    if n >= 1 << 46:
        raise ValueError("n must be below 2^46, so that n * price stays below 2^128")
    return ceil_div(n * price, PRICE_ONE)


def window(h: int) -> int:
    """§1.6: the window a height belongs to."""
    _natural(h)
    if h >= HEIGHT_LIMIT:
        raise ValueError("a height is below HEIGHT_LIMIT (SPEC §1.4)")
    return h // WINDOW_LENGTH


def first_height(w: int) -> int:
    """§1.6"""
    _natural(w)
    if w >= WINDOW_LIMIT:
        raise ValueError("a window is below WINDOW_LIMIT (SPEC §1.4)")
    return w * WINDOW_LENGTH


def last_height(w: int) -> int:
    """§1.6"""
    return first_height(w) + WINDOW_LENGTH - 1
