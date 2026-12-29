# SEIF Configuration Assets v1 (`SEIF-CONFIG-ASSETS-v1`)

**Status** — Candidate layer-2 profile for interoperable implementation (`v1`: D1, D2, D3, D5). Outside the Protocol v0.1 conformance baseline. This candidate does not grant capabilities, authenticate operators or agents, prove host telemetry, or define declarative rule ASTs.

The keywords MUST, MUST NOT, SHOULD, and MAY are used as described in BCP 14.

`SEIF-CONFIG-ASSETS-v1` unifies layered SEIF configuration across `product`, `host`, `workspace`, `session`, and `child` tiers. It composes [`seif.default-inheritance.v1`](default-inheritance-v1.md) as the authority-plane backbone without modifying `default-inheritance-v1` rules R1–R6, pairs it with a bounded `preference` plane and host-tier ceilings sourced from [`SEIF-REGISTRY-v1`](host-registry.md) (`host_hard_limits`), and isolates project-specific fields inside a closed `extensions.{schema_ref, fields}` container.

Declarative conditional rules (D4 — AST, Kleene K3 trivalent logic, `on_unknown`, cooldowns, and `room.agent_count` with `declared` epistemic origin) are specified in sibling candidate specification [`SEIF-CONFIG-RULES-v1`](config-rules.md), which binds to the shared envelope, field classes, resolution digest model, and `seif.config-switch-event.v1` vocabulary defined here.

Candidate schemas live in `seif-schema/experiments/config-assets/`; offline conformance vectors live in `seif-protocol-contract/corpus/069-config-assets/`.

---

## 1. Conventions, Strict Parsing, and Canonical Identity

- `J(x)` is RFC 8785 JSON Canonicalization Scheme (JCS) encoded as UTF-8 without a BOM or trailing LF.
- `H(x)` is `sha256:` followed by the 64 lowercase hexadecimal digits of SHA-256 over `J(x)`.
- **Size-first limits (R1):**
  - Individual config asset or preset document: `<= 262144` UTF-8 bytes.
  - Combined `seif.config-bundle.v1` document: `<= 1048576` UTF-8 bytes.
  - Project `extension_schema` document: `<= 65536` UTF-8 bytes.
  - Readers MUST enforce the byte limit before opening or parsing a file; in-memory validators MUST measure `J(x)` against the same limit before schema or semantic validation.
- **Strict JSON (R1):** Consumers MUST reject invalid UTF-8, duplicate JSON object keys, non-finite numbers (`NaN`, `Infinity`, `-Infinity`), and integers outside `[-9007199254740991, 9007199254740991]` (`±(2^53 - 1)`).
- **Content-pinned references (R2):** Governed artifact references MUST carry `{ "kind": <closed kind>, "id": <stable id>, "version": <non-empty semver/label>, "digest": "sha256:<64 hex>" }`. Pinned references resolve offline against the workspace's SEIF asset store ([`asset-versioning.md`](asset-versioning.md) — `.seif/assets` in the workspace, where versions are admitted and labels are recorded as append-only `label_set` amendment events). The target asset MUST match `(kind, id, version, H(value))` and carry an active `production` label (`label_set` head for `"production"`, not revoked). The host tier (`SEIF-REGISTRY-v1` at `$SEIF_HOME/registry.json`, `seif-cli#598`) is a future additional source tier that resolves by the exact same `(kind, id, version, H(value))` identity and `production` label requirement. A pin absent from the store MUST fail closed with `R2 unavailable-source`, and matching by position, filename, or display name alone is invalid.
- **Closed objects:** Unless explicitly stated otherwise inside `extensions.fields`, all objects in `SEIF-CONFIG-ASSETS-v1` are closed (`additionalProperties: false`).
- **No secrets or absolute host paths (R8):** Secret literals (including credential values, private keys, bearer/API tokens, or sensitive secret-named literals matching `TOKEN`, `PASSWORD`, `SECRET`, `PRIVATE`, `API_KEY`, `DSN`, `DATABASE_URL`, `ACCESS_KEY`, `SIGNING_KEY`) and absolute host paths (`/...`, `C:\...`, `\\...`) MUST NOT appear in any config asset, preset, or `extensions.fields`.

