# SEIF Perspective v1

**Wire schema:** `seif.perspective.v1` (`seif-schema/schemas/perspective/perspective-v1.schema.json`; legacy path `seif-schema/experiments/perspective/` retained during the deprecation window)

**Status:** normative generic contract (ratified via `decision-2026-12-21-contracts-v1-ratification`, DRAFT rev `sha256:de189c37155ecfe914fba3eb64621d378ff9c9a9ced847a54357f026a3e0cbb7`, ratified rev `sha256:53a126acd3e1afc63cfe8785bfdbaaeb684acc83a897881903c43d8653b65fae`, `owner:c5fdab2564f735d1`, `2026-12-21T21:49:39.31775Z`); outside the Protocol v0.1
conformance baseline

**Conformance corpus:** `seif-protocol-contract/corpus/060-perspective/`

This contract makes the existing `spec/core/perspective.md` profile reusable
as a generic read model. It does not replace that profile's wire shape or
semantic rules. An implementation MUST satisfy this contract and the profile
and corpus rules together. Presentation layers may project the document, but
must not redefine its meaning.

The keywords MUST, MUST NOT, SHOULD and MAY are used as described by BCP 14.

## 1. Observer, scope and view

A perspective MUST identify its observer as `subject`, report the resolved
situation in `situation`, and identify its presentation view by the existing
`spaces.layout.ref` when known. The observer is the party for whom the
producer built the read model. `situation` is descriptive scope; it does not
select authority or imply membership beyond what the source records establish.
An unresolved value remains unknown under profile rule P3; a producer MUST
NOT infer scope from presentation state, layout, proximity, or a guessed
identity.

The view reference is `view:<id>` or `null`, as specified by the perspective
profile. It identifies presentation context only. A view MUST NOT change the
observer, scope, source facts, or access limits. A perspective without a known
view remains valid with a null view reference and the corresponding explicit
unknown when required by its profile.

## 2. Stable selection and inspectable filters

When a view selects an object from perspective data, it MUST address that
object by a typed `seif.object-ref.v1` reference, not by row order, display
label, coordinates, or a transient array index. The selected reference MUST
remain stable when presentation order or layout changes. If a reference
cannot be resolved, the view preserves the unresolved reference as unknown;
it MUST NOT silently substitute another object.

Filters are presentation inputs governed by `view-manifest.md`. A filter that
changes which records the view displays MUST be declared and inspectable in
the view definition, including the source field and its operator/value. A
renderer MUST NOT hide or reinterpret a filter as a protocol fact. A filter
only narrows a projection; it MUST NOT widen the observer's source scope or
access. This contract does not add filter fields to `seif.perspective.v1`.

## 3. Freshness, unknowns and authority boundary

Freshness is evaluated using the source timestamps and validity rules of
`perspective.md` sections 8, 10 and 13 (P2). A consumer MUST preserve the
distinction between `fresh`, `stale`, and `unknown`; stale evidence is not
evidence of a stopped or completed process. A consumer MUST preserve explicit
unknowns and MUST NOT fill them from current policy, a view, or a newer
unrelated observation.

A perspective is read-only. It MUST NOT authenticate its subject, grant or
widen access, authorize an operation, mutate source records, or act as a
second authority or store. `limits` reports existing constraints; it does not
issue a decision. Any operation uses its owning authority and
`operation-capability.v1` correlation rules.

## 4. Compatibility

The wire format remains `seif.perspective.v1`; this contract adds cross-view
consumer obligations without adding wire properties. Existing closed-schema
and P1–P8 rules continue to apply. Unknown wire members remain invalid. A
future wire-breaking change requires a new major schema identifier. The
existing profile remains outside the Protocol v0.1 conformance baseline until
its candidate status is changed by the protocol release process.
