# SEIF environment graph

**Status** — Candidate for interoperable implementation.

The keywords MUST, MUST NOT, SHOULD and MAY are used as described in
[BCP 14](https://www.rfc-editor.org/info/bcp14).

This profile defines how a SEIF environment is read: the identity of a
resource, the descriptor of one resource (`seif.inspect.v2`), the graph of
many resources (`seif.graph.v1`), the epistemic state attached to each fact,
and the delta that tells a watcher that the graph changed
(`seif.graph-delta.v1`). Candidate JSON Schemas live in
`seif-schema/experiments/environment-graph/`. Conformance vectors are not part
of this revision.

The profile is a read model. It never changes the store, the workspace, the
engine or the host. It does not define how a producer is invoked, how it is
exposed on a network, or how a browser authenticates to it.

## 1. Conventions

- `H(b) = "sha256:" + lowercase_hex(SHA-256(b))`, with 64 hex digits.
- `J(x)` is the UTF-8 encoding of
  [RFC 8785 JCS](https://www.rfc-editor.org/rfc/rfc8785.html), with no BOM
  and no trailing LF. JSON readers and writers follow the interoperable
  number profile and the duplicate-key rule of
  [`asset-versioning.md`](asset-versioning.md).
- Byte order means the comparison of UTF-8 bytes. Every ordering in this
  profile is byte order unless it says otherwise.
- A timestamp is RFC 3339. `observed_at` MUST be UTC with a trailing `Z`. A
  timestamp that a source records (`at`) keeps the offset the source wrote.
- A producer MUST emit lists as lists, even when empty, so that a consumer
  never tests for a missing list.
- A consumer MUST ignore properties it does not know only where this profile
  says so. A producer MUST NOT emit a property that this profile does not
  define. The reserved properties of section 5.3 are not defined in this
  version.

## 2. Resource identity and reference

A resource is identified by a reference `{kind, id}`.

- In text (command line, URL path) the reference is written `kind:id`, split
  at the **first** `:`. A `kind` never contains `:`, so an `id` that contains
  `:` is unambiguous. In a URL the `id` is percent-encoded as by
  `encodeURIComponent`.
- `kind` MUST be one of the kinds of section 3. A reference with another
  kind is malformed (`BAD_REF`), not unsupported.
- `id` MUST be 1 to 512 characters. It MUST NOT contain a control character
  or a backslash. It MUST NOT start with `/` or `~`, MUST NOT start with a
  drive prefix such as `C:/`, and MUST NOT have a `.` or `..` path segment.
  An `id` is never an absolute path, a user name, a host name or a hash of a
  path.
- A resource kept in a store has the id `<workspace_id>/<local id>`. On input
  the prefix MAY be omitted when the scope holds exactly one store. When more
  than one store is a candidate the producer MUST answer `RESOURCE_AMBIGUOUS`.
- A context project uses its `projectId`. A resource that comes from a
  langchain-seif release uses the namespace `lcs:` followed by the release
  `projeto`: `lcs:<projeto>/<local id>`.
- An asset has three forms: the logical asset `<workspace_id>/<asset_id>`, a
  version `<workspace_id>/<asset_id>@sha256:<hex>` and a label
  `<workspace_id>/<asset_id>#<environment>/<label>`.
- When an id that should be unique appears in more than one place (for
  example two clones with the same `workspace_id`), each occurrence gets the
  suffix `~<n>`, where `n` is the 1-based position in the canonical discovery
  order, and the producer MUST report `ID_NOT_UNIQUE`. The suffix is not
  portable and MUST NOT be stored by a consumer as an identity.

## 3. Kinds

A kind says what a resource declares (what configuration states), what it
observes (what the producer sees at `observed_at`) and which vocabulary its
state uses. A producer that does not implement a kind MUST answer
`RESOURCE_KIND_UNSUPPORTED` for it. It MUST NOT answer `RESOURCE_NOT_FOUND`.

Canonical kind order, used wherever this profile orders kinds: the
hierarchy `environment`, `nexus`, `runtime-host`, `pod`, `workspace`, `store`,
`project`, `team`, `agent`, then the remaining kinds alphabetically.

| kind | id | Declares | Observes | State vocabulary |
|---|---|---|---|---|
| `environment` | `node_<32hex>` when a node identity exists, else `self` | Name and role of the node identity; the registered workspaces | How many registered workspaces exist on disk | none |
| `nexus` | `host` | nothing | nothing | none |
| `runtime-host` | `<provider>/<runtime-namespace-id>/<instance-id>` | Runtime target and service binding, when declared | Provider-reported runtime instance identity and workspace attachment | `runtime-host.availability`: `available`, `unavailable` |
| `pod` | `<user>/<slug>` or `local-compose-v1:<16hex>` | Declared members and roles | Materialized members | `pod.source`: `declared`, `persisted`, `both`; `pod.engine` |
| `workspace` | `workspace_id` | `workspace_type`, container name, share allowlist, members | Whether a store exists; the observed workspace kind | `workspace.kind`: `none`, `lite`, `full`, `member` |
| `store` | `workspace_id` of the owner | What is shareable | Counts per admitted kind; `excluded_counts` | none |
| `member` | `<workspace_id>/<name>` | `name`, pin commit, pin policy, git URL without user information | Current HEAD and the state of the pin | `member.pin`: `ok`, `advanced`, `drift`, `unreachable`, `no-pin` |
| `project` | `projectId` | Name, project kind, consumers, federated projects | Whether the project loaded | `project.load`: `LOADED` or the loader error code |
| `build` | `<projectId>/build-NNNN` | Environment, build reference, runtime contract | Recorded tests and release quality | `build.verification`: `VERIFIED` or the loader error code |
| `agent` | `<projectId>/<consumerId>` or `lcs:<projeto>/<consumer_id>` | Objective and default profile; for a release, role, model, policy, objectives | Tests of the agent | none |
| `team` | `<projectId>/team` or `lcs:<projeto>/<equipe>` | Members and roles | nothing | none |
| `routine` | `<projectId>/launch/<id>` or `<projectId>/team/<id>` | Definition | Date of the last recorded run | none |
| `release` | `sha256:<64hex>` | The stable release fields | Whether the recomputed digest matches the anchored digest | `seif.release-digest`: `MATCH`, `MISMATCH`, `NO_ANCHOR` |
| `skill` | `lcs:<projeto>/<id>` | Pin, version, selection label | nothing | none |
| `tool` | `lcs:<projeto>/<name>` | Call limit, timeout, approval | nothing | none |
| `flow` | `lcs:<projeto>/<id>` | Pin, steps | nothing | none |
| `cycle` | `<workspace_id>/<cycle_id>` | Opening date, track, parent cycle, branches | Sealing date | `seif.cycle.status`: `OPEN`, `SEALED`, `UNKNOWN`, `archived` |
| `decision` | `<workspace_id>/<module_id>` | Title, ratified memo, evidence references, cycle | Ratification | `seif.decision.status`: the value of the artifact |
| `pending` | `<workspace_id>/<module_id>` | Title, category, severity, target consumer | Consuming cycle | `seif.pending.status`: the value of the artifact |
| `memo` | `<workspace_id>/<memo_id>` | Date, dependencies, supersession | nothing | `seif.memo.status`: the value of the artifact |
| `memory` | `<workspace_id>/<name>` | Name and description | nothing | `seif.memory.status`: `active`, `deprecated` |
| `invariant` | `<workspace_id>/<invariant_id>` | Registered product invariant | nothing | none |
| `asset` | see section 2 | Labels and the decision that ratified them | The version each label resolves to; revocation | `asset.version`; `asset.label` |
| `evidence` | `<workspace_id>/ev_<hex>` | Issuer and target | Result of the local verifier (in `seif.inspect.v2` only) | none |
| `receipt` | `sha256:<hex of the package>` | Declared layers | State of each layer | `delivery-receipt.layer`: `verified`, `invalid`, `unverified` |
| `trace` | `traceRef` | nothing | Status of the result | none |
| `process` | `seif-daemon`, `leg/<capability>` | Enabled capabilities | Whether the process answers; pid; active legs | `daemon.state`: `running`, `not_running`; `capability.enabled` |

Rules:

- A state value comes from its source with the name of its vocabulary. A
  producer MUST NOT invent a state value.
- A source that does not record a value (an agent "running", a routine
  "scheduled") yields `UNKNOWN` with `NOT_IN_SOURCE`. A producer MUST NOT fill
  it in.
- `nexus` has the single id `host` in this version. Other nexus ids are
  `UNAVAILABLE` until an id that is not derived from a path exists.
- `runtime-host` is a distinct runtime instance or container resource. Its id
  is a tuple rendered as `<provider>/<runtime-namespace-id>/<instance-id>`:
  all three components are non-empty opaque identifiers supplied by the
  provider or its stable registry. The namespace identifies the provider's
  runtime authority; the instance id identifies one runtime host within that
  namespace. Components MUST NOT contain `/`, `\\`, or control characters,
  and MUST NOT be `.` or `..`, so the tuple is unambiguous and satisfies the
  reference path rule. No component may be a filesystem path, a host name, a
  user name, or a value derived from a path. A provider without both stable
  namespace and instance identifiers MUST NOT emit a `runtime-host` reference.
  It reports the missing identity or observation on the owning resource using
  `unknowns` instead. A provider MAY retain a known reference while its runtime
  is unavailable; this does not assert that the instance is currently running.
- Runtime-host declarations and observations MUST remain separate in
  `seif.inspect.v2`: intended service, image, or workspace bindings belong in
  `declared` with their declaration origin; provider identity components,
  availability, and workspace attachment belong in `effective` with their
  source and epistemic state. A declaration MUST NOT be presented as an
  observation, and an observation MUST NOT be merged into `declared`.
- `trace` and `receipt` MAY be `UNAVAILABLE` when the producer has no place
  to find them.
- A governed SEIF skill is an `asset`. `skill` is the skill listed by a
  release.

`runtime-host` state reports provider availability, not process health or
workspace authorization. `OBSERVED` with state `available` or `unavailable`
means the provider answered with that status at `observed_at`. `UNAVAILABLE`
with `state: null` means the runtime source did not answer; `unknowns` gives
the reason. `UNKNOWN` means the descriptor has no observation channel. If no
provider-stable reference exists, the producer MUST omit the runtime-host node
and relation and put `NO_OBSERVATION_CHANNEL` or `NOT_IN_SOURCE` on the
workspace's `runtime_host` field. It MUST NOT synthesize a reference from a
workspace name, service name, path, host name, or unavailable status.

### 3.1 Relations

Every edge names its `origin`, the record that asserts it. A relation that no
record asserts MUST NOT be emitted. Only edges with `containment: true`
place a node in the tree.

| relation | containment | `basis` | Meaning |
|---|---|---|---|
| `contains` | `true` | `contract`, `declared` or `observed` for runtime-host containment | Parent holds child |
| `member-of` | `true` or `false` | `declared` | `true` from workspace to pod, `false` from agent to team |
| `is-workspace` | `false` | `observed` | A member folder is itself a workspace |
| `depends_on`, `supersedes`, `fulfills` | `false` | `declared` | Links between governed artifacts |
| `in-cycle`, `consumed-in`, `includes`, `child-of` | `false` | `declared` | Cycle membership and lineage |
| `ratifies`, `cites`, `evidences` | `false` | `declared` | Decision and evidence links |
| `built-from` | `true` | `declared` | Build to project |
| `composes` | `false` | `declared` | Project composes a project |
| `has-version` | `true` | `declared` | Asset to version |
| `resolves` | `false` | `declared` | Label to version |
| `in-release` | `true` | `declared` | Skill, tool or flow to release |
| `of-project` | `false` | `declared` | Release to project |
| `uses` | `false` | `declared` | Agent or flow uses a tool or a skill |
| `serves` | `false` | `observed` | Process serves an environment |
| `runs` | `false` | `declared` or `observed` | A runtime-host is assigned to run a workspace or project (declared by its runtime contract, or observed from provider attachment data) |
| `lcs.fluxo`, `lcs.contem`, `lcs.depende`, `lcs.complementa`, `lcs.substitui` | `false` | `declared` | Relations exported by a langchain-seif release |

`basis` is one of `contract`, `declared` or `observed`:

- `contract` holds by definition (a workspace has its store). The `origin` of
  such an edge is the literal `contract:contains`.
- `declared` is stated by a record. The `origin` locates it relative to the
  source, for example `workspace.seif.json#members/3` or `#body/parent_cycle`.
- `observed` is seen at `observed_at`.

The graph MAY additionally show an Outter `nexus:host`, a distinct
`runtime-host`, and the workspace it runs. The `runtime-host` node uses its
provider-stable reference. A `runs` edge from runtime-host to workspace uses
`basis: declared` and an origin in the project/runtime declaration when it
records placement, or `basis: observed` and an origin in provider data when it
records actual attachment. If the runtime-host is also a child in the observed
environment tree, the producer MAY emit `contains` edges only for the Outter
host to runtime-host and runtime-host to attached workspace, with the provider
record as origin; these placement edges are `observed` and never substitute
for the `runs` edge. These edges assert topology only and grant no authority.

The value `inferred` of `basis` and the relation prefix `field.` are reserved
for the field space of section 5.3. They MUST NOT be emitted in this version.

## 4. Epistemic states

The epistemic vocabulary is the one of the SEIF application SDK: `KNOWN`,
`OBSERVED`, `PROVEN`, `DERIVED`, `UNKNOWN`, `NOT_PROVEN`, `UNAVAILABLE`. A
producer assigns the state by source, not by guessing from a value:

| State | When |
|---|---|
| `KNOWN` | Read from a declaration that has local authority (a workspace manifest, a cycle file, a release file) |
| `OBSERVED` | Seen on disk or in a process at `observed_at` (member HEAD, running daemon, recomputed release digest) |
| `PROVEN` | A verifier returned `verified` for every layer (evidence with a trusted key; a receipt whose `signature`, `selection`, `delivery`, `asset_bindings` and `inclusion` are verified) |
| `DERIVED` | Computed from other facts: counts, coordinates, effective role of a pod member |
| `UNKNOWN` | The source does not record the value, or the consumer is external and has no observation channel |
| `NOT_PROVEN` | A check ran and did not establish the claim |
| `UNAVAILABLE` | The source exists in principle but did not answer: engine not queried or down, local runtime absent, unreadable file |

A producer MUST NOT convert an arbitrary text value to an epistemic state.
An unknown text is not `OBSERVED`.

### 4.1 `state` and `contradicts`

`state` is `{value, vocabulary}` or, in a descriptor of a resource without a
state, `null`. `value` is the value the source or verifier produced.
`vocabulary` names where the value comes from (`seif.cycle.status`,
`delivery-receipt.layer`, ...).

A verifier may find evidence **against** a claim, which differs from finding
no evidence for it. The delivery receipt profile separates `invalid` (a
divergence or a failed cryptographic check) from `unverified` (insufficient
evidence). To carry that difference without a new epistemic state, `state`
MAY contain `contradicts: true`.

- `contradicts`, when present, MUST be the boolean `true`. A producer MUST
  omit it instead of writing `false`.
- When `state.contradicts` is present, the `epistemic` of the same object MUST
  be `NOT_PROVEN`. The affirmed claim ("these bytes were delivered") is not
  proven, so `NOT_PROVEN` is correct. The fact that there is proof against it
  is in `contradicts`.
- A receipt with a layer `invalid` is `NOT_PROVEN` with
  `state: {"value": "invalid", "vocabulary": "delivery-receipt.layer",
  "contradicts": true}`. The state of a `receipt` is the worst state among its
  layers, with `invalid` before `unverified`, as the exit code of the
  delivery receipt profile orders them.
- A release with `MISMATCH` and an evidence with an invalid signature carry
  `contradicts: true` in the same way.
- A change to `state` in a delta follows the same rule: if the changed
  `state` has `contradicts` and the change carries `epistemic`, it MUST be
  `NOT_PROVEN`.

## 5. Logical coordinate

A coordinate is a symbolic function of the containment path. It has no
layout.

```json
{
  "path": [["server", "self"], ["nexus", "host"], ["workspace", "ws_x"], ["store", "ws_x"]],
  "key": "seif:/server=self/nexus=host/workspace=ws_x/store=ws_x",
  "digest": "sha256:<hex>",
  "anchored": false
}
```

- `path` is a list of `[level, id]` pairs. The first pair is always
  `["server", <id>]`: `<id>` is the node identity, or `self` without one.
  The hierarchy levels follow in the fixed order `nexus`, `runtime-host`,
  `pod`, `workspace`, `store`, `project`, `team`, `agent`. A runtime host that is
  in the containment tree appears between its containing nexus and the
  workspace it runs. The workspace's `runs` edge alone does not change its
  coordinate; only an emitted containment edge does.
- A level that does not exist is omitted, not filled. Without a pod, the path
  goes from `nexus` to `workspace`.
- A resource outside the hierarchy (cycle, decision, member, build, release,
  skill, evidence) has as its last pair `[kind, local id]`, below its nearest
  containment parent. The local id is the id without the `<workspace_id>/`
  prefix of the workspace in the path.
- The parent comes only from edges with `containment: true`. A documentary
  edge never changes the coordinate.
- A context project goes below the store of the workspace that contains its
  folder. A release goes below `project=lcs:<projeto>`. An agent of a release
  is `agent=lcs:<projeto>/<consumer_id>` and a team is
  `team=lcs:<projeto>/<equipe>`.
- `key` is the raw UTF-8 concatenation of `seif:/` and the `<level>=<id>`
  pairs of `path`, in order, joined by `/`. The ids are written exactly as in
  `path`, with no escaping and no percent-encoding. Because an id may contain
  `/`, `:` and `=`, `key` is not parseable. A consumer MUST NOT parse it, and
  MUST use `path` and the node `ref` for identity and comparison. `key` is an
  index and display string, and the sort key for `alt_coords`.
- Example: the agent of a release has the reference `{"kind": "agent", "id":
  "lcs:demo/planner"}`, which is written `agent:lcs%3Ademo%2Fplanner` in a URL
  path. Its `path` ends with `["project", "lcs:demo"]` and `["agent",
  "lcs:demo/planner"]`, and its `key` ends with
  `/project=lcs:demo/agent=lcs:demo/planner`. Splitting that `key` at `/`
  gives segments that are not the pairs of `path`.
- `digest` is `H(J(path))`.
- `anchored` is `false` when the server id is `self` (no node identity) and
  `true` otherwise.
- A resource that has two paths (a workspace in two pods) has `coord`, the
  first by byte order of `key`, and `alt_coords`, the others in the same
  order. `alt_coords` is a sibling property of `coord` in a node and in a
  descriptor, and is absent when there is one path.
- The coordinate changes when the path changes, for example when a workspace
  joins a pod. It is a function of the path and not an identity. The identity
  is the reference.

### 5.1 What a coordinate never carries

Position (`x`, `y`, `z`), radius, angle, orbit, colour and size are layout.
They MUST NOT appear in any structure of this profile. A renderer derives its
layout from `coord`. Logical coordinate, renderer layout and attribute field
are three separate spaces.

### 5.2 Containment is not authority

The coordinate says where a resource sits. It does not say who may act on it.

### 5.3 Reserved field space

The name `field` on a node and on a descriptor, and `field_layers` on a
graph, are reserved for an optional attribute-field space (`seif.field.v1`)
that a later profile may define. This profile does not define its content. A
producer of this version MUST NOT emit them. A consumer MUST ignore them if
they appear. When defined, the field space:

- MUST NOT change `coord`, containment, authority, node order or `revision`;
- MUST carry any edge it derives with `basis: inferred` and the state
  `DERIVED`, never positioning a node;
- MAY only order items that are already eligible. A geometric neighbourhood
  is not membership and not authorization.

## 6. Descriptor `seif.inspect.v2`

The descriptor describes one resource. The `v1` descriptor with camelCase
keys that other tools emit under the name `seif.inspect.v1` is a different
format and is not changed by this profile.

Properties, in output order. Output order is the order below. `alt_coords`
is optional and follows `coord`. All other properties are required.

| Property | Type | Rule |
|---|---|---|
| `schema` | `"seif.inspect.v2"` | |
| `ref` | reference | |
| `label` | text | From the source (title, name) after the secret scan of section 10 |
| `kind_label` | text | |
| `coord` | coordinate | Section 5 |
| `alt_coords` | coordinates | Optional, section 5 |
| `authority` | `{owner, source}` | `owner` is `local` or `engine`. `source` is the relative file or the verb that supplied the resource |
| `epistemic` | state | The state of the resource as a whole |
| `state` | state object or `null` | Section 4.1 |
| `declared` | `[{key, label, value, origin}]` | What configuration says |
| `effective` | `[{key, label, value, status?, origin, epistemic}]` | What was observed locally |
| `persisted` | `[{key, label, value, origin}]` | Only with the engine consulted; otherwise empty |
| `facts` | `[{key, label, value, source}]` | Identifiers and dates |
| `counts` | `{<kind>: n}` | Admitted children per kind |
| `operations` | list | Section 6.2 |
| `related` | `[{relation, direction, ref, label, origin, basis, epistemic}]` | `direction` is `in` or `out` |
| `evidence` | list | Section 6.3 |
| `unknowns` | `[{field, code, detail?}]` | Section 8 |
| `excluded_counts` | `{<reason>: n}` | Section 7.6 |
| `source_revision` | digest or `null` | See below |
| `revision` | digest | `H(J(descriptor))` without `observed_at` and without `revision` |
| `engine` | `not_queried`, `ok`, `not_logged_in`, `unreachable`, `not_bound` | Whether and how the engine was consulted |
| `observed_at` | UTC timestamp | The only property that changes between two reads of the same state |

- `source_revision` is `H` of the bytes of the source file. For a resource
  that is a folder it is `H(J(list))`, where the list holds the non-null
  `source_revision` of its children in byte order. It is `null` when the
  resource has no file.
- `value` is `null`, a boolean, a finite number, a string, or a list of those.
- Lists are in byte order: `declared`, `effective`, `persisted` and `facts` by
  `key`; `operations` by `id`; `related` by `(relation, direction, ref.kind in
  canonical kind order, ref.id)`; `evidence` by `ref` in the same order;
  `unknowns` by `(field, code)`.
- When `engine` is `not_queried`, `persisted` MUST be empty and `unknowns`
  MUST contain `{field: "persisted", code: "ENGINE_NOT_QUERIED"}`. Persisted
  values are never merged into `declared`.
- With the engine consulted, a failure is not an error of the read: it is
  `engine: unreachable` or `not_logged_in` plus the matching `unknowns`.
- `declared` values and `persisted` values are never swapped. What the engine
  returns goes only to `persisted`.

### 6.1 `authority`

`owner` is `engine` only for a value whose source of truth is the engine.
Local files are `local`.

### 6.2 `operations`

`operations` states what exists and where it is done. A read model does not
execute operations.

```
{ id, label, effect, engine, availability, reason_code?, surface: "cli", gate?, argv? }
```

- `effect` is `read`, `write_local`, `write_remote`, `account` or `unknown`.
  `engine` is `none`, `optional`, `required` or `unknown`. Both come from the
  capability catalog of the implementation.
- `availability` is `OK` or `UNSUPPORTED`.
  - `OK` only for `effect: read`, with `argv`, the command to copy. It has no
    `reason_code` and no `gate`.
  - `UNSUPPORTED` always has a `reason_code`.
    `READ_ONLY_MVP` marks an operation that writes (or an `unknown` effect
    known to write). It carries `gate`, the command that performs it.
    `EFFECT_NOT_CURATED` marks `effect: unknown` that no one has classified:
    an unknown effect is treated as the most restrictive class.
- `argv` MAY be present on an `UNSUPPORTED` operation, to show the read
  command that would be offered once its effect is classified.

### 6.3 `evidence`

```
{ ref, kind, at, verify: { argv } }
```

`kind` is `SEIF-EVIDENCE-v1` or `SEIF-DELIVERY-RECEIPT-PACKAGE-v1`. `at` is
the source timestamp or `null`. `argv` is the local verification command with
paths relative to the workspace root. In the descriptor of an `evidence`
resource the producer runs the same verifier in process and puts the result
in `state`. In a graph it does not verify: it reports `NOT_VERIFIED_IN_GRAPH`.

### 6.4 Runtime-host examples

The examples in [`examples/environment-graph/`](examples/environment-graph/)
are native Inspect descriptors and Graph node, edge, and unknown fragments.
They show an Outter `nexus:host`, the distinct IOC Inner Docker runtime host,
and the workspace attached to it. They also show an unavailable host whose
provider-stable reference is known, and an unobserved host for which no
reference can be emitted. Fragments are intentionally not a new envelope or
wire format. The example test checks their typed references, provenance,
epistemic states, and declared/observed separation.

## 7. Graph `seif.graph.v1`

```
{ schema: "seif.graph.v1",
  scope: { ref, depth, level, kinds, engine },
  revision,
  scope_revision,
  nodes: [node],
  edges: [edge],
  totals: { <kind>: n },
  limits: { max_nodes, returned, truncated, next_cursor? },
  unknowns: [{ ref, field, code, detail? }],
  excluded_counts: { <reason>: n },
  observed_at }
```

Properties are in this output order and all are required except
`limits.next_cursor`.

A node is `{ref, label, kind_label, coord, alt_coords?, epistemic, state?,
counts?, has_children, source, source_revision, at?}`.

- `source` is the relative file or verb. It MAY start with `~/` for a file
  under the user home that is not in a workspace. `source_revision` is as in
  section 6.
- `counts` are the admitted direct children by kind.
- `at` is the date the **source** records (`opened_at`, `ratified_at`,
  creation date of a build, `discovered_at`). It is never a file modification
  time.

An edge is `{from, to, relation, containment, origin, basis, epistemic}`.
Relations, bases and containment follow section 3.1.

### 7.1 Scope and parameters

`scope.ref` is a reference, or the string `environment`.

| Parameter | Values | Default | Effect |
|---|---|---|---|
| `scope` | `environment` or `<kind>:<id>` | `environment` | With a reference: the node and its descendants to `depth` |
| `depth` | 1 to 8 | 2 | Depth of containment |
| `level` | `world`, `nexus`, `pod`, `project`, `team`, `agent` | `project` | Which hierarchy kinds are returned (below) |
| `kinds` | list of kinds | all kinds of the level | An additional filter. `scope.kinds` is the requested list in canonical kind order, and `[]` when there is no filter |
| `limit` | 1 to 2000 | 400 | `limits.max_nodes` |
| `cursor` | opaque | none | See section 7.5 |

- `world`: `environment` and `nexus`. `nexus` adds `runtime-host`, `pod` and
  `workspace`.
  `pod` adds `store` and `member`. `project` adds `project`, `build`,
  `routine` and `release`. `team` adds `team`. `agent` adds `agent`, `skill`,
  `tool` and `flow`.
- Governance kinds (`cycle`, `decision`, `pending`, `memo`, `memory`,
  `invariant`, `asset`, `evidence`) are returned when the scope is a `store`
  or when `kinds` names them.
- The level filters nodes. It does not change the tree or the operations.
- `scope.engine` is `true` when the engine was consulted. The `revision`
  therefore differs from a local read, on purpose.

### 7.2 Order

- The node of the scope comes first and does not count toward
  `limits.max_nodes`. It has the same shape as when it is a child. Every page
  of a paginated read starts with it.
- The other nodes are ordered by `(kind in canonical kind order, id)`, and
  edges by `(from, relation, to)`, with references compared by `(kind in
  canonical kind order, id)`.
- `unknowns` are ordered by `(ref, field, code)`.
- An edge is emitted only when both of its ends are in the response.

### 7.3 `totals`

`totals` counts, per kind, everything the scope holds before the cut by
`limit`. A consumer uses it for legends and for overall status.

### 7.4 `revision`

`revision = H(J({scope, nodes, edges, totals, limits, unknowns,
excluded_counts}))`. It is the digest of the page. For this purpose `limits`
omits `next_cursor`. The revision does not cover `observed_at`,
`scope_revision` or `next_cursor`. Two pages of one scope have different
`revision` values.

`scope_revision = H(J({scope, nodes, edges, totals, unknowns,
excluded_counts}))`, computed over the complete result of the read before the
cut by `limit`: every node (the scope node first, the others in the order of
section 7.2), every edge between them, and `unknowns` without the `TRUNCATED`
entries. It omits `limits`, so it does not depend on the page size. Every page
of one read of one scope, with no change in between, carries the same
`scope_revision`. It changes when any node, edge, count or unknown of the
scope changes, even outside the returned page. A producer MUST read the whole
scope to compute it, also when it returns one page.

### 7.5 Pagination and `truncated`

- `limits.returned` is the number of nodes in the response, not counting the
  scope node. It is at most `limits.max_nodes`.
- `limits.truncated` is `true` when the limit cut nodes. Then `next_cursor` is
  present and the graph has one `unknowns` entry `{ref, field: "children",
  code: "TRUNCATED"}` for each node whose children were cut. When `truncated`
  is `false`, `next_cursor` MUST be absent.
- The schema enforces what one object can show: `truncated: true` requires
  `next_cursor` and at least one `unknowns` entry with `code: "TRUNCATED"`,
  and `truncated: false` forbids `next_cursor`. That there is exactly one
  entry for each node whose children were cut is a semantic rule that the
  producer MUST satisfy and that a schema cannot check.
- A `cursor` is opaque to the consumer. A producer MUST build it as the
  unpadded base64url (RFC 4648 section 5) encoding of
  `J({"after": <ref>, "scope_revision": <digest>})`, where `<ref>` is the
  reference of the last node of the page, not counting the scope node, and
  `<digest>` is exactly the `scope_revision` of that page. It carries nothing
  else. The next page continues with the nodes that follow `after` in the
  order of section 7.2.
- A producer MUST compare the `scope_revision` of the cursor with the one it
  computes now for the same `scope`. If they differ it MUST answer
  `CURSOR_STALE`. The consumer then starts again without a cursor. A cursor
  used with other scope parameters also differs, because `scope` is part of
  `scope_revision`.
- Pages fetched with the cursors of one read, with no change in between,
  rebuild `totals`.

### 7.6 `excluded_counts`

Items that the read hides because of classification, quarantine, state or
secret detection are not shown. They are counted by **reason**, never by kind,
id or title. Reasons: `scope`, `type`, `metadata`, `classification`, `state`,
`secret`, `ambiguous`. A reason with a zero count MUST be omitted. A hidden
item answers `RESOURCE_NOT_FOUND` on a descriptor read.

## 8. `unknowns`

Each entry says why a value is missing. A missing value that the source does
not record is never filled.

| Code | When |
|---|---|
| `NOT_IN_SOURCE` | The source does not record the value |
| `ENGINE_NOT_QUERIED` | A persisted representation may exist and the engine was not consulted |
| `ENGINE_UNREACHABLE`, `ENGINE_NOT_LOGGED_IN` | The engine was consulted and failed |
| `MOTOR_UNAVAILABLE` | The part that needs the local runtime has no runtime |
| `SOURCE_UNREADABLE` | A file exists and could not be read or parsed |
| `NODE_IDENTITY_ABSENT` | There is no node identity |
| `NO_OBSERVATION_CHANNEL` | External consumer with no runtime or trace |
| `ID_NOT_UNIQUE` | Section 2 |
| `REDACTED` | A field was found to contain a secret and was replaced by `REDACTED` |
| `PATH_OUTSIDE_CONTAINER` | A declared path leaves its container. The entry MUST NOT repeat the path |
| `NOT_VERIFIED_IN_GRAPH` | Evidence not verified in a listing |
| `TRUNCATED` | The limit cut the children of this node |

`field` names the property, in the notation of the output (`persisted`,
`children`, `identity`). `detail` is optional, fixed text without paths.

## 9. Errors

An error body is `{"error": {"code", "message", "candidates?"}}`. `message`
is fixed for each code and MUST NOT carry a path, an id or a hint about
whether a resource exists.

| HTTP | Code | CLI exit | Message | When |
|---|---|---|---|---|
| 400 | `BAD_REF` | 2 | `Malformed resource reference.` | The reference is malformed or its kind is not in section 3 |
| 404 | `RESOURCE_NOT_FOUND` | 3 | `Resource not found.` | The resource does not exist, **or** it exists but is ineligible (classification, quarantine, state), **or** it is outside the declared roots |
| 409 | `RESOURCE_AMBIGUOUS` | 4 | `Reference matches more than one resource.` | More than one candidate |
| 412 | `CURSOR_STALE` | 2 | `Cursor no longer matches the current graph.` | The `scope_revision` of the cursor is not the current one |
| 422 | `RESOURCE_KIND_UNSUPPORTED` | 5 | `Resource kind is not supported in this version.` | A kind of section 3 that the producer does not implement |
| 503 | `SOURCE_UNAVAILABLE` | 5 | `Scope root could not be read.` | The root of the scope could not be read |

- `RESOURCE_NOT_FOUND` MUST be byte-identical for a missing resource and for
  one that is hidden. A producer MUST NOT reveal existence through the
  message, the code, a candidate list or timing it controls.
- `RESOURCE_AMBIGUOUS` carries `candidates`, at least two references such as
  `ws_x~1` and `ws_x~2`, in canonical order. They are references, never paths.
  No other code carries `candidates`.
- A failure below the root of a scope is not an error. It becomes `unknowns`.

## 10. Secrets and paths

- A producer MUST read only a fixed list of files for each kind. It MUST NOT
  read key material, session tokens, credential stores, environment files
  or `secrets/` directories, and it MUST NOT discover files by exclusion.
- A producer MUST NOT return the content of a file. It returns the properties
  that section 3 lists.
- Text fields (labels, descriptions, names) MUST go through a secret scan. A
  field that is found to contain a secret becomes the string `REDACTED` and
  the entry gets `REDACTED` in `unknowns`.
- No structure of this profile contains an absolute path, a drive path, a
  user or host name, or a hash of a path. `source`, `origin`, `authority.source`
  and every locator are relative to the workspace root, or start with `~/`.
  Error messages of the host language are not copied. They are replaced by
  codes (`PATH_OUTSIDE_CONTAINER`, `SOURCE_UNREADABLE`).
- A git URL MUST have its user information removed.
- An item whose classification is outside `PUBLIC` and `INTERNAL`, that is in
  quarantine, or whose state is ineligible, is not shown. It is counted in
  `excluded_counts` and answers `RESOURCE_NOT_FOUND`.

## 11. Determinism and read-only

- For the same store and the same options, two reads MUST produce the same
  bytes, except for `observed_at`. Discovery order of directory entries MUST
  NOT affect output.
- A read MUST NOT write to the store, the workspace, the user home, a cache,
  or the engine. Without the engine option a producer MUST NOT open a
  network connection and MUST NOT read an engine credential.
- The part that needs a local runtime is the only one that may call it. If it
  is absent the producer returns `UNAVAILABLE` with `MOTOR_UNAVAILABLE` and
  the rest of the output is complete.
- The graph `revision` and the descriptor `revision` are functions of the
  content. A consumer MAY use them as an entity tag.

## 12. Graph delta (reference)

A producer that watches the environment MAY publish deltas on the topic
`graph` of its local bus. The payload is `seif.graph-delta.v1`:

```json
{ "schema": "seif.graph-delta.v1", "daemon_instance": "<16 hex per start>",
  "revision_from": "sha256:…" | null, "revision_to": "sha256:…",
  "observed_at": "2026-12-04T12:00:05Z",
  "changes": [ { "op": "node.changed", "ref": {"kind": "cycle", "id": "…"},
                 "state": {"value": "SEALED", "vocabulary": "seif.cycle.status"},
                 "epistemic": "KNOWN" } ] }
```

| `op` | Properties |
|---|---|
| `node.added` | `node`: the whole node |
| `node.removed` | `ref` |
| `node.changed` | `ref` and at least one of `state`, `epistemic`, `counts`, `label`, `source_revision`, carrying only what changed |
| `edge.added` | `edge`: the whole edge |
| `edge.removed` | `from`, `to`, `relation` |
| `resync` | none |

- A delta is a hint, not a store. A consumer MUST read the graph again when
  `revision_from` is not the last revision it holds, or when it missed a
  message.
- `revision_from` is a digest, or `null`. `null` is allowed only on a
  `resync` that the producer emits to a client for which it has no revision
  to chain from, for example a client that resumed with `Last-Event-ID`. Such
  a delta carries `resync` as its only change, and the consumer MUST read the
  graph again. A `resync` that the producer emits while it knows the previous
  revision keeps that digest in `revision_from`. A producer MUST NOT use
  `null` with any other operation.
- A producer MUST send `resync` as the only change when a computation would
  carry more than 200 changes or the graph has more than 5000 nodes.
- `daemon_instance` changes when the producer restarts, which tells the
  consumer that message counters restarted.
- The delta applies to the `environment` graph at the `agent` level. A
  consumer of a narrower scope applies only the changes that touch its nodes
  and reads again for the rest.

How a producer is served on a network, how a browser authenticates to it and
which limits it enforces are outside this profile.

## 13. Out of scope

- Execution of operations, writes of any kind, and editing.
- The attribute field (`seif.field.v1`), beyond the reservation in section
  5.3.
- Nexus other than `host`, delivery receipt discovery and trace discovery.
- Product CLI syntax, engine HTTP endpoints, and the listener of a local
  server.
- Conformance vectors.