---

## 2. Field Classification (D1)

Every configurable field is governed by two orthogonal attributes declared exclusively by the **protocol schema and field catalog** (never by an instance document):

1. `merge_op`: `immutable | narrow_min | narrow_max | narrow_intersect | narrow_union | override_lww`
2. `writable_layers`: `host_only | workspace_gov | product_to_host | product_to_child | workspace_to_session`

These map into three normative field classes:

| Class | `merge_op` | `writable_layers` | Semantics |
|---|---|---|---|
| `host_hard_limit` | `narrow_min` (numeric ceiling) or `narrow_intersect` (allowlist) | `host_only` | Declared exclusively in `SEIF-REGISTRY-v1` `host_hard_limits` at the `host` tier (`$SEIF_HOME/registry.json`). Absent `host_hard_limits` (or no host-tier registry) means no host ceiling and is recorded as `undeclared` in provenance. A present but malformed value fails closed. |
| `authority_capacity` | `immutable`, `narrow_min`, `narrow_max`, `narrow_intersect`, `narrow_union` | `workspace_gov`, `product_to_host`, `product_to_child` | Monotonically narrowed across layers; governs `authority_digest` and `#13` consent checks. |
| `preference` | `override_lww` | `product_to_child` (authored in `product..session`; `child` inherits) | Overridable within validated ceilings without changing `authority_digest`. |

**Fail-closed classification:** Any field appearing in a config bundle, preset, or resolution catalog that has no class assigned in the protocol schema/catalog MUST be rejected (`R4`). Instances MUST NOT declare, reclassify, or override a field's class.

### 2.1 Normative Field Inventory

| Field / Path | Class | `merge_op` | `writable_layers` | Notes |
|---|---|---|---|---|
| `host_hard_limits.max_agents` | `host_hard_limit` | `narrow_min` | `host_only` | Sourced from `SEIF-REGISTRY-v1`; integer `>= 1`. |
| `host_hard_limits.allowed_clients` | `host_hard_limit` | `narrow_intersect` | `host_only` | Optional client allowlist; when present, constrains `preference` client selection. |
| `host_hard_limits.allowed_models` | `host_hard_limit` | `narrow_intersect` | `host_only` | Optional model allowlist; when present, constrains `preference` model selection. |
| `authority.default_items` | `authority_capacity` | `narrow_intersect` | `product_to_child` | Composes `seif.default-inheritance.v1` R1–R6 intact; absent = empty `[]` (grants no items). |
| `authority.context_policy.verbs` | `authority_capacity` | `narrow_intersect` | `product_to_child` | Composes `seif.default-inheritance.v1` §3 (`∩`); introducing an absent verb widens. |
| `authority.context_policy.verbs.*.expand` | `authority_capacity` | `narrow_intersect` (`AND`) | `product_to_child` | Logical `AND` per `default-inheritance-v1` §3 (`true` only when every source says `true`); `false → true` widens. |
| `authority.context_policy.verbs.*.budget` | `authority_capacity` | `narrow_min` | `product_to_child` | Minimum integer budget per `default-inheritance-v1` §3; absent = widest (no ceiling). |
| `authority.context_policy.verbs.*.max_age_seconds` | `authority_capacity` | `narrow_min` | `product_to_child` | Minimum age ceiling in seconds per `default-inheritance-v1` §3; absent = widest (no ceiling). |
| `authority.context_policy.verbs.*.min_relevance` | `authority_capacity` | `narrow_max` | `product_to_child` | Maximum relevance floor per `default-inheritance-v1` §3; absent = widest (no floor). |
| `authority.context_policy.verbs.*.layer_limits.*` | `authority_capacity` | `narrow_min` | `product_to_child` | Minimum integer limit per named layer per `default-inheritance-v1` §3; absent layer limit = widest (no limit). |
| `authority.context_policy.verbs.*.required_layers` | `authority_capacity` | `narrow_union` | `product_to_child` | Set union (`∪`), UTF-8 bytewise sorted per `default-inheritance-v1` §3; absent/empty = widest, removing a required layer widens. |
| `authority.role_capabilities` | `authority_capacity` | `narrow_intersect` | `product_to_child` | Composes `SEIF-ROLE-CAPABILITIES-v1` (`parent ∩ child`). |
| `authority.max_agents_ceiling` | `authority_capacity` | `narrow_min` | `product_to_child` | Layer capacity ceiling; cannot exceed `host_hard_limits.max_agents`. |
| `authority.perception_interval_seconds` | `authority_capacity` | `narrow_max` | `product_to_child` | Floor semantics (`>=` host floor). |
| `authority.perception_validity_seconds` | `authority_capacity` | `narrow_min` | `product_to_child` | Ceiling semantics (`<=` host ceiling). |
| `authority.guru_context_budget` | `authority_capacity` | `narrow_min` | `host_only` for `"unbounded"`; `product_to_child` numeric below host | `"unbounded"` is valid ONLY for `guru` at `host`; any layer below `host` MUST use a finite integer budget. |
| `preference.active_preset` | `preference` | `override_lww` | `workspace_to_session` | Selects a declared preset; effective `max_agents` remains bounded by `authority_capacity` and `host_hard_limits`. |
| `preference.preset_max_agents` | hybrid (`authority_capacity` ceiling + `preference` selection) | `narrow_min` | `workspace_to_session` | Selected value MUST satisfy `<=` host and authority ceilings; raising effective `max_agents` requires `#13` `consent_ref`. |
| `preference.roles.<role>.{client,model,reasoning_effort}` | `preference` | `override_lww` | `workspace_to_session` | `client` and `model` MUST satisfy host allowlists when declared. |
| `preference.guru.{client,model}` | `preference` | `override_lww` | `workspace_to_session` | `client` and `model` MUST satisfy host allowlists when declared. |
| `extensions.fields.x-<project>-*` | `preference` | `override_lww` | `workspace_to_session` | Validated offline against pinned `schema_ref`; non-authority barrier applies. |

