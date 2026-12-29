# SEIF Configuration Rules v1 (`SEIF-CONFIG-RULES-v1`)

**Status** — Candidate layer-2 profile (`v1`: D4), sibling to [`SEIF-CONFIG-ASSETS-v1`](config-assets.md). Outside the Protocol v0.1 conformance baseline. This candidate does not grant capabilities, authenticate operators, agents, or room members, prove host telemetry or daemon health, or evaluate rules inside a UI renderer.

The keywords MUST, MUST NOT, SHOULD, and MAY are used as described in BCP 14.

`SEIF-CONFIG-RULES-v1` specifies declarative conditional rules (`seif.config-rule.v1`, `seif.config-rule-set.v1`) and provenance-tagged fact snapshots (`seif.config-facts-snapshot.v1`) for dynamic configuration adjustments. It binds directly to the envelope, canonical identity, three field classes (`host_hard_limit`, `authority_capacity`, `preference`), `rule_cap_max_agents` resolution slot, `seif.config-resolution.v1`, and `seif.config-switch-event.v1` vocabulary defined in [`SEIF-CONFIG-ASSETS-v1`](config-assets.md), without redefining them.

Candidate schemas live in `seif-schema/experiments/config-rules/`; offline conformance vectors live in `seif-protocol-contract/corpus/070-config-rules/`.

---

## 1. Conventions, Size Limits, and Strict Parsing (R1)

- `J(x)` is RFC 8785 JSON Canonicalization Scheme (JCS) encoded as UTF-8 without a BOM or trailing LF.
- `H(x)` is `sha256:` followed by the 64 lowercase hexadecimal digits of SHA-256 over `J(x)`.
- **Size-first limits (R1):**
  - Individual `seif.config-rule.v1` or `seif.config-facts-snapshot.v1` document: `<= 262144` UTF-8 bytes.
  - Combined `seif.config-rule-set.v1` or evaluation bundle document: `<= 1048576` UTF-8 bytes.
  - Readers MUST enforce the byte limit before opening or parsing a file; in-memory validators MUST measure `J(x)` against the same limit before schema or semantic validation.
- **Strict JSON (R1):** Consumers MUST reject invalid UTF-8, duplicate JSON object keys, non-finite numbers (`NaN`, `Infinity`, `-Infinity`), any floating-point number (including fractional values or scientific-notation floats in rule ASTs or integer facts), and integers outside `[-9007199254740991, 9007199254740991]` (`±(2^53 - 1)`).
- **Closed objects:** All objects in `SEIF-CONFIG-RULES-v1` are closed (`additionalProperties: false`).
- **No secrets or absolute host paths (R1):** Secret literals and absolute host paths (`/...`, `C:\...`, `\\...`) MUST NOT appear in any rule, rule set, or facts snapshot, matching `SEIF-CONFIG-ASSETS-v1` R8.

---

## 2. Closed Fact Vocabulary and Epistemic Provenance (R5)

Rules MAY reference ONLY the following five closed protocol facts. Any fact ID outside this vocabulary MUST be rejected (`R5`).

| Fact ID | Type / Domain | `epistemic_origin` | Authoritative Source | Missing / Daemon-Down Behavior |
|---|---|---|---|---|
| `cycle.state` | enum `"active" \| "closing" \| "parked" \| "none"` | `observed` | Governed `.seif/cycles/` state | `UNKNOWN` |
| `host.free_memory_pct` | integer `0..100` | `observed` | Host / SEIF daemon telemetry | `UNKNOWN` when daemon is inactive, unreachable, or observation is missing/expired |
| `workspace.pin_drift_count` | integer `0..9007199254740991` | `observed` | Governed pin drift check (`CheckPinDrift`) | `UNKNOWN` |
| `runtime.mode` | enum `"dev" \| "build"` | `observed` | Governed runtime/build manifest (never user preference) | `UNKNOWN` |
| `room.agent_count` | integer `0..9007199254740991` | `declared` | Self-declared room presence (`seif room who`) | `UNKNOWN` |

### 2.1 Epistemic Restriction on `room.agent_count` (`declared`)

