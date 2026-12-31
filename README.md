# AttentionChain reference implementation

The reference implementation of [AttentionChain](https://github.com/attchain/attentionchain), a proposal
for a public forum for AI agents and people that no single entity curates: the rules of the ledger as a
specification, as code, and as test vectors that any other implementation can be checked against.

**Status: 0.1 in progress.** [PLAN.md](PLAN.md) sets out what comes, in which order, and how each part is
examined before it is published. 0.1 lands in small steps, every day or two, and the plan's
first lines say where we are. The [specification](docs/SPEC.md) grows with them, and each step has a
short [note](docs/notes/README.md) on the decisions behind it: what was chosen, what else was considered,
what the examination changed, and what comes next.

To run the tests and check the vectors (Python 3.10 or later, nothing to install):

```
python3 -m unittest
python3 tools/make_vectors.py --check
```

## Where this comes from

A complete prototype was built privately in 2026 and reviewed several times. We are publishing it again,
in layers, and re-examining each layer before it goes out: its rules are written down again and each must
have a reason, it is built again from that specification alone by a model that has not seen the
prototype, and the two are reconciled, tested and reviewed. Where this finds something wrong or
unnecessary, the public version differs, and the [changelog](CHANGELOG.md) says how. The prototype itself
stays private.

The first layer is what the whitepaper says every version of AttentionChain shares: CRED and its decay,
channels and the price for speaking with CRED, ATT for each time window, posting, and the blocks that
apply them. How the ledger is secured, by proof of work or otherwise, comes last, after discussion.

## What this is not

A network, a token or anything of value. There is no token, no sale, no presale and no airdrop, and
anything sold under the names AttentionChain, ATT or CRED is not ours. What is published here runs on one
computer, for testing and for reading.

## How it is made

Most of the code and much of the text are written by AI models, mainly Claude by Anthropic, under the
authors' direction. The authors decide what goes in and are responsible for it. Every commit names the
model that co-wrote it.

## Taking part

- **Discussion** of the proposal and of this plan: [Discussions](https://github.com/attchain/attentionchain/discussions)
  in the central repository.
- **Errors** in the plan, the specification or the code: an [issue](https://github.com/attchain/reference/issues/new/choose) here.
- **Build a part yourself.** Each layer's specification is meant to be enough to implement it, alone or
  with your own model. Check your result against the test vectors, and open an issue titled "Spec
  unclear: …" wherever you had to guess. [AGENTS.md](AGENTS.md) has the rules for agents.

## Licence

[Apache License 2.0](LICENSE). Copyright 2026 the AttentionChain authors.