### 2.2 Closed Precedence for `max_agents`

The effective agent limit is defined by the deterministic formula:

```text
effective_max_agents = min(
  host_hard_limits.max_agents,
  authority_cap_max_agents,
  rule_cap_max_agents?,      # optional slot populated only by config-rules.md
  active_preset.max_agents
)
```

---

## 3. Dual-Plane Layered Composition (D2)

The layer chain is fixed and ordered:

`product` → `host` → `workspace` → `session` → `child`

No additional layer tier is introduced. Each layer entry in `seif.config-bundle.v1` carries optional `authority` and optional `preference` members (plus `host_hard_limits` on `host` only).

### 3.1 `authority_plane` and Preservation of `seif.default-inheritance.v1`

- The `authority_plane` delegates directly to [`seif.default-inheritance.v1`](default-inheritance-v1.md) (rules R1–R6 unchanged) for `defaults_source`, `default_items`, and `context_policy`, combined with the typed monotonic operators (`narrow_min`, `narrow_max`, `narrow_intersect`, `narrow_union`) for `max_agents_ceiling`, `role_capabilities`, and `perception` bounds.
- **Preference-only layer rule (R4 compatibility):** A layer below `host` (`workspace`, `session`, or `child`) that **only** changes `preference` fields (i.e. omits `authority` / declares no `default-inheritance-v1` entry and no `authority_capacity` delta) MUST be omitted from the `seif.default-inheritance.v1` authority chain. It inherits the parent's `authority_plane` unchanged (`authority_digest` stays identical) while updating `preference_plane` and `effective_digest`. When a layer below `host` **does** participate in `seif.default-inheritance.v1` (declares an `authority` entry), `default-inheritance-v1` R4 strict-narrowing applies unchanged.
- `authority_digest` is `H(effective_authority_plane)`.

### 3.2 `preference_plane` and Separate Digests

- `preference_plane` is optional at `product`, `host`, `workspace`, and `session`; `child` inherits the resolved preferences from `session` without widening `authority_capacity` or `host_hard_limits`.
- Within `product..session`, `preference` fields resolve by `override_lww` (last declared layer wins), subject to:
  1. any `allowed_clients` / `allowed_models` declared in `host_hard_limits`, and
  2. any `authority_capacity` ceiling (e.g. `active_preset.max_agents` cannot introduce an active limit exceeding `min(host_hard_limits.max_agents, authority_cap_max_agents)` unless evaluated under supervening `host_clamp`, §5.2).
