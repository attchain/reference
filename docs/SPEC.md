# AttentionChain specification

*Protocol version 1 · draft for release 0.1 · nothing is frozen before 1.0*

This document states the rules of AttentionChain precisely enough for two independent implementations to
agree on every block. It grows one step at a time, as the [plan](../PLAN.md) sets out; what is still to
come is listed at the end. Where it disagrees with the code or the test vectors, this document governs,
and the disagreement is a bug to report.

Every rule is followed by its reason: a statement in the [whitepaper][wp], or the attack or failure it
prevents. A rule without a reason does not belong here. The reasons use the whitepaper's words (channel,
tranche, output, weight, a message's fingerprint); the steps that use them define them.

[wp]: https://github.com/attchain/attentionchain/blob/cf9654031a529cabe1c2e2c1a43583a5e864968f/WHITEPAPER.md

## 1. Numbers

### 1.1 Words

MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119 and RFC 8174, and only when in capitals. A range
`x … y` includes both ends.

### 1.2 Integers only

Every quantity in the rules is a non-negative integer. There is no floating point and there are no
negative numbers: where a rule needs a difference, it states the two cases so that nothing becomes
negative.

*Why.* Implementations must agree on every block to the last atom. Floating point can round differently
on different machines, and languages disagree on how a negative number is divided (Python rounds down, C
and Rust toward zero).

### 1.3 Division and rounding

For `0 ≤ a < 2¹²⁸` and `0 < b < 2¹²⁸`, `a / b` is division rounded down, and `ceil_div(a, b)` is division
rounded up: `a / b`, plus one if `b` does not divide `a`. (It is not computed as `(a + b − 1) / b`, whose
sum could pass 2¹²⁸.)

Where an amount of CRED is rounded, it is rounded against whoever holds, pays or receives it: what is
paid is rounded up, what is kept or received is rounded down.

*Why.* Otherwise one payment split into many small ones would gain the rounding each time, and rounding
would create CRED that no block created.

### 1.4 Bounds

| Quantity | Bound |
|:--|:--|
| An amount of CRED, in atoms | below 2⁶³ |
| A window, or a number of windows | below `WINDOW_LIMIT` = 2³² / `WINDOW_LENGTH` = 429,496,729 |
| A height, or a number of blocks | below `HEIGHT_LIMIT` = `WINDOW_LIMIT × WINDOW_LENGTH` = 4,294,967,290 |
| A price (§1.5) | 1 … `MAX_PRICE`, which is below 2⁸² |
| Any intermediate result | below 2¹²⁸ |

Implementations MUST compute exactly, with unsigned integers of at least 128 bits where a product needs
them. A formula whose intermediate result could come near 2¹²⁸ states the bound on its inputs. A height
plus a number of blocks, or a window plus a number of windows, is an intermediate result, not a height or
a window. Each function in §1 is defined only for the inputs stated with it, and the rules that use it
keep within them.

*Why.* Languages differ when a number grows too large for its type: some wrap around, some fail, some
never overflow. Bounds that every formula keeps make the result the same everywhere. Amounts stay below
2⁶³ so that languages and databases with signed 64-bit integers (Java's `long`, Go's `int64`, SQL's
`BIGINT`) can hold any amount, and the value of all CRED in existence; §2.3 shows why they stay there.
Heights stay below 2³², about 8,000 years at a block a minute, so that they fit in four bytes, and stop a
little short of it so that every window is whole.

### 1.5 CRED, ATT and prices

**CRED** is counted in atoms: one CRED is `ATOMS_PER_CRED` = 100,000,000 atoms.

*Why.* Prices, fees and decay need amounts much smaller than one CRED.

**ATT** is counted in units. A message whose text is `b` bytes long costs

```
units(b) = BASE_UNITS + ceil_div(b, UNIT_BYTES)        for 0 ≤ b ≤ MAX_BODY
```

which is 4 units for no text, 5 for 1 to 256 bytes, and `MAX_UNITS` = 36 for the longest text.

