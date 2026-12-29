# SEIF Protocol v0.1 — Conformance Model

**Status:** IN_FIRST_PROTOCOL_BASELINE (Protocol v0.1)  

---

## 1. Scope-Bounded Conformance

A SEIF Protocol conformance claim MUST be scoped to a specific surface and
role. There is no global "SEIF conformant" predicate.

The conformance statement form is:

> *Implementation* conforms to *Protocol release* for *surface/profile* in *role(s)*.

### 1.1 Protocol release

The protocol release is the version string of this repository (e.g., `v0.1`).

### 1.2 Surface/profile

A surface identifies the wire type and optional profile:

- `SEIF-EVIDENCE-v1` — the evidence provenance surface
- `SEIF-EVIDENCE-v1 / sign+verify` — the signing and verification sub-surface
- `observation-evidence/v1` — the observation profile carried inside SEIF-EVIDENCE-v1
- `SEIF-ENVELOPE-v1.1` — the envelope container format

### 1.3 Role

Defined roles for Protocol v0.1:

| Role | Description |
|------|-------------|
| `producer` | Creates valid artifacts for a surface |
| `consumer` | Accepts and validates artifacts for a surface |
| `verifier` | Verifies signatures and canonical hashes |
| `validator` | Validates profile-specific structure (e.g., observation bounded surface) |

An implementation may hold multiple roles for a surface.

---

## 2. Machine-Verifiable Conformance

Protocol v0.1 provides a reproducible conformance harness in the
`seif-protocol-contract` repository:

```
repository:  seif-protocol-contract
commit:      2465979eb08bc43989ca7809ef46a31d10be5c9d
entry point: scripts/run-protocol-conformance.sh
invocation:  bash scripts/run-protocol-conformance.sh --seif-cli /path/to/seif-cli
environment: Python 3.11+; uses .venv if present; pip install -e .
exit code:   0 on full pass; non-zero on any failure
```

The harness runs four check groups:

| Check | Description |
|-------|-------------|
| A | SEIF-EVIDENCE-v1 golden corpus reproducibility (9 tests) |
| B | SEIF-ENVELOPE-v1.1 golden corpus reproducibility (5 tests) |
| C | Cross-impl canonical-hash parity for cross-implementation corpus layer |
| D | Corpus manifest entry SHA-256 verification |

The conformance corpus manifest is at
`corpus/protocol-conformance-manifest-v0.1.json` (at the pinned commit) with
SHA-256 `560d42d58a4c8874de5f194671770502f3a54515dfe8e62f3c496853d9405007`
and contains 52 entries:

- 50 entries: SEIF-EVIDENCE-v1/golden (byte-stable)
- 2 entries: SEIF-EVIDENCE-v1/cross-impl (P2 vectors 051, 052)

---

## 3. Known Conformance Attestations

The following attestations are drawn from Evidence produced during the P2
interoperability baseline. Implementation revisions are listed here for
traceability only; they are NOT part of Protocol identity.

### A1 — seif-cli (Go, revision fc19f3f36acc)

| Field | Value |
|-------|-------|
| Protocol baseline | PBC-P2-2026-08-24 |
| Surface/profile | SEIF-EVIDENCE-v1 / sign+verify |
| Role | producer, consumer |
| Status | CONFORMANT |
| Evidence refs | `ev_0be8e1855828c04b` |
| Notes | 26/26 P1 acceptance criteria proven bilateral; real subprocess process boundary (AC 2j) |

### A2 — seif-cli (Go, revision 465cf3b)

| Field | Value |
|-------|-------|
| Protocol baseline | PBC-P2-2026-08-24 |
| Surface/profile | SEIF-EVIDENCE-v1 / sign+verify; observation-evidence/v1 bounded validation |
| Role | producer, consumer, validator |
| Status | CONFORMANT |
| Evidence refs | `ev_62fd15c7a015efe6` |
| Notes | Descends from fc19f3f; adds CLIENT_PREFLIGHT_FIX; produced P2 cross-impl vectors 051 and 052; verified by Python Engine |

### A3 — seif-engine (Python, revision b1060f2)