- `effective_digest` is `H(effective_config)` over the full resolved configuration (`host_hard_limits` + `authority_plane` + `preference_plane`).
- Changing a `preference` field (such as `reasoning_effort` or `extensions.fields`) changes `effective_digest` and MUST NOT change `authority_digest` or trigger false pin drift.

### 3.3 Per-Field Provenance (`seif.config-resolution.v1`)

Every resolved field emitted in `seif.config-resolution.v1` MUST carry a provenance record:

```json
{
  "value": "<resolved value>",
  "class": "host_hard_limit | authority_capacity | preference",
  "winning_layer": "product | host | workspace | session | child",
  "source_ref": "<stable asset or registry ref>",
  "rule_applied": "<merge_op or clamp rule>"
}
```

This provenance satisfies field-level inspection (such as `seif config explain <field>`).

---

## 4. Closed `extensions` Container and `SEIF-EXT-SCHEMA-PROFILE-v1` (D3)

`SEIF-PROJECT-v1` rule P3 (`additionalProperties: false`) and closed top-level schemas remain intact. Project-specific fields MUST NOT appear on the root of `SEIF-PROJECT-v1`, `seif-formation.json`, `seif-roles.json`, or `seif.config-bundle.v1`.

### 4.1 The `extensions` Container

Configurable assets and layer `preference` blocks MAY include an optional closed `"extensions"` object containing exactly two members:

1. `"schema_ref"`: required content-pinned reference:
   ```json
   {
     "kind": "extension-schema",
     "id": "<project>/<name>",
     "version": "1.0.0",
     "digest": "sha256:<64 lowercase hex>"
   }
   ```
   Resolution of `schema_ref` MUST be 100% **offline** against the workspace SEIF asset store ([`asset-versioning.md`](asset-versioning.md), `.seif/assets`, requiring an active `production` `label_set` event) or local governed schema bundle by exact `(kind, id, version, digest)` (with the host tier as a future additional source using the same identity); missing pins fail closed with `R2 unavailable-source`. HTTP(S) URLs and filesystem paths are forbidden. Projects without custom schemas MAY reference the built-in scalar preset `seif/scalar-extensions-v1` (content-pinned by digest).
2. `"fields"`: closed object (`additionalProperties: false`) whose property names MUST match the portable RE2/ECMA-262 pattern:
   `^x-[a-z0-9][a-z0-9-]{0,31}-[a-z0-9][a-z0-9_.-]{0,63}$`
   - The reserved prefix `x-seif-` MUST be rejected for project extensions.
   - When `project.slug` is declared in context, the `<project>` prefix segment (`x-<project>-*`) MUST match `project.slug`.
   - Any unknown field outside `extensions.fields` or lacking the `x-<project>-` prefix MUST be rejected (`R6`).

### 4.2 `SEIF-EXT-SCHEMA-PROFILE-v1` (Restricted JSON Schema 2020-12)

Every `extension_schema` referenced by `schema_ref` MUST conform to `SEIF-EXT-SCHEMA-PROFILE-v1` before any instance is validated against it:

- `"$schema"` MUST equal `"https://json-schema.org/draft/2020-12/schema"`.
- Canonical `J(schema)` size MUST NOT exceed `65536` UTF-8 bytes.
- Maximum object/array nesting depth MUST NOT exceed `16`.
- **No external or dynamic references:** `$dynamicRef`, `$dynamicAnchor`, `$recursiveRef`, `$recursiveAnchor`, `unevaluatedProperties`, and `unevaluatedItems` are forbidden. `$ref` MUST be local (`#/$defs/<name>`) and acyclic.
- **Explicitly closed objects:** every schema node with `"type": "object"` (or `"properties"` / `"patternProperties"`) MUST declare `"additionalProperties": false`.
- **Portable regex (`RE2 ∩ ECMA-262`):** every `pattern` and `patternProperties` key MUST belong to the portable intersection of Go RE2 and ECMA-262:
  - Forbidden constructs: lookahead (`(?=`, `(?!`), lookbehind (`(?<=`, `(?<!`), backreferences (`\1`–`\9`, `\k<`), named/non-portable group syntax (`(?P<`, `(?<`), atomic groups (`(?>`), possessive quantifiers (`++`, `*+`, `?+`, `}+`), and ambiguous shorthand escapes (`\d`, `\D`, `\w`, `\W`, `\s`, `\S` — authors MUST use explicit ASCII character classes such as `[0-9]`, `[A-Za-z0-9_]`, `[ \t\n\r]`).
