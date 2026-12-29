# SEIF-EVIDENCE-v1 — Normative Specification

**Wire version:** v1  
**Status:** IN_FIRST_PROTOCOL_BASELINE (Protocol v0.1)  
**Provenance:** PSR-1, PSR-2, PSR-5, PSR-6 — all MACHINE_VERIFIABLE_PROTOCOL  

---

## 1. Canonical Hash Formula (PSR-1)

An implementation MUST compute the canonical hash of a SEIF-EVIDENCE-v1
artifact using SHA-256 over the following UTF-8 encoded string:

```
SEIF-EVIDENCE-v1\n
kind=<kind>\n
content_type=<content_type>\n
content_sha256=<sha256_hex(content)>\n
classification=<classification>\n
workspace_id=<workspace_id>\n
metadata=<jcs(evidence.metadata)>\n
```

Where:

- Each field appears on its own line, terminated with `\n` (U+000A).
- Field values are the literal string values from the artifact; no quoting or escaping is applied to the values themselves.
- `sha256_hex(content)` is the lowercase hexadecimal SHA-256 digest of the raw artifact content bytes.
- `jcs(evidence.metadata)` is the RFC 8785 JSON Canonicalization Scheme serialization of the `metadata` object (see Section 2).
- Field order is fixed as listed above.
- The trailing `\n` after the last field is required.

**Authority:** protocol-spec-v0 §8.1; seif-cli `internal/protocol/canonical.go`;
seif-engine `provenance/evidence_store.py:canonical_hash`.

**Conformance corpus:** vectors 001–050 (golden layer) and vectors 051–052
(cross-implementation layer) at
`seif-protocol-contract@2465979eb08bc43989ca7809ef46a31d10be5c9d`.

---

## 2. Evidence.metadata Canonicalization (PSR-2)

### 2.1 Open region (generic Evidence.metadata)

The `evidence.metadata` object is serialized using RFC 8785 JSON
Canonicalization Scheme (JCS) before inclusion in the canonical hash string.

Implementations MUST NOT strip or omit keys from `evidence.metadata` before
computing the canonical hash. Unknown keys in the generic `evidence.metadata`
object MUST be preserved verbatim in the hash input.

A nil or absent `metadata` value MUST be treated as an empty JSON object (`{}`)
for JCS serialization.

**Region boundary:** This rule applies to the `evidence.metadata` object as a
whole, excluding the `metadata.observation` sub-object, which is governed by
PSR-3.

**Authority:** seif-cli `internal/protocol/canonical.go:canonicalizeMetadata`;
conformance vector `004-unknown-payload-field` (P1 AC 2d-unknown-payload-extension=PROVEN);
evidence ref: `ev_0be8e1855828c04b`.

### 2.2 Observation sub-object (CLOSED region — see PSR-3)

The `metadata.observation` sub-object is a separately governed region with a
closed extension model. See [`observation-profile.md`](observation-profile.md).

---

## 3. Evidence Identity (PSR-5)

The canonical identity of a SEIF-EVIDENCE-v1 artifact is its `evidence_id`,
computed as:

```
evidence_id = "ev_" + canonical_hash_hex[:16]
```

Where `canonical_hash_hex` is the lowercase hexadecimal encoding of the full
32-byte SHA-256 canonical hash (Section 1).

Implementations MUST derive `evidence_id` by this formula. `evidence_id` values
are not assigned externally; they are deterministically derived from content.

**Authority:** seif-cli `internal/protocol/evidence_id.go`.

**Conformance corpus:** any entry in the golden corpus at
`seif-protocol-contract@2465979eb08bc43989ca7809ef46a31d10be5c9d`
(all 50 entries carry `evidence_id` derived by this formula).

---

## 4. Ed25519 Signing (PSR-6)

An implementation that signs SEIF-EVIDENCE-v1 artifacts MUST sign the raw
32 bytes of the canonical hash (Section 1), not the hexadecimal string
encoding of those bytes.

The public key MUST be a base64-encoded Ed25519 public key representing 32 raw bytes.

Signature verification MUST operate over the same raw 32 bytes.

**Authority:** seif-cli `internal/protocol/ed25519.go`; protocol-spec-v0 §8.1.

**Conformance corpus:** all golden corpus entries carry a valid `signature`
field produced and verifiable by this scheme.

---

## 5. Version Namespace

The SEIF-EVIDENCE wire version (`v1`) is an independent namespace from:

- Protocol release version (v0.1)
- SEIF-ENVELOPE wire version (v1.1)
- Schema bundle version (0.1.2)

A third-party implementer MUST track these independently.

---

## Normative cross-references

| Section | PSR | Classification |
|---------|-----|---------------|
| 1 — Canonical Hash Formula | PSR-1 | MACHINE_VERIFIABLE_PROTOCOL |
| 2.1 — Open metadata region | PSR-2 | MACHINE_VERIFIABLE_PROTOCOL |
| 2.2 — Observation closed region | PSR-3 | See observation-profile.md |
| 3 — Evidence Identity | PSR-5 | MACHINE_VERIFIABLE_PROTOCOL |
| 4 — Ed25519 Signing | PSR-6 | MACHINE_VERIFIABLE_PROTOCOL |
