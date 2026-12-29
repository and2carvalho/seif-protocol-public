# SEIF-ENVELOPE-v1.1 — Normative Specification

**Wire version:** v1.1  
**Status:** IN_FIRST_PROTOCOL_BASELINE (Protocol v0.1)  
**Provenance:** PSR-4 — MACHINE_VERIFIABLE_PROTOCOL  

---

## 1. Purpose

SEIF-ENVELOPE-v1.1 is the container format for `.seif` artifacts. All
SEIF-EVIDENCE-v1 artifacts and workspace governance artifacts are serialized
in this envelope format.

---

## 2. Hash Scope and Volatile Keys (PSR-4)

SEIF-ENVELOPE-v1.1 computes its integrity hash over
`hash_scope = envelope_frontmatter_plus_body_excluding_volatile`.

The following keys are **volatile** and MUST be excluded from the hash computation:

```
integrity_hash
key_fingerprint
signature
fingerprint
generated_at
status
updated_at
consumed
consumed_at
parked_at
```

An implementation MUST exclude these keys when computing or verifying the
envelope integrity hash. Including any volatile key in the hash input is a
hard incompatibility.

**Authority:** `seif-schema/canonicalization.json` at commit
`3773b9141dfb1b3ff9452fb40ae8e169dff635c7` (schema bundle version 0.1.2).

**Conformance vectors:**
- `corpus/052-version-skew-signature-volatile.json` (cross-impl layer)
- `corpus/envelope_v1_1/004-volatile-status`

Both vectors are at
`seif-protocol-contract@2465979eb08bc43989ca7809ef46a31d10be5c9d`.

---

## 3. Canonical Form

The canonical form of SEIF-ENVELOPE-v1.1 is defined in
`seif-schema/canonicalization.json` at the schema revision pinned for
Protocol v0.1. This specification document states the normative semantic;
the schema repository provides the mechanical definition.

---

## 4. Relationship to SEIF-EVIDENCE-v1

SEIF-EVIDENCE-v1 artifacts (see [`evidence.md`](../evidence-provenance/evidence.md))
are serialized inside SEIF-ENVELOPE-v1.1. The SEIF-EVIDENCE canonical hash
formula (PSR-1) is distinct from the SEIF-ENVELOPE integrity hash: each
operates over different scopes and serves a different purpose.

---

## 5. Version Namespace

The SEIF-ENVELOPE wire version (`v1.1`) is an independent namespace from:

- Protocol release version (v0.1)
- SEIF-EVIDENCE wire version (v1)
- observation-evidence profile version (v1)
- Schema bundle version (0.1.2)

The schema bundle version (0.1.2) governs the `canonicalization.json`
definition but does NOT set the Protocol release version.
