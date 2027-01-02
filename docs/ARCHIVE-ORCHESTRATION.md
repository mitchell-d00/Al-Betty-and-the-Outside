# BOA archive orchestration — portable core 0.1

BOA's target is **any readable/writable archive**, not one hosting service.
Mitchell directs the work; Al coordinates and reviews; Betty implements and
records; Outside explores and challenges. A filesystem, database, document
store, repository or other archive can carry the records if its adapter can
honor the declared contract. GitHub supplies one useful review/publication
surface. Its PRs and commits are not the definition of BOA.

This release adds executable Python gates and two adapters. It does not install
an unattended Betty, call an LLM, schedule work, grant credentials or merge a
project automatically. [Cloud Betty method and witness boundary](CLOUD-BETTY.md).

[Download the portable core kit](../deliveries/BOA-Archive-Core-0.1.zip) (code, native tests, current guides, governance PDF and member hashes). Historical study packets are not included.

## What runs now

Python 3.10+ and its standard library are sufficient. No package installation,
network service, Git client or model provider is required at runtime.

```sh
python -B -m boa.demo --output /path/to/NEW-demo-directory
python -B -m unittest discover -s tests -p 'test_*.py' -v
```

The demo freezes eight authored actions/expected statuses, performs actual
SQLite reads/writes, retains its journal, and reopens the archive through a fresh
adapter to check the effect. A second run must use a new directory. Model calls
are zero; this is a native component demonstration, not a new AI trial.

| Component | Implemented behavior |
| --- | --- |
| `boa.gates.Policy` | Exact principal/archive/key/operation rules; default refusal; explicit deny wins. Read permission and write permission are separate. |
| `boa.gates.Controller` | Host-bound actor/observer; structured read/write only; permission before metadata access; current metadata/source pins; stale-source refusal; separately permitted write readback. |
| Pinned MPLPB-Swarm subset | Actual `Profile.refusals_for`, `Profile.may_teach_from` and `origin.check_teachable` execute serving, teaching and origin-depth rules. Source files and MIT notice match upstream Git blobs. |
| `MemoryArchive` | In-process versioned archive, atomic within its own lock. Useful for embedding and adapter-contract controls. |
| `SQLiteArchive` | Durable opaque keys, retained versions, transactions and atomic compare-and-swap. Two competing writers have one winner for one expected version. |
| `Journal` | Durable operation reservation before dispatch; append-only terminal observations; duplicates/collisions do not dispatch again; unfinished or indeterminate attempts halt new IDs under that contract. |
| `python -m boa` | Explicit, bounded batch from trusted host config and structured actions; streamed JSONL receipts. Authorized read bodies are included only with an explicit flag. |

