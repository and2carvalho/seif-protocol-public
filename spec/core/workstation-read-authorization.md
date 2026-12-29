# SEIF workstation read authorization

**Status:** accepted v1 (ratified by owner decision `decision-2026-12-07-workstation-read-authorization-promotion`; label updated by `c20-decision-2026-12-28-sweep-lote-1` #7).

This contract defines `seif.read-grant.v1` (an owner-side permission) and
`seif.read-decision.v1` (a content-free result of evaluating a read). It fills
the gap between the listener-issued Workstation session in
[`perspective.md`](perspective.md), the context-only grants in
[`spatial-profile.md`](spatial-profile.md), and read operations on session
lineage, context-entry, room and journal resources. It does not change those
contracts.

The keywords MUST, MUST NOT, SHOULD and MAY are used as described by BCP 14.
Candidate schemas are in `seif-schema/experiments/workstation-read-authz/`;
candidate vectors are in `seif-protocol-contract/corpus/063-workstation-read-authz/`.

## 1. Objects and trust boundary

- A **bearer** is a secret transport credential. It is never a principal id,
  subject claim, grant, or resource reference, and MUST NOT appear in either
  format here.
- The **requester** is the principal the serving endpoint derived from its
  trusted authentication mechanism. `kind` and `id` in a request body, query,
  environment variable, room label, or UI state are not authentication.
- A **Workstation principal** is the opaque session id issued by the local
  listener and recovered from the successfully authenticated bearer. A
  **target session principal** is the SEIF session identity resolved by the
  serving endpoint from a trusted session registry for the exact session
  resource. A declared `executor_id` is not a principal.
- A **grant** is read permission published by the authority that owns the
  resource or its policy boundary. It is loaded from that authority's trusted
  source, never accepted from the reader as proof. A grant is not a signature
  and its schema does not authenticate the grantor or requester.
- A **resource** is an exact typed reference. No parent, workspace, host,
  coordinate, room membership, lineage edge, or matching name implies access
  to another reference.

Authentication, trusted issuer configuration, proof that the listener minted
a Workstation principal, proof that a SEIF session principal is live, and
protection of owner-side grant storage are implementation trust decisions
outside these wire formats. A runtime MUST NOT claim those properties merely
because a JSON Schema accepts a document. Until a trusted principal is
available, it MUST deny.

## 2. Grant

`seif.read-grant.v1` is an immutable grant record. Its `source.ref` MUST be
the resource reference of `grantor`; `source.pointer` locates the record in
the grantor's authority-controlled policy. The grantor MUST be the authority
that owns the resource or has an explicitly delegated grant-management right
for it. A reader cannot author or widen a grant for itself. A deployment MUST
validate source ownership and grantor authority against trusted state; these
relationships are semantic and cannot be proven by the schema.

`requester` names exactly one authenticated principal and its configured
`issuer`. `target_principal` is either null or the SEIF session principal
resolved for the resource by the trusted session registry. For a `session`
resource it is required; for other resource kinds it is null. A request body
MUST NOT choose either value: the runtime derives `requester` from successful
bearer authentication and resolves `target_principal` from the trusted
registry. The grant authorizes exactly one `resource` and one `action` for
that requester and target pair. Version 1 has no wildcard, subtree, ancestor
inheritance, or transitive delegation. To authorize another resource or
action, the owner issues a separate grant.

This representation does not prove that a bearer belongs to an owner, that a
session registry is trustworthy, or that a grant is authentic. In particular,
including a Workstation requester and a target SEIF session in the same grant
is an authorization declaration, not proof of a bearer-to-owner identity
binding. The trusted authenticator, registry provenance, and owner approval
mechanism remain runtime prerequisites and are not defined by this candidate.

Actions are:

| Action | Allowed resource kind(s) | Read surface |
|---|---|---|
| `read.perspective.own` | `session`, `workstation-session` | The authenticated requester's own perspective only. A `seif-session` requester targets its matching session; a `workstation-session` requester targets its matching listener session. Never granted for another principal. |
| `read.lineage.metadata` | `session` | Redacted lineage relationships and scope result; no task body, message, or envelope body. Every returned other-session reference requires authorization for that referenced session. |
| `read.context-entry.metadata` | `host`, `workspace`, `session` | Delivery time/digest and governed item references/classification that survive redaction; no governed body text. |
| `read.context-entry.body` | `host`, `workspace`, `session` | The exact context-entry body for the exact resource, subject to classification ceiling and source redaction. |
| `read.room.metadata` | `room` | Room identity and permitted membership summary; no message text or other member's private identifiers. |
| `read.room.messages` | `room` | Only messages allowed by the room owner, subject to the grant's age limit and per-message redaction. |
| `read.journal.metadata` | `journal` | Journal entry identifiers, timestamps and permitted summaries; no entry body. |
| `read.journal.entries` | `journal` | Journal entry bodies allowed by the journal owner, subject to the grant's age limit and redaction. |

An action on a resource kind outside this table MUST be denied before reading
the resource, even when a grant has otherwise matching fields. A grant whose
action/resource-kind pair is not in this matrix is invalid.

Every grant states a `classification_ceiling`. For room and journal content
actions, `max_age_seconds` is a required positive retention window. Other
actions use zero. Runtime MUST apply both the grant and the source's own
redaction/retention rules; a grant never lowers classification or overrides a
source policy.

The authority owner MUST check current revocation state at each read. A
revocation record is maintained beside the grant in the same authority source;
this candidate intentionally does not treat a stale grant document's fields
as current state. Expired, revoked, missing, malformed, or unavailable grant
state denies. Expiry is exclusive: the grant is expired when
`evaluated_at >= expires_at`.

## 3. Evaluation and decision

The trusted adapter supplies an authenticated `requester`, exact resource and
action, current classification and current time to the policy evaluator. For
a session resource, it resolves `target_principal` by looking up that exact
resource in the trusted session registry. The evaluator MUST NOT accept
caller-supplied requester or target identity in place of these derived values.
If the registry cannot resolve the session or its issuer is not trusted, the
request is denied.

An authenticated `seif-session` may read its own already-delivered
context-entry metadata/body without a cross-session grant only when its id
matches the target principal resolved by the trusted registry for the
resource. The source policy for every item in
the delivery still applies; this self rule is not an expansion grant for an
upstream asset or another session's material. A Workstation session may use
`read.perspective.own` only for the browser-session resource id the listener
derived from its bearer. An own-session lineage response without a grant MUST
be a self-only projection: it omits other session ids and content. Returning
parent, child or sibling identifiers requires an owner-side grant for each
referenced session. These self rules do not grant access to room, journal,
workspace, host or another session. All other reads require one current
owner-side grant whose requester, trusted target principal, exact resource,
exact action and classification ceiling match. The resource owner's current
source policy applies after both self-authorization and grant matching: an
explicit source-policy denial MUST deny without reading or returning the
resource body. Source-policy redactions MUST be applied to each returned field.
Room and journal content additionally require `evaluated_at` to fall inside
the granted retention window.

Missing authentication, unresolved or spoofed target, no matching grant,
wrong requester, wrong resource kind/action pair, insufficient classification,
expiry, revocation or unavailable authority MUST deny. The public denial is deliberately uniform: `outcome:
denied`, `denial_code: NOT_AUTHORIZED`, and no grant id or resource-existence
detail. A runtime MAY return `allow` only after every check has completed.
When a field is excluded by redaction, the source MUST omit it; it MUST NOT
substitute a body or a guessed value.

`seif.read-decision.v1` is a content-free result containing the derived
requester (null when authentication failed), the registry-resolved target
session principal (null when the resource is not a session or resolution
failed), resource, action, outcome, denial code, optional grant id, evaluation
time and redactions. An allowed session-resource decision has a resolved target
principal; an unresolved session target can only produce a denial. An allowed
decision may name the grant id. A denied decision MUST use the uniform code
and MUST NOT reveal which check failed. The authority-controlled audit sink records the detailed
reason code, authenticated requester (or anonymous status), resolved target
session principal if present, resource reference,
action, outcome, grant id if applicable, evaluation time and correlation id.
It MUST NOT record bearer tokens, message text, context-entry body, journal
body, secrets or absolute paths. Audit failure MUST NOT turn a denied request
into an allowed one. This spec does not prescribe a journal or a new shared
audit log format.

## 4. Scope and composition

- Spatial `access_grants` continue to govern which context items are eligible
  for delivery. They do not satisfy a read grant for a daemon API.
- Downward context sharing remains a separate source-side policy: descendants
  receive only references and expansion instructions the source elected to
  share, with classification, profile/verb, scope and lineage restrictions
  intersected monotonically. Inherited context or a delivered reference does
  not grant arbitrary API reads, host filesystem access, or access to another
  recipient's session. Expansion still requires the source's authorized
  reader and fails closed when that authorization is unavailable.
- Perspective remains observation, not authentication or authority.
- Perception profiles remain requests for signals. In particular, their
  explicit no-cross-task rule is unchanged; this contract does not enable
  perception reads for another task.
- Lineage parentage and handback are not grants. Room membership and `--as`
  labels are not grants. A shared host or workspace does not imply a grant.
- Host-to-workspace and workspace-to-host reads are separate exact resources;
  neither is inherited from the other. Session, room and journal records
  likewise require their respective resource owner's authorization.
- A metadata grant never permits reading the corresponding body. Context-entry
  body, room messages and journal entry bodies are distinct actions.

## 5. Conformance expectations

Conformance MUST cover own-session reads; a listener-issued browser's own
perspective; a valid explicit cross-session grant; no grant; caller spoofing a
requester or target; wrong-requester grant; expired and revoked grant; metadata grant used
for body; host/workspace boundary without grant; room/journal reads without
their own grant; insufficient classification; expired retention window; and
unavailable authority. The same public denial shape MUST be used for every
unauthorized case. Tests of these vectors establish only conformance to this
candidate's data rules, not trusted runtime authentication or integration.

**Ratification & baseline promotion:** Ratified for runtime adoption via
`decision-2026-12-07-workstation-read-authorization-promotion`. Full protocol
baseline inclusion requires two independent implementations to pass the corpus.
