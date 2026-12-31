# Changelog

Each release says what it adds and how it differs from the private prototype it is rebuilt from. The
[notes](docs/notes/README.md) give the reasons.

## Unreleased

Release 0.1, in nine steps ([plan](PLAN.md)). Landed: step 1.

### Step 1: numbers and parameters ([note](docs/notes/0.1-step-1.md))

- [Specification](docs/SPEC.md) §1, numbers, and §2, parameters; code in `attn/`, tests in `tests/`, and
  vectors in `vectors/numbers.json` and `vectors/params.json`.
- Differs from the prototype: names follow the whitepaper; no negative numbers; the bound on all CRED
  holds for every half-life (the prototype's did not for very short ones) and is 2⁶³ instead of 2⁵⁵;
  heights and counts are bounded; price floors, the fee for a channel and each block's new CRED are at
  least one atom; rounding up stays within 128 bits; parameters that nothing in 0.1 uses are left out.

## 0.0.0, December 2026: the outline

- The README, the [plan](PLAN.md), [AGENTS.md](AGENTS.md), how to contribute, and the licence. No code.