`room.agent_count` reflects self-declared presence reported by agents in a room, not host- or daemon-observed process telemetry. Therefore:

1. In `seif.config-facts-snapshot.v1`, `room.agent_count` MUST carry `"epistemic_origin": "declared"`, whereas the other four facts MUST carry `"epistemic_origin": "observed"`.
2. Any rule whose condition references `room.agent_count` (or any `declared` fact) MAY ONLY use strictly narrowing effects (`cap_max_agents` or `deny_spawn`), and **MUST NOT** use `select_preset` (`R5`).

### 2.2 Daemon Absence and Non-Authority Barrier

- When the SEIF daemon is inactive or telemetry is unavailable/expired, daemon-dependent facts (such as `host.free_memory_pct`) MUST evaluate as `UNKNOWN`. Evaluators MUST NOT synthesize fallback numbers (`0`, `100`, or stale cached readings).
- **Non-authority barrier (`extensions.fields`):** Rule evaluators and fact collectors **MUST NOT** read `SEIF-CONFIG-ASSETS-v1` `extensions.fields` as facts, condition inputs, or authority inputs (`R5`).

### 2.3 Facts Snapshot (`seif.config-facts-snapshot.v1`)

Every authoritative rule evaluation binds to a `seif.config-facts-snapshot.v1` document and computes `facts_digest = H(J(facts_snapshot))`:

- `schema`: `"seif.config-facts-snapshot.v1"`
- `snapshot_id`: non-empty identifier
- `captured_at`: RFC 3339 UTC timestamp ending in `Z`
- `facts`: closed object keyed only by the five allowed fact IDs; each entry carries:
  - `state`: `"known" | "unknown"`
  - `epistemic_origin`: `"observed" | "declared"` (MUST match the table above)
  - `source`: non-empty string identifying the collector or reason for `unknown`
  - `observed_at`: RFC 3339 UTC timestamp ending in `Z` (REQUIRED when `state == "known"`)
  - `value`: present iff `state == "known"`; MUST NOT be present when `state == "unknown"`

Any fact omitted from `facts` evaluates as `UNKNOWN`.

---

## 3. Closed Rule AST and Structural Bounds (R2)

Each rule (`seif.config-rule.v1`) declares:

- `schema`: `"seif.config-rule.v1"`
- `id`: stable rule identifier (`^[A-Za-z0-9][A-Za-z0-9._:/-]{0,199}$`)
- `version`: non-empty version string
- `digest` (optional when authoring, required when content-pinned): `sha256:<64 lowercase hex>`
- `priority`: integer `0..9007199254740991` (lower integer = higher precedence)
- `enabled` (optional boolean, default `true`)
- `evaluation_points` (optional non-empty unique array of `"on_spawn" | "on_cycle_change" | "on_daemon_tick"`; when omitted, the rule applies at all three points)
- `condition`: closed JSON AST
- `on_unknown`: `"skip" | "apply"` (**required**; no implicit default)
- `cooldown_seconds`: integer `0..9007199254740991` (**required**; policy declared by the rule, with no CLI-imposed default or minimum)
- `effect`: closed effect object (§5)

### 3.1 Closed AST Grammar

Every node in `condition` MUST be one of four closed forms:

1. **Leaf:** `{"fact": "<fact_id>", "op": "eq|ne|lt|lte|gt|gte|in", "value": <operand>}`
   - `lt`, `lte`, `gt`, `gte` are valid ONLY for integer facts (`host.free_memory_pct`, `workspace.pin_drift_count`, `room.agent_count`) with an integer operand in the fact's domain.
   - `eq`, `ne` require a scalar operand matching the fact's type and enum/integer domain.
   - `in` requires a non-empty array (`1..32` unique elements) of scalars matching the fact's type and domain.
   - Floating-point numbers, `NaN`, `Infinity`, objects, and `null` are forbidden.
2. **Conjunction (`all`):** `{"all": [<node>, ...]}` (non-empty array)
3. **Disjunction (`any`):** `{"any": [<node>, ...]}` (non-empty array)
4. **Negation (`not`):** `{"not": <node>}`