| Field | Value |
|-------|-------|
| Protocol baseline | PBC-P2-2026-08-24 |
| Surface/profile | SEIF-EVIDENCE-v1 / canonical_hash formula |
| Role | verifier, canonical_hash producer |
| Status | CONFORMANT |
| Evidence refs | `ev_0be8e1855828c04b`, `ev_62fd15c7a015efe6` |
| Notes | Go and Python produce identical canonical_hash for all tested vectors; P1 bilateral Go→Python subprocess proven |

### A4 — seif-engine (Python, revision b1060f2)

| Field | Value |
|-------|-------|
| Protocol baseline | PBC-P2-2026-08-24 |
| Surface/profile | observation-evidence/v1 / bounded validation |
| Role | validator, consumer |
| Status | CONFORMANT |
| Evidence refs | `ev_0be8e1855828c04b` |
| Implementation path | `observation_exchange.py:consume_observation_frame → _validate_observation` |
| Notes | Go→Python direction; P1 ACs 2b/2c(×4)/2d-unknown-profile-field/2e/2i/2j PROVEN |

### A5 — seif-log (Python, revision eee1c2b)

| Field | Value |
|-------|-------|
| Surface/profile | SEIF-EVIDENCE-v1 |
| Role | Merkle/hash/persistence/history/proof |
| Status | NOT_APPLICABLE for Evidence sign/verify/canonical_hash surface |
| Notes | seif-log is a separate component; sign/verify protocol is not a seif-log concern |

---

## 4. Surfaces Not in v0.1 Conformance Scope

The following surfaces are **DEFERRED** — they have schemas but lack
cross-implementation conformance evidence:

| Surface | Reason |
|---------|--------|
| SEIF-INBOX-MESSAGE-v0.5 | No cross-impl conformance evidence yet |
| sync-manifest-v0.5 | Superseded by `sync-manifest-v0.6` (still not in v0.1 conformance scope; minimum corpus lives in `seif-protocol-contract/docs/schemas/sync-manifest-v0.6.json` and `seif-protocol-contract/tests/fixtures/sync/`, decision `c20-decision-2026-12-28-sweep-lote-2#7`, review `2027-01-31`) |
| SEIF-LINK-IMPORT-PULL-v1 | Runtime-local; deferred |

The following are **UNRESOLVED** and MUST NOT be claimed as Protocol v0.1
conformance targets:

| Surface | Reason |
|---------|--------|
| SEIF-POD-NUCLEUS-REF-v1 | Pod authority boundary not closed |

### Promoted v1 semantics (outside the v0.1 conformance claim)

These surfaces are recorded under `plain-b/plans/ecossistema/decisions/c20-decision-2026-12-28-sweep-lote-2.md`
and do not retroactively change any Protocol v0.1 conformance claim.

| Surface | Status and semantics |
|---------|----------------------|
| Workspace identity | Promoted for v1 (decision #9). Local `workspace_id` identifies the `.seif` store; `engine_workspace_id` in `workspace.seif.json` identifies its Engine workspace. An active organization owner signs `SEIF-TENANT-WORKSPACE-BINDING-v1` (`seif-engine/src/seif_engine/auth/identity_registry.py`, `bind_workspace_to_tenant`, `seif-engine#365`), binding that Engine ID to its `tenant_id` without any local ID field. The two IDs MUST NOT be compared, canonicalized or substituted for one another, and neither grants authority. |
| SEIF-WORKSPACE-CONFIG-v1 | Promoted for v1 (decision #9). Declares workspace-relative paths such as `routines.composition` (from the umbrella root; absolute paths and parent traversal are invalid; paired with `seif-protocol-contract#116`). |
| SEIF-COHERENCE-REPORT-v1 | Promoted for v1 (decision #10; already produced in `seif-engine`). Remains excluded from v0.1 conformance claims. |
| SEIF-INCLUSION-PROOF-v1 | Promoted for v1 (decision #10; `seif-log` provenance inclusion proof). Remains excluded from v0.1 conformance claims. |

None of these rows adds a Protocol v0.1 conformance claim.

---

## 5. seif-cli, seif-engine, seif-log Are Not Protocol Components

`seif-cli`, `seif-engine`, and `seif-log` are implementations that attest
conformance to Protocol v0.1 surfaces. They are NOT components of Protocol
identity. Protocol v0.1 is defined by this specification and the pinned
machine-contract artifacts; implementations are consumers and validators of
that specification.
