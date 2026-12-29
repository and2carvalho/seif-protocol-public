# Role ingress declaration

**Status** - Interoperable protocol contract.

**Schema** - `seif.role-ingress.v1`

This contract defines how a workspace declares the instructions, context and
room introduction selected when an agent enters by role. It is declarative:
it does not authenticate an agent, grant authority or capability, resolve
execution code, or replace an environment policy.

The keywords MUST, MUST NOT, SHOULD and MAY are used as described in BCP 14.

## 1. Document and identity

```json
{
  "schema": "seif.role-ingress.v1",
  "cycle": "c17-fase10-integrated-editor",
  "orchestrators": ["dyan", "dyan-2"],
  "rules": "Read governed skills as files when the client does not deliver an envelope at launch.",
  "roles": [
    {
      "id": "executor",
      "client": "codex",
      "executor_id_prefix": "kerwal",
      "context_profile": "executor",
      "skills": [
        "seif-executor",
        "seif-context-cascade",
        "seif-issue-reporting"
      ],
      "onboarding": "plans/ecossistema/briefs/c17-onboard-executor.md",
      "measure": [],
      "presentation": "@{orchestrators} @guru {executor_id} (executor) pronto",
      "wait_for": "espere um brief do orquestrador da sua faixa"
    }
  ]
}
```

The top-level object MUST contain exactly `schema`, `cycle`, `orchestrators`,
`rules`, and `roles`. Objects are closed. A producer MUST NOT emit unknown
fields, and a consumer MUST reject duplicate JSON keys and unknown fields.
Arrays are emitted even when empty. String values MUST be valid UTF-8.

`schema` MUST equal `seif.role-ingress.v1`. `cycle` and `rules` MUST be
non-empty strings. `orchestrators` MUST be an array of unique, non-empty room
identifiers. `roles` MUST be an array of role declarations.

## 2. Role declaration

A role object MUST contain exactly `id`, `client`, `executor_id_prefix`,
`context_profile`, `skills`, `onboarding`, `measure`, `presentation`, and
`wait_for`. Unknown fields, including `capabilities`, MUST invalidate the
declaration.

`id` MUST be a non-empty, stable role identifier. `roles` MUST be ordered by
`id` according to UTF-8 bytewise lexicographic order, with no duplicate `id`.
`client` and `executor_id_prefix` MUST be non-empty strings.

`skills` MUST be an array of governed skill IDs. `context_profile` MUST be a
single governed context-profile ID. `onboarding` MUST be a governed-document
reference expressed as a workspace-relative path. `measure` MUST be an array
of strings containing entry measurements. `presentation` and `wait_for` MUST
be non-empty strings used only for presentation and entry instructions.

## 3. Governed references

A governed skill or context-profile reference MUST resolve to the exact ID in
the relevant governed registry. Resolution by display name, latest file,
filesystem location or array position is invalid. A missing, ambiguous, stale
or malformed reference MUST invalidate the declaration.

The production label of each resolved skill MUST be active. A skill with
candidate, excluded, revoked or unresolved status MUST NOT be selected for
launch. A skill's production status MUST be resolved from its governed asset
store, not inferred from a version, graph declaration or path.

`onboarding` identifies a governed document, not merely a file. It MUST be:

- relative to the workspace root;
- expressed with `/` separators;
- free of `.` and `..` path components;
- free of absolute paths, URL schemes, leading or repeated separators,
  NUL bytes and backslash separators.

A missing, ambiguous or unavailable governed onboarding document invalidates
the role and MUST NOT fall back to a local, ungoverned or built-in document.
No onboarding path may escape the workspace root.

## 4. Templates and placeholders

Template strings are `presentation`, `wait_for`, and every string in `measure`.
The only permitted named placeholders are the members of this allowlist:

| Placeholder | Meaning |
| --- | --- |
| `{orchestrators}` | The room's declared orchestrator identifiers |
| `{guru}` | The room's currently declared GURU identifier |
| `{executor_id}` | The exact executor identity selected or allocated for this launch |
| `{cycle_prefix}` | The declared cycle prefix |