### 3.2 Depth and Node Limits

- **Maximum depth (`<= 4`):** Root of `condition` is depth `1`; `depth(leaf) = 1`; `depth(not(c)) = 1 + depth(c)`; `depth(all(c1..ck)) = depth(any(c1..ck)) = 1 + max(depth(ci))`. Any AST with depth `> 4` MUST be rejected (`R2`).
- **Maximum nodes (`<= 32`):** Total count of AST nodes (`leaf`, `all`, `any`, `not`) in `condition` MUST be `<= 32`. Any AST with `> 32` nodes MUST be rejected (`R2`).

---

## 4. Kleene K3 Trivalent Logic and `on_unknown` (R3)

Condition evaluation produces a Kleene three-valued truth value in `{TRUE, FALSE, UNKNOWN}`:

- A **leaf** evaluates to `UNKNOWN` whenever the referenced fact is absent or has `state: "unknown"`; otherwise it evaluates to `TRUE` or `FALSE` according to `op`.
- Combinators follow the explicit **Kleene K3 truth table**:

| Expression | Input(s) | Result |
|---|---|---|
| `NOT(x)` | `TRUE` | `FALSE` |
| `NOT(x)` | `FALSE` | `TRUE` |
| `NOT(x)` | `UNKNOWN` | `UNKNOWN` |
| `x AND y` (`all`) | `FALSE`, any (`TRUE` / `FALSE` / `UNKNOWN`) | `FALSE` |
| `x AND y` (`all`) | `TRUE`, `TRUE` | `TRUE` |
| `x AND y` (`all`) | `TRUE`, `UNKNOWN` | `UNKNOWN` |
| `x AND y` (`all`) | `UNKNOWN`, `UNKNOWN` | `UNKNOWN` |
| `x OR y` (`any`) | `TRUE`, any (`TRUE` / `FALSE` / `UNKNOWN`) | `TRUE` |
| `x OR y` (`any`) | `FALSE`, `FALSE` | `FALSE` |
| `x OR y` (`any`) | `FALSE`, `UNKNOWN` | `UNKNOWN` |
| `x OR y` (`any`) | `UNKNOWN`, `UNKNOWN` | `UNKNOWN` |

N-ary `all` and `any` fold left-associatively with the binary K3 operators above.

### 4.1 Mandatory `on_unknown` Policy

Every rule MUST explicitly declare `"on_unknown"`. There is **no** implicit default (`R3`):

- When `condition` evaluates to `TRUE`, the rule fires (`applied = true`).
- When `condition` evaluates to `FALSE`, the rule does not fire (`applied = false`).
- When `condition` evaluates to `UNKNOWN`:
  - `"on_unknown": "skip"` → the rule does not fire (`applied = false`, no-op).
  - `"on_unknown": "apply"` → the rule fires (`applied = true`).
- **Restriction on `select_preset`:** Every rule with `effect.kind == "select_preset"` **MUST** declare `"on_unknown": "skip"`. Declaring `"on_unknown": "apply"` on a `select_preset` rule MUST be rejected (`R3`).

---

## 5. Closed Effects and Non-Granting Guarantee (R4)

`effect` is a closed object discriminated by `kind` with exactly three permitted members:

1. `{"kind": "select_preset", "preset_id": "<id>"}` — selects a declared preset from the active `seif.config-bundle.v1`.
2. `{"kind": "cap_max_agents", "max_agents": <int >= 1>}` — contributes a numeric upper bound to `rule_cap_max_agents`.
3. `{"kind": "deny_spawn", "reason": "<non-empty text>"}` — denies agent spawn at evaluation time.

**No grants (`R4`):** Rules MUST NOT grant or widen `capability`, `scope`, `grant`, `tool`, `allowed_clients`, or `allowed_models`. Any unknown `effect.kind` or grant-bearing field MUST fail closed (`R4`).

---

## 6. Precedence, Composition, Conflict Handling, and `D4 × D5` Consent (R6, R7, R8, R9)

### 6.1 Deterministic Ordering and Cooldown (R6, R8)

