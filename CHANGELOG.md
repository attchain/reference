# Changelog

Each release says what it adds and how it differs from the private prototype it is rebuilt from, and why.

## Unreleased

Release 0.1, in nine steps ([plan](PLAN.md)). Landed: step 1.

### Step 1: numbers and parameters

- The [specification](docs/SPEC.md) begins. §1 covers numbers: integers only, rounding, bounds, how CRED,
  ATT and prices are counted, time, and the codes for refusals. §2 covers parameters: the constants, the
  network parameters, and the check a set of network parameters must pass.
- Code in `attn/numbers.py`, `attn/params.py` and `attn/errors.py`, tests in `tests/`, and test vectors
  in `vectors/numbers.json` and `vectors/params.json`, written by `tools/make_vectors.py`.

How it differs from the prototype, and why:

- **Names follow the whitepaper:** windows rather than epochs, decay rather than demurrage, the fee for
  space rather than the byte fee.
- **No negative numbers in the rules.** The prototype divided a negative number in one place, the price
  step, and languages round that differently. The public rules will state the two cases instead (step
  3), with the same results.
- **The bound on all CRED in existence now holds for every half-life.** The prototype's check (new CRED
  per block × half-life ≤ 2.4 × 10¹⁶) rested on an approximation that fails for very short half-lives: at
  a half-life of one block it let CRED be worth a third more than the bound it was meant to keep. The
  check is now `BLOCK_CRED × (3 × DECAY_HALFLIFE + 2) ≤ 2⁶⁴`, and the bound it keeps is 2⁶³ atoms, the
  range of a signed 64-bit integer, instead of a margin of 2⁵⁵ that had no stated need.
- **How long the ledger remembers a posted message is counted in windows,** so it needs no separate check
  that it is at least one window.
- **Each block must create some CRED**, at least one atom; the prototype allowed none. Every block
  creates CRED (whitepaper §3).
- **Heights, windows and every count of blocks or windows have upper bounds,** so that a height fits in
  four bytes and the last window is whole: heights and counts of blocks stay below 4,294,967,290, just
  short of 2³², and windows below 429,496,729. The prototype's check of parameters bounded none of the counts.
- **Rounding up no longer needs more than 128 bits.** The prototype computed it as `(a + b − 1) / b`,
  whose sum can pass 2¹²⁸ for large inputs.
- **Price floors are at least one atom**, so that no bounded step of a price can round to nothing; the
  prototype allowed any positive price, down to 2⁻³² atom. **Creating a channel always costs something**;
  the prototype allowed a fee of zero, against the reason for the fee.
- **A refused set of parameters gives a code**, so that the vectors can check why it is refused.
- **Values that are judgements are marked as such** in the tables: they are the numbers most open to
  argument.
- **Left out of 0.1, because nothing in 0.1 uses them:** invitations (0.5), the keys that sign blocks
  (0.3), difficulty and merged mining (the open question of how the ledger is secured), changing
  parameters on a running network by signalling, the block interval and the rules on clocks (0.1 does not
  check how often blocks come), and a limit on references in a message's text, which is a rule for
  clients and not for the ledger.
- **Moved to step 8:** the check that the smallest block can pay its own fee for space, which depends on
  the format of a block. It will also check that what is left is not below `DUST_LIMIT`, which the
  prototype's check of parameters did not.

The rebuild from the specification alone, by a model that had not seen the prototype, matched the vectors
in 122 of 124 checks. The two that failed, and its list of places where it had to guess, led to the
changes on heights, rounding up, price floors and the channel fee, and to clearer wording in §1.3, §1.4
and §2.3.

The review by a model that wrote neither version found no disagreement between the rules, the code and
the vectors, but a false figure in the specification (a message with no text costs 0.04 CRED at the
lowest floor, not 0.05), a test that could not fail, a check of the vectors that would have missed
changed line endings, counts that could exceed any height, and reasons that were missing or weak. All are
fixed, and the proof in §2.3 is now written out in full.

## 0.0.0, December 2026: the outline

- The README, the [plan](PLAN.md), [AGENTS.md](AGENTS.md), how to contribute, and the licence. No code.
