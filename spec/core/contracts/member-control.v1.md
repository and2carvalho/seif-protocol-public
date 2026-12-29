# SEIF Member Control v1

**Wire schema:** `seif.member-control.v1`

**Status:** normative contract (ratified via `decision-2026-12-21-contracts-v1-ratification`, DRAFT rev `sha256:de189c37155ecfe914fba3eb64621d378ff9c9a9ced847a54357f026a3e0cbb7`, ratified rev `sha256:53a126acd3e1afc63cfe8785bfdbaaeb684acc83a897881903c43d8653b65fae`, `owner:c5fdab2564f735d1`, `2026-12-21T21:49:39.31775Z`)

**Conformance vectors:** `seif-protocol-contract/corpus/078-member-control-v1/`

This contract records a time-bounded desired control state for one exact member of one exact `seif.composition.v1`. It references `seif.object-ref.v1` and `seif.operation.v1`. The operation authority and receipt remain domain-owned and must be checked by the consumer against the resolved operation record.

The keywords MUST, MUST NOT, and MAY are used as described by BCP 14.

## 1. Member identity

**R1 — Derived member reference.** 
A composition member is the closed tuple `{package_ref, composition_point_id, target_ref}` from `seif.composition.v1`. Its identity is derived without changing Composition v1: canonicalize that tuple using JSON Canonicalization Scheme (RFC 8785); let `member_digest` be `sha256:` plus the lowercase SHA-256 hex digest of those canonical bytes; let `member_ref.id` be the lowercase hex digest without the `sha256:` prefix. `member_ref` MUST be a `seif.object-ref.v1` with `kind: composition-member`, `scope` copied from the referenced composition, `version` copied from the composition version, and `digest` equal to `member_digest`. This derivation is stable for that exact tuple and changes when any member field changes. A consumer MUST locate exactly one byte-equivalent canonical tuple in the referenced composition and recompute the derived reference; a caller-supplied member reference is not trusted by itself.

## 2. Control envelope

**R2 — Closed envelope and expiry.** 
A member-control document MUST be at most 65,536 bytes in JCS form; validators MUST enforce this size limit before reading or parsing a file, and MUST measure the canonical form before schema validation for in-memory values. A member-control document is a closed JSON object with `schema`, `control_id`, `composition_ref`, `member_ref`, `state`, `valid_until`, `reason`, and `operation_ref`. `schema` MUST equal `seif.member-control.v1`. `composition_ref` MUST be a pinned `seif.object-ref.v1` with `kind: composition` and MUST resolve to `seif.composition.v1`. `operation_ref` MUST be a pinned object reference with `kind: operation` and MUST resolve to a `seif.operation.v1` record. `state` is exactly `active`, `paused`, or `throttled`. `valid_until` is an RFC 3339 UTC timestamp with `Z` offset. `reason` is a non-empty, bounded, non-control-text explanation; it MUST NOT contain credentials or absolute host paths. `control_id` is a stable non-empty identifier for this control record.

A control is effective only until `valid_until`; after that instant a consumer MUST treat it as expired and MUST NOT infer a different state or an effect. Expiry does not itself mutate the composition or create an operation. An `active` control is an explicit state and is not equivalent to absence of a control.

## 3. Operation and authority requirements

**R3 — Verified operation required.** 
The resolved operation record MUST have a decision outcome of `allowed`, an applied effect, and a `CONSUMER_CONFIRMED` receipt under the owning authority contract. Its request target MUST equal `member_ref`, its requested capability MUST identify member-control change, and its expected effect MUST identify the state transition recorded by this control. The consumer MUST check the operation's request/decision/effect/receipt correlation and the domain authority's live verification rules; matching references and digest strings alone do not prove authorization, effect, receipt validity, identity, or provenance.

A `pending` or `denied` decision, a missing/unresolvable operation, a non-applied effect, or a missing/failed/unconfirmed receipt MUST NOT create or replace a control. In those cases the previously effective control remains unchanged. A later authorized control supersedes the previous control only after the consumer verifies the new operation record and its receipt. These rules do not turn this portable document into an executable or replayable grant.

## 4. Authority and scope limits

**R4 — No portable authority.** 
This contract records a requested and verified control state. It does not define who the owner is, how owner identity is authenticated, how an operation is decided or consumed, how receipts are authenticated, or how a launcher enforces pause/throttle. Those remain domain authority and execution responsibilities. A composition, member reference, control document, digest, or `allowed` label alone never grants authority. No member-control state sends a signal to a process or changes `seif.composition.v1`.

## 5. Compatibility and deprecation

**R5 — Closed version and migration.** 
Unknown members and lifecycle values are invalid. Breaking changes use a new major wire identifier and schema. Deprecation requires a dated notice, an explicit old-to-new mapping, and a consumer inventory before removal, under the shared policy in `spec/core/contracts/README.md`. Protocol release records bind the normative source, schema, and conformance corpus revisions together.
