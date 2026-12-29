# Room delivery and session preservation — accepted baseline extension

**Status:** accepted baseline extension (`c20-decision-2026-12-28-sweep-lote-1` #3, rules 20 and 32). This specification composes the existing `seif.read-grant.v1` and `seif.read-decision.v1` from `workstation-read-authorization.md`, the caller/grant binding gap in `seif-cli#729`, and the evidence-read boundary selected by the owner in `seif-engine#271` / `seif-protocol#38`. It does not replace the existing authority formats or claim that the runtime currently authenticates room access.

**Decision sources:** (1) ratified decision `decision-2026-12-07-workstation-read-authorization-promotion`, recorded digest `sha256:9442f90437d980bd08fa3461b362dcb89a0918ecf78c0750344f25de59e1da81`, for adoption of `workstation-read-authorization.md`; (2) the owner decision recorded in `seif-engine#271` comment `issuecomment-7681757360` and `seif-protocol#38` comment `issuecomment-7681757677`: the public evidence URL returns a verification projection, while full payload requires a credential authorized for the evidence workspace, and a foreign-workspace credential receives the same projection as an anonymous request; and (3) `c20-decision-2026-12-28-sweep-lote-1` #3 (rules 20 and 32), promoting the specification to the baseline. Note: runtime room caller/grant binding (`seif-cli#729`) remains an open implementation gap and is not declared delivered here. Recorded digests and public comments are references, not signatures or cryptographic provenance.

Normative words MUST, MUST NOT, SHOULD and MAY are used as described by BCP 14.

## 1. Existing trust contract

The server derives the requester from its trusted authenticator, resolves the target session from its trusted session registry, and loads the resource owner's current grant state. Caller supplied `principal`, `grant`, `role`, `session_id`, `executor_id`, and room labels are not proof. If identity, grant state, target session, classification or the authority source is unknown, deny before returning message text or changing state.

A room message's sender and room membership do not grant a read. The exact `room` resource and `read.room.messages` action use a current `seif.read-grant.v1`; each returned message also has a trusted classification decision within that grant's ceiling. A grant never overrides source redaction or an explicit owner policy denial. `read.room.metadata` does not permit message text. The public denial shape is the uniform content free decision in the existing read authorization contract.

### 1.1 Candidate exact room grant binding

`seif.room.read-grant.v1` specializes the ratified `seif.read-grant.v1` for message delivery. It binds one authenticated requester and target session to one `(workspace_id, room_id)`, the `read.room.messages` action, a classification ceiling, a positive maximum age and an expiry. It carries the owner-controlled source reference and policy pointer. It has no wildcard, role-derived grant, room-membership inference, or caller-supplied requester/target. A separate current revocation record in the same authority source remains required; the immutable grant document is not proof that it is still active.

The Engine's workspace membership result MAY be an additional ceiling check. It is not a substitute for this exact room grant and MUST NOT by itself authorize message bodies. `room:member_perception` is a separate capability and is not inferred from this grant. The runtime derives requester from the authenticated bearer and target session from its trusted live-session registry, then verifies the exact grant and current revocation state before reading message text. Classification is checked per message against both the grant ceiling and trusted source policy. A missing, expired, revoked, mismatched, or unavailable grant denies uniformly before body read.

The schema and vectors below define the accepted baseline contract; runtime Engine routes/tables and CLI membership resolver enforcement remain open until implemented (`seif-cli#729`).

The current `workstation-read-authorization.md` specifies these authority inputs but does not define the pending-delivery envelope, ACK idempotency, or the preservation evidence required before an idle session may be ended. This proposal defines those additions only.

## 2. `seif.room.pending-deliveries.v1`

A delivery producer creates a projection only after it has authorized the exact room read and classified each candidate message from trusted source metadata or the source's classification policy. It MUST bind the response to the authenticated requester, resolved target session, canonical workspace, room resource, read-decision ID and policy revision. The response MUST NOT contain another recipient's private message ID, sender, body or existence.

Ordering is ascending by canonical room sequence; IDs are unique and indexes are contiguous from zero. The policy MUST set positive `max_items` and `max_body_bytes`, a valid classification ceiling and an enabled flag. The producer MUST stop at the first bound and return only a reason code for each omitted message it is authorized to name. A missing or ambiguous classification is excluded as `CLASSIFICATION_UNKNOWN`. A private message not addressed to the target is silently absent, including from exclusions. An absent room or unavailable authority is not an empty successful projection.

This is a next-action projection and MUST NOT advance the legacy unread cursor. The delivery receipt states `read_only`; message ACK is an independent write.

## 3. `seif.room.delivery-ack.v1`

The ACK writer accepts a message ID only when the transport derives the same requester, workspace, target session and room as the original delivery decision, and the current owner policy still permits `ack.room.message` for that exact recipient/message. The caller cannot select a different recipient or use an ACK issued to another session.

ACK is durable and idempotent by `(workspace_id, room_id, target_session_id, message_id)`. A repeated matching ACK returns the original receipt. An unknown message, wrong recipient, expired/revoked grant, stale session, changed room binding or unavailable authority is denied without mutating the ledger. ACKing one ID never advances the byte-offset cursor for other messages. The public denial remains uniform; audit records may contain a bounded reason and correlation ID but never body text or bearer material.

### Candidate request

```json
{
  "schema": "seif.room.delivery-ack.v1",
  "message_id": "m-example-01",
  "delivery_decision_id": "rd-example-01",
  "delivery_digest": "sha256:0000000000000000000000000000000000000000000000000000000000000000"
}
```

Requester, workspace, room and target session are derived from the authenticated transport and saved delivery binding; they are intentionally absent from the request body.

## 4. Session preservation before idle close

`seif.session.preservation-check.v1` is an internal authority decision, not a caller-authored declaration. It is evaluated for the exact live session and correlated to the idle policy revision and observation window. A close is eligible only when all of the following are measured and current:

- the idle threshold and grace period have elapsed, and no owner exemption is active;
- the exact session contract, payload and lineage are readable and bind to the active lease, workspace and target principal;
- no active writer, claim or protected worktree would be discarded;
- either the canonical session contract and payload have a verified durable store receipt, or a copy of the client's own session document has a verified HOST archive receipt with exact byte digest, owner, destination tier and timestamp;
- the supported session lifecycle actuator confirms that the exact session remains active and can be closed without signaling an unrelated process;
- the close transition can be appended to the authority-controlled audit sink.

Any absent, stale, unreadable, mismatched or unavailable observation means `DENY`; preserve the session and record only a bounded reason. Presence `idle`, a missing PID, a caller assertion, or a room message count alone is not sufficient evidence. This contract does not authorize force-kill, archive of another client's document, or automatic fallback to a guessed local path.

A permitted close decision is a one-session, one-use authorization bound to session ID, lease ID, workspace, payload/archive digest, policy revision, expiry and correlation ID. The actuator revalidates the binding immediately before close and rejects a consumed, expired, revoked or changed decision. If revalidation fails, it leaves the session open. There is no side effect before the preservation receipt is durable.

## 5. Candidate schemas and vectors

The schemas in `schemas/room-delivery-and-session-preservation-v1.schema.json` are closed objects with `additionalProperties: false`. The vectors in `vectors/room-delivery-and-session-preservation-v1/` cover the positive and negative semantic cases that JSON Schema cannot express, including exact room-grant binding. A schema-valid vector does not prove a trusted principal, current grant/revocation, durable writer or safe actuator; those require integration tests in the runtime repositories.

### 5.1 Public evidence verification projection

For `GET /v1/evidence/{id}`, an unauthenticated caller receives only the verification projection: evidence ID, canonical digest, signature and public key, verification status, and signing/verification timestamps. The projection MUST omit artifact content, metadata, and any field from which the payload can be reconstructed. A valid credential whose authenticated workspace differs from the evidence workspace receives the same public projection fields as an anonymous request (the verification timestamp may differ). A credential MUST NOT reduce access below the anonymous projection or widen access across workspaces. The full payload MAY be returned only after the Engine resolves the bearer through its trusted credential store and the resulting workspace ID exactly matches the frame's workspace ID. Missing workspace binding, invalid/revoked credentials, or unavailable credential authority yields the public projection, never the payload. This public projection is a verification view, not a `seif.read-grant.v1` for the payload.

The Engine must bind `workspace_id` when evidence is stored; a missing or ambiguous owner binding is never treated as a match. The response projection is defined in the schema. The runtime must verify the signed frame before constructing the projection. The owner decision is tracked at `seif-engine#271`; this text records the accepted contract requirements and does not claim runtime implementation.

Required conformance cases:

1. authorized, bounded, oldest-first pending delivery; stable contiguous indexes and unique IDs;
2. private recipient omitted without an exclusion or existence leak;
3. missing, forged, expired or revoked grant; wrong room/action/session; authority unavailable — uniform denial before body read;
4. unknown/above-ceiling classification, source redaction, item cap and byte cap — excluded without body leakage;
5. ACK succeeds for the exact recipient; retry returns the same receipt; unknown ID, second recipient, stale decision and revoked grant have no ledger/cursor side effect;
6. idle close denied for owner exemption, incomplete idle/grace, absent/unreadable contract/payload/lineage, active writer/claim, unverifiable HOST archive, unavailable audit or changed lease;
7. store-backed and HOST-archive-backed preservation paths allow only an exact one-use close decision; replay and changed payload digest deny;
8. synthetic Confidential canary absent from public default, package, issue projection and runtime log, with each surface tested through its real producer and consumer. The real HOST Confidential asset MUST NOT be used as fixture.
9. anonymous and foreign-workspace evidence reads return the same content-free verification projection; the exact workspace credential may receive payload; credentials never widen access across workspace boundaries.

The room-grant vectors keep caller request fields separate from `authority_state`.
The latter represents Engine-derived identity and target resolution, the live
revocation lookup, authority availability, and Engine evaluation time. A
consumer MUST derive those values from authenticated/session/registry/authority
sources; it MUST NOT accept them from the request body. The fixture oracle checks
the contract's expected decisions from this separation; runtime integration is
proved by the Engine consumer tests.

## 6. Compatibility and non-goals

Legacy `seif room unread` cursors and existing PTY delivery behavior remain intact until an implementation is separately accepted. A projection is not a receipt that an agent understood content. An ACK proves only that the authorized caller acknowledged one delivery ID. It does not certify work, close a conversation, or grant authority.

This proposal introduces no Engine table, HTTP route, process kill behavior, public default, role grant or Host filesystem read. Runtime adapters and persistent writers must be reviewed separately against these contracts. `seif-cli#729`, `seif-engine#262`, `seif-engine#271`, protocol#38, and the owner decisions remain separately tracked; a draft or passing fixture does not close them.
