# Layer 2 team, role and prompt declaration

**Status** — DRAFT candidate; not part of Protocol v0.1 conformance and not an activation contract.

**Wire schema** — `seif.layer2.declaration.v0`

This declaration carries one team's roles and the prompt material referenced by
those roles. It is portable data for review and release preparation. It does
not authorize a team or person, activate a prompt, launch an agent, select a
runtime, or grant a skill. A consumer MUST treat every document with
`status: "candidate"` as inert data.

The keywords MUST, MUST NOT, SHOULD and MAY are used as described in BCP 14.

## 1. Document and digest

The JSON Schema is `schemas/seif.layer2.declaration.v0.schema.json`. The
positive and negative vectors under `examples/layer2-declaration/` are offline
shape and semantic fixtures. These files are draft artifacts pending review by
the protocol and machine-contract owners.

The top-level object contains exactly `schema`, `status`, `source`, `team`,
`roles`, `prompts` and `digest`. Objects are closed. Duplicate JSON keys,
invalid UTF-8, unknown fields and non-finite numbers MUST be rejected before
use. The encoded document MUST be no larger than 1 MiB.

`digest` is `sha256:` followed by lowercase SHA-256 over RFC 8785 JCS of the
object with `digest` omitted. A consumer MUST recompute it before accepting a
candidate for review. This digest detects changed canonical content; it does
not establish who produced or approved it.

`source` records `system` and `revision`. It is provenance supplied by the
producer, not cryptographic provenance. A signature or governed decision is
needed before making either claim.

## 2. Team, roles and prompt pins

`team` has a stable `id` and a human-readable `description`.

Each role has a stable `id`, `description`, a `prompt` reference and zero or
more governed `skills` references. Roles and skills MUST be sorted by `id` in
UTF-8 byte order and unique within their array. A prompt reference is the exact
`{id, version, digest}` of one member of `prompts`.

Each prompt contains `id`, `version`, `digest`, `classification` and `content`.
`version` and `digest` MUST both equal SHA-256 of the UTF-8 `content` bytes.
Each prompt's UTF-8 content MUST be no larger than 262,144 bytes; the full
encoded declaration remains bounded by 1 MiB.
Only `PUBLIC` and `INTERNAL` prompts may be exported; `CONFIDENTIAL` content is
host-tier and MUST NOT enter this declaration. A consumer MUST verify every
prompt digest and every role reference; missing or mismatched prompts make the
whole declaration invalid.

A skill reference contains `id`, `version_digest` and `production_label`. The
producer MUST obtain these facts from the governed backend. It MUST refuse a
skill that is absent, stale, revoked, unresolved, or not currently labeled
`production`. The declaration only records the reference. It cannot set a
label or activate a skill. The serialized `production_label` is an untrusted
claim, not proof of current state. Before accepting a declaration whose roles
contain skills for governed use, a consumer MUST resolve each skill ID to its
current governed asset record in the selected workspace store. The record is
the append-only amendment history replayed in inclusion order: require the
current `production` label head for the active environment to equal the pinned
version digest, and require that version and its dependencies to be unrevoked.
The record's revision and decision references establish which ratified
`label_set` produced the label head. A release manifest pins packaged bytes but
is not the current authority for a label change or revocation. Missing records,
stale heads, revoked versions/dependencies, or store lookup failure reject that
acceptance. This lookup MUST NOT activate or mutate the skill.

The consumer obtains `workspace_id` from the authenticated, currently selected
workspace and `environment` from the host's active runtime configuration before
reading the declaration. Neither value may come from the declaration. The
resolver receives both values with each skill ID and MUST resolve only within
that workspace and environment. Its trusted result identifies the same workspace
and environment, the current production label head, the pinned version, whether
the version and transitive dependencies are revoked, and whether the referenced
ratified decision is verified. Missing or mismatched context/result fields fail
closed. The resolver MUST replay the asset's append-only amendment history in
inclusion order and validate the `label_set` decision reference and revision
against the governed decision record.

## 3. Inertness and authority boundary

The declaration contains no executable script, tool grant, capability, model
credential, host path, resolver, or command. Importing, parsing, displaying or
reviewing it MUST NOT execute its contents, change a governed label, create a
release, update defaults, launch a session, or write to `.seif/`.

Promotion and use as a default require the existing governed flow: a ratified
decision covering the exact digest, active production label, and a release
package that pins the same content. Each consuming product remains responsible
for enforcing its own authority path and for linking the declaration to its
accepted release.

## 4. Conformance requirements

A conforming producer MUST:

1. Emit only the closed schema and one team per declaration.
2. Pin every prompt by both version and digest, calculated from the exact UTF-8
   bytes included in the document.
3. Include only non-confidential prompts and governed skills currently labeled
   production; the producer checks current backend state.
4. Sort and deduplicate roles, skills and prompts by stable ID.
5. Emit the canonical digest over the document without its `digest` field.

A conforming reader MUST:

1. Enforce the size limit, strict JSON, closed objects and JSON Schema.
2. Verify the top-level digest and every prompt digest.
3. Reject missing, mismatched or duplicate references. Resolve skills against
   current backend state and reject absent, stale, revoked, unresolved, or
   non-production records; the declaration's own label field is never proof.
4. Keep the document inert until the separate governed ratification and
   release/package flow has completed.

## 5. Non-claims and unresolved questions

This draft does not define multi-team bundles, external template archives,
license verification, package installation, or model catalogs. It does not
extend `seif.role-ingress.v1`; role
ingress remains a separate launch declaration and its strict reader rejects
unknown fields. The resolver contract above is an interface requirement; this
draft does not prescribe a programming language or storage API.