- `format` is treated as annotation-only; implementations MUST NOT rely on divergent `format` assertions across languages.

### 4.3 Non-Authority Barrier and Fail-Closed Behavior

- Every member of `extensions.fields` has fixed class `preference` and `merge_op: override_lww`.
- **Non-authority barrier:** `seif-cli`, the SEIF daemon, declarative rules (`config-rules.md`), capability evaluators, and routing/scheduling components MUST NOT read `extensions.fields` as an input to authority, capabilities, routing, or observed facts.
- **Fail-closed:** If `schema_ref` is missing from the offline store, fails digest verification, violates `SEIF-EXT-SCHEMA-PROFILE-v1`, or if `extensions.fields` fails validation against `extension_schema`, the **entire document or resolution MUST fail closed**. Implementations MUST NOT ignore `extensions` on error.

---

## 5. Host Hard Limits, Formation Presets, Switch Events, Consent `#13`, and Migration (D5)

### 5.1 Host Tier Reuse (`SEIF-REGISTRY-v1` / `seif-cli#598`)

- `host_hard_limits` lives exclusively at the `host` layer, stored in `SEIF-REGISTRY-v1` (`$SEIF_HOME/registry.json`, `seif-cli#598` host tier) rather than a separate `$SEIF_HOME/host-config.seif.json` file.
- An absent `host_hard_limits` (or absent host-tier registry) means no host ceiling: the resolver MUST record `host_hard_limits: undeclared` in per-field provenance (an epistemic state, not a value) and the `min(...)` formula MUST skip the host term. A present but malformed `host_hard_limits` MUST fail closed (`R1`/`R8`).
- Declaring `host_hard_limits` in `workspace`, `session`, or `child` MUST be rejected (`R3`).
- When `host_hard_limits.allowed_clients` or `host_hard_limits.allowed_models` is declared, any `roles.<role>.client`/`model` or `guru.client`/`model` outside those allowlists MUST be rejected (`R4`/`R5`).

### 5.2 Preset Bounds vs. Supervening Host Clamp (`host_clamp`)

- **Declaration / selection check:** When proposing, selecting, or validating a configuration bundle, a workspace preset declaring `max_agents > host_hard_limits.max_agents` (or attempting to widen any host restriction) MUST be rejected (`R3`/`R4`).
- **Supervening host reduction (`host_clamp`):** When an already-active workspace preset has `max_agents` higher than a newly reduced `host_hard_limits.max_agents` during active evaluation (`evaluation_mode: "active_clamp"`), the resolver MUST clamp `effective_max_agents` monotonically to `min(host_hard_limits.max_agents, authority_cap_max_agents, active_preset.max_agents)`, set `clamped: true` and `clamped_fields: ["max_agents"]` on `seif.config-resolution.v1`, and emit a `seif.config-switch-event.v1` with `event_type: "host_clamp"` and `trigger: "host_policy"`.

### 5.3 Audit Event (`seif.config-switch-event.v1`) and Consent `#13`

Every configuration switch or host clamp emits an immutable `seif.config-switch-event.v1` record with:

- `schema`: `"seif.config-switch-event.v1"`
- `event_id`, `event_type` (`preset_switch | host_clamp | rule_switch | migration`), `actor`, `workspace_id`
- `before_authority_digest`, `after_authority_digest`, `before_effective_digest`, `after_effective_digest`
- `before_max_agents`, `after_max_agents`
- `trigger` (`manual | host_policy | rule_eval | migration`)
- `clamped` (boolean)
- `consent_ref` (optional string, bound to `#13` consent dialog)
- `facts_digest` (optional `sha256:...`, populated only by `config-rules.md` rule evaluations)
- `at` (RFC 3339 UTC timestamp ending in `Z`)

