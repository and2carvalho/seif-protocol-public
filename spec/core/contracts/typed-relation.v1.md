# SEIF Typed Relation v1

**Wire schema:** `seif.typed-relation.v1`

**Status:** normative contract (ratified via `decision-2026-12-21-contracts-v1-ratification`, DRAFT rev `sha256:de189c37155ecfe914fba3eb64621d378ff9c9a9ced847a54357f026a3e0cbb7`, ratified rev `sha256:53a126acd3e1afc63cfe8785bfdbaaeb684acc83a897881903c43d8653b65fae`, `owner:c5fdab2564f735d1`, `2026-12-21T21:49:39.31775Z`)

**Conformance vectors:** `seif-protocol-contract/corpus/074-typed-relation-v1/`

This contract defines a typed directed relation between Object References in
an explicit relation scope. It reuses `seif.object-ref.v1`; it does not change
workspace-specific `workspace_ref` or the exact read-grant contract.

The keywords MUST, MUST NOT, and MAY are used as described by BCP 14.

## 1. Wire shape

A relation is a closed JSON object with `schema`, `source`, `predicate`,
`target`, `scope`, and `access_condition`. `schema` MUST equal
`seif.typed-relation.v1`. `source`, `target`, and `scope` MUST each validate
as `seif.object-ref.v1`. The relation direction is always `source` to `target`;
implementations MUST NOT reverse an edge based on presentation or query
convenience.

V1 predicates are closed:

| Predicate | Direction means |
|---|---|
| `depends-on` | source requires target as a declared prerequisite |
| `composes` | source declares target as a component |
| `observes` | source identifies target as its observation subject |
| `belongs-to` | source is a member of target |
| `delivers-to` | source delivery is addressed to target |

These meanings describe the relation only. `depends-on` does not resolve or
install a package; `composes` does not materialize; `observes` does not prove a
measurement; `belongs-to` does not grant membership authority; and
`delivers-to` does not prove delivery or receipt. A consumer MUST use the
domain contract to validate state and effects. V1 rejects other predicates; a
new predicate requires an explicitly versioned contract change and migration
compatibility review.

`scope` identifies the namespace in which this edge is declared. It MUST be
explicit and MUST NOT be inferred from either endpoint, the process, a host
path, a repository name, or a UI view. The endpoint references and relation
scope may be different; a cross-scope edge still carries no permission.

## 2. Access condition

`access_condition` is one of:

- `{ "state": "not-specified" }`: this relation makes no access claim.
- `{ "state": "requires-evaluation", "authority_contract": "…" }`: a
  separately governed authority contract must decide access before a
  protected read or effect.

Neither form means public access or creates a grant. `authority_contract` names
the contract that owns the decision, not a grant, capability, token, allow
result, or executable action. The relation validator MUST NOT evaluate it or
derive authority from this field. For example, room read access remains owned
by `seif.read-grant.v1` (#44) and its consumer; this relation contract does not
replace or restate those grant rules.

## 3. Compatibility and domain anchors

`SEIF-PROJECT-v1` W5 already defines workspace relations
`CONTROL_OF`, `IMPLEMENTATION_TARGET`, and `PEER`. That closed project-specific
vocabulary and its validation remain in force. It is an existing domain anchor,
not a second generic edge format to reinterpret silently; migration to this
wire form requires an explicit mapping and preservation of its semantics.

The exact read-grant relation remains governed by
`workstation-read-authorization.md` (#44), which c17-contracts-acceptance owns
while its acceptance work is active. This contract references but does not
edit, copy, narrow, or widen those authority semantics.

Unknown members and predicates are invalid. A breaking wire change uses a new
major schema identifier. Deprecation requires a dated notice, an old-to-new
mapping, and a consumer inventory before removal, under the shared policy in
`spec/core/contracts/README.md`.

## 4. Scope limits

A relation is a declaration or graph fact, not a capability or access grant.
It does not authenticate the producer, prove that either endpoint exists,
establish freshness, verify delivery, execute an operation, or authorize a
consumer to read either endpoint. Those claims belong to Object/Ref,
Observation, Operation/Capability, and the applicable domain authority
contract.