*Why.* An ATT is the right to say a fixed amount (whitepaper §3), so a longer message costs more. Every
message costs at least `BASE_UNITS`, however short, because each one takes a place in the ledger and a
reader's attention.

**A price** is a number of atoms per unit of ATT, or per unit of weight for the fee for space, with 32
binary places after the point: a price of `x` atoms is stored as `x × PRICE_ONE`, with `PRICE_ONE` = 2³².
Paying for `n` units at the price `p` costs

```
cost(n, p) = ceil_div(n × p, PRICE_ONE)        in atoms, for n < 2⁴⁶ and 1 ≤ p ≤ MAX_PRICE
```

so that `n × p` stays below 2¹²⁸. It is rounded up because it is paid (§1.3). A cost can be larger than
any amount of CRED that can exist (§1.4); the rule that uses it then refuses the payment before anything
is stored as an amount.

*Why.* Prices move by a bounded fraction after each block (step 3). In whole atoms, a price of 7 atoms
could not move by an eighth, and low prices would be stuck. With 32 binary places a price can move by
less than a billionth of an atom.

### 1.6 Time

Time is counted in blocks. The height `h` of a block is the number of blocks before it, so the first block
has height 0. Blocks are grouped into windows of `WINDOW_LENGTH` blocks:

```
window(h)       = h / WINDOW_LENGTH                for h < HEIGHT_LIMIT
first_height(w) = w × WINDOW_LENGTH                for w < WINDOW_LIMIT
last_height(w)  = (w + 1) × WINDOW_LENGTH − 1      for w < WINDOW_LIMIT
```

*Why.* The only clock that all nodes share is the ledger's own height; the clocks of machines differ and
can be set. This document assumes about one block a minute, so a window is about ten minutes, but release
0.1 does not check how often blocks come.

### 1.7 Refusals

A transaction, a block or a set of network parameters that breaks a rule is refused. Each refusal has a
short code, such as `params-range`. The codes are not part of consensus, but implementations SHOULD use
them. Where several rules are broken, the first in the order this document states them gives the code.

*Why.* Implementations can then compare not only whether something is refused but why, and the test
vectors check both.

## 2. Parameters

The concepts are shared by every version of AttentionChain; their parameters are a matter of
implementation (whitepaper §3). This specification has two kinds.

- **Constants** are the same on every network. They fix formats and the bounds the arithmetic relies on
  (§1.4). Changing one makes a new protocol version.
- **Network parameters** are chosen by each network when it starts, and a test network may choose other
  values. They are the economic numbers, and those that depend on how final a network's blocks are.
  Release 0.1 has one network, with the values below and no way to change them later.

The column *Steps* names the steps of the [plan](../PLAN.md) whose rules use the parameter. Where a value
is a judgement rather than something that follows from a reason, the table says so: those are the numbers
most open to argument.

### 2.1 Constants