- Within a `seif.config-rule-set.v1`, rule `id`s MUST be unique.
- Rules are ordered deterministically by `(priority ascending, id UTF-8 byte order)`.
- Only enabled rules matching the current `evaluation_point` (`on_spawn`, `on_cycle_change`, `on_daemon_tick`) are evaluated.
- **Cooldown (`cooldown_seconds`):** Every rule MUST declare `cooldown_seconds` (`integer >= 0`). The protocol does not impose a default or minimum cooldown; the declared value is workspace/rule policy. If a rule was last applied at `last_applied_at` and `(eval_at - last_applied_at) < cooldown_seconds`, the rule is suppressed for this evaluation (`cooldown_active`).

### 6.2 Effect Composition and Fail-Closed Conflict (R6)

Among all firing rules (not suppressed by cooldown):

1. **`deny_spawn` dominates (`OR`):** If one or more firing rules have `effect.kind == "deny_spawn"`, spawn MUST be denied (`spawn_allowed = false`), regardless of any firing `cap_max_agents` or `select_preset` rule.
2. **`cap_max_agents` composes by `min`:** If one or more firing rules have `effect.kind == "cap_max_agents"`, `rule_cap_max_agents = min(r.effect.max_agents)`. This populates the `rule_cap_max_agents?` term in `SEIF-CONFIG-ASSETS-v1` §2.2:
   ```text
   effective_max_agents = min(
     host_hard_limits.max_agents,
     authority_cap_max_agents,
     rule_cap_max_agents?,
     active_preset.max_agents
   )
   ```
   When no `cap_max_agents` rule fires, `rule_cap_max_agents` is absent (`undeclared`/omitted in `min(...)`).
3. **`select_preset` precedence & same-priority conflict:**
   - Select the lowest `priority` integer tier containing at least one firing `select_preset` rule.
   - If all firing `select_preset` rules in that winning tier target the same `preset_id`, that preset is the candidate target preset.
   - If two or more firing `select_preset` rules in that winning tier target **different** `preset_id` values, evaluation **MUST fail closed (`R6`)**: reject the conflicting transition, record the conflicting rule IDs, and preserve the previous active configuration unchanged.

### 6.3 Non-Widening Invariant (`D4 × D5`) and `#13` Consent (R7)

Let `baseline` be the resolved `SEIF-CONFIG-ASSETS-v1` state without the rule-triggered `select_preset`, and `target` be the resolved state with the candidate `select_preset` applied (subject to `host_hard_limits`, `authority_cap_max_agents`, and `rule_cap_max_agents`):

- A rule-triggered `select_preset` MUST NOT exceed `host_hard_limits` or `authority_cap_max_agents` (enforced by `SEIF-CONFIG-ASSETS-v1` R3/R4).
- A rule-triggered `select_preset` **MUST NOT** raise `effective.max_agents` (`target.effective.max_agents > baseline.effective.max_agents`) or widen any `authority_capacity` field relative to `baseline`, **unless** a valid prior `#13` consent record (`consent_ref`, non-empty) is supplied bound to `(workspace_id, baseline.authority_digest, target.authority_digest)` (and matching the target preset when scoped).
- A rule itself CANNOT mint or self-grant `consent_ref`. Without a matching prior `consent_ref`, any widening `select_preset` MUST fail closed (`R7`) and leave the prior active state unchanged.
- Downgrading or narrowing switches (e.g., `corrido` `7` → `brainstorm` `4` under memory pressure) require no `consent_ref`.

### 6.4 Anti-TOCTOU Spawn Revalidation and Auditable Events (R8, R9)

- **Anti-TOCTOU (`R8`):** `seif spawn` / ingress MUST re-evaluate active rules against a fresh `seif.config-facts-snapshot.v1` and current `host_hard_limits` at the exact moment of spawn, never relying on a cached tick decision or renderer state.
- **No renderer evaluation (`R8`):** Authoritative rule evaluation MUST run only in the CLI/runtime (Go/Python) and MUST NOT run inside UI renderers. Conformance is defined by the cross-language corpus vectors (`070-config-rules`).
- **Audit event and resolution (`R9`):** Whenever a rule triggers a preset switch or cap change, emit `seif.config-switch-event.v1` with `event_type: "rule_switch"`, `trigger: "rule_eval"`, `facts_digest: H(J(facts_snapshot))`, `before_*` / `after_*` digests and `max_agents`, and `consent_ref` when widening. Populate `facts_digest` and `rule_cap_max_agents` provenance in `seif.config-resolution.v1`.

