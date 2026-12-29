# Core contract index

## Non-normative proposals

- [`lifecycle-v1.md`](lifecycle-v1.md) proposes `SEIF-LIFECYCLE-v1`. Its
  candidate cycle record schema is `../schemas/seif.lifecycle-cycle.v1.schema.json`
  (with a pending-only example at `../examples/lifecycle/pending-cycle.json`),
  and its candidate asset catalog schema is
  `../schemas/seif.lifecycle-catalog.v1.schema.json`.

This index links the seven generic protocol contracts in the ecosystem DoD and the dependent Member Control v1 contract.
The contracts are normative inputs for producers and consumers; UI, SDK, and
package implementations consume them and do not define their semantics.

| Contract | Normative source | Schema | Conformance corpus | Status |
|---|---|---|---|---|
| Object / Ref | [object-ref.v1.md](object-ref.v1.md) | `spec/core/schemas/seif.object-ref.v1.schema.json` | `seif-protocol-contract/corpus/072-object-ref-v1/` | Normative v1 (`decision-2026-12-21-contracts-v1-ratification`) |
| Observation | `spec/core/perception-profile.md` §13 (`seif.observation.v1`; preserves perception profile/resolution/event semantics) | `spec/core/schemas/seif.observation.v1.schema.json` | `seif-protocol-contract/corpus/073-observation-v1/` | Normative v1 (`decision-2026-12-21-contracts-v1-ratification`) |
| Typed relation | [typed-relation.v1.md](typed-relation.v1.md), with `project.md` W5 and #44 as domain anchors | `spec/core/schemas/seif.typed-relation.v1.schema.json` | `seif-protocol-contract/corpus/074-typed-relation-v1/` | Normative v1; #44 remains c17-owned |
| Operation / Capability | [operation-capability.v1.md](operation-capability.v1.md), referencing role/build profiles, #95, kit #794, and `CONSUMER_CONFIRMED` | `spec/core/schemas/seif.operation.v1.schema.json` | `seif-protocol-contract/corpus/075-operation-v1/` | Normative v1; #95/#794 semantics remain domain-owned |
| Perspective | [perspective.v1.md](perspective.v1.md), specializing `spec/core/perspective.md` | `seif-schema/schemas/perspective/perspective-v1.schema.json` (legacy `experiments/perspective/` kept during deprecation window) | `seif-protocol-contract/corpus/060-perspective/` | Normative v1; profile remains outside Protocol v0.1 baseline |
| Package | [package.v1.md](package.v1.md), referencing Layer 2 #43 and Build profile #15 | `spec/core/schemas/seif.package.v1.schema.json`, `spec/core/schemas/seif.package-lifecycle.v1.schema.json` | `seif-protocol-contract/corpus/076-package-v1/` | Normative v1; #43/#15 remain domain-owned |
| Composition / Provisioning | [composition-provisioning.v1.md](composition-provisioning.v1.md), referencing `project.md`, composition lock, `seif-project.json`, `seifrt`, and #15 | `spec/core/schemas/seif.composition.v1.schema.json`; `seif.composition-lifecycle.v1.schema.json` | `seif-protocol-contract/corpus/077-composition-v1/` | Normative v1; existing owners remain unchanged |
| Member Control | [member-control.v1.md](member-control.v1.md), referencing exact Composition members and domain-verified Operation records | `spec/core/schemas/seif.member-control.v1.schema.json` | `seif-protocol-contract/corpus/078-member-control-v1/` | Normative v1; operation authority and enforcement remain domain-owned |
| Build Manifest | [build-manifest.v1.md](build-manifest.v1.md), referencing `seif.composition.v1`, `seif.package.v1`, and `seif.runtime.source-composition-lock.v1` | `spec/core/schemas/seif.build-manifest.v1.schema.json` | `seif-protocol-contract/corpus/079-build-manifest-v1/` | Normative v1 (`decision-2026-12-25-build-manifest-v1-promotion`); outside Protocol v0.1 baseline |

## Compatibility and deprecation

Each versioned contract states its own compatibility boundary. A compatible
reader may accept only explicitly documented additive changes; closed v1
schemas reject unknown members. A breaking change requires a new major
contract identifier and schema, with the old version retained for the
published support window. Deprecation requires a dated notice, migration
mapping, and a consumer inventory; removal is permitted only after the
declared window and consumer migration evidence. A protocol release records
the exact contract, schema, and corpus revisions it includes. No consumer may
silently reinterpret or drop fields during migration.

These rules apply to the seven contracts in this index and the dependent member-control contract. They do not activate a
draft, grant authority, or claim implementation conformance.

See also:
- [Release candidate v1 checklist and digest inventory](release-candidate-v1.md) (ratified via `decision-2026-12-21-contracts-v1-ratification`, DRAFT rev `sha256:de189c37155ecfe914fba3eb64621d378ff9c9a9ced847a54357f026a3e0cbb7`, ratified rev `sha256:53a126acd3e1afc63cfe8785bfdbaaeb684acc83a897881903c43d8653b65fae`, `owner:c5fdab2564f735d1`, `2026-12-21T21:49:39.31775Z`)
- [Candidate v1 compatibility and deprecation policy](../../../compatibility/candidate-v1-deprecation.md)