**Mandatory consent rule (R10):** Whenever a switch raises `effective.max_agents` (`after_max_agents > before_max_agents`, e.g., `brainstorm` 4 → `corrido` 7, **even when `after_max_agents <= host_hard_limits.max_agents`**) or widens any `authority_capacity` field or `host_hard_limits` ceiling/allowlist relative to the active effective configuration, `consent_ref` MUST be present and non-empty (bound to the `#13` consent dialog for `(workspace_id, before_authority_digest, after_authority_digest)`). Any widening switch without `consent_ref` MUST be rejected. Reducing `effective.max_agents` or changing only `preference` fields (`before_authority_digest == after_authority_digest` and `after_max_agents <= before_max_agents` with no authority widening) does not require `consent_ref`.

- **Absent values in R10 widening:** An absent ceiling, floor, allowlist, or required-layer list counts as the **widest** value of its `merge_op` (except `authority.default_items`, where an absent list is empty `[]` and grants no items):
  - `narrow_min` (`max_agents_ceiling`, `guru_context_budget` when absent or `"unbounded"`, `perception.validity_seconds`, `host_hard_limits.max_agents`, `context_policy.verbs.*.budget`, `max_age_seconds`, `layer_limits.*`): absent means no ceiling (`+∞`).
  - `narrow_max` (`perception.interval_seconds`, `context_policy.verbs.*.min_relevance`): absent means no floor (`-∞`).
  - `narrow_intersect` allowlists (`host_hard_limits.allowed_clients`, `host_hard_limits.allowed_models`, `context_policy.verbs`): absent means unrestricted (all values permitted).
  - `narrow_union` (`context_policy.verbs.*.required_layers`): absent or empty `[]` means no required layers.
  Consequently, **removing** a ceiling, floor, allowlist (`allowed_clients`, `allowed_models`), or required layer **widens** authority and requires `consent_ref`, whereas **adding** a ceiling, floor, allowlist, or required layer **narrows** authority and does not require `consent_ref`.

### 5.4 Migration from `seif.formation-preset.candidate.v0` (R11)

Legacy workspace files carrying `"schema": "seif.formation-preset.candidate.v0"` with an inline `host_hard_limits` block MUST be migrated explicitly into `SEIF-REGISTRY-v1` (`$SEIF_HOME/registry.json`) `host_hard_limits` before v1 resolution. Strict v1 parsers MUST reject `host_hard_limits` in any workspace-layer file.

---

## 6. Shared Vocabulary Reserved for Sibling `config-rules.md` (D4 Boundary)

Declarative conditional rules (D4) are intentionally excluded from `SEIF-CONFIG-ASSETS-v1` v1 and specified in sibling `config-rules.md`. To guarantee wire compatibility without coupling this profile to AST or K3 evaluation, `SEIF-CONFIG-ASSETS-v1` fixes the following shared vocabulary:

- **Envelope & identity:** `{schema, kind, id, version, digest}` (`H(J(x))`), `classification`, and `production` label checks.
- **Field classes:** `host_hard_limit`, `authority_capacity`, `preference`.
- **Switch event (`seif.config-switch-event.v1`):** `event_type: "rule_switch"`, `trigger: "rule_eval"`, `facts_digest`, and `consent_ref` (mandatory whenever any switch — manual or rule-triggered — raises `effective.max_agents`).
- **Resolution output (`seif.config-resolution.v1`):** optional `facts_digest` and the `rule_cap_max_agents` term in the `min(...)` precedence formula (§2.2).

---

## 7. Normative Rules

