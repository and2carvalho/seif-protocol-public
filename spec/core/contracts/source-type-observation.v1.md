# Source-Type Observation v1: Digest and Trust Boundary Slice

**Status:** issue #48 candidate slice; not a complete producer contract
**Wire schema:** none defined by this slice
**Vectors:** `spec/core/vectors/source-type-observation-v1/vectors.json`

This note captures a bounded part of the source-type producer gap. It gives
consumers a vocabulary for keeping descriptor equality separate from claims
about origin, registry trust, availability, installation, and effective
binding. The vectors are synthetic fixtures. They are not producer output,
real project descriptors, or evidence of provenance.

## Digest boundary

If a future versioned source-type descriptor defines a `digest`, it MUST
specify the exact descriptor fields covered. For a descriptor whose digest
covers its complete JSON object, the candidate rule is lowercase SHA-256 over
RFC 8785 JSON Canonicalization Scheme (JCS) bytes after removing only the
top-level `digest` member. Missing or malformed digests are invalid for a
descriptor that requires one. A correctly recomputed digest establishes
content equality under that rule; it does not establish who produced the
descriptor, whether its origin is trusted, whether a registry is trusted,
whether content is available, or whether a source type is installed or
effectively bound.

When registry presence is `UNAVAILABLE`, a syntactically present digest or
metadata match still leaves registry trust and origin `UNKNOWN`. Neither match
is evidence of cryptographic provenance.

The exact field set and digest rule remain subject to adoption in a complete
versioned contract. This candidate rule does not amend `seif.package.v1`,
`seif.composition.v1`, or any existing source-composition lock.

## Separate observation dimensions

A producer that cannot establish a value reports it as `UNKNOWN` or
`UNAVAILABLE`, as applicable; it does not infer a positive result from a
matching digest or reference. Consumers keep these dimensions separate:

| Dimension | What a positive observation would describe | What it does not establish |
|---|---|---|
| Metadata | Descriptor fields and recomputed digest match | Trusted origin or registry |
| Origin | Reported issuer/source identity and any available provenance reference | That the origin is trusted |
| Registry | Reported registry identity and an independently established trust status | Availability or installation |
| Availability | Whether descriptor/content bytes could be observed at a stated time | Installation or effective binding |
| Declaration | A source type is named by a project in a qualified scope | Installation or runtime use |
| Installation | An owning producer reports an exact source type as installed | Effective binding |
| Effective binding | An owning runtime producer reports an exact source type bound to a target | Authorization to change that binding |

References are qualified by the full identity tuple `(scope.kind, scope.id,
kind, id)`. A bare ID, or a match on only part of the tuple, is ambiguous and
does not identify a source type. Project scopes remain disjoint even when
they use the same local IDs.

These are observation labels only. This slice defines no resolver, registry,
store, trust root, provisioning path, grant, install/revoke operation, or
runtime effect. Existing owners remain responsible for their respective
claims. Missing evidence remains unknown.

## Fixture vectors

The adjacent vectors are intentionally descriptive rather than a conformance
corpus. They cover a digest match with unknown trust, an untrusted reported
origin, an unknown registry, a digest and metadata match while registry
presence is unavailable, an absent digest, an ambiguous unqualified reference,
and same local IDs in two disjoint project scopes. Each fixture states the
permitted distinction; none is evidence about a real producer.

## Compatibility and source of truth

There is no wire compatibility promise in this slice because it defines no
wire schema. A complete contract must define its source of truth, schema,
canonicalization, provenance vocabulary, availability semantics, positive
and negative vectors, and compatibility rules before consumers treat these
fields as interoperable. Real producer descriptors and provenance require an
authorized producer source; synthetic fixtures cannot satisfy that evidence
requirement.
