# Installation and Nexus governance

**Status:** promoted (`c20-decision-2026-12-28-sweep-lote-1` #6, rules 20 and 32; design ratified for `seif-protocol#39`). **Legacy Nexus note:** where this document references the legacy host-level Nexus model, that operational topology is superseded by rules 21 (single SEIF Studio interface) and 25 (multi-node ecosystem governed above individual nodes).

**Publication boundary:** Promoted by AI governance decision (`c20-decision-2026-12-28-sweep-lote-1` #6) under brief rules 20 and 32; the PBC/release-binding step and cross-implementation conformance verification are deferred to the final c20 pass. This specification does not alter approval requirements or grant authority.

This contract defines the identity and governance boundaries around a SEIF
Installation and its Nexus. It keeps deployment, execution, location,
persistence, human identity, policy role, executor identity, and session
identity separate. It specifies protocol semantics only; CLI behavior and
machine-readable schemas are separate deliverables.

The keywords MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY are used as described
in BCP 14. A declaration is not authentication, an observation, a grant, or
proof that a process or resource exists.

## 1. Terms and boundaries

| Term | Meaning | Does not mean |
| --- | --- | --- |
| **Installation** | One explicitly identified SEIF deployment and its governed installation configuration. It is the administrative boundary for an installed SEIF environment. | A machine, process, workspace, store, user account, or bearer credential. |
| **Nexus** | The logical coordination anchor through which an Installation's host-level governance and environment graph are addressed. In the current environment-graph version, its sole identifier is `host`. | An installation identity, a server process, a remote authority, or a grant. |
| **Sovereign administrative workspace** | The single owner-designated workspace that governs an Installation's durable administrative record. | A project workspace, a historical product workspace, or a principal merely because it is named `admin`. |
| **Node / runner** | A named execution environment capable of running a SEIF client, daemon, service, or workload. A runner may be local to or explicitly enrolled with an Installation. | The Installation itself, a Nexus, an operator, or evidence of authorization. |
| **Locus** | A logical place in the governance/environment graph at which an identity or resource is declared or observed. A locus is expressed by a typed reference or graph coordinate. | A filesystem path, network address, storage backend, proximity relation, or permission. |
| **Store** | A persistence boundary that owns or serves stored artifacts and records. A Store has its own identity and lifecycle, even when colocated with a Node or Installation. | The workspace that uses it, the host filesystem as a whole, or proof that a read/write is authorized. |
| **Administrative Store** | The canonical Store owned by the sovereign administrative workspace for this Installation. | A second parallel Store, a cache, or every Store reachable from the Nexus. |
| **Operator principal** | A human principal established by the Installation's trusted authentication and explicit owner-binding procedure. | An OS username, email string, executor ID, role, session, or bearer token supplied as an untrusted claim. |
| **Role** | A governed policy label that selects a declared set of capabilities or instructions for an execution. | An identity, authentication result, approval, or grant. |
| **Executor** | The declared agent/client identity participating in work, such as an executor ID in a room or session record. | An authenticated human principal or proof that the named agent controls a process. |
| **Session** | One bounded execution instance with its own session identity, lifecycle, and optional parent lineage. | An Installation, Node, executor, role, Store, or durable operator identity. |

These terms are orthogonal. A Node may host more than one session; an executor
may participate in multiple sessions; a role may be assigned to different
executors; a Store may serve several workspaces; and one Installation may
contain or coordinate multiple loci. None of those relationships merges the
identities involved.

## 2. Identity and relationship model

An implementation MUST assign each Installation, Node, Store, workspace,
operator principal, executor, and session a stable identifier in its own
namespace. An identity reference MUST be origin-qualified by the stable
identity namespace that issued it, its entity kind, and its local identifier.
For an Installation, the origin is the authenticated owner/issuer authority;
for an Installation-local workspace, Store, role, executor, Node, or session,
the origin is the Installation; for an operator principal, it is the trusted
authentication authority. The Installation identifier itself MUST identify
its authenticated issuer as well as its local identifier. An origin is a
stable, authenticated identity namespace, not a display name, filesystem path,
repository URL, network address, or inferred machine identity. Identifiers
MUST NOT be derived from mutable paths, display names, OS usernames, roles, or
another entity's identifier. A Locus is identified by its typed graph
reference or canonical coordinate; it MUST NOT be substituted for an entity
identity.

Names and labels are for display and MUST NOT be used as identity keys. Two
Installations MAY use homonymous workspace, role, Store, or executor names;
origin-qualified references MUST keep their entities distinct. An
implementation MUST reject duplicate local identifiers within the same
issuing authority and entity kind, and MUST report ambiguity rather than select
a first match when a reference lacks enough origin information.

Relationships MUST be represented as explicit, typed, attributable bindings.
Each binding MUST identify its two endpoints, the asserting authority or
authenticated principal, the binding state, and the evidence or governed
record that established it. A reader MUST distinguish a declared relationship
from one independently observed. A relationship not present in valid evidence
is `UNKNOWN`; implementations MUST NOT synthesize it from co-location, shared
filesystem access, a common network, a Git remote, workspace membership, a
Pod declaration, a room label, or matching strings.

Each Installation MUST be bound to exactly one sovereign administrative
workspace through explicit owner designation recorded as governed evidence.
The designated workspace MUST be distinct from project workspaces and
historical product workspaces. It MUST own exactly one canonical
Administrative Store. The Store MUST be the designated workspace's existing
governed Store; this contract MUST NOT create a parallel Store to duplicate
the same administrative authority. An Installation MAY declare associations
to its Nexus, Nodes, other Stores, and Loci. Such associations describe
topology only. The current graph's `host` Nexus MUST retain the meaning defined
in [`environment-graph.md`](environment-graph.md); this contract does not mint
additional `nexus` IDs or redefine graph containment. The Nexus is not the
sovereign workspace, and neither a Nexus nor a coordinate selects or
authorizes that workspace. A Store's ownership and access policy MUST be
stated independently of the Node or Locus where it is reachable.

## 3. Sovereign administrative workspace and durable records

The designated sovereign administrative workspace and its Administrative
Store are the Installation's canonical source for durable governance. The
Administrative Store MUST hold authoritative records and lineage for:

- durable objectives and their completion or supersession state;
- ratified decisions and their evidence;
- pending items, ownership, and lifecycle; and
- receipt records, including canonical identity, verification outcome, and
  references to immutable receipt payloads.

The Store MUST also hold the Installation's governed role profiles, default
profiles, context policies, and the version, digest, and label references that
govern its skills. Installation-wide defaults and their generic skill assets
MUST resolve to governed, versioned material in this Store. A role, default,
or context policy MUST identify its source and scope. A skill reference MUST
resolve to an eligible governed version; discovery, a reference, a production
label, or a digest alone does not prove that its body was delivered or
authorize its execution.

Each managed project or workload workspace MUST have an explicit, attributable
governance relation to the Installation and to the designated administrative
workspace. That relation MUST name the exact workspace identity, scope, source
decision or owner designation, and the governing Store reference. It records
which Installation administers the workspace; it does not grant access to the
workspace, its Store, or its contents. Project workspaces remain authoritative
for project-specific records and context. Project-specific roles, defaults,
and skills MUST stay scoped to their declaring project unless the
Administrative Store explicitly records an accepted, versioned reference for
a defined installation-wide use. Historical product workspaces remain
provenance sources and MUST NOT become current authority through path,
ancestry, prior use, or matching data.

Replicas, exports, caches, indexes, release bundles, and receipt payload
stores MAY serve a declared purpose, but MUST retain references to canonical
records and MUST NOT become a second authority. If the designated workspace
or Administrative Store is absent, unavailable, ambiguous, or invalid,
operations requiring its governance MUST fail closed. An implementation MUST
NOT fall back to a project, historical, local, or unregistered Store.

## 4. Operator binding and fail-closed evaluation

The operator principal is established only from a trusted authentication
result that the Installation can validate and an explicit owner-binding
operation. A display name, caller-supplied principal field, local account,
installation file, process environment, session metadata, or possession of a
Store path MUST NOT establish that binding by itself.

The Installation's operator-binding record MUST be scoped to one Installation
and MUST carry:

- the stable Installation identity;
- an explicit state (`unbound`, `bound`, or terminal `revoked`); and
- `created_at`, plus `bound_at` and `revoked_at` when those transitions occur.

When the state is `bound`, the record MUST also carry the authenticated
operator-principal identity, authentication basis, binding authority, evidence
reference, and optional `valid_until`. When revoked, it MUST retain the
binding identity and evidence and carry `revoked_at`.

An absent validity end means the binding remains valid until it is explicitly
revoked; it does not make a revoked or otherwise invalid binding valid again.

An implementation MUST fail closed when identity resolution is absent,
ambiguous, stale beyond its declared validity, revoked, malformed, or based on
untrusted input. It MUST NOT select the first matching principal, fall back to
the local OS user, or infer ownership from a successful filesystem operation.
Revocation or failed binding validation MUST remove the binding from effective
authority before the next protected operation. An observation that a principal
is currently bound MUST NOT imply that every role or resource grant is valid.

Whether a protected operation requires operator approval MUST be resolved from
the active owner-governed decision or policy applicable to that exact operation
and target scope. The decision source MUST be identifiable, current, and
authorized by the authority that owns the approval requirement. It MUST state
whether approval is required and, when required, whose authenticated approval
and what evidence satisfy it. Roles, command names, implementation defaults,
and caller input MUST NOT decide, infer, or waive this requirement. If the
decision source is absent, ambiguous, expired, revoked, or unavailable, the
operation MUST fail closed; an implementation MUST NOT assume approval is
unnecessary. This candidate does not set or alter approval requirements.

## 5. Authority composition

Every protected operation MUST independently establish all of the following:

1. the requesting executor and exact session are resolved from trusted runtime
   state;
2. the session's role is explicitly selected by governed policy;
3. the operator principal, when operator approval is required, is authenticated
   and explicitly bound to the relevant Installation;
4. the action is allowed by the effective role capabilities, including
   applicable client and host safety floors; and
5. the authority that owns the target resource explicitly grants the requested
   action and scope.

The effective decision is the intersection of these independent checks. A
successful check at one boundary MUST NOT fill a missing check at another.
Installation membership, Nexus reachability, Node enrollment, Locus
containment, Store access, executor identity, session lineage, role assignment,
or operator binding alone MUST NOT grant authority. No grant may be inferred
from a coordinate, graph edge, capability request, successful prior action, or
the fact that a principal created the Installation.

Implementations MUST deny when any required binding or grant cannot be
validated. They SHOULD return a stable denial reason identifying the missing
boundary without disclosing credentials or protected resource contents.

## 6. Lifecycle

### 6.1. Clean installation

Creation MUST establish a new Installation identity, an initial Nexus
association, and an explicit owner-designated sovereign administrative
workspace with its canonical Store. The setup path MUST authenticate the
human making that designation; a generated config file or local filesystem
ownership is not sufficient evidence. The Installation MUST remain unbound
and deny owner-gated actions until both the administrative workspace
designation and authenticated operator binding are complete. Nodes, other
Stores, managed-workspace relations, Loci, executors, roles, and sessions are
registered only through their respective explicit procedures.

An Installation MAY be usable for non-privileged local inspection before owner
binding, provided the implementation clearly reports the unbound state and
does not enable protected operations. It MUST NOT silently bootstrap a
privileged principal from the first process, first session, or first Store
writer.

### 6.2. Enrollment and operation

Node enrollment, Store association, and Locus declaration MUST cite the
Installation and the authority that made the association. Enrollment MUST be
revalidated at the operation boundary where policy requires a live Node or
Store binding. A stale declaration is not evidence of current reachability or
health.

Role assignment is governed policy. Executor and session identities are
resolved independently for each execution. This contract defines no implicit
inheritance of roles, defaults, skills, objectives, receipts, context, or
authority. A child session MUST receive no parent material or authority merely
because it was spawned. A separate ratified policy MAY explicitly select
versioned context references and a bounded delivery scope; that selection
remains subject to source-side read grants and MUST NOT transfer or widen any
grant. Creating a child MUST NOT create an operator binding or resource grant.

### 6.3. Rotation, revocation, and retirement

Changing an operator authenticator MUST preserve the principal identity only
when an authenticated rotation procedure proves continuity. Otherwise, the
old binding MUST be revoked and a new principal MUST be bound explicitly.
Revoking an operator, Node, or Store binding MUST be recorded and MUST deny
future operations that depend on it. Retiring an Installation MUST revoke its
active bindings before removal. Historical records MAY retain the retired
identifiers for audit but MUST NOT treat them as active authority.

### 6.4. Restart and recovery

After a process restart, lost client thread, or interrupted coordination, an
implementation MUST recover only identity, bindings, and custody that it can
revalidate against their governed source. Recovery MUST be idempotent for the
same origin-qualified operation identity. Before creating a replacement
session, claim, or pending operation, it MUST determine whether an equivalent
record already exists and is still active. An unresolved prior state MUST be
reported as `UNKNOWN` and MUST NOT trigger a duplicate claim, session, or
pending operation, nor consume a pending item a second time. A new session or
claim requires a distinct governed transition and auditable handback; matching
names or missing local process IDs are not sufficient evidence that prior
custody ended.

## 7. Alternatives and consequences

**Selected option B (owner-ratified).** Each Installation binds by explicit
owner designation to one sovereign administrative workspace and its canonical
Administrative Store. That workspace remains separate from project and
historical product workspaces. The binding defines the governance source and
managed-workspace relations; it does not make those workspaces members of one
authority domain or grant inherited access.

| Alternative | Consequence | Disposition |
| --- | --- | --- |
| Treat Installation, Node, Nexus, Store, and Locus as one host identity. | Simple lookup, but a runner move or Store relocation silently changes authority and makes remote execution indistinguishable from installation ownership. | Rejected; identities and associations remain separate. |
| Infer the operator from the OS account or filesystem owner. | Works only for a narrow local setup and confuses host access with authenticated human intent; shared accounts and services can inherit unintended authority. | Rejected; OS access may be reported as a trust limitation, never as operator binding. |
| Let a role, executor ID, or session claim establish the principal. | Agent-controlled metadata could self-assert owner authority and survive across the wrong execution boundary. | Rejected; role, executor, session, and principal are distinct. |
| Permit a declaration or coordinate to imply grants. | Convenient topology-based access, but placement and graph changes would widen permissions without a decision from the resource owner. | Rejected; topology is descriptive and grants remain explicit. |
| Treat an Installation's project or historical workspace as its sovereign administrative workspace. | Reuses existing files, but mixes product data and durable governance and makes historical provenance appear current. | Rejected; the owner designates a separate sovereign administrative workspace and its canonical Store. |

The selected model requires explicit setup and repeated boundary checks. It
adds enrollment and migration work, but preserves stable identities across
runner movement, separates persistence from execution, and makes missing or
conflicting evidence deny by default.

## 8. Migration and rollback

Migration from an installation that has only host, workspace, or executor
labels MUST begin with a read-only inventory. The inventory MAY propose
candidate Installation, Node, Store, Locus, and sovereign administrative
workspace identities, but MUST preserve their provenance and MUST NOT convert
a proposed match into a binding or grant. An authenticated owner MUST
explicitly designate the sovereign administrative workspace and its canonical
Store, and confirm each operator binding and authority-bearing association,
before the new contract governs protected operations. Existing project or
historical workspaces MUST NOT be silently designated as the administrative
workspace.

Existing identifiers MUST be retained as legacy aliases only when their
namespace and collision behavior are explicit. A legacy alias MUST NOT be
accepted as an authenticated principal, and a missing or ambiguous mapping
MUST deny the affected operation. Data conversion MUST preserve unrecognized
source information or report it as unsupported; it MUST NOT silently drop
fields or broaden scope.

Rollback MUST disable the new binding evaluator and restore the previous
reader only as a compatibility mode for data inspection. It MUST NOT restore
authority from unverified legacy labels, recreate revoked bindings, or
automatically grant access. If a deployment cannot distinguish the old and
new authority states, rollback MUST stop protected operations until an owner
reconciles the bindings. Migration and rollback MUST be auditable and
repeatable without changing the Installation, principal, Node, Store, or
session identifiers already established.

## 9. Acceptance and negative cases

A clean-install implementation conforms when an independent reviewer can
verify all of the following from the declared contract and its observable
results:

1. A fresh installation has a stable Installation identity and the current
   Nexus association without conflating either with a Node, Store, or path;
   owner evidence designates exactly one separate sovereign administrative
   workspace and its canonical Store.
2. Before authenticated owner binding, the Installation reports `unbound` and
   denies owner-gated actions; the first local process or session cannot claim
   ownership.
3. After a valid explicit binding, a protected action succeeds only when its
   session, role capability, operator requirement, and resource-owner grant
   all resolve and cover the exact action and scope.
4. Durable objectives, decisions, pending items, and receipt records resolve
   to the designated Administrative Store; role/default/skill context resolves
   to governed versions and retains project scope unless explicitly accepted
   for installation-wide use.
5. Moving a runner, relocating a Store, changing a Locus coordinate, or
   changing an executor display ID does not silently change principal identity
   or widen a grant.
6. Revoking a binding prevents the next protected action and remains
   distinguishable from an unknown or merely stale observation.
7. Managed workspace relations are explicit and attributable; they do not
   grant access or inherit authority from the sovereign administrative
   workspace.
8. Migration inventory proposes mappings without activating them; owner
   confirmation is required before those mappings authorize any operation.
9. Rollback preserves records and denies authority that cannot be proven under
   the legacy contract.
10. Two independent Installations can contain homonymous workspace, role,
    Store, and executor names without identity collision, cross-installation
    lookup, or grant leakage; every reference identifies its issuing origin and
    entity kind.
11. After restart and client-thread failure, recovery either resumes verified
    existing custody or reports the unresolved state without creating duplicate
    claims, sessions, or pending operations and without consuming a pending
    item twice.
12. Whether approval is required resolves from the active owner-governed
    decision for the exact operation and target scope; absent, ambiguous,
    expired, revoked, or unavailable decision evidence denies the operation.

The following negative cases MUST be rejected or denied without side effects:

- missing, malformed, ambiguous, expired, or revoked operator binding;
- caller-supplied principal ID that disagrees with trusted authentication;
- executor ID, role, session, local username, or Store owner presented as the
  operator principal;
- unregistered or stale Node/runner presented as a current execution locus;
- unknown or conflicting Installation, Nexus, Locus, or Store association;
- a grant inferred from shared host, path, Pod membership, graph containment,
  coordinate proximity, or a previous successful operation;
- a grant, role, default, skill, or context inherited from the Installation,
  sovereign administrative workspace, parent session, or managed-workspace
  relation without explicit governing policy and source-side grant;
- an objective, decision, pending item, or receipt read from a project,
  historical, replica, or cache Store as if it were the canonical durable
  administrative record;
- an action outside the role capability or resource-owner grant, even when
  operator binding is valid;
- migration or rollback that resolves a collision by selecting the first
  record, dropping unknown data, restoring revoked authority, or widening
  scope.

## 10. Dependencies and scope boundary

This contract depends on the governance distinctions and decisions recorded in
`seif-protocol#37` and `seif-protocol#38`. Related implementation work is
tracked separately in `seif-cli#736`, `seif-cli#732`, `seif-cli#603`,
`seif-cli#604`, and `seif-cli#735`. Those issues are dependencies and follow-up
work, not evidence that a CLI implementation or runtime binding already
conforms.

This document defines no JSON Schema, corpus vectors, CLI commands, runtime
consumer behavior, authentication mechanism, or deployment procedure. Those
remain separate contracts and repositories. It does not claim that an
Installation is reachable, that a Node is healthy, that a Store is available,
that an executor is authenticated, or that any grant has been issued.