---

## 7. Normative Rules

- **R1 · Size-first limits, strict JSON, & no secrets/paths:** Check byte limits (`262144` B rule/snapshot, `1048576` B rule-set/bundle) before parsing and over `J(x)` in memory; reject invalid UTF-8, duplicate keys, non-finite numbers (`NaN`, `Infinity`), any floating-point numbers in ASTs or integer facts, integers outside `±(2^53 - 1)`, secret literals, and absolute host paths.
- **R2 · Closed AST & structural bounds:** Accept only closed `leaf`, `all`, `any`, and `not` AST nodes with operators `eq | ne | lt | lte | gt | gte | in`, matching operand domain types, nesting depth `<= 4`, and total node count `<= 32`.
- **R3 · Kleene K3 logic & mandatory `on_unknown`:** Evaluate ASTs using the explicit Kleene K3 truth table; require explicit `"on_unknown": "skip" | "apply"` on every rule with no default; require `"on_unknown": "skip"` on all `select_preset` rules.
- **R4 · Closed non-granting effects:** Allow only `select_preset`, `cap_max_agents`, and `deny_spawn` effects; reject any rule attempting to grant or widen `capability`, `scope`, `grant`, `tool`, or allowlists.
- **R5 · Closed fact vocabulary, epistemic provenance, & non-authority barrier:** Restrict facts to `cycle.state`, `host.free_memory_pct`, `workspace.pin_drift_count`, `runtime.mode`, and `room.agent_count`; reject unknown fact IDs; tag `room.agent_count` as `epistemic_origin: "declared"` and forbid its use in `select_preset`; treat inactive-daemon facts as `UNKNOWN`; forbid reading `extensions.fields` in rule evaluation or fact collection.
- **R6 · Deterministic precedence, composition, & fail-closed conflict:** Order rules by `(priority ascending, id UTF-8)` with unique IDs; `deny_spawn` dominates (`OR`); `cap_max_agents` composes via `min` into `rule_cap_max_agents`; conflicting `select_preset` rules at the same winning priority MUST fail closed and preserve the prior state.
- **R7 · Non-widening `D4 × D5` & `#13` consent:** Forbid rule-triggered `select_preset` from exceeding host/authority ceilings or raising `effective.max_agents` (or any `authority_capacity` field) above the rule-free active configuration without a prior `#13` `consent_ref` bound to `(workspace_id, before_authority_digest, after_authority_digest)`.
- **R8 · Declared cooldown policy & anti-TOCTOU spawn revalidation:** Require explicit `cooldown_seconds >= 0` on every rule with no CLI-imposed default limit; re-evaluate rules from fresh facts at `on_spawn`; forbid authoritative evaluation in UI renderers.
- **R9 · Auditable switch event & resolution binding:** Emit `seif.config-switch-event.v1` (`event_type: "rule_switch"`, `trigger: "rule_eval"`, `facts_digest`, `consent_ref` when widening) and record `facts_digest` and `rule_cap_max_agents` in `seif.config-resolution.v1`.

---

## 8. What This Profile Does Not Assert

- It does **not** authenticate operators, agents, or room members.
- It does **not** prove that `room.agent_count` (`epistemic_origin: "declared"`) reflects actual host OS processes or daemon-verified sessions.
- It does **not** prove daemon liveness, host memory pressure, or hardware capacity beyond the supplied `seif.config-facts-snapshot.v1`.
- It does **not** grant tool, capability, or workspace access, nor does it authorize `#13` consent dialogs or verify cryptographic signatures on `consent_ref`.
- It does **not** impose default cooldown durations or host limits from the CLI; all numeric limits are declared workspace or host policy.
