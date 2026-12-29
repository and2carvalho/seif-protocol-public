# Role capability profile and capability requests

**Status** — Candidate for interoperable implementation.

This contract defines `SEIF-ROLE-CAPABILITIES-v1`, the workspace declaration of
the actions available to each role, and `SEIF-CAPABILITY-REQUEST-v1`, a governed
request to change the effective capability of one session. These documents
replace the `roles[].capabilities` field in `seif-roles.json` with a versioned
profile. Candidate schemas live in `seif-schema/experiments/role-capabilities/`;
vectors live in `seif-protocol-contract/corpus/066-role-capabilities/`, outside
the conformance baseline.

The role profile extends the production capability profile from
`seif-protocol#15`: both use the same action vocabulary, but remain distinct
documents with different purposes. A production profile describes capabilities
of a Build; this profile describes the declared ceiling for workspace roles and
their sessions. It does not import production-profile authority or replace it.

## 1. Conventions

- Timestamps are RFC 3339 UTC strings ending in `Z`.
- Objects are closed and arrays are emitted even when empty.
- `action` is a canonical identifier. `seif:<verb>` uses the exact verb spelling
  from `seif-cli/internal/capability/catalog.json` (spaces separate CLI
  components); `tool:<class>` uses one of `shell.read`, `shell.write`,
  `fs.write`, `net.egress`, or `process.spawn`; `ext:<provider>.<action>` names
  an external service action, such as `ext:github.issue.create` or
  `ext:github.pr.merge`.
- `scope` is declarative. Its optional `repos` values are repository slugs,
  `paths` are workspace-relative paths, and `worktree` is a worktree identity.
  A scope MUST NOT contain an absolute path, secret, token, credential, or
  environment variable value. An omitted scope means the action has no narrower
  target declared; it does not expand resource authority grants.
- A capability is an `{action, scope}` pair. Scope intersection is field-wise:
  both sides must declare an action, and each scope dimension is intersected.
  An absent dimension is unconstrained; an empty intersection denies the
  capability. Implementations MUST compare scope values exactly and MUST NOT
  infer a broader scope from a wildcard or path prefix unless that matching
  behavior is explicitly supplied by the relevant action evaluator.

## 2. Role capability profile

```json
{
  "schema": "SEIF-ROLE-CAPABILITIES-v1",
  "roles": [
    {
      "id": "governance",
      "capabilities": [
        {"action": "seif:admin audit", "scope": {"repos": ["and2carvalho/seif-protocol"]}},
        {"action": "tool:shell.read", "scope": {"worktree": "current"}},
        {"action": "ext:github.issue.create", "scope": {"repos": ["and2carvalho/seif-*"]}}
      ]
    }
  ]
}
```

`roles` is the complete role declaration. Each role has a unique `id`, an
optional `capabilities` array, and an optional boolean `deny_all` flag.
Omitting `capabilities` imposes no capability projection from this profile.
Declaring `"capabilities": []` with `"deny_all": true` imposes explicit total
denial. Declaring `"capabilities": []` without `"deny_all": true` is ambiguous
and consumers SHOULD emit a warning and treat it as no projection rather than
silent total denial; `"deny_all": true` MUST NOT be combined with non-empty
`capabilities`. Each `{action, scope}` pair MUST be unique within the role. A
`seif:` action is known only if the exact verb exists in the CLI capability
catalog and its catalog effect is not `unknown`; an `unknown` catalog effect is
denied unless and until the catalog classifies it. The other namespaces are
limited to the registered tool classes or explicitly recognized external provider
actions. A syntactically plausible but unlisted action is unknown and denied.

## 3. Capability request

```json
{
  "schema": "SEIF-CAPABILITY-REQUEST-v1",
  "id": "request-42",
  "agent": "plain-b/coordinator",
  "role": "governance",
  "session": "plain-b/session-7",
  "action": "ext:github.issue.create",
  "scope": {"repos": ["and2carvalho/seif-protocol"]},
  "reason": "Create the contract tracking issue",
  "status": "approved",
  "requested_at": "2026-12-06T12:00:00Z",
  "decided_at": "2026-12-06T12:01:00Z",
  "approval_evidence": {
    "kind": "authenticated-approval",
    "ref": "consent-evt-42",
    "approver": "owner:and2carvalho"
  }
}
```

