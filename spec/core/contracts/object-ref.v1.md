# SEIF Object Reference v1

**Wire schemas:** `seif.object-ref.v1`, `seif.object-resolution.v1`  
**Status:** normative contract (ratified via `decision-2026-12-21-contracts-v1-ratification`, DRAFT rev `sha256:de189c37155ecfe914fba3eb64621d378ff9c9a9ced847a54357f026a3e0cbb7`, ratified rev `sha256:53a126acd3e1afc63cfe8785bfdbaaeb684acc83a897881903c43d8653b65fae`, `owner:c5fdab2564f735d1`, `2026-12-21T21:49:39.31775Z`)  
**Conformance vectors:** `seif-protocol-contract/corpus/072-object-ref-v1/`

This contract defines a typed, scoped reference to a logical SEIF object and a
content-free resolution result. It is a common identifier envelope for
projects, workspaces, packages, resources, and sessions. Domain contracts keep
their own lifecycle and authority rules and may add constraints on the kinds
they accept.

The keywords MUST, MUST NOT, and MAY are used as described by BCP 14.

## 1. Object reference

An object reference is a closed JSON object with `schema`, `kind`, `id`, and
`scope`. `schema` MUST equal `seif.object-ref.v1`. `kind` is a non-empty,
case-sensitive type label. `id` is an opaque, non-empty stable identifier
within its kind and scope. A reader MUST preserve its bytes as Unicode text
after JSON decoding and MUST NOT normalize case or Unicode. The producer MUST
not place credentials, secret values, or absolute host paths in `id` or
`scope.id`.

`scope` is a closed object with a non-empty `kind` and `id`. It identifies the
namespace in which the target ID is stable. The target identity is the tuple
`(scope.kind, scope.id, kind, id)`. Scope is a namespace label; it does not
assert ownership or sovereignty. An implementation MUST NOT infer scope from a
process, selected workspace, host path, repository name, role, or UI view.

`version` and `digest` are optional pins. `version`, when present, is a
non-empty opaque version label. `digest`, when present, MUST be
`sha256:` followed by 64 lowercase hexadecimal digits and identifies content
according to the domain contract. These fields pin a revision; they do not
establish that the target exists, that a digest was verified, or that the
caller may read or change it. Domain-specific digest semantics remain with the
owning contract.

## 2. Resolution result

A resolution result is a closed JSON object with `schema`, `ref`, and `status`.
`schema` MUST equal `seif.object-resolution.v1`, `ref` MUST validate as
`seif.object-ref.v1`, and `status` MUST be `known` or `unknown`.

For `known`, `resolved` MUST be present and contain the effective `version`
and/or `digest`; at least one MUST be present. If the reference pinned a
version or digest, the corresponding effective value MUST match it. A
resolver MUST NOT return `known` until it has verified the target identity in
the relevant domain registry. A digest is not cryptographic provenance and
must not be reported as verified unless the implementation actually recomputed
it against the contract-defined bytes.

For `unknown`, `resolved` MUST be absent. `unknown` means this result does not
establish that the reference resolves; it is not an access-denial code and
MUST NOT be used to disclose whether an inaccessible object exists. A
resolution result does not include freshness or observation provenance; those
belong to the Observation contract.

## 3. Authority and domain boundaries

A reference is an identifier, not a bearer token or grant. A resolution result
is an epistemic result, not authorization. Neither a reference, its scope, its
version, its digest, nor `status: known` grants access, creates a workspace,
installs a package, materializes a composition, or authorizes an operation.
Consumers MUST apply the relevant domain and authority contract before
performing a read or effect.

The existing `SEIF-PROJECT-v1` identity and `workspace_ref` rules remain in
force for project documents, and Layer 2 references remain governed by their
own declaration contract. This v1 contract does not rewrite those documents
or redefine `ref-…` families already in use. Migration adapters MUST map a
source identifier to an explicit kind, scope, and ID or report it unsupported;
they MUST NOT guess a scope or silently discard a pin.

## 4. Compatibility and deprecation

Unknown members are invalid in v1. An additive field therefore requires a new
contract revision unless an enclosing contract explicitly defines an
extension point. Breaking changes use a new major wire identifier and schema;
the previous major remains supported through a published migration window.
Deprecation requires a dated notice, an explicit old-to-new mapping, and
consumer inventory/evidence before removal. Protocol release records bind the
normative source, schema, and conformance corpus revisions together.

## 5. Scope limits

This contract does not define global naming, object lifecycle, discovery,
federation, content storage, observation freshness, graph relations,
capabilities, grants, or operation execution. Those remain separate contracts.
