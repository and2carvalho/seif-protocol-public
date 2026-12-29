# SEIF Protocol v0.1 — Glossary

Normative vocabulary for this specification. Terms used in normative contexts
(MUST, MUST NOT, SHOULD, MAY) carry the meanings defined here.

---

**canonical hash** — The SHA-256 digest produced by the canonical hash formula
defined in PSR-1. Uniquely identifies a SEIF-EVIDENCE-v1 artifact by its
content and metadata.

**canonical_hash_hex** — The lowercase hexadecimal string encoding of the
32-byte canonical hash.

**conformance corpus** — The set of test vectors in `seif-protocol-contract`
that define expected input/output pairs for machine verification of Protocol
semantics.

**conformance harness** — The reproducible test runner (`scripts/run-protocol-conformance.sh`)
that executes conformance corpus checks against an implementation under test.

**DEFERRED** — A surface or semantic that has been explicitly excluded from
Protocol v0.1 pending additional evidence or owner ratification.

**evidence_id** — The string identity of a SEIF-EVIDENCE-v1 artifact, derived
as `"ev_" + canonical_hash_hex[:16]`.

**Evidence.metadata** — The `metadata` JSON object within a SEIF-EVIDENCE-v1
artifact. Divided into an open generic region and the closed `metadata.observation`
sub-object (see `observation-profile.md`).

**in-baseline surface** — A surface explicitly included in Protocol v0.1:
SEIF-EVIDENCE-v1, observation-evidence/v1, and SEIF-ENVELOPE-v1.1.

**JCS** — JSON Canonicalization Scheme, RFC 8785. Used to produce a
deterministic serialization of `evidence.metadata` for inclusion in the
canonical hash.

**observation-evidence/v1** — The SEIF observation profile. An Evidence
artifact carrying this profile string in `metadata.observation.profile` is
subject to the bounded surface rules defined in `observation-profile.md`.

**profile** — A named, versioned interpretation of a SEIF-EVIDENCE-v1 artifact
specialization, discriminated by a string value in `metadata.observation.profile`.

**promoted_semantic_ref (PSR)** — A normative claim admitted to Protocol v0.1
from the owner-accepted Protocol Baseline Candidate PBC-P2-2026-08-24. PSR-1
through PSR-6 are the promoted semantic references for this release.

**Protocol release version** — The version of this normative specification
(v0.1). Independent from wire versions, schema bundle version, and
implementation versions.

**SEIF-ENVELOPE-v1.1** — The container artifact format for `.seif` files.
Governs the hash scope and volatile key exclusion (PSR-4).

**SEIF-EVIDENCE-v1** — The wire type for provenance artifacts. Governed by
PSR-1 through PSR-6.

**SEIF-EVIDENCE wire version** — The `v1` version identifier embedded in the
canonical hash formula input string. Independent from Protocol release version.

**schema bundle version** — The version of the `seif-schema` release (0.1.2
for Protocol v0.1). Governs wire/schema definitions. Independent from Protocol
release version.

**surface** — A wire type and optional profile combination that can be the
subject of a scoped conformance claim.

**UNRESOLVED** — A semantic or surface whose authority or precision is
insufficient for inclusion in Protocol v0.1. UNRESOLVED items MUST NOT be
promoted into this release.

**volatile key** — A SEIF-ENVELOPE-v1.1 field that MUST be excluded from the
envelope integrity hash (see PSR-4 and `envelope.md`).

**wire version** — The version string embedded in the artifact type identifier
(e.g., the `v1` in `SEIF-EVIDENCE-v1`). Governs the serialization format for
a specific artifact type.
