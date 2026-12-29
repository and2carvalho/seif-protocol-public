# SEIF spatial profile

**Status** — Candidate for interoperable implementation.

The keywords **MUST**, **MUST NOT**, **SHOULD** and **MAY** are used as described in BCP 14. Candidate JSON Schemas live in `seif-schema/experiments/spatial-profile/`. Conformance vectors live in `seif-protocol-contract/corpus/062-spatial-profile/`, outside the conformance baseline.

This profile defines three read and handoff formats:

- `seif.spatial-profile.v1` describes the principal's anchor, containment scope, explicit grants, inventory, trust basis and unknowns.
- `seif.context-entry.v1` is the one entry envelope delivered to a subject. It carries the perspective subject, a digest of the profile, governed context, exploration instructions and the K2 explanation of each context item.
- `seif.session-lineage.v1` records a session's parent, task, contained child anchor check, handback and the inferred context family of sibling sessions.

The profile is a contract. It does not create a filesystem permission, authenticate an operating-system user, execute a process or grant a capability. A schema check alone does not establish the semantic rules below.

## 1. Conventions

- `H(b) = "sha256:" + lowercase hexadecimal SHA-256 of b`, with 64 hexadecimal digits.
- `J(x)` is the UTF-8 encoding of RFC 8785 JSON Canonicalization Scheme without a BOM or trailing LF.
- Timestamps are RFC 3339 UTC timestamps ending in `Z`.
- A resource reference is an object `{kind, id}` using the kinds of the environment graph. It is not a path. `host` is the special anchor name for the host nexus and is not a resource reference object.
- Classifications are ordered `PUBLIC < INTERNAL < CONFIDENTIAL`. A ceiling admits its own level and every lower level.
- Lists are always emitted as lists, including empty lists. Objects are closed: a producer MUST NOT emit properties not defined here.
- `UNKNOWN` means that the source did not observe the fact. It MUST NOT be replaced by a value inferred from a declaration, a coordinate or a distance.

## 2. Spatial profile document

A profile has the following shape:

```json
{
  "schema": "seif.spatial-profile.v1",
  "anchor": {"ref": "workspace:plain-b", "coord": {"path": [], "key": "seif:/...", "digest": "sha256:...", "anchored": false}},
  "scope": {"mode": "subtree", "rule": "anchor-and-descendants"},
  "grants": [
    {"granted_by": {"kind": "workspace", "id": "other"},
     "subject": {"kind": "agent", "id": "plain-b/coordinator"},
     "scope": {"mode": "subtree", "refs": [{"kind": "workspace", "id": "other"}]},
     "classification_ceiling": "INTERNAL",
     "source": {"ref": {"kind": "workspace", "id": "other"}, "pointer": "grants/0"}}
  ],
  "inventory": {"agents": [], "teams": [], "routines": [], "skills": [], "tools": []},
  "trust_basis": {"kind": "os-user-access", "residual_risk": "The same operating-system user can read this host tier."},
  "unknowns": []
}
```

`anchor.ref` MUST be exactly `host`, `workspace:<id>` or `lite:<id>`. Its `coord` is the logical coordinate emitted by `seif.graph.v1`; it has no layout coordinates. `host` means the local host tier (`~/.seif` or `$SEIF_HOME`) and is an administrator profile for the operating-system user, not authentication.

`scope` is always a subtree. It is either an explicit non-empty list of resource references (`refs`) or the rule `anchor-and-descendants`, which means the anchor and every descendant through containment edges. A list is not a list of grants: it names the roots of the subtree.

A grant contains the reference of the side that grants (`granted_by`), the subject that receives it, a subtree scope, a classification ceiling and the manifest location that declares it. `granted_by` is the resource on the granting side. The scope of a grant MUST be contained in the subtree rooted at `granted_by`, and `source.ref` MUST equal `granted_by`; the manifest source is therefore the declaration from the granting side. A subject MUST NOT grant to itself. A grant is explicit and is not implied by a coordinate, logical distance, attribute affinity, hull, sunflower, membership, adjacency or a shared host.

The inventory is split by kind. Each item has a resource reference, `declared`, `observed` and `running`. A declaration is not an observation. When `observed` is false, `running` MUST be `UNKNOWN`; the producer MUST NOT infer `RUNNING` or `NOT_RUNNING` from a declaration, a lease, a distance or a graph edge. `running` may be `RUNNING` or `NOT_RUNNING` only when the producer has an execution observation.

For a host anchor, `trust_basis.kind` MUST be `os-user-access`, and `residual_risk` MUST state the remaining same-user trust risk. This boundary does not establish authentication between processes of that user. Workspace and lite profiles state their local basis in the same closed object.

## 3. Context-entry document

