# SEIF Lifecycle v1

**Status:** proposal; non-normative until reviewed and ratified.
**Wire schema:** `seif.lifecycle-cycle.v1`

This contract records a governed path from an interaction to a reusable,
measured context build. It connects existing SEIF operations; it does not add a
new authority system or make raw interaction content reusable.

## Lifecycle

The six stages are:

1. **interaction** — record references to a trace, outcome, and observed gap;
   the cycle record MUST NOT contain raw interaction content.
2. **triage** — turn a gap into one or more bounded candidates.
3. **gate** — a curator agent reviews each candidate. A second reviewer from a
   different model family records an independent result. Human review is
   required only for authority, security, or privacy decisions, and for a
   separately selected audit sample.
4. **build** — build only after required context tests pass. The receipt binds
   the test evidence and produced build digest.
5. **distribution** — publish or share an approved build or fixed asset by
   reference. Distribution never grants authority.
6. **measure** — record coverage, gap rate, test outcomes, promoted assets,
   avoided failures, and the build digest.

The candidate types are `test`, `memory_knowledge`, `capability`, and
`reusable_asset`. Candidates remain inert until their gate is approved.

## Invariants

- Raw traces and outcomes are references for triage only. Their bodies MUST
  NOT be copied into a cycle, memory, common context, or reusable asset.
- Secret and private data MUST NOT enter shared context or catalog assets.
- Every candidate MUST identify its source, creation time, reviewer, and
  SHA-256 content digest. A digest establishes byte equality, not signature or
  provenance.
- Approval requires both curator approval and an independent review from a
  different model family. Consumers MUST verify the two family identifiers are
  distinct; the JSON Schema cannot establish the truth of those identities.
  Missing or conflicting review leaves the candidate pending or rejected; it
  MUST NOT be represented as approved.
- Human review is required when a candidate changes authority, security, or
  privacy policy. A curator cannot grant authority to another agent.
- A build MUST reference passing context-test evidence with zero required
  failures. A failed or missing test blocks the build.
- A distribution reference MUST preserve the source digest and MUST NOT
  silently replace bytes or transfer authority.

## Cycle record

`seif.lifecycle-cycle.v1` is a closed JSON object. Its stage is the latest
completed stage, and its `candidates` carry explicit gate dispositions. The
record is evidence about a cycle, not a signature. Implementations MUST
validate its schema and independently verify every referenced artifact and
digest before relying on it.

Metrics are measurements, not claims of improvement by themselves. A reported
coverage increase MUST use the same question set and denominator for the
compared cycles; otherwise the comparison is `not_comparable`.

## Asset catalog

`seif.lifecycle-catalog.v1` (`spec/core/schemas/seif.lifecycle-catalog.v1.schema.json`)
is a closed JSON object for distributing digest-pinned reusable assets across
workspaces. Every asset MUST be marked `secret_free: true` and carry a SHA-256
digest, and the catalog MUST declare `authority_transfer: false`. `assets[].path`
and `consumers[].consumed_assets[].target_path` are relative POSIX paths scoped
to the catalog and consumer workspace roots respectively (no absolute paths,
drive prefixes, backslashes, control characters, or `.`/`..` segments).

Because JSON Schema cannot express all cross-record rules, consumers MUST also
verify before copying or loading any asset:

- the declared SHA-256 digest matches the asset bytes;
- `target_path` resolves inside the workspace root (reject symlinks escaping
  the root);
- `assets[].id` values are unique;
- every `consumed_assets[].asset_id` exists in `assets` with an identical
  `digest`;
- UTC `date-time` timestamps represent valid calendar dates;
- approval provenance (including independent cross-family review where required)
  is verified via the linked cycle record (`source_cycle_digest` when present)
  outside the catalog schema.

## Compatibility

This proposal is additive. It does not change existing memory, context,
candidate, build, or publication contracts. Runtime routine names and cadence
are implementation concerns and are not defined by this wire contract.