| Name | Value | Steps | What it is, and why this value |
|:--|:--|:--|:--|
| `PROTOCOL_VERSION` | 1 | 6 | Carried by every transaction, so that a later version can change a format without old nodes misreading it |
| `WINDOW_LENGTH` | 10 blocks | 1, 4 | ATT belongs to one window and expires when it ends (whitepaper §3). About ten minutes: short enough that speech cannot be saved for a decisive moment, long enough to pass a right on and still use it. A judgement |
| `ATOMS_PER_CRED` | 100,000,000 | 1 | §1.5. As many as Bitcoin has per coin |
| `PRICE_ONE` | 2³² | 1 | §1.5 |
| `MAX_PRICE` | 10¹⁵ × `PRICE_ONE` | 1, 3, 6 | The highest price, ten million CRED per unit. A bound for the arithmetic (§1.4), not a policy: no channel would still be used anywhere near it |
| `UNIT_BYTES` | 256 bytes | 1, 7 | Text bought by one unit beyond the base (§1.5). A judgement: fine enough that a short message does not pay for a long one |
| `BASE_UNITS` | 4 | 1, 7 | Units every message costs (§1.5). A judgement: a message's place in the ledger costs about as much as a kilobyte of its text |
| `MAX_BODY` | 8,192 bytes | 1, 7 | The longest text a message may have. It bounds what a node fetches to check one message against its fingerprint. About 1,200 words. A judgement |
| `MAX_UNITS` | 36 | 1, 3, 7 | `BASE_UNITS + MAX_BODY / UNIT_BYTES`: the units of the longest message |
| `TRANCHE_OFFSETS` | 144, 6, 2 windows | 1, 4 | How many windows ahead each of a window's three tranches of ATT is issued: about a day, an hour and twenty minutes. "From about a day to minutes before it opens" (whitepaper §3), so that those who plan can obtain rights early and those who react to news can still obtain them. The last is at least 2, so that ATT can be collected before its window opens (`COLLECT_MATURITY`) |
| `WEIGHT_PER_LEDGER_BYTE` | 8 | 6 | Weight of a byte the ledger keeps. A message's text weighs 1 per byte: it travels beside the ledger, and a node may drop it after checking it, but every node must keep the ledger for good. The factor 8 is a judgement |
| `MAX_BLOCK_WEIGHT` | 4,194,304 | 6, 8 | The heaviest block: 512 KiB of ledger bytes. It bounds what every node must check and keep per block. A judgement, for a block a minute |
| `SPACE_TARGET` | 2,097,152 | 6 | Half of `MAX_BLOCK_WEIGHT`. The fee for space rises after a heavier block and falls after a lighter one, so blocks have room for a burst |

### 2.2 Network parameters

Amounts are in atoms. Prices are in atoms per unit here, and are stored multiplied by `PRICE_ONE` (§1.5).

| Name | Value | Allowed | Steps | What it is, and why this value |
|:--|:--|:--|:--|:--|
| `BLOCK_CRED` | 100 CRED | 1 … 2⁶³ − 1 | 1, 8 | New CRED each block creates for its producer. Fixed per block, so more effort cannot create more, and never none: every block creates CRED (whitepaper §3). The scale is arbitrary; what matters is its ratio to prices and fees |
| `BLOCK_CRED_MATURITY` | 100 blocks | 0 … `HEIGHT_LIMIT` − 1 | 8 | That CRED can be spent from the block this many blocks later. A recent block can be replaced by another; the CRED it created then never existed, and every payment made from it would vanish too. A network whose blocks are final once made can use 0. 100 is a judgement, as in Bitcoin |
| `COLLECT_MATURITY` | 6 blocks | 0 … `WINDOW_LENGTH` | 7 | A block's producer may collect the block's ATT from the block this many blocks later, for the same reason. ATT cannot wait as long as CRED, because it expires: the last tranche of a window's ATT is issued in a block 2 windows ahead (`TRANCHE_OFFSETS`), and a wait of at most one window lets it be collected, and passed on or sold, before its window opens. 6 is a judgement, as Bitcoin users wait six blocks |
| `DECAY_HALFLIFE` | 2,102,400 blocks | 1 … `HEIGHT_LIMIT` − 1 | 1, 2 | Blocks over which a held amount of CRED loses half its value. About four years, so a holder loses about 16 % a year: "over years rather than months" (whitepaper §3). How fast is open question 3 of the whitepaper |
| `MIN_CHANNEL_FLOOR` | 0.01 CRED per unit | 1 atom … `MAX_PRICE` | 3, 7 | The lowest floor a channel may set for its price. At a price of zero anyone could fill a channel for nothing, and the price could never rise, since each step is a fraction of it. At least one atom, because a single unit is charged at least an atom anyway (§1.3), and so that the steps of step 3 cannot round to nothing. A message with 1 to 256 bytes of text then costs at least 0.05 CRED, one with no text 0.04. The value is a judgement |
| `SPACE_FEE_FLOOR` | 25 atoms per unit of weight | 1 atom … `MAX_PRICE` | 6, 8 | The lowest fee for space, for the same reasons. A transaction posting a short message, about 500 ledger bytes, then pays about 0.001 CRED for its space. A judgement |
| `CHANNEL_FEE` | 100 CRED | 1 … 2⁶³ − 1 | 7 | Burned to create a channel. Every channel adds ATT to every block and state that every node keeps, so channels cannot be created by the thousand for nothing. One block's new CRED, a judgement |
| `REPLAY_WINDOWS` | 1,008 windows | 1 … `WINDOW_LIMIT` − 1 | 7 | How long the ledger remembers that a message was posted. Its author signs it, so without this memory anyone could post it again and make its author seem to repeat it. A message names the last window in which it may be posted, which must fall within this memory, so the memory stays bounded. About a week, a judgement |
| `DUST_LIMIT` | 20,000 atoms | 1 … 2⁶³ − 1 | 6, 8 | The smallest CRED a new ledger output may hold. An output worth less than the fee to spend it would never be spent, and every node would keep it forever. About what spending one output, about 100 ledger bytes, costs at `SPACE_FEE_FLOOR`. Decay later shrinks every output below it; what becomes of those is a rule of step 6 |