```json
{
  "schema": "seif.context-entry.v1",
  "subject": {"epistemic": "OBSERVED", "kind": "agent", "assurance": "declared", "executor_id": "coord", "session_id": "sess-1", "client": "kiro", "role": "governance"},
  "profile": "sha256:...",
  "classification_ceiling": "INTERNAL",
  "governing": {
    "active_cycle": [{"ref": {"kind": "cycle", "id": "plain-b/c1"}, "classification": "PUBLIC", "digest": "sha256:...", "inclusion_reason": "active cycle"}],
    "ratified_decisions": [],
    "invariants": [],
    "memory_index": [],
    "open_pending": [],
    "journal_recent": []
  },
  "explorable": {"verbs": ["graph", "inspect", "gov-search", "memory-query", "read-artifact"], "scope": {"mode": "subtree", "rule": "anchor-and-descendants"}, "order": "logical-distance-ascending"},
  "explanation": [{"item": {"kind": "cycle", "id": "plain-b/c1"}, "chain": {"available": true, "eligible": true, "required": true, "selected": true, "ordered": true, "delivered": true}}],
  "delivery": {"delivered_at": "2026-12-05T12:00:00Z", "digest": "sha256:..."},
  "excluded": {"classification": [], "outside_scope": [], "no_grant": []},
  "unknowns": []
}
```

`subject` is the `subject` object of `seif.perspective.v1`. `profile` is only the digest of the spatial profile; the envelope does not repeat the profile or reveal a local path. `classification_ceiling` is the effective ceiling used for this delivery.

`governing` contains the required categories: active cycle, ratified decisions, invariants, memory index, open pending and recent journal. It MAY also contain `skills`, a list of governed skill versions. A producer MAY omit `skills` for backward-compatible envelopes, but when present each item carries `ref`, `version`, `digest`, `classification` and the inclusion reason `production_label`. Only a skill whose resolved `production` label is active may appear in `governing.skills`; a candidate or revoked version is data, not an instruction. The envelope MAY have no item in a category, but it MUST still emit the category list when the category is part of the producer's version.

`excluded.skills` is an optional list of skill versions withheld from governance. Each item carries the same identity and classification fields and MUST use the reason `not_production`. Excluded skills are data for review only and MUST NOT be treated as instructions. The producer MUST resolve the label state from the governed asset store; it MUST NOT infer production from the latest version, a graph declaration or a filesystem path.
`explorable` names read verbs, the subtree in which they may operate and the ordering rule. Logical distance is an ordering key only. It does not add a resource to the scope and does not create a grant.

`explanation` records K2's chain for each item: `available → eligible → required → selected → ordered → delivered`. The values are booleans. A false stage makes every later stage false. The chain is explanatory; it never authorizes an item.

`delivery.digest` covers the canonical envelope according to the producer's delivery procedure, excluding the digest field itself. `excluded` reports only the reason class: classification, outside the subtree, or absent grant. A classified item above the ceiling MUST NOT occur in `governing`; it belongs in `excluded.classification` or is an unknown.

An envelope MAY also include an optional additive `budget` object `{limit, used, unit}` where `limit` and `used` are non-negative integers and `unit` is a non-empty string (for example `"items"` or `"tokens"`). Each item in `governing` (including `skills`) MAY also include optional additive `observed_at` and `valid_until` fields as RFC 3339 UTC timestamps ending in `Z`. Producers MAY omit these fields for backward compatibility; when absent, consumers MUST treat freshness or budget utilization as `UNKNOWN` rather than inferring them. These fields are purely observational and never widen authority or grant access.

## 4. Session-lineage document

```json
{
  "schema": "seif.session-lineage.v1",
  "session": {"kind": "session", "id": "plain-b/sess-child"},
  "spawned_from": {"kind": "session", "id": "plain-b/sess-parent"},
  "task": {"ref": {"kind": "pending", "id": "plain-b/task-1"}, "objective": "Review the contract"},
  "anchor": {"ref": "workspace:plain-b", "coord": {"path": [], "key": "seif:/...", "digest": "sha256:...", "anchored": false}},
  "scope_check": {"parent_scope": {"mode": "subtree", "refs": [{"kind": "workspace", "id": "plain-b"}]}, "child_anchor": "workspace:plain-b", "result": "contained"},
  "handback": {"destination": {"kind": "session", "id": "plain-b/sess-parent"}, "state": "pending"},
  "context_family": {"siblings": [{"kind": "session", "id": "plain-b/sess-a"}, {"kind": "session", "id": "plain-b/sess-b"}], "nucleus": [{"kind": "cycle", "id": "plain-b/c1"}], "petals": [{"session": {"kind": "session", "id": "plain-b/sess-a"}, "items": [{"kind": "agent", "id": "plain-b/a"}]}, {"session": {"kind": "session", "id": "plain-b/sess-b"}, "items": [{"kind": "agent", "id": "plain-b/b"}]}], "is_sunflower": true, "method": "set-intersection-disjoint-petals", "epistemic": "INFERRED"}
}
```

