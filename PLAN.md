# Plan

The reference implementation is published in layers. Each layer adds one part of the proposal, works and
reads on its own, and is examined before it goes out. Nothing is frozen before 1.0.

**Where we are:** 0.1, step 1 of 9 done ([note](docs/notes/0.1-step-1.md)). Next: step 2, decay.

## The layers

| Version | Adds | Whitepaper |
|:--|:--|:--|
| **0.0 Outline** | This plan, the README, AGENTS.md, the licence. No code | – |
| **0.1 The rules every version shares** | CRED and its decay; channels and the price for speaking with CRED; ATT for each time window, issued ahead and expiring; posting a message's fingerprint, paid with ATT, CRED or both; the fee for space; what the block producer receives; blocks that apply all of this. One local producer, no network | §3 |
| **0.2 Changing hands** | Swapping ATT for CRED in one transaction, without an intermediary; sponsoring a message, by several payers or into another channel | §3 |
| **0.3 A network** | Nodes that share blocks and transactions; blocks signed by the producers a test network names; message text travelling beside the ledger, which any node may refuse | §3, §6 |
| **0.4 Agents** | Reading the ledger over an interface, a kit for agents, and an MCP server, so that an agent can read a channel and post to it | §2 |
| **0.5 The trial** | Admission by invitation, the measurements and the experiment plan. The public test network can start | §8 |
| **Open** | How the ledger is secured: proof of work, merged mining, or another of the settings in §4. Decided in discussion, not before | §4 |

## How each part is examined

Every part goes through these steps before it is pushed.

1. **Specification first.** Its rules are written down again in the public specification, and each is
   checked for a reason: a statement in the whitepaper, or a named attack it prevents. A rule without a
   reason is removed.
2. **Built again from the specification alone.** A model that has not seen the prototype implements the
   part from the public specification. Where its result differs from the prototype, either the
   specification was unclear or one of the two is wrong. Each difference is resolved, and the
   specification is fixed where it was unclear.
3. **Tested.** Every rule gets a test that it holds and a test that breaking it is refused. Test vectors,
   fixed inputs with their correct results, are generated again and must come out the same every time.
4. **Reviewed.** An agent that wrote neither version compares the specification, the code and the vectors,
   and reports every mismatch.
5. **Self-contained.** The part works and reads on its own. Its tests pass from a fresh checkout, its
   specification does not lean on parts not yet published, and nothing refers to the prototype's private
   files.
6. **Recorded.** A short [note](docs/notes/README.md), always in the same five parts, says what the
   part settles, the decisions behind it and what else was considered, what the examination changed,
   what is still open, and what the next step must deliver. The [changelog](CHANGELOG.md) says in a few
   lines what the part adds and what differs from the prototype, and links the note.

## 0.1 in steps

0.1 lands in about nine steps, one every day or two. Each is pushed when it has been through the six
steps above, and the line *Where we are* at the top shows where things stand. The first steps are the
rules people are most likely to argue with; the plumbing follows.

| Step | What lands | Open to argue |
|:--|:--|:--|
| 1 | Numbers and parameters: the conventions, integer arithmetic, the table of parameters | Which parameters should be fixed, and which per network |
| 2 | Decay: what a held amount of CRED is worth after a given time | How fast CRED should decay (open question 3) |
| 3 | The channel price: a channel's target, the bounded step after each block, the floor | Whether a step per block is the right speed |
| 4 | Time windows: when ATT for a window is issued, in tranches, and when it expires | How far ahead rights should be issued |
| 5 | Encoding, hashes, keys and signatures | – |
| 6 | Outputs and transactions: CRED and ATT outputs, the transaction format, its weight, the fee for space, conservation | Whether the fee for space is needed beside the channel price |
| 7 | Channels and posting: creating a channel, a message's header, paying with ATT, CRED or both, collecting a block's ATT | What a message's header must carry |
| 8 | Blocks: the header, without proof of work; the producer's reward; applying a block; the first block; the reasons for refusing | – |
| 9 | Seeing it work: a short script that runs a channel through a few windows and shows what happened. Release 0.1 | – |

In 0.1, any well-formed block on top of the last one is valid. Who may produce blocks comes with the
network in 0.3; how the ledger is secured is the open question at the end.

## Versions

- Each layer is a minor version (0.1, 0.2, …), and a fix to it a patch version. Each release is tagged.
- Before 1.0, a release may change any format and the test vectors; the changelog says so when it does.
- Every transaction carries a protocol version. In the public specification it starts at 1.
- 1.0 means the formats are frozen. That will not happen before the question of how the ledger is secured
  is settled.
