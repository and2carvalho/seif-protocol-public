# Protocol Baseline Candidate Reference

This document identifies the owner-accepted baseline from which Protocol v0.1
normative content is derived.

---

## Accepted Baseline

```
protocol_baseline_id:  PBC-P2-2026-08-24
gate_status:           P2_INTEROPERABILITY_BASELINE_COMPLETE
owner_accepted:        and2carvalho, 2026-08-24
acceptance_record:     .seif/modules/decisions/decision-2026-08-24-decision-2026-08-24-p2-protocol-baseline-candidate.seif
                       amendment: amend-pbc-003-owner-acceptance
decision_hash:         e03a0b14f2f10dd6dc156b5b65717340c2b5c2733bb0d231010df90a5d362e6e
```

The decision artifact in the seif-labs governance store is the authoritative
source. This document is a pointer, not a copy.

---

## Governing Amendments (in order)

| Amendment ID | Summary |
|-------------|---------|
| amend-pbc-001-immutable-rebind | Full PBC rebind with immutable Git SHAs, corpus manifest SHA, corrected PSRs, surface classification, version domains, attestations |
| amend-pbc-002-schema-sha-correction | Corrected seif-schema commit SHA (dfb not dbf) |
| amend-a4-attestation-conformant | A4 attestation corrected to CONFORMANT per durable Evidence ev_0be8e1855828c04b |
| amend-pbc-003-owner-acceptance | Owner acceptance; P2_INTEROPERABILITY_BASELINE_COMPLETE declared |

---

## Bootstrap Cycle

```
cycle_id:         c25-protocol-bootstrap
workspace:        seif-labs (ws_14a4eb99077445a2)
parent_cycle:     c24-p2-interoperability-baseline (SEALED 2026-08-24T03:54:02Z)
continuation_seed: SEED-s34-2026-08-24
```

This repository was created in a separate bootstrap session explicitly
authorized by amend-pbc-003 action item 5:

> Create seif-protocol repository in a SEPARATE bootstrap cycle + new agent session.

---

## Relationship to seif-labs Workspace

```
seif-labs workspace_id:    ws_14a4eb99077445a2
seif-protocol workspace_id: ws_952801c48bbf7fd9
```

The seif-protocol workspace is an independent governance home for normative
publication. It was initialized via `seif init` on 2026-08-24 as part of
c25-protocol-bootstrap. It does NOT inherit the seif-labs `.seif` store.

The relationship is: seif-labs governs the product, labs cycles, and the
PBC process that authorized this repository. seif-protocol is the publication
surface for normative content derived from accepted PBC decisions.

---

## What Is NOT in This Repository

The following are explicitly absent from this repository by design:

- seif-labs governance artifacts (.seif/ store)
- Historical design memos
- Implementation source code
- Product roadmap
- Research hypotheses
- Unresolved semantic claims

Normative content in this repository is derived exclusively from
promoted_semantic_refs PSR-1 through PSR-6 of PBC-P2-2026-08-24.