- **R1 · Size & strict JSON:** Check byte limits (`262144` B asset/preset, `1048576` B bundle, `65536` B `extension_schema`) before parsing and over `J(x)` in memory; reject invalid UTF-8, duplicate keys, non-finite floats, and integers outside `±(2^53 - 1)`.
- **R2 · Canonical pinning & dual digests:** Pin governed references by exact `(kind, id, version, H(value))` resolved offline against the workspace SEIF asset store (`.seif/assets` per [`asset-versioning.md`](asset-versioning.md)) with an active `production` `label_set` event (host tier as a future additional source with the same identity); reject missing store pins with `R2 unavailable-source`; emit distinct `authority_digest` and `effective_digest`.
- **R3 · Fixed 5-layer order & host-only limits:** Enforce exact layer order `product → host → workspace → session → child`. Source `host_hard_limits` exclusively from `SEIF-REGISTRY-v1` at the `host` layer; absent `host_hard_limits` (or absent host-tier registry) means no host ceiling, recorded as `undeclared` in provenance; present but malformed `host_hard_limits` fails closed (`R1`/`R8`); `host_hard_limits` declared below `host` MUST be rejected.
- **R4 · Protocol classification & monotonic `authority_plane`:** Read field classes exclusively from the protocol schema/catalog; reject any unclassified field fail-closed. Preserve `seif.default-inheritance.v1` R1–R6 unchanged; omit preference-only layers below `host` from the `default-inheritance-v1` narrowing chain; reject any layer below `host` that widens `host_hard_limits` or `authority_capacity` ceilings; compute `effective_max_agents` via `min(...)`.
- **R5 · Bounded `preference_plane`:** Resolve `preference` fields (`product..session`, inherited by `child`) via `override_lww` within host allowlists (`allowed_clients`, `allowed_models`) and authority ceilings without altering `authority_digest`.
- **R6 · Closed objects & `extensions` gate:** Enforce `additionalProperties: false`; permit project fields only in `extensions.{schema_ref, fields}` with offline content-pinned `schema_ref`, conformance to `SEIF-EXT-SCHEMA-PROFILE-v1` (including `RE2 ∩ ECMA-262` regexes), `x-<project>-` prefix matching `project.slug` (rejecting `x-seif-`), fixed `preference` class, non-authority barrier, and fail-closed validation of the entire document on any extension error.
- **R7 · Shared vocabulary boundary:** Keep declarative rule AST, Kleene K3 logic, `on_unknown`, cooldowns, and `room.agent_count` in sibling [`SEIF-CONFIG-RULES-v1`](config-rules.md); bind to the shared envelope, classes, `rule_cap_max_agents`, `facts_digest`, and `seif.config-switch-event.v1` schema defined here.
- **R8 · No secrets or absolute host paths:** Reject secret literals and absolute host paths anywhere in config assets, presets, or `extensions.fields`.
- **R9 · Atomic validation & application:** Validate every layer, pinned reference, `extension_schema`, host limit, and consent requirement before mutating active state; any failure leaves active state unchanged.
- **R10 · Auditable switch event, consent `#13`, & provenance:** Emit `seif.config-switch-event.v1` with `before/after` digests and `max_agents`; require non-empty `#13` `consent_ref` whenever `effective.max_agents` increases (even within `host_hard_limits.max_agents`) or any `authority_capacity` / `host_hard_limits` ceiling or allowlist widens (treating absent ceilings, floors, allowlists, and `required_layers` as widest per §5.3, so removing a ceiling, allowlist, or required layer widens and adding one narrows); attach per-field provenance on every resolved output field.
- **R11 · Explicit migration:** Require explicit migration of legacy `host_hard_limits` from `seif.formation-preset.candidate.v0` into `SEIF-REGISTRY-v1`; reject `host_hard_limits` in workspace-layer v1 files.

---

## 8. What This Profile Does Not Assert

- It does **not** authenticate an operator, agent, or room member.
- It does **not** grant tool, workspace, or resource capabilities (role capabilities remain governed exclusively by `SEIF-ROLE-CAPABILITIES-v1` and resource grants).
- It does **not** prove host hardware capacity, memory availability, or runtime health.
- It does **not** prove that a `#13` consent dialog occurred or verify a cryptographic signature on `consent_ref`.
- It does **not** define declarative rule ASTs, Kleene K3 truth tables, `on_unknown`, hysteresis cooldowns, or `room.agent_count` (deferred to `config-rules.md`).