The required identity fields name the requesting agent, its role, its session,
the action and scope requested, and a human-readable reason. `status` follows
the lifecycle `requested` → `approved` | `rejected` | `withdrawn`. `requested_at`
is always present; `decided_at` is present for a terminal decision. An approved
request MUST include `approval_evidence` with kind `ratified-decision` or
`authenticated-approval`, a non-empty reference, and an owner approver. The
requesting agent MUST NOT be its own approver. Approval evidence points to the
governed decision or authenticated consent event; a free-form claim is not
evidence. A request is not itself a role amendment or a grant.

## 4. Evaluation, inheritance, and amendments

An evaluator receives a role profile, an action, a target scope, the current
session's effective capabilities, and the relevant vocabularies. It MUST deny
when the action is absent, unknown, has a catalog effect of `unknown`, or its
requested scope is not covered by a declared capability. It MUST fail closed on
malformed or unresolvable vocabulary entries. Permission from a role profile
does not bypass a client safety floor or the resource owner's authority grant.

For a child session created by spawn, effective capabilities are the
intersection of the child's role capabilities and the parent's effective
capabilities, including scope. A child MUST NOT receive an action or wider scope
that the parent does not effectively hold. A requested child capability outside
that intersection is refused; it does not widen inheritance.

Widening a role's profile is a governed amendment that cites either a ratified
decision or authenticated owner approval. Reducing or removing declared
capabilities does not require approval. An approved request may be the input to
such an amendment only when its evidence satisfies the rule above; it never
changes a profile by itself.

## 5. Normative rules

**R1 · Profile identity.** A profile MUST use schema
`SEIF-ROLE-CAPABILITIES-v1`; every role MUST have a unique non-empty `id`.
`capabilities`, when present, MUST be an array; `deny_all`, when present, MUST
be a boolean and MUST NOT be `true` with non-empty `capabilities`.

**R2 · Canonical actions.** An action MUST use a recognized `seif:`, `tool:`, or
`ext:` identifier. CLI verbs MUST match the exact catalog spelling. An unknown
action or a catalog entry with effect `unknown` MUST be denied.

**R3 · Default denial.** When a role enforces a capability ceiling (non-empty
`capabilities`, or `"capabilities": []` with `"deny_all": true`), an action not
declared for the role, or a target not covered by its scope, MUST be denied.
Omitting `capabilities` imposes no projection from this profile; declaring
`"capabilities": []` without `"deny_all": true` SHOULD warn and impose no
projection.

**R4 · Safe scope.** Scope values MUST be declarative workspace-relative or
logical identifiers. Absolute paths, secrets, credentials, tokens and
environment variable values MUST NOT appear in a profile or request.

**R5 · Unique declarations.** A role MUST NOT repeat an action-and-scope pair.

**C1 · Evaluation inputs.** An evaluator MUST resolve the action against the
relevant vocabulary and deny unknown or malformed actions. A profile alone
cannot mark an action as known.

**C2 · Scope coverage.** An action is allowed only when a matching declared
capability covers its requested scope. Omission or mismatch MUST fail closed.

**C3 · Monotonic inheritance.** A child session's effective set MUST be the
intersection of its role's declared set and its parent's effective set,
including scope. It MUST NOT be broader than either input.

**C4 · Safety and resource authority.** Evaluation MUST retain client safety
floors and resource-owner grants. Role capabilities do not replace those
checks.

**C5 · Governed widening.** A widening amendment MUST cite a ratified decision
or authenticated owner approval. A reduction MAY be made without approval.

**Q1 · Request lifecycle.** A request MUST transition from `requested` to
exactly one terminal state: `approved`, `rejected`, or `withdrawn`.

**Q2 · Request identity.** A request MUST identify agent, role, session, action,
scope, reason, request timestamp, and status. Terminal requests MUST identify a
decision timestamp.

**Q3 · Approval evidence.** An `approved` request MUST reference a ratified
decision or authenticated owner approval. Missing or malformed evidence makes
the request invalid.

**Q4 · No self-approval.** The requesting agent MUST NOT approve its own
request. The approver MUST be identified as the owner human.

**Q5 · Request is not a grant.** A request, including an approved request,
MUST NOT independently alter a role profile or authorize an action.

## 6. What this contract does not assert

The profile does not authenticate an agent, prove that an action occurred,
replace resource authority grants, or make a manifest authoritative by itself.
It does not guarantee that a client projects or enforces the profile. The
profile describes a policy input; authenticated identity, runtime enforcement,
event recording, and resource grants remain separate responsibilities.