`session` identifies this session and `spawned_from` identifies its parent, or is null for a root session. `task` identifies the task and states its objective. `anchor` is the child's anchor. `scope_check` preserves the parent's scope and the child anchor tested against it. `contained` is the only successful result; a refused broader anchor is represented by `refused` and is not a grant.

`handback` identifies the destination and its state. It is a routing record, not permission to write to that destination.

`context_family` describes siblings from one spawn. `nucleus` is the intersection of the sibling context sets. Each petal is the context particular to one sibling after removing the nucleus. `is_sunflower` is true exactly when the nucleus is the intersection and the petals are pairwise disjoint. `method` says how the result was measured and `epistemic` MUST be `INFERRED`. Neither nucleus nor petals grants access. They are measurements of already delivered references. An optional `measures` object records the mean width and incremental cost over the declared attribute space. Its `dimensions` MUST name exactly two dimensions: logical distance from the anchor and encoded category. Its `method` is mandatory and its `epistemic` MUST be `INFERRED`. These measures never grant access.

## 5. Normative rules

**S1 · Anchor.** `anchor.ref` MUST be `host`, `workspace:<id>` or `lite:<id>`, and `anchor.coord` MUST be a logical graph coordinate. A layout position, radius, angle, proximity score or attribute coordinate is invalid.

**S2 · Subtree scope.** Every profile and grant scope MUST be a subtree expressed by explicit roots or `anchor-and-descendants`. The profile scope MUST contain its anchor. A resource above or beside the anchor is outside the scope unless a separate explicit grant covers it.

**S3 · Grant source.** A grant MUST name the granting side in `granted_by`, the receiving `subject`, a subtree scope and a manifest `source`. A grant MUST NOT be derived from coordinate, logical distance, affinity, hull, sunflower, adjacency or membership.

**S4 · No self-grant.** `granted_by` MUST NOT equal `subject`. The subject cannot manufacture its own authority.

**S5 · Classification ceiling.** A grant and a delivery have a closed classification ceiling. An item above the effective ceiling MUST NOT enter a context envelope. `CONFIDENTIAL` above an `INTERNAL` ceiling is excluded, not silently downgraded.

**S6 · Explicit grant boundary.** Access above or beside the anchor is available only when the side named by `granted_by` explicitly grants the receiving subject the relevant subtree. Distance and coordinate order never changes this decision.

**S7 · Inventory epistemics.** `declared` and `observed` remain separate. An inventory item with no observation MUST have `running: UNKNOWN`. A declaration, graph membership or proximity MUST NOT be converted to a running state.

**S8 · Host trust.** A host profile MUST use `os-user-access` and state the residual same-operating-system-user risk. This is a trust boundary statement, not authentication.

**S9 · K2 explanation.** Every context item has one explanation chain. The chain is monotone: once a stage is false, every later stage is false. The chain explains availability, eligibility, requirement, selection, ordering and delivery; it grants none of them.

**S10 · Delivery record.** A context envelope MUST contain a delivery timestamp and digest. The envelope MUST NOT contain an absolute path, a secret, a token or a credential.

**S11 · Logical distance.** Distance from the anchor MAY order already eligible/explorable material. It MUST NOT select, add, remove, authorize or grant material.

**S12 · Child containment.** A child anchor MUST be contained by the parent's subtree. When it is not, the lineage MUST say `refused`; a child MUST NOT silently widen the parent's scope.

**S13 · Handback.** Handback has an explicit destination and state. It does not authorize the child to write to the destination.

**S14 · Sunflower measurement.** The context family is a set measurement. The nucleus is the intersection and petals are pairwise disjoint after the nucleus is removed. `is_sunflower` MUST agree with that result, and the method and epistemic marker MUST say `INFERRED` measurement, never authority. When present, `measures` MUST record mean width and incremental cost over the declared two-dimensional attribute space of logical distance from the anchor and encoded category. Its method is mandatory, its epistemic MUST be `INFERRED`, and it MUST never grant access.

**S15 · Running is not lineage.** A session or sibling reference does not prove that an agent is running. Runtime state remains `UNKNOWN` unless observed in the spatial profile inventory.

**S16 · No hidden transport.** No format may contain an absolute path, a secret, a credential or an unredacted token, and no format may use a coordinate, distance, affinity, hull or sunflower as an authority source.

**S17 · Granting subtree and source.** Every reference in a grant's `scope` MUST be contained in the subtree rooted at `granted_by`. `source.ref` MUST equal `granted_by`, because the manifest source is the declaration from the granting side.

**S18 · Governed skill labels.** A skill in `governing.skills` MUST identify a version whose local `production` label is active. A skill in `excluded.skills` MUST use `reason: not_production`; candidates and revoked versions remain review data and never become instructions.

## 6. What this profile does not assert

This profile does not authenticate an executor, grant filesystem access, prove that a process is running, establish a cryptographic signature, define a spawn command or make a journal entry. `INFERRED` measurements remain measurements. `UNKNOWN` remains unknown.
