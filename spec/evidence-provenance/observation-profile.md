# observation-evidence/v1 — Profile Specification

**Profile discriminant:** `metadata.observation.profile = "observation-evidence/v1"`  
**Status:** IN_FIRST_PROTOCOL_BASELINE (Protocol v0.1)  
**Provenance:** PSR-3 — MACHINE_VERIFIABLE_PROTOCOL  

---

## 1. Profile Identity

An observation evidence artifact is a SEIF-EVIDENCE-v1 artifact (see
[`evidence.md`](evidence.md)) whose `metadata.observation.profile` field
equals the string `"observation-evidence/v1"`.

Implementations MUST use this exact string as the profile discriminant. A
value that differs in case, whitespace, or version suffix does not match this
profile.

---

## 2. metadata.observation Structure

The `metadata.observation` sub-object carries the observation-specific fields.
It MUST be a JSON object with the following structure:

### 2.1 Required fields

An implementation MUST include all of the following fields in
`metadata.observation`:

| Field | Type | Semantics |
|-------|------|-----------|
| `profile` | string | MUST equal `"observation-evidence/v1"` |
| `observation_type` | string | Classifier for the kind of observation recorded |
| `observed_at` | string | ISO 8601 timestamp of when the observation was made |
| `sourceRevision` | string | Revision identifier of the artifact or source observed |

### 2.2 Optional fields

The following fields MAY appear in `metadata.observation`:

| Field | Type |
|-------|------|
| `subject_ref` | string |
| `actor_ref` | string |
| `correlation_id` | string |
| `labels` | object or array |

---

## 3. Bounded Surface (CLOSED Extension Model)

`metadata.observation` is a **closed** region at validation time.

An implementation acting as a profile validator MUST return an error
equivalent to `ErrUnknownObservationMetadata` when any key appears in
`metadata.observation` that is not listed in Section 2.1 (required) or
Section 2.2 (optional).

This closed model applies exclusively to the `metadata.observation` sub-object.
It does NOT apply to the generic `evidence.metadata` object, which is an open
region (see [`evidence.md`](evidence.md) Section 2.1).

**Authority:** seif-cli `internal/protocol/observation_evidence.go` (line 164,
`ErrUnknownObservationMetadata`); seif-engine
`provenance/observation_exchange.py:_validate_observation`.

**Conformance evidence:**
- `ev_0be8e1855828c04b` — P1 ACs 2d-unknown-profile-field=PROVEN (Go→Python bilateral)
- `ev_62fd15c7a015efe6` — P2 vector 051 (cross-impl layer)

---

## 4. Canonical Hash Inclusion

The `metadata.observation` sub-object is part of `evidence.metadata` and is
therefore included in the `jcs(evidence.metadata)` term of the canonical hash
formula (PSR-1). No special treatment is applied to `metadata.observation`
during hash computation — it is subject to the same JCS canonicalization as
the rest of `evidence.metadata`.

---

## 5. Profile and Generic Metadata Regions — Summary

| Region | Extension model | Rule on unknown keys |
|--------|----------------|---------------------|
| `evidence.metadata` (generic) | OPEN | MUST be preserved in canonical hash |
| `metadata.observation` | CLOSED | MUST return error at validation time |

These are independent regions. An artifact may carry unknown keys in the
outer `evidence.metadata` (preserved in hash, not rejected) while the
`metadata.observation` sub-object rejects unknown keys during validation.

---

## 6. Version Namespace

The observation-evidence profile version (`v1`, expressed as the string
`"observation-evidence/v1"`) is an independent namespace from:

- Protocol release version (v0.1)
- SEIF-EVIDENCE wire version (v1)
- SEIF-ENVELOPE wire version (v1.1)
- Schema bundle version (0.1.2)