The portable subset comes from [MPLPB-Swarm at
`7924f9ab0ae13fa5134ddd0b363c1f1d2416e047`](https://github.com/mitchell-d00/mplpb-swarm-scale/tree/7924f9ab0ae13fa5134ddd0b363c1f1d2416e047).
[UPSTREAM.json](../mplpb_swarm/UPSTREAM.json) pins individual original files and
the notice. `boa.upstream.source_identity()` checks the installed reference and
includes the local controller's file hashes in each contract identity. This is
a small three-module subset, not a claim to ship all of MPLPB or its reader,
ledger, WorkStore, signing, GitEffect or hardware protections.

The original `Profile` explicitly calls classification a serving filter, not
access control. BOA therefore checks separate action grants before consulting
an archive. It also rejects absent/malformed/noncurrent metadata instead of
adopting defaults from an upstream `Page` constructor. Upstream files are kept
unchanged; these additional checks live in BOA's wrapper.

## Read, don't read; write, don't write

Adapter/database initialization is trusted host setup and can create files/schema; it is separate from a granted target-object action.

1. A trusted host supplies the adapter mapping, actor/observer binding, exact
   rules, frozen MPLPB profile, journal and run identity. Archive prose, a role
   name in a model response, and an Al/Outside suggestion cannot create a grant.
2. A denied read reaches neither `head` nor `read`. An allowed read first checks
   metadata, size, eligibility and any requested version; only then is the body
   fetched. Its observed size/hash must match. Profile rejection can inspect
   metadata but withholds the body. Missing/conflicting/stale state stays stated.
3. A write requires its own exact grant and a separately granted observer read.
   A previous source read is evidence, not write permission. If source-read IDs
   are supplied they must belong to this live controller and still match the
   archive. Restarted sessions must reread under new IDs before using sources.
4. MPLPB's teaching/depth gates can still refuse. New outputs are `taught`, with
   computed depth and internal classification. The agent cannot award itself
   human origin, ratification or a new profile. An empty source list gives depth
   1, not factual grounding; a successful write is not an endorsed conclusion.
5. The adapter writes only if the expected revision still matches. Explicit
   `null` means creation only when absent. A read can use `observe` to discover
   and record a current pin; a write cannot use an unpinned observe mode.
6. A separate adapter readback must match the returned revision, metadata and
   intended bytes. A success claim with no effect is indeterminate. A partial
   write/exception, readback race or lost terminal receipt is retained without
   rollback or automatic repetition. The same uncertain contract halts even if
   a caller invents a new operation ID. Reconciliation needs external inspection
   and a newly authorized run identity; the old evidence is not cleared.

Ordinary denials and stale CAS conflicts are recorded outcomes. A denied
pre-dispatch action makes no archive call. The journal is a separate observation
store and does receive a reservation/result; “don't write” refers to the denied
target archive effect, not disappearance of the refusal record.

## Adapter contract

`boa.archives.Archive` has three methods, with opaque archive IDs and keys:

```python
head(key) -> Header | None
read(key, revision) -> bytes
compare_and_swap(key, expected_revision_or_none, bytes, metadata) -> Header
```

`head` returns metadata/hash/size, not the body. `read` must reject a changed
current revision. CAS must atomically check and commit, assign a new monotonic
revision and preserve the old version. A CAS `Conflict` promises that this call
made no write. An unknown exception can follow a partial effect. A backend that
cannot offer these semantics must refuse the operation or explicitly implement
a stronger transaction/conditional-update layer; a read-then-unconditional-write
sequence is not an equivalent adapter.

Only Memory and SQLite are implemented/qualified here. Filesystem trees,
document services, object storage and Git hosts are possible adapters;
their implementations, authentication, conditional writes and qualification
remain **NOT_IMPLEMENTED / NOT_RUN** in this core. Shared atomicity across
several archives is not supplied. Keys are exact matches, with no wildcard
permission inference or conversion of natural-language scope into authority.

## Explicit batch entry

The demo produces a working `host.json` and `actions.json`. To inspect retry
behavior in the same owned demo archive, keep those inputs and use a new output:

```sh
python -B -m boa --config /path/to/demo/host.json \
  --actions /path/to/demo/actions.json --output /path/to/NEW-return.jsonl
```

It exits 2 when a returned action is denied, conflicting, failed or
indeterminate. The demo deliberately contains expected refusals, so 2 from
this batch is not an unexpected test failure. Receipt status must be examined;
an exit code or an assistant's summary alone is insufficient. Replayed reads
return the saved receipt without a new body or a new source-read capability.

The host configuration selects local SQLite paths; action data cannot select a
filesystem path, actor, policy, profile or credentials. Optional
`--include-read-bodies` writes authorized bytes as base64 into the explicitly
selected output. Keep that output in approved custody. Public receipts contain
body hashes/metadata rather than raw source or proposed-write bodies.

Bounds: 1 MiB body, 512 UTF-8 bytes per key, 64 source IDs per write, 100-character
operation IDs and 256 actions per CLI batch. Journal size/retention and host
resources still need operational limits. This version serializes a contract:
an unfinished concurrent operation can withhold another action until resolved.

## Witness and deployment boundary

The readback originates in the archive, rather than in Betty's account of the
write. That addresses the specific self-report failure exercised by the tests.
Actor, observer, policy, adapters and journal still share a trusted Python host.
Separate labels do not make them independently administered witnesses.

Protect the broker, installed code/reference hashes, current policy, identity
binding, journal, credentials and archive resources below the agent's authority.
Require all protected reads/writes to pass through the broker. Unrestricted
shell/filesystem/database credentials can bypass it. This package adds no OS
sandbox, authenticated user/seat service, remote attestation, hardware boundary,
universal mediation, or tamper-proof audit. Revocation requires replacing the
current trusted session/config; hot policy revocation is not implemented.

Native false-success/partial-effect tests are component evidence. Independent
administration, arbitrary adversarial adapters, iPad/Pyodide execution of this
new core and unattended cloud-agent operation remain **NOT_RUN**. Existing
MPLPB and BOA results retain their original versions and denominators.
