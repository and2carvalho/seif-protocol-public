# SEIF Composition and Provisioning v1

**Wire schemas:** `seif.composition.v1` and `seif.composition-lifecycle.v1`

**Status:** normative generic contract (ratified via `decision-2026-12-21-contracts-v1-ratification`, DRAFT rev `sha256:de189c37155ecfe914fba3eb64621d378ff9c9a9ced847a54357f026a3e0cbb7`, ratified rev `sha256:53a126acd3e1afc63cfe8785bfdbaaeb684acc83a897881903c43d8653b65fae`, `owner:c5fdab2564f735d1`, `2026-12-21T21:49:39.31775Z`); outside the Protocol v0.1
conformance baseline

**Conformance corpus:** `seif-protocol-contract/corpus/077-composition-v1/`

This contract describes desired package composition and a separate lifecycle
observation. It connects the generic package, operation, and observation
contracts. It does not define a new executor, store, authority, or runtime.
Project declaration, composition lock, Build profile, and `seifrt` remain the
owners of their existing semantics.

The keywords MUST, MUST NOT, and MAY are used as described by BCP 14.

## 1. Desired composition

`seif.composition.v1` is a closed manifest with `schema`, `id`, `scope`,
`version`, `digest`, `target_ref`, `project_ref`, `composition_lock`,
`build_profile_ref`, and `members`. The manifest is desired state. It does not
prove that dependencies resolve, that a plan is executable, that a consumer
has authority, or that anything has been materialized.

`target_ref` names the intended target by Object Reference. `project_ref`
pins the exact project version and digest. `composition_lock` names the
existing `seif.runtime.source-composition-lock.v1` schema and the digest of
the complete lock object, following `build-capability-profile.md` §1. The
lock remains the sole owner of runtime-code and build-recipe pins. A
`build_profile_ref` is either null or an exact pinned reference to the
applicable Build capability profile; it does not grant the capabilities it
lists.

Each `member` pins one `seif.package.v1` by version and digest and binds one
named `composition_point_id` from that package to a target Object Reference.
Members MUST be sorted by the UTF-8 byte tuple of package scope kind, package
scope id, package kind, package id, composition point id, and the RFC 8785 JCS
bytes of `target_ref`, with no repeated binding. Including the target reference
in the ordering makes the serialized member list canonical when one package
point is bound to multiple targets. A consumer validates each member against the pinned package's
manifest and rejects missing or ambiguous points. The composition digest is
SHA-256 over RFC 8785 JCS of the complete manifest with only `digest` removed.
The digest proves content equality, not approval, signature, or provenance.

## 2. Lifecycle and dependency closure

`seif.composition-lifecycle.v1` is a separate snapshot that pins the
composition reference and digest, records one `state` and its
`previous_state`, and reports `observed_at`. Its normal path is:

`desired → closure-resolved → planned → authorization-required → materializing → verifying → observed`

- `desired`: the composition manifest exists as data.
- `closure-resolved`: every direct and transitive package dependency has an
  exact resolved package reference; missing, cyclic, ambiguous, or conflicting
  references prevent this state.
- `planned`: the consumer has a plan reference describing the proposed
  materialization and required mutations. A plan is not authority.
- `authorization-required`: the snapshot lists the `seif.operation.v1`
  request references needed for mutations. Each operation remains subject to
  its owning authority's live decision and consume path.
- `materializing`: authorized operation requests are being applied through
  their owning consumers. Each mutation MUST have an Operation record with
  its effect and receipt; composition state itself cannot execute it.
- `verifying`: completed operation effects are checked against the desired
  composition and the pinned lock/profile.
- `observed`: a `seif.observation.v1` reference records the verified result.
  The reference is evidence for the result, not proof of authorship.

A lifecycle snapshot cannot skip or reverse a normal transition. The snapshot
does not authorize an operation, and an `allowed` value in an Operation
envelope is not a portable grant. Before each effect, the consumer MUST
consult the domain authority's current path. A failed or missing operation
receipt prevents the consumer from claiming successful verification.

## 3. Drift and rollback

`drifted` records that an observation no longer matches the desired
composition, package pins, or composition lock. It MUST reference the
observation that established the mismatch. `rollback-required` records an
explicit rollback target composition. `rolling-back` lists the new Operation
references that perform rollback mutations. `rolled-back` references an
Observation of the resulting state and retains the rollback target reference.

Drift detection never changes runtime state. Rollback is never inferred or
triggered by a lifecycle label: each rollback mutation requires its own
authorized Operation and receipt. The rollback target is a desired identity,
not permission to restore it. A consumer that cannot verify the operations or
final observation MUST leave the result unknown or failed in its owning
domain; it MUST NOT claim rollback succeeded.

The allowed transition graph is closed: `desired → closure-resolved → planned
→ authorization-required → materializing → verifying → observed → drifted →
rollback-required → rolling-back → rolled-back`. A state outside this graph,
or a `previous_state` that does not match its incoming edge, is invalid. A
future recovery or failure path requires a versioned contract change.

## 4. Existing owners and authority boundary

`project.md` (`SEIF-PROJECT-v1`) remains the owner of project/workspace/runtime
declarations and its compatibility rules. The exact source composition lock
remains the owner of source members and build recipe pins. `build-capability-profile.md`
(#15) remains the owner of Build inputs and host-policy narrowing. `seifrt`
and the existing domain consumer remain responsible for actual composition,
materialization, verification, and rollback behavior. This contract adds no
fields or rules to those records.

The composition manifest, closure, plan, and lifecycle are not another store
of record or executor. They cannot widen access, change a package's requested
capabilities into grants, or replace a domain authority. A digest is not a
signature. An observation is not a decision. Each mutation is an operation;
each verified result is an observation.

## 5. Compatibility

Both v1 schemas are closed. Unknown members are invalid. Consumers MUST
preserve unresolved references as unresolved and MUST NOT substitute a
similarly named package, project, operation, or observation. A breaking wire
change requires a new major schema identifier. Candidate status does not add
these contracts to the Protocol v0.1 conformance baseline.
