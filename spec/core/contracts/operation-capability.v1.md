# SEIF Operation v1

**Wire schema:** `seif.operation.v1`

**Status:** normative contract (ratified via `decision-2026-12-21-contracts-v1-ratification`, DRAFT rev `sha256:de189c37155ecfe914fba3eb64621d378ff9c9a9ced847a54357f026a3e0cbb7`, ratified rev `sha256:53a126acd3e1afc63cfe8785bfdbaaeb684acc83a897881903c43d8653b65fae`, `owner:c5fdab2564f735d1`, `2026-12-21T21:49:39.31775Z`)

**Conformance vectors:** `seif-protocol-contract/corpus/075-operation-v1/`

This contract defines a common correlation envelope for an operation request,
its authority decision, measured effect, and consumer receipt. It reuses
`seif.object-ref.v1` and the existing capability vocabulary. The domain
contract that owns an operation remains authoritative for request fields,
authorization, execution, effect semantics, and receipt verification.

The keywords MUST, MUST NOT, and MAY are used as described by BCP 14.

## 1. Request and correlation

An operation document is a closed JSON object with `schema`, `operation_id`,
`authority_contract`, `request`, `decision`, `effect`, and `receipt`.
`schema` MUST equal `seif.operation.v1`. `operation_id` is stable for this
single lifecycle. `authority_contract` names the domain contract that decides
the request; it is not a capability, grant, token, or evaluator.

`request` records `request_id`, typed `caller` and `target` Object References,
the requested `capability` identifier, `expected_effect`, and `requested_at`.
The expected effect has a non-empty kind and a reversibility declaration of
`reversible`, `irreversible`, or `unknown`. The capability field describes the
requested operation; it does not grant permission. A request is intent, not an
effect.

`decision.request_id` MUST equal `request.request_id`. `decision.outcome` is
`pending`, `allowed`, or `denied`. A completed decision records a unique
`decision_id`, `decided_at`, and the authority contract's reason or `null`.
`allowed` is a recorded domain decision, not a portable grant. A consumer
MUST NOT replay this envelope to authorize an effect; it MUST consult the
domain authority's live decision/consume path.

`effect` is `not-started`, `applied`, `not-applied`, or `unknown`. A measured
effect records its ID and `observed_at`; `result_digest`, when present, binds
the result bytes under the owning contract. A digest does not identify or
authenticate its producer.

`receipt` reuses the lifecycle vocabulary from real consumer delivery: `NOT_STARTED`,
`NOT_REQUIRED`, `PENDING`, `CONSUMER_CONFIRMED`, or `FAILED`. A
`CONSUMER_CONFIRMED` receipt identifies the consumer, receipt ID, and time and
binds to the applied effect. This state records a consumer claim under the
domain's receipt rules; it does not cryptographically prove provenance by
itself.

## 2. Required lifecycle relationships

- A pending decision has no decision ID or time, has no effect started, and has
  a `NOT_STARTED` receipt.
- A denied decision MUST have effect `not-started`, no effect ID/result digest,
  and receipt `NOT_REQUIRED`. **Denial means no effect.**
- An allowed decision may have no started effect, a completed applied or
  not-applied effect, or an unknown effect. The envelope MUST not claim
  `CONSUMER_CONFIRMED` unless an effect was applied.
- An applied effect has an effect ID and observation time; receipt is pending,
  confirmed, or failed. A confirmed receipt has an ID, consumer Object Ref,
  and confirmation time.
- All phase identifiers correlate to the same operation: the decision binds
  the request ID, the effect binds the decision ID, and the receipt binds the
  effect ID.

These relationships describe the chain; domain authorities still validate
each message and binding. A missing phase is not silently inferred from a
later one.

## 3. Reuse and domain boundaries

The `seif.workspace.file-capability.v1` family (#95) already defines exact
workspace-file request, decision, consume, effect, and receipt semantics,
including one-use authority and denied-without-side-effect vectors. The CLI
kit proposal #794 (PR #813) defines its own request/consent/effect/receipt
boundary. `seif-protocol-contract` consumers and the CLI
`DeliveryConsumerConfirmed` state (`CONSUMER_CONFIRMED`) provide a real receipt
anchor. Those domain records are inputs to this generic correlation shape;
this contract does not duplicate their fields, grant semantics, signing
requirements, or transport.

Role capability profiles and Build capability profiles remain declarations of
available capabilities, not operation grants. A caller/target reference,
capability label, allowed decision, relation, or receipt alone never authorizes
an operation. Authority stays at the existing control-plane/owner boundary.

## 4. Compatibility and deprecation

Unknown members and lifecycle values are invalid. A breaking wire change uses
a new major schema identifier. Deprecation requires a dated notice, an
old-to-new mapping, and a consumer inventory before removal, under the shared
policy in `spec/core/contracts/README.md`. Domain contracts keep independent
versions and may map only fields whose semantics they own.

## 5. Scope limits

The envelope is not an executor, authority store, token, generic grant,
signature, or durable audit log. It does not authenticate callers, make an
effect happen, create a receipt, or establish cryptographic provenance. Real
producers/consumers must use the existing domain request, decision, effect,
and receipt paths.
