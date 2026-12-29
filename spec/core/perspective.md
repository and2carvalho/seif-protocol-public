# SEIF perspective

**Status** — Candidate for interoperable implementation. Outside the Protocol v0.1 conformance baseline.

The keywords MUST, MUST NOT, SHOULD and MAY are used as described in
[BCP 14](https://www.rfc-editor.org/info/bcp14).

This profile defines `seif.perspective.v1`: a read-only description of where
the party that asks stands. The party is a human, an agent or a browser
session of the Workstation. The description says who the party is as far as
the producer can tell, where it sits (task, workspace, pod, room), what it
can and cannot do there, which signals of presence and progress the producer
saw and how old they are, what context was last delivered to it, and what the
producer does not know. A human panel and an agent read the same document.

The profile specializes the generic candidate contract in
[`contracts/perspective.v1.md`](contracts/perspective.v1.md). That contract
adds consumer obligations for observer/scope/view, stable selection,
inspectable view filters, freshness and unknown preservation without changing
this wire format.

Candidate JSON Schemas live in `seif-schema/experiments/perspective/`.
Conformance vectors live in
`seif-protocol-contract/corpus/060-perspective/`, outside the conformance
baseline. The document also serves as a source type of the view contract
([`view-manifest.md`](view-manifest.md) section 6), so that a player can show
it as a panel (section 12).

A perspective is an observation, not a credential. It does not authenticate
the party, does not grant or widen anything, and does not prove that work is
running, stopped or finished. A schema check alone does not establish these
properties: the semantic rules of section 13 are normative and a validator
MUST implement them.

## 1. Conventions

- `H(b) = "sha256:" + lowercase_hex(SHA-256(b))`, with 64 hex digits.
- `J(x)` is the UTF-8 encoding of
  [RFC 8785 JCS](https://www.rfc-editor.org/rfc/rfc8785.html), with no BOM
  and no trailing LF. JSON readers and writers follow the interoperable
  number profile and the duplicate-key rule of
  [`asset-versioning.md`](asset-versioning.md). This profile has no number
  that is not an integer.
- A timestamp is RFC 3339. `observed_at` and `valid_until` MUST be UTC with a
  trailing `Z`. A timestamp that a source records (`delivered_at`) keeps the
  offset the source wrote.
- An *id* is a resource identifier of [`environment-graph.md`](environment-graph.md)
  section 2: never an absolute path, a home path, a drive path or a path with
  dot segments.
- A *typed reference* is `kind:id` as in the same section.
- Epistemic states are the vocabulary of [`environment-graph.md`](environment-graph.md)
  section 4: `KNOWN`, `OBSERVED`, `PROVEN`, `DERIVED`, `UNKNOWN`,
  `NOT_PROVEN`, `UNAVAILABLE`.
- A producer MUST emit lists as lists, even when empty, and MUST NOT emit a
  property that this profile does not define. A consumer MUST NOT read a
  property that this profile does not define as part of the format.
- A *subject* is the party the document describes: the one that asked. The
  *producer* is the program that builds the document. An *other* is any
  party that is not the subject.

## 2. What a perspective is not

- **Not authentication.** The subject of an agent is what its environment
  declares (`assurance: declared`). Another process can declare the same
  names. Only a browser session that the listener itself issued is
  `listener-issued`, and that says who holds the session, not who the person
  is.
- **Not authority.** Nothing in a perspective grants, widens or withdraws a
  permission. `limits` reports constraints that other records impose. A
  coordinate says where a resource sits, never who may act on it
  ([`environment-graph.md`](environment-graph.md) section 5.2).
- **Not a verdict on work.** A signal that is old is `stale`. A signal that
  was never seen is `unknown`. Neither means that the work stopped, failed or
  finished (section 8).
- **Not a log.** It describes one instant. It stores nothing and sends
  nothing.

## 3. Document

```json
{
  "schema": "seif.perspective.v1",
  "subject":   {"epistemic": "OBSERVED", "kind": "agent", "assurance": "declared",
                "executor_id": "claude-a1b2", "session_id": "3f2c…", "client": "claude-code", "role": "governance"},
  "situation": {"epistemic": "OBSERVED", "nexus": "host", "workspace": "ws_0123456789abcdef", "pod": null,
                "task": {"cycle_id": "c15", "track": null, "branch": "c15/perspective", "objective": null},
                "room": {"member_id": "claude-a1b2", "role": "agent", "others": 1},
                "member": {"name": null, "role": null}},
  "spaces":    {"membership": {"coord": {"path": […], "key": "…", "digest": "sha256:…", "anchored": false}},
                "layout": {"ref": null}, "attributes": {"ref": null}},
  "limits":    {"epistemic": "DERIVED", "access": "per-verb", "checkout_lease": "self", "own_claims": 1,
                "capabilities": [{"id": "graph-notify", "state": "paused", "source": "daemon-config"}],
                "denied": [{"code": "PATHS_CLAIMED_BY_OTHERS", "source": "claim", "count": 2}]},
  "signals":   {"daemon_heartbeat": {…}, "session_presence": {…}, "claim_renewal": {…}, "activity_evidence": {…}},
  "context":   {"epistemic": "UNKNOWN", "state": "unknown", "trace": null, "delivered": [], "delivered_at": null},
  "origin":    {"producer": "seif-cli", "producer_version": "…", "channel": "cli"},
  "revision": "sha256:…",
  "observed_at": "2026-12-05T12:00:00Z",
  "unknowns": [{"field": "context", "code": "NO_CONTEXT_TRACE"}]
}
```

All properties are required, except `perception` (section 16), which is present
only when the workspace of the subject declares a perception profile. A value the producer does not know is `null` (or,
for a list, an empty list) and has an entry in `unknowns` where section 13 (P3)
says so. A value is never filled in from a guess.

## 4. `subject`

| Property | Meaning |
|---|---|
| `epistemic` | `OBSERVED` when the producer read the identity from the environment or from the listener, `UNKNOWN` when the subject declares nothing |
| `kind` | `agent`, `human` or `workstation-session` |
| `assurance` | `declared`, `listener-issued` or `none` |
| `executor_id` | The executor the environment declares (`SEIF_EXECUTOR_ID`, or the live lease of the process), or `null` |
| `session_id` | The session the environment declares, or `null`. A process-id fallback (`pid-N`) is not a session and is `null` |
| `client` | The client the environment or the connection names (`claude-code`, `codex`, `kiro`, …), or `null` |
| `role` | The role the session was started with (`governance`), or `null` |

- `kind: agent` when the environment declares an executor or a client;
  `human` when it declares neither; `workstation-session` only for a browser
  session of a listener (P7).
- `agent` and `human` have `assurance: declared` when they declare at least
  an executor id, and `none` when they declare nothing. `workstation-session`
  has `listener-issued` and `executor_id: null`.
- The producer reads identity from the records that already exist: the
  executor and session of the environment, the live workspace lease, the
  session the MCP connection materialized. It MUST NOT create a parallel
  identity and MUST NOT write one.

## 5. `situation`

| Property | Meaning |
|---|---|
| `epistemic` | `OBSERVED` when anything was resolved, `UNKNOWN` when nothing was |
| `nexus` | `host` (the only id of this version) or `null` |
| `workspace` | The `workspace_id` of the workspace the subject works in, or `null` |
| `pod` | The pod the workspace declares, or `null` |
| `task` | `cycle_id`, `track`, `branch` and `objective`, each a string or `null`. `cycle_id` and `track` come from the active cycle pointer; `branch` from the working tree; `objective` from the intent the session was launched with |
| `room` | `member_id` and `role` (`human` or `agent`) of the subject in the workspace room, and `others`, the number of other live members. `null` members when the subject has not joined |
| `member` | `name` and `role` of the workspace in the pod it declares, or `null` |

A workspace the subject is not in gives `workspace: null` and the unknown
`WORKSPACE_NOT_RESOLVED`. A browser session is not bound to a workspace: its
`workspace` is `null` with `NOT_BOUND_TO_WORKSPACE`.

A string in this section is free text of a record. It MUST go through the
secret scan and the path rule of [`environment-graph.md`](environment-graph.md)
section 10: a value that fails becomes `null` with the unknown `REDACTED`.

## 6. Three spaces

A perspective names three spaces and keeps them apart, as
[`environment-graph.md`](environment-graph.md) section 5.1 and
[`field-measures.md`](field-measures.md) do:

| Space | Property | Content |
|---|---|---|
| Logical coordinate of belonging | `spaces.membership.coord` | The `coord` of the subject's workspace (or of the nexus, for a browser session), exactly as the graph emits it, or `null` |
| Layout | `spaces.layout.ref` | A reference `view:<view id>` to the view that presents the perspective, or `null` |
| Attribute space | `spaces.attributes.ref` | A reference `field:<id>` to an attribute or affinity space, or `null` |

- Layout and attribute space carry **references only**. They have no
  position, radius, angle, colour, size or any number. Position, radius,
  angle, orbit, colour and size are layout and MUST NOT appear in any
  structure of this profile.
- Moving an element in the layout, or being near it in an attribute space,
  changes nothing in `subject`, `situation` or `limits`. Proximity is neither
  membership nor authorization.
- No `limits` entry names layout or attribute space as its source (P4).

## 7. `limits`

| Property | Meaning |
|---|---|
| `epistemic` | `DERIVED` |
| `access` | `read-only` when the surface can only read (the Workstation), `per-verb` when each verb applies its own gate (CLI, MCP) |
| `checkout_lease` | Who holds the single-writer lease of the working tree: `self`, `other`, `none` or `unknown`. Never the holder's identity |
| `own_claims` | The number of live claims the subject holds, or `null` |
| `capabilities` | The capabilities the host configured, `{id, state, source}`, with `state` `enabled` or `paused` and `source: daemon-config`, in byte order of `id` |
| `denied` | What the subject cannot do now, and why |

A `denied` entry is `{code, source, count?}`:

| `code` | `source` | When |
|---|---|---|
| `SURFACE_READ_ONLY` | `surface` | The surface offers no write (`access: read-only`) |
| `CHECKOUT_HELD_BY_OTHER` | `checkout-lease` | `checkout_lease` is `other` |
| `PATHS_CLAIMED_BY_OTHERS` | `claim` | Other parties hold live claims. `count` is the number of claimed paths, at least 1 |

`denied` has one entry per code, in byte order of `code`. It reports a
constraint that exists; it does not enumerate what a verb would refuse.
`capabilities` are the host's configuration. A paused capability is not a
failure and an enabled one is not a promise that it runs.

## 8. `signals`

Four signals, kept apart because each says something different and none of
them stands for another:

| Signal | What it observes | Sources |
|---|---|---|
| `daemon_heartbeat` | That the host daemon answered | `daemon-probe` (the producer asked the daemon), `daemon-process` (the daemon reports itself) |
| `session_presence` | That the subject's session has a live holder | `workspace-lease` (the live lease of the session), `room-member` (a live room member), `session-registry` (the entry the client wrote), `listener-session` (the browser session of the listener) |
| `claim_renewal` | That the claims the subject holds are renewed | `claim-record` |
| `activity_evidence` | That the subject produced output or progress | `room-output` |

A signal is:

| Property | Meaning |
|---|---|
| `state` | `fresh`, `stale` or `unknown` |
| `source` | One of the sources of that signal, or `null` |
| `observed_at` | When the producer saw the evidence (for a probe) or when the source recorded it (for a record), or `null` |
| `validity_from` | `source` when the source declares how long the evidence holds (a claim expires), `reader` when the producer sets the window, or `null` |
| `valid_until` | The instant at which the evidence stops being current, or `null` |
| `items` | Optional. `{total, fresh, stale}` when the signal summarizes several records |

Rules (P2):

- `fresh`: `observed_at` and `valid_until` are present, and
  `observed_at ≤ perspective.observed_at < valid_until`. The boundary is
  exclusive, as for a claim.
- `stale`: `observed_at` and `valid_until` are present, and
  `perspective.observed_at ≥ valid_until`.
- `unknown`: `valid_until` is `null`, and there is an entry in `unknowns`
  with the field `signals.<name>` (P3).
- A producer MUST NOT turn a signal that expired into `unknown` to hide it,
  and MUST NOT turn `stale` or `unknown` into any word for stopped, dead,
  idle, failed or done. The format has no such state.
- `stale` says that the evidence is old. It does not say what the party is
  doing. A reader that needs to know asks the party.
- For `claim_renewal` with several claims, `observed_at` is the latest
  renewal, `valid_until` the earliest expiry, `state` is `fresh` only when
  every claim is fresh and `stale` when at least one is not, and `items` has
  the counts.
- For `session_presence`, a producer that has several sources takes the first
  it finds in the order `workspace-lease`, `room-member`, `session-registry`.
  A live holder is seen at the instant of the read. A session entry is the
  instant the client wrote, and nobody renews it after the start.
- The validity window that a producer sets itself (`validity_from: reader`) is
  its own policy. The reference producer uses 30 seconds for a daemon answer,
  60 seconds for a live holder, 900 seconds for a session entry and 300 seconds
  for the last output. A window is not a promise about the party.
- The producer does not invent a heartbeat. When a source records none (a
  session entry that nobody renews), the signal is what that record says, with
  its own `valid_until`. It becomes `stale` after that, and the party may be
  perfectly alive.

## 9. `context`

What was last delivered to the subject as context.

| Property | Meaning |
|---|---|
| `epistemic` | `OBSERVED` with a trace, `UNKNOWN` without |
| `state` | `known` when a trace of a delivery to this subject exists, otherwise `unknown` |
| `trace` | The id of the trace, or `null` |
| `delivered` | Typed references of what was delivered, in the order of delivery. Empty when `unknown` |
| `delivered_at` | When the source recorded the delivery, or `null` |

`state: unknown` has `trace: null`, `delivered: []`, `delivered_at: null` and
the unknown `NO_CONTEXT_TRACE`. A producer without a trace of delivery MUST
say `unknown`: it MUST NOT reconstruct what was delivered from what the
policy would select now. The chain from eligibility to delivery is outside
this version.

## 10. `origin`, `revision`, `observed_at`, `unknowns`

- `origin` is `{producer, producer_version, channel}`. `channel` is `cli`,
  `mcp` or `workstation`: the surface through which the subject asked.
- `observed_at` is the instant the producer built the document.
- `revision` is `H(J(x))` where `x` is the document with the top-level
  `revision` removed and every property named `observed_at` or `valid_until`
  removed at any depth (P6). It changes when what is said changes, including
  a signal that moves from `fresh` to `stale`, and not when time passes
  without a change of state.
- `unknowns` lists why a value is missing: `{field, code, detail?}`. `field`
  is the path of the value in the notation of this document
  (`signals.claim_renewal`, `situation.task.cycle_id`). `detail` is fixed text
  without paths, ids or names. The list has no repeated pair and is in byte
  order of `field`, then `code`.

| Code | When |
|---|---|
| `NOT_IN_SOURCE` | The source does not record the value |
| `NO_OBSERVATION_CHANNEL` | The producer has no channel to the source |
| `SOURCE_UNREADABLE` | A file exists and could not be read or parsed |
| `REDACTED` | A value failed the secret scan or the path rule and was removed |
| `IDENTITY_NOT_DECLARED` | The environment declares no executor, session or client |
| `WORKSPACE_NOT_RESOLVED` | The subject is not inside a workspace |
| `NOT_BOUND_TO_WORKSPACE` | The subject is a browser session, which belongs to no workspace |
| `DAEMON_NOT_REACHABLE` | The daemon did not answer. This is not evidence that it stopped |
| `PRESENCE_NOT_OBSERVED` | No record of a live holder of the session |
| `NO_CLAIM_HELD` | The subject holds no claim, so there is nothing to renew |
| `NO_ACTIVITY_RECORDED` | No source recorded output or progress for the subject |
| `NO_CONTEXT_TRACE` | No trace of a delivery to the subject |

## 11. Who sees what

A perspective is filtered by who asks. The producer builds it for the subject
and for no one else.

- **Own records only.** It reads, for the subject, the subject's own records:
  identity, claims, lease, room membership, session entry, trace.
- **Others are counts.** Other parties appear only as a number
  (`room.others`, `denied[].count`, `checkout_lease: other`). Their
  identifiers, sessions, claim ids, paths, intents and messages are never in
  the document (P8). Whether a count may be shown is decided before it is
  computed.
- **A browser session is not an agent.** For `workstation-session` the
  subject is the session, the producer does not read any agent's record, and
  `channel` is `workstation` (P7). A session sees its own document and no
  other session's.
- **Secrets and paths.** No string of the document contains an absolute path,
  a drive path, a user name, a host name, a credential or a token. A value
  that would is removed and reported as `REDACTED`. The final document is
  scanned once more before it leaves the producer, and a document that fails
  is not sent.
- **Refusal does not leak.** A producer that cannot build the document answers
  with a fixed message, not with the text of the failure.

## 12. Source type for views

A player that implements [`view-manifest.md`](view-manifest.md) can present the
perspective as a panel. The source type definition is in the corpus
(`valid/source-types/seif.perspective.v1.source-type.json`):

- `id: seif.perspective.v1`, `producer.adapter: http-json`, no parameters.
  The player reads it from its own local listener, and the subject is the
  session of the browser. It is not an agent.
- Outputs, all `record`: `subject`, `situation`, `signals` and `limits`, each
  at the path of the same name. A panel picks fields by option, for example
  `signals.claim_renewal.state`.
- `freshness`: `observed_at` from the response field `observed_at`, with
  `max_age_seconds` 30. A player shows an older document as `stale`, as R18
  of the view manifest says.
- No operation. The perspective is read-only.

## 13. Semantic rules

These rules are normative in addition to the schemas. A validator reads the
file (P1), checks the schema, and, when the schema accepts the value, checks P2
to P8 and reports every rule that fails. The code `SCHEMA` means the schema
refused the value, and nothing else is reported then. A file that breaks P1 is
read leniently (the last duplicate wins) so that the rest can still be checked.

When `perception` is present (section 16), the rules Q6 to Q10 of
[`perception-profile.md`](perception-profile.md) apply to it as well, and a validator
reports them with their own codes.

**P1 · Reading.** The file is UTF-8 without a byte order mark, with no
duplicate key in an object, and its numbers are integers in
`[-9007199254740991, 9007199254740991]`.

**P2 · Signals.** Each signal satisfies section 8: `fresh` and `stale` have
`observed_at`, `valid_until` and `source`; `fresh` has
`observed_at ≤ perspective.observed_at < valid_until`; `stale` has
`perspective.observed_at ≥ valid_until`; `unknown` has `valid_until: null`.
A signal that is expired and asserted `fresh` breaks P2, and so does one that
is `fresh` with an `observed_at` in the future.

**P3 · Unknowns are explicit.** Each of these has an entry in `unknowns` with
that exact `field`: every signal in `unknown`, `context` when its `state` is
`unknown`, and each of `subject.executor_id`, `subject.session_id` and
`situation.workspace` when `null`. Every entry of `unknowns` points at a value
that is `null`, `unknown` or empty: an entry for a signal that is `fresh` or
`stale` breaks P3.

**P4 · Authority has no spatial source.** A `limits` entry has a source from
the closed sets of section 7. A source that names layout, attribute space or
proximity is not one of them. `denied` entries pair `code` and `source` as
the table of section 7 says, and a `PATHS_CLAIMED_BY_OTHERS` entry has
`count`. The schema enforces this with closed sets and the pairing. A
validator that does not run the schema applies the rule itself.

**P5 · Order.** `capabilities` are in byte order of `id`, `denied` in byte
order of `code`, `unknowns` in byte order of `field` then `code` without a
repeated pair.

**P6 · Revision.** `revision` is the value of section 10.

**P7 · Subject and surface.** `channel: workstation` if and only if `kind` is
`workstation-session`. A `workstation-session` has `assurance:
listener-issued`, `executor_id: null`, `access: read-only`, `workspace: null`
and a `SURFACE_READ_ONLY` entry in `denied`. A subject with `kind: agent` or
`human` has `assurance: declared` when `executor_id` is present and `none`
when it is not.

**P8 · No other party.** No string of the document contains an identifier of
a party that is not the subject: an executor id, a session id, a claim id or
a path that the producer knows from another party's record. The validator
checks it against the identifiers it is given for the case.

## 14. What this profile does not assert

- **Identity.** A declared subject can be wrong. `assurance` says how the
  producer learned the name, not that the name is true.
- **Work.** No signal says that work is happening, paused, stopped or done.
  `fresh` says that the evidence is still inside its validity, and nothing
  more.
- **Completeness.** A document with unknowns is a true, partial one. It is
  not an error.
- **Delivery.** `context: unknown` does not say nothing was delivered. It says
  there is no trace.
- **Layout and proximity.** The three spaces are separate. A position in one
  says nothing in the others.
- **Remote hosts.** A perspective describes the host that produced it. A
  remote host that cannot be reached is `unknown`, never stopped.

## 15. Out of scope

- Events that push a change of perspective to an agent. They are
  [`perception-profile.md`](perception-profile.md) section 5.
- The explanation chain from eligibility to delivered context.
- Signatures over a perspective.
- Any write: renewing a claim, joining a room, sending a heartbeat. A perspective
  only reads. What a host applies for a profile is described in
  [`perception-profile.md`](perception-profile.md), and the perspective shows
  the result.

## 16. Perception (optional)

A perspective MAY carry `perception`: the `seif.perception-resolution.v1` of
[`perception-profile.md`](perception-profile.md) for its subject. For each item
that the project's profile requests, it shows what was requested, what the host
allows, what is enabled and what is effective, with the reason of each.

- The property is present only when a profile is declared for the workspace
  of the subject. A producer that has none omits it. A perspective of a browser
  session of the Workstation omits it.
- `perception.scope` equals `situation.workspace` and `situation.task.cycle_id`.
- The profile requests and never authorizes: `limits` does not change because
  a profile asked for something, and `perception` adds no entry to `unknowns`.
- The signals of section 8 stay what they are. `signals.claim_renewal` is the
  evidence of the claim records whoever renewed them. A resolution item for
  `claim_renewal` says whether the host applies a renewal and what it observes.
