# SEIF perception profile

**Status** — Normative for interoperable implementation (ratified via `decision-2026-12-21-contracts-v1-ratification`, DRAFT rev `sha256:de189c37155ecfe914fba3eb64621d378ff9c9a9ced847a54357f026a3e0cbb7`, ratified rev `sha256:53a126acd3e1afc63cfe8785bfdbaaeb684acc83a897881903c43d8653b65fae`, `owner:c5fdab2564f735d1`, `2026-12-21T21:49:39.31775Z`). Outside the Protocol v0.1 conformance baseline.

The keywords MUST, MUST NOT, SHOULD and MAY are used as described in
[BCP 14](https://www.rfc-editor.org/info/bcp14).

This profile defines three wire formats that work together:

- `seif.perception-profile.v1`: what a project **asks** for a consumer and a
  task. Which signals it wants kept alive, which events it wants to hear, how
  often, for how long, where it stops and what happens when it fails.
- `seif.perception-resolution.v1`: what a host **answers**, item by item:
  requested, allowed, enabled and effective, each with its reason.
- `seif.perception-event.v1`: what a host **pushes** to an agent when something
  that the profile asked about changes, with the rules to resynchronize after a
  loss.

It extends [`perspective.md`](perspective.md) (`seif.perspective.v1`), which
describes where the party that asks stands. A perspective can carry a
resolution (section 9). Decision D11 of phase 8 (amendment
`amend-001-percepcao-situada`) is the source of the requirements.

Candidate JSON Schemas live in `seif-schema/experiments/perception/`.
Conformance vectors live in
`seif-protocol-contract/corpus/061-perception-profile/`, outside the
conformance baseline. A schema check alone does not establish the properties
below: the semantic rules of section 10 are normative and a validator MUST
implement them.

## 1. The central rule

**A profile requests. It never authorizes.**

- A profile has no property that grants, allows, signs or carries a credential.
  Its format is closed: a property that this profile does not define makes the
  document invalid.
- What a host actually does for a request depends on its own policy, on the
  credentials it holds and on the capabilities that its operator turned on. A
  host MAY refuse any request, MAY lower a validity and MUST NOT raise
  anything the profile asked.
- A request that names another task or another workspace than the one of the
  consumer is refused (`allowed: false`) with a reason. It is never granted
  because the profile wrote it.
- Moving, reordering or copying a profile to another consumer does not change
  what that consumer is allowed to do.

The host answers with four separate facts for every item, and they do not stand
for one another:

| Fact | Question it answers |
|---|---|
| `requested` | What did the profile ask? |
| `allowed` | Do the policy and the capabilities of this host permit it for this consumer? |
| `enabled` | Is the host applying it now? |
| `effective` | What is observed: how old is the evidence, and until when does it hold? |

## 2. Conventions

- `H(b)`, `J(x)`, the timestamp rules, the *id* and the epistemic vocabulary are
  those of [`perspective.md`](perspective.md) section 1. This profile has no
  number that is not an integer.
- A *key* is a lowercase name, `^[a-z][a-z0-9_.-]{0,63}$`.
- A producer MUST emit every property of an object and MUST NOT emit a property
  that this profile does not define. A value that is not known is `null` or an
  empty list.
- The *consumer* is the party the profile is for: an agent or a human. The
  *subject* of a resolution is the consumer that asked. A *host* is the program
  and the machine that applies the profile (the daemon of a workstation).
- An *item* is one request of a profile: a *signal item* or an *event item*.

## 3. Profile document

```json
{
  "schema": "seif.perception-profile.v1",
  "profiles": [
    {
      "id": "agent-c15",
      "consumer": {"kind": "agent", "client": null, "role": null},
      "task": {"cycle_id": "c15"},
      "signals": [
        {"id": "claim-keepalive", "signal": "claim_renewal",
         "interval_seconds": 120, "validity_seconds": 600,
         "scope": {"task": "own", "workspace": "own"},
         "stop": {"when": ["claim-released", "session-ended"], "at": null},
         "on_failure": {"action": "report", "after": 3}}
      ],
      "events": [
        {"id": "my-signals", "source": "signals",
         "interval_seconds": 30, "validity_seconds": 120,
         "scope": {"task": "own", "workspace": "own"},
         "stop": {"when": ["session-ended"], "at": null},
         "on_failure": {"action": "report", "after": 3}}
      ]
    }
  ]
}
```

A project declares the document. The reference producer reads it from
`seif-perception.json` at the root of the workspace, a regular file of at most
64 KiB. The location is not part of the wire format.

### 3.1 Profile

| Property | Meaning |
|---|---|
| `id` | A key. Unique in the document |
| `consumer` | Who the profile is for: `kind` (`agent` or `human`), `client` and `role`, the last two a key or `null` for any |
| `task` | `cycle_id`, the cycle the profile is for (an id of the same form as a scope id), or `null` for any task |
| `signals` | The signal items |
| `events` | The event items |

A profile applies to a subject when the `kind` is the subject's, and each of
`client`, `role` and `cycle_id` is `null` or equal to the subject's. No two
profiles of a document can apply to the same subject (Q5), so there is no
precedence to resolve.

### 3.2 Item

Both kinds of item have the same request fields:

| Property | Meaning |
|---|---|
| `id` | A key. Unique among all items of the profile |
| `scope` | `task` and `workspace`: the word `own` (the task or workspace of the consumer) or an id that names one: letters, digits, `.`, `_`, `:` and `-`, at most 128 characters, never a path |
| `interval_seconds` | How often the host should apply the item, 1 to 86400 |
| `validity_seconds` | How long the evidence that the item produces holds, 1 to 86400, at least `interval_seconds` |
| `stop` | When the host stops applying the item (3.3) |
| `on_failure` | What happens when applying the item fails (3.4) |

A *signal item* adds `signal`:

| `signal` | What the host does when it applies it |
|---|---|
| `daemon_heartbeat` | The daemon records that it ran, for this consumer, at this instant |
| `session_presence` | The daemon checks that the session of the consumer has a live holder and records the instant |
| `claim_renewal` | The daemon renews the claims that the consumer holds and that are still live, so that they expire `validity_seconds` after the renewal |

An *event item* adds `source`:

| `source` | What the consumer is told |
|---|---|
| `signals` | That a signal item of the profile changed state, failed or stopped |
| `graph` | That the environment graph changed in a way that touches the workspace of the consumer. It is a hint: it names nothing |
| `task` | That the active task of the workspace changed |

For an event item, `interval_seconds` is how often the host looks at the source
and `validity_seconds` is how long a silence can be trusted after it looked.
No event does not mean no change unless the channel is fresh (section 7).

### 3.3 `stop`

`stop` is `{when, at}`:

- `when` is a list without repetition of `claim-released` (the consumer held
  claims and now holds none; only for `claim_renewal`), `task-ended` (the active
  task is no longer the one the item started under) and `session-ended` (the
  session of the consumer has no live holder).
- `at` is a UTC timestamp or `null`: the host stops applying the item at that
  instant.

An item has at least one condition: `when` is not empty or `at` is not `null`
(Q3). A request that never ends is not valid. A stop is the host ending its own
application of the item. It says nothing about the work of the consumer.

A host stops applying every item when the session of the consumer has no live
holder, whether or not `session-ended` is listed: there is no consumer left to
apply it for. The condition exists so that a profile can say so.

### 3.4 `on_failure`

`{action, after}`. After `after` consecutive failures to apply the item, the
host does `action`: `report` (tells the consumer through an event of `source:
signals` and keeps trying) or `stop` (reports and stops applying the item). A
successful application resets the count.

## 4. Resolution document

```json
{
  "schema": "seif.perception-resolution.v1",
  "profile": {"id": "agent-c15"},
  "reason": null,
  "scope": {"workspace": "ws_0123456789abcdef", "task": "c15"},
  "daemon": "reachable",
  "observed_at": "2026-12-05T12:00:00Z",
  "items": [
    {"id": "claim-keepalive", "type": "signal", "name": "claim_renewal",
     "requested": {"interval_seconds": 120, "validity_seconds": 600,
                   "scope": {"task": "own", "workspace": "own"},
                   "stop": {"when": ["claim-released"], "at": null},
                   "on_failure": {"action": "report", "after": 3}},
     "allowed": {"allowed": true, "reason": null,
                 "granted": {"interval_seconds": 120, "validity_seconds": 600}},
     "enabled": {"enabled": true, "reason": null},
     "effective": {"state": "fresh", "source": "claim-record",
                   "observed_at": "2026-12-05T11:59:00Z", "validity_from": "source",
                   "valid_until": "2026-12-05T12:09:00Z", "reason": null}}
  ]
}
```

| Property | Meaning |
|---|---|
| `profile` | `{id}` of the profile that applies to the subject, or `null` |
| `reason` | Why `profile` is `null`: `NO_PROFILE_DECLARED`, `NO_PROFILE_FOR_SUBJECT`, `PROFILE_INVALID`, or `null` when a profile applies |
| `scope` | The workspace and the task (cycle) of the subject, each an id or `null`. It is what `own` means |
| `daemon` | `reachable` when the producer reached the host daemon, `unreachable` when it did not. `unreachable` is not evidence that the daemon stopped |
| `observed_at` | The instant of the resolution |
| `items` | One entry per item of the applying profile, in byte order of `id`. Empty when `profile` is `null` |

An item entry has `id`, `type` (`signal` or `event`), `name` (the `signal` or the
`source`) and the four facts:

### 4.1 `requested`

The item as the profile wrote it: `interval_seconds`, `validity_seconds`,
`scope`, `stop` and `on_failure`. The producer copies it and changes nothing.

### 4.2 `allowed`

`{allowed, reason, granted}`.

- `allowed: false` has a `reason` and `granted: null`. The reasons:

  | Reason | When |
  |---|---|
  | `SCOPE_OTHER_WORKSPACE` | `scope.workspace` names a workspace that is not the subject's |
  | `SCOPE_OTHER_TASK` | `scope.task` names a task that is not the subject's |
  | `WORKSPACE_NOT_RESOLVED` | The subject is in no workspace, so there is nothing for `own` to mean |
  | `IDENTITY_NOT_DECLARED` | The item acts on claims of the consumer and the consumer declares no executor |
  | `SURFACE_READ_ONLY` | The surface that asked can only read and the item writes (`claim_renewal`) |
  | `CAPABILITY_ABSENT` | The host has no capability that carries this item |
  | `INTERVAL_BELOW_FLOOR` | The host does not apply an item more often than its floor |
  | `INTERVAL_ABOVE_CEILING` | The interval is longer than the host keeps evidence |

- `allowed: true` has `granted`, `{interval_seconds, validity_seconds}`. The
  interval is the requested one. The validity is the requested one or lower. A
  validity that was lowered has `reason: CLAMPED`, otherwise `reason` is
  `null`. A host never grants more than was asked (Q6).
- The checks of scope come first: a request that names another task or workspace
  gets `SCOPE_OTHER_TASK` or `SCOPE_OTHER_WORKSPACE` whatever else holds.
- The floor, the ceiling and the capabilities are the host's policy. The
  reference producer uses a floor of 15 seconds and a ceiling of 3600 seconds.
  They are not normative.

### 4.3 `enabled`

`{enabled, reason}` with `enabled` `true`, `false` or `null` (the producer could
not tell).

| `enabled` | `reason` |
|---|---|
| `true` | `null` |
| `false` | `NOT_ALLOWED` (the item is not allowed), `CAPABILITY_PAUSED` (the operator of the host turned the capability off), `NO_CLAIM_HELD` (nothing to renew), `STOPPED_AT`, `STOPPED_CLAIM_RELEASED`, `STOPPED_TASK_ENDED`, `STOPPED_SESSION_ENDED` (a stop condition of the item holds) or `FAILURE_LIMIT_REACHED` |
| `null` | `DAEMON_NOT_REACHABLE` (the host daemon did not answer) or `NOT_REPORTED_BY_DAEMON` (it answered and does not report this item) |

`enabled: true` requires `allowed: true` (Q6). An item that is not allowed is
never enabled, whatever the capabilities are. `STOPPED_*` and
`FAILURE_LIMIT_REACHED` are the host ending its own application. They say
nothing about whether the consumer's work stopped.

### 4.4 `effective`

What is observed, in the vocabulary of the signals of
[`perspective.md`](perspective.md) section 8:

| Property | Meaning |
|---|---|
| `state` | `fresh`, `stale` or `unknown`. No other: there is no state for stopped, dead or done |
| `source` | Where the evidence comes from, or `null` |
| `observed_at` | When the evidence was seen, or `null` |
| `validity_from` | `source` (the source declares how long it holds, as a claim expiry does), `reader` (the producer set the window) or `profile` (the window is the `validity_seconds` that the host granted), or `null` |
| `valid_until` | The instant the evidence stops being current, or `null` |
| `reason` | Why the state is `unknown`: `NOT_ALLOWED`, `DAEMON_NOT_REACHABLE`, `NO_CLAIM_HELD`, `PRESENCE_NOT_OBSERVED`, `NO_OBSERVATION`, or `null` |

- `source` is one of `daemon-probe` (the producer asked the daemon),
  `daemon-process` (the daemon reports itself), `workspace-lease`, `room-member`,
  `session-registry`, `claim-record`, `graph-watch` (the daemon looked at the graph)
  or `task-pointer` (the daemon read the active task), or `null`.
- `fresh` and `stale` have `source`, `observed_at`, `validity_from` and
  `valid_until`, and `reason: null`. `fresh` holds while
  `observed_at ≤ resolution.observed_at < valid_until`; `stale` from `valid_until`
  on. `unknown` has `valid_until: null` and a `reason` (Q7).
- An expired signal is `stale`. A signal never seen is `unknown`. Neither is a
  verdict on the consumer. The format has no word for stopped or done.
- A denied item has `effective.state: unknown` with `reason: NOT_ALLOWED`: the
  host reads nothing for an item it does not allow (Q6).
- For `claim_renewal` the evidence is the claim record, with the validity that
  the record declares (`validity_from: source`), whoever renewed it. For
  `daemon_heartbeat` and `session_presence` that the host applies, the evidence
  is the host's own application, valid for the granted `validity_seconds`
  (`validity_from: profile`). When the host does not apply the item, the
  producer reports the observation it can make itself (a probe of the daemon, a
  live lease) with its own window.
- For an event item, `observed_at` is the last instant the host looked at the
  source, and the channel is `fresh` until `observed_at` plus the granted
  validity. A channel that is `stale` or `unknown` says that the absence of
  events proves nothing.

## 5. Event document

```json
{
  "schema": "seif.perception-event.v1",
  "daemon_instance": "9f2c41aa0b7d3e11",
  "kind": "change",
  "source": "signals",
  "counter": 7,
  "previous_counter": 6,
  "observed_at": "2026-12-05T12:01:00Z",
  "changes": [
    {"item": "claim-keepalive", "kind": "state", "from": "fresh", "to": "stale",
     "reason": null, "count": null}
  ],
  "snapshot": null,
  "reason": null
}
```

| Property | Meaning |
|---|---|
| `daemon_instance` | 16 hex digits, one per start of the daemon |
| `kind` | `change`, `resync` or `stopped` |
| `source` | `signals`, `graph` or `task` for a `change`, otherwise `null` |
| `counter` | A counter of the events of the consumer's stream, at least 1. The first value is 1, and it grows by one with each event |
| `previous_counter` | The `counter` of the event before this one, `null` for a `resync` |
| `observed_at` | When the host produced the event |
| `changes` | For a `change`, the changes (5.1), at least one. Empty otherwise |
| `snapshot` | For a `resync`, the resolution document of the consumer. `null` otherwise |
| `reason` | For `stopped`, `session-ended` (the session of the consumer has no live holder) or `profile-changed` (the profile that applied was removed or is another one now, or the host stopped applying profiles because its perception capability was paused). `null` otherwise |

### 5.1 Changes

A change is `{item, kind, from, to, reason, count}`. `item` is the id of an item
of the applying profile. Unused properties are `null`.

| `kind` | Properties | Meaning |
|---|---|---|
| `state` | `from` and `to`: signal states, different | A signal item moved from one state to another |
| `failure` | `count`, at least 1; `reason: APPLY_FAILED` | `after` consecutive failures to apply the item were reached |
| `stopped` | `reason`: a stop condition (`claim-released`, `task-ended`, `session-ended`, `at`, `failure-limit`) | The host stopped applying the item |
| `hint` | `reason`: `GRAPH_CHANGED` or `TASK_CHANGED` | The thing that an event item watches changed. It names nothing else |

A host MUST NOT send an event for something that did not change. A heartbeat
that renews a signal that stays `fresh` is **not** an event: heartbeats stay in
the host, and the consumer reads their effect in `effective`. A consumer MUST
NOT put a heartbeat in a prompt.

### 5.2 Following a stream

A consumer holds the `daemon_instance` and the `counter` of the last event it
applied, and treats an event as a hint, never as a store. Q11 says when to
apply an event and when to read again. In short: apply a `change` only when it
chains (`previous_counter` is the `counter` held, same instance). Any other case (a jump of
`counter`, another instance, an event that does not parse, a connection that ended
and came back) means that something was lost, and the consumer asks for a
resolution again. A new subscription starts with a `resync` that carries the
resolution, so that a reconnection resynchronizes without a separate read. A
`stopped` event ends the stream.

### 5.3 What an event never holds

An event has no identifier of any party (executor, session, claim, path), no
name of a task or workspace other than through the `item` ids of the profile of
the consumer, and no text of a record. A host filters by authorization and
relevance **before** it builds the event (section 8).

## 6. Signals the profile can keep alive

The three signal items correspond to the first three signals of the perspective
(section 8 of [`perspective.md`](perspective.md)). They stay apart:

- `daemon_heartbeat` is that the **daemon** ran for this consumer. It says
  nothing about the consumer.
- `session_presence` is that the **session** has a live holder. It is not a
  heartbeat of the daemon and not a renewal of a claim.
- `claim_renewal` is that the **claims** are renewed. The host renews claims that
  already exist, with the existing renewal of the claim store. It creates no
  claim, no second kind of lease and no second clock.
- Evidence of **activity or progress** (`activity_evidence`) is not a signal
  item: no host can keep it alive. It is only observed.

A host MUST NOT renew a claim that is expired or released, and MUST NOT renew a
claim of another executor.

## 7. Staleness

- A signal or a channel whose evidence is past `valid_until` is `stale`.
- A host that cannot be reached is `unknown`. The consumer says `daemon:
  unreachable`, never `stopped`.
- `stale` and `unknown` do not say what the consumer is doing. A reader that
  needs to know asks the consumer.

## 8. Who sees what

- **A profile is the project's text.** The consumer reads its own profile. A
  resolution never carries the requests of another consumer.
- **Isolation by task.** The host keeps one stream and one state per consumer
  (workspace and executor). An event, a snapshot or a state of one consumer is
  not handed to another one. Two tasks on the same host do not see each other's
  signals. No grant between tasks exists in this version: a request for another
  task or workspace is always refused (`SCOPE_OTHER_TASK`,
  `SCOPE_OTHER_WORKSPACE`).
- **Authorization before relevance.** The host first decides what the consumer
  may receive (allowed and enabled items), then what is relevant (an event of a
  watched source, for the consumer's own scope). What is neither is not sent and
  not counted in an event.
- **The identity is declared.** On the local socket of the host the consumer
  declares a workspace and an executor. As for a perspective, that is
  `declared`, not authenticated. The same executor in two workspaces is two
  consumers, and a consumer is served only for the pair it declares.
- **Residual risk: the trust boundary is the operating-system user.** A process
  of the same user can declare the workspace and executor of another task and
  read that consumer's stream and state. The exposure is the one of the files
  that a task already leaves readable for that user (its claim records) and of
  the socket of the daemon, which only that user can open. Nothing in this
  profile is authentication, and a host MUST NOT present it as one. A host MAY
  harden it (for example, by checking that the peer process belongs to the live
  lease of the consumer) without changing the format.
- **Wildcards do not widen.** A subscription to every topic of the bus does
  not receive these events.

## 9. In a perspective

A perspective ([`perspective.md`](perspective.md)) MAY carry the property
`perception`, the resolution of this profile for its subject. It is the only
optional property of that format. A producer that has a profile for the
workspace of the subject emits it, and one that has none (or that describes a
browser session) omits it. When present:

- It is part of the document and of its `revision` (the timestamps at any depth
  are not).
- Its `scope` is the `situation.workspace` and `situation.task.cycle_id` of the
  same document (Q10).
- It adds nothing to `unknowns`: each item says why it is unknown.

## 10. Semantic rules

These rules are normative in addition to the schemas. A validator reads the file
(Q1), checks the schema, and, when the schema accepts the value, checks the
rules of the document and reports every rule that fails. The code `SCHEMA`
means that the schema refused the value, and nothing else is reported then. A
file that breaks Q1 is read leniently (the last duplicate wins) so that the rest
can still be checked.

**Q1 · Reading.** UTF-8 without a byte order mark, no duplicate key in an
object, integers in `[-9007199254740991, 9007199254740991]`.

**Q2 · Order and uniqueness** (profile). `profiles` are in byte order of `id`,
without a repeated `id`. In a profile, `signals` and `events` are each in byte
order of `id`, and no `id` is used twice among the signals and the events
together.

**Q3 · Cadence and stop** (profile). Each item has `validity_seconds ≥
interval_seconds`, at least one stop condition (`when` not empty or `at` not
`null`), no repeated entry in `when`, and `claim-released` only on a
`claim_renewal` item.

**Q4 · A request is not authority** (profile). The schema closes every object
and every set of values, so that no property can grant or authorize, and no
string is a path or a secret. A validator that does not run the schema applies
the same check itself.

**Q5 · One profile per subject** (profile). No two profiles can apply to the same
subject: two profiles with the same `consumer.kind` overlap when each of `client`,
`role` and `task.cycle_id` is `null` in at least one of them or equal in both.
Overlap is not allowed.

**Q6 · The chain** (resolution). For each item, `allowed: false` has a
`reason`, `granted: null`, `enabled: false` with `NOT_ALLOWED`, and `effective`
unknown with `NOT_ALLOWED`. `allowed: true` has `granted` with the requested
interval and a validity that is not above the requested one and not below the
interval; `reason` is `CLAMPED` if and only if the validity was lowered, and
`null` otherwise. `enabled: true` requires `allowed: true`, and `NOT_ALLOWED` is
the reason of an item that is not allowed and of no other. `requested` is a copy
of the item of the profile, so `granted` never exceeds it.

**Q7 · Evidence** (resolution). Each `effective` satisfies section 4.4:
`fresh` and `stale` have `source`, `observed_at`, `validity_from` and
`valid_until`; `fresh` has `observed_at ≤ resolution.observed_at < valid_until`;
`stale` has `resolution.observed_at ≥ valid_until`; `unknown` has `valid_until:
null`, and a `reason` that is not `null`.

**Q8 · Reasons** (resolution). A `profile` of `null` has a `reason` and no
items. A `profile` that is not `null` has `reason: null`. (The reasons that
belong to `enabled: true`, `false` and `null`, and the `reason` of an `unknown`
observation, are the closed sets of section 4 and are enforced by the schema.)

**Q9 · Order** (resolution). `items` are in byte order of `id`, without
repetition.

**Q10 · Scope** (resolution). When `scope.workspace` is `null`, every item is
`allowed: false` with `WORKSPACE_NOT_RESOLVED`. Otherwise an item whose
`requested.scope.workspace` is not `own` and not `scope.workspace` of the
resolution is `allowed: false` with `SCOPE_OTHER_WORKSPACE`; else an item whose
`requested.scope.task` is not `own` and not `scope.task` is `allowed: false` with
`SCOPE_OTHER_TASK`. The workspace comes first. An item that names neither another
workspace nor another task does not get `SCOPE_OTHER_WORKSPACE` or
`SCOPE_OTHER_TASK`. In a perspective, `perception.scope` equals
`situation.workspace` and `situation.task.cycle_id`.

**Q11 · Chain** (event). A `change` has `previous_counter = counter - 1`, and `counter ≥ 2`. A
`resync` has `previous_counter: null`, a `snapshot` that is a resolution, `source:
null` and no changes. A `stopped` has `previous_counter = counter - 1`, `reason`, no
`snapshot` and no changes. A follower that holds the instance and the `counter` of the
last event applies a `change` if and only if `daemon_instance` is the same and
`previous_counter` is the `counter` held. Otherwise it reads again.

**Q12 · No heartbeat** (event). A change of `kind: state` has `from` different
from `to`. A `failure` has `reason: APPLY_FAILED` and a `count ≥ 1`. A `hint` has `reason` `GRAPH_CHANGED`
or `TASK_CHANGED`. Unused properties of a change are `null`.

**Q13 · No other party** (event). No string of the event is an identifier of a
party that is not the consumer. The validator checks it against the identifiers
it is given for the case.

## 11. What this profile does not assert

- **Authority.** Nothing here grants, widens or withdraws a permission. A
  resolution reports what a host decided.
- **Work.** No state says that the consumer's work is running, stopped, failed
  or done. A host that renews a claim says that the claim is renewed.
- **Identity.** The consumer is the executor that its environment declares.
- **Delivery.** An event is a hint. A host that dropped one for a slow consumer
  says so only by the jump of `counter`.
- **Other hosts.** A resolution describes the host that produced it.

## 12. Out of scope

- A grant that lets one task read the signals of another.
- The write of a profile, and its signature.
- A journal of events, and any store of them (the journal belongs to the world
  composition work, W4).
- A profile for a browser session of the Workstation.
- Evidence of activity as a signal that a host keeps alive.

## 13. Generic observation envelope

The ecosystem's generic observation contract is `seif.observation.v1`, with a
closed JSON Schema at `schemas/seif.observation.v1.schema.json` and conformance
vectors in `seif-protocol-contract/corpus/073-observation-v1/`. This envelope
does not replace `seif.perception-profile.v1`, `seif.perception-resolution.v1`
or `seif.perception-event.v1`; it supplies a common outer record for a single
declared, effective, observed, or unknown value.

An observation carries typed `source` and `target` references, a `method`,
`recorded_at`, `knowledge`, `freshness`, and (when known) a JSON `value`.
`source` identifies the evidence source and `target` the referenced object; a
consumer MUST NOT infer either reference's scope. `method` names how the value
was produced. `recorded_at` is when the envelope was recorded. `observed_at`,
when present, is when the source measurement was made. A `value_digest`, when
present, is SHA-256 of the RFC 8785 JCS bytes for `value`; it is only an
integrity check and does not attest who produced the value.

`knowledge` is `declared` for intent, `effective` for resolved configuration,
`observed` for a measured state, or `unknown` when this record makes no claim
about the value. Unknown is epistemic: it does not mean absent, denied, stopped,
or unhealthy. A declared value has no `observed_at` and has unknown freshness.
An effective or observed value has an `observed_at`; freshness is `fresh`,
`stale`, or `unknown`, with `valid_until` present only for fresh or stale
evidence. Freshness is evaluated at `recorded_at`: `fresh` requires
`valid_until > recorded_at`; `stale` requires `valid_until <= recorded_at`.
Consumers MUST preserve the distinction between these knowledge
states and MUST NOT promote declared/effective data into an observed claim.

None of this envelope grants access, changes the authority of a
`perception-resolution`, verifies a source signature, or establishes that a
target is reachable. In particular, the existing perception `effective`
object's string `source` does not become a generic `source` reference by
renaming: a projection into `seif.observation.v1` requires a typed, scoped
reference supplied by that source's owner. Existing perception messages remain
valid under their current schema and behavior.