As stored, `MIN_CHANNEL_FLOOR` is 10⁶ × `PRICE_ONE` and `SPACE_FEE_FLOOR` is 25 × `PRICE_ONE`, and each
may lie in `PRICE_ONE … MAX_PRICE`.

### 2.3 Checking a set of network parameters

A set of network parameters is refused:

1. `params-range` if it does not have exactly the parameters of the table in §2.2 (a constant is not a
   network parameter), or if a parameter is not an integer or lies outside its allowed range;
2. `params-supply` if `BLOCK_CRED × (3 × DECAY_HALFLIFE + 2) > 2⁶⁴`.

*Why the second.* Each block creates `BLOCK_CRED`, and nothing else creates CRED (whitepaper §3). Decay
(step 2) MUST leave an amount `a` worth at most `a × 2^(−d / H)` after `d` blocks, with
`H = DECAY_HALFLIFE`, where an amount's worth is its value after decay. However the CRED a block created
`d` blocks ago has been passed on since, it is then worth at most `BLOCK_CRED × 2^(−d / H)`, and all CRED
in existence is worth less than

```
BLOCK_CRED × Σ 2^(−d / H) over d ≥ 0  =  BLOCK_CRED / (1 − 2^(−1 / H))
                                     <  BLOCK_CRED × (H / ln 2 + 1)        since eˣ > 1 + x
                                     <  BLOCK_CRED × (3 × H + 2) / 2       since 1 / ln 2 < 1.5
                                     ≤  2⁶³                                by the check
```

Every amount the ledger stores is made from CRED that exists when it is made, so it is below 2⁶³ too
(§1.4). With the values above, all CRED in existence is worth at most about 3 × 10¹⁶ atoms, or
3 × 10⁸ CRED.

Step 8 adds a third check, which depends on the format of a block: that the smallest possible block can
pay its own fee for space at `SPACE_FEE_FLOOR` and keep what is left in an output of at least
`DUST_LIMIT`.

### 2.4 Open

- Which parameters should be constants, and which network parameters. `WINDOW_LENGTH`,
  `TRANCHE_OFFSETS` and `MAX_BLOCK_WEIGHT` assume a block about every minute; a ledger with faster blocks
  (whitepaper §4) would need other values.
- How fast CRED should decay (whitepaper, open question 3).
- The values marked as judgements above.

## Still to come

The [plan](../PLAN.md) lists the steps of release 0.1. Step 2 adds decay; step 3 the channel price; step 4
time windows and the issuing of ATT; step 5 encoding, hashes, keys and signatures; step 6 outputs,
transactions and the fee for space; step 7 channels and posting; step 8 blocks.