A placeholder MUST have the exact `{name}` form with a name from the allowlist.
Text outside placeholders is literal. A placeholder outside the allowlist, an
unterminated placeholder, a nested placeholder, or a template after rendering
that contains an unresolved or unknown placeholder MUST invalidate or refuse
the launch.

Named placeholders do not make values executable or authoritative. Rendering
MUST substitute an exact declared or resolved value and MUST perform no shell,
template-language or expression evaluation.

## 5. Launch, production and authority

A role declaration MUST NOT be launched unless every referenced skill resolves
to an active production asset. Resolution failure or any skill outside
production is fail-closed and prevents launch.

Role ingress selects instructions and context that the environment already
permits; it does not itself create, widen or transfer authority. The
`SEIF-ROLE-CAPABILITIES-v1` declaration in `seif-roles.json` is the exclusive
source of role capabilities. No `capabilities` field in this document or any
role object grants, requests or infers capability. A role ingress MAY select
only governed skills and context already allowed by the environment and the
downward inheritance rules from `seif.default-inheritance.v1`.

An implementation MUST reject a role that declares a capability field or claims
authority. The effective capabilities of a session remain the intersection of
the environment's grants and the role capability profile; role ingress does not
change that intersection.

## 6. Executor allocation and room presentation

Before launch, the Workstation or launcher MUST allocate or select exactly one
executor identity for the role, using `executor_id_prefix` and the allocation
rules of the client environment. The selected identity MUST be a single string
and is the value of `{executor_id}`.

The room presentation MUST use exactly the selected `executor_id`. It MUST NOT
invent another ID, reuse an unrelated agent ID, omit the ID, render multiple
IDs as the executor ID, or replace it with a prefix. A presentation that
cannot be rendered with the exact allocated ID MUST be withheld.

The presentation is room text only. It does not authenticate the executor,
create an authority grant or prove a capability.

## 7. Normative rules

- **R1 - Schema identity.** The document MUST use `seif.role-ingress.v1`.
- **R2 - Closed structure.** Unknown top-level fields, role fields and template
  fields MUST invalidate the document. Duplicate JSON keys MUST be rejected.
- **R3 - Ordered unique roles.** Roles MUST be sorted by `id` in UTF-8
  bytewise lexicographic order and MUST contain no duplicate ID.
- **R4 - Governed skill IDs.** Every skill reference MUST resolve exactly to a
  governed ID and every resolved skill MUST have active production status.
- **R5 - Governed context ID.** `context_profile` MUST resolve exactly to a
  governed context-profile ID.
- **R6 - Governed onboarding.** `onboarding` MUST be a governed document with
  a workspace-relative, traversal-free path.
- **R7 - Bounded placeholders.** Template placeholders MUST come only from the
  declared allowlist and MUST render to exact resolved values.
- **R8 - Production launch gate.** A role with any unresolved or non-production
  skill MUST NOT be launched.
- **R9 - No ingress authority.** Role ingress MUST NOT grant, infer or select
  capabilities. Capability belongs exclusively to
  `SEIF-ROLE-CAPABILITIES-v1` in `seif-roles.json`.
- **R10 - Exact room identity.** The room presentation MUST contain and use
  exactly the executor ID allocated for that launch.

## 8. Conformance checks

A conforming validator MUST:

1. Reject documents larger than the applicable transport limit before parsing.
2. Reject duplicate keys, malformed UTF-8 and unknown properties.
3. Check schema, role ordering, unique IDs and exact governed references.
4. Resolve skill production labels and fail closed on candidate, excluded,
   revoked or unavailable skills.
5. Validate onboarding paths and resolve the governed document.
6. Extract placeholders from templates and reject names outside the allowlist
   or malformed placeholder syntax.
7. Reject `capabilities` or equivalent authority claims in the document.
8. Reject a launch or presentation when an exact executor allocation is absent
   or does not match the rendered presentation.
