# SEIF Protocol v0.1 — Release Candidate

**Status:** RELEASE_CANDIDATE — pending owner review and public tag authorization.

SEIF (Signed Evidence and Integrity Framework) is a protocol for creating,
signing, and verifying provenance artifacts across independent implementations.
This repository is the canonical normative publication for Protocol v0.1.

## What this release defines

Three interoperable surfaces are normative in v0.1:

| Surface | Wire version | Status |
|---------|-------------|--------|
| SEIF-EVIDENCE-v1 | v1 | IN_FIRST_PROTOCOL_BASELINE |
| observation-evidence profile | v1 | IN_FIRST_PROTOCOL_BASELINE |
| SEIF-ENVELOPE-v1.1 | v1.1 | IN_FIRST_PROTOCOL_BASELINE |

All three surfaces are FULLY_EXCHANGEABLE: independently implemented producers
and consumers have demonstrated hash-identical outputs under conformance testing.

## Specification

- [`spec/evidence-provenance/evidence.md`](spec/evidence-provenance/evidence.md) — SEIF-EVIDENCE-v1: canonical hash formula, JCS canonicalization, evidence identity, signing
- [`spec/evidence-provenance/observation-profile.md`](spec/evidence-provenance/observation-profile.md) — observation-evidence/v1 profile structure and bounded surface
- [`spec/core/envelope.md`](spec/core/envelope.md) — SEIF-ENVELOPE-v1.1: container format and hash scope
- [`spec/interoperability/conformance.md`](spec/interoperability/conformance.md) — Conformance model and capability attestations

## Candidate profiles

- Member Control v1: `spec/core/contracts/member-control.v1.md` (`seif.member-control.v1`).

- [`spec/core/project.md`](spec/core/project.md) — Candidate `SEIF-PROJECT-v1`: project identity, N isolated workspaces, declarative runtime, `default` and `full` profiles, named build credentials, and compatibility mappings from E38 and the runtime-project prototype. No authority, health, secrets, or absolute host paths.
- [`spec/core/contracts/README.md`](spec/core/contracts/README.md) — index and compatibility/deprecation policy for the seven generic ecosystem contracts; Object/Ref v1 is the first candidate slice.

- [`spec/core/host-registry.md`](spec/core/host-registry.md) — `SEIF-REGISTRY-v1` host index format, composite pending identity, generation checks and locked atomic writes
- [`spec/core/installation-nexus-governance.md`](spec/core/installation-nexus-governance.md) — Candidate only; outside Protocol v0.1 and its release/conformance baseline, with no normative effect pending PBC promotion and explicit owner release acceptance. Records the owner-ratified option B design: an Installation binds to one sovereign administrative workspace and its canonical Store, separate from project and historical product workspaces. This candidate does not grant access or establish implementation conformance.
- [SEIF-DELIVERY-RECEIPT-v1](spec/evidence-provenance/delivery-receipt.md) — signed call receipt, captured delivery and detachable log inclusion
- [`spec/core/asset-versioning.md`](spec/core/asset-versioning.md) — Skill and prompt version, capture, asset and label identities
- [`spec/core/environment-graph.md`](spec/core/environment-graph.md) — Candidate read model of an environment: resource references, `seif.inspect.v2`, `seif.graph.v1`, epistemic states, logical coordinates, and distinct provider-identified nested runtime hosts
- [`spec/core/field-measures.md`](spec/core/field-measures.md) — Euclidean measures over points and sets the caller supplies: ruler, mean width, incremental cost, sunflower and an affinity baseline. Measures only: no spatial scheme, no authority
- [`spec/core/view-manifest.md`](spec/core/view-manifest.md) — Portable views for a player: `seif.view.v1` manifest, component catalog, source type and app package, with semantic rules. Presentation only: no code, no address, no authority
- [`spec/core/perspective.md`](spec/core/perspective.md) — `seif.perspective.v1`: where the party that asks stands (subject, situation, limits, four separate signals with their age, delivered context, unknowns), the same for a human and an agent. Observation only: no authentication, no authority, and an expired signal is stale, never stopped
- [`spec/core/perception-profile.md`](spec/core/perception-profile.md) — `seif.perception-profile.v1`, `seif.perception-resolution.v1` and `seif.perception-event.v1`: a project asks for signals, heartbeat and events per consumer and task; the host answers requested, allowed, enabled and effective for each item. A profile requests and never authorizes; an expired signal is stale, never stopped
- [`spec/proposals/perception-reindex-outcomes.md`](spec/proposals/perception-reindex-outcomes.md) — Candidate extension `vigilant_reindex_status` (`seif.perception-reindex-outcomes.v1.schema.json`): per-leg `memory`, `context`, and `chunk` reindex outcomes (`noop`, `reindexed`, `skipped`, `error`, `deferred`, `dry_run`), closed `detail_code`, and independent status-channel freshness (`effective.state`).
- [`spec/core/workstation-read-authorization.md`](spec/core/workstation-read-authorization.md) — Candidate `seif.read-grant.v1` and `seif.read-decision.v1`: exact resource/action grants for an authenticated requester and registry-resolved target session, with an explicit action/resource matrix, metadata/body separation, expiry, revocation checks and fail-closed read decisions. It does not prove or create bearer-to-owner binding.
- [`spec/core/room-delivery-and-session-preservation.md`](spec/core/room-delivery-and-session-preservation.md) — Draft extension composing room caller/grant binding (`seif-cli#729`), bounded delivery and ACK, fail-closed session preservation, and the owner-directed public evidence verification projection (`seif-engine#271`, `seif-protocol#38`). Not part of the Protocol v0.1 baseline; schemas and vectors remain review candidates.
- [`spec/core/default-inheritance-v1.md`](spec/core/default-inheritance-v1.md) — DRAFT candidate `seif.default-inheritance.v1`: pinned generic defaults and context-policy references with monotonic product→host→workspace→session→child narrowing. No authority, promotion or runtime.
- [`spec/core/role-capabilities.md`](spec/core/role-capabilities.md) — Candidate `SEIF-ROLE-CAPABILITIES-v1` and `SEIF-CAPABILITY-REQUEST-v1`: deny-by-default role actions, scoped monotonic child inheritance, governed widening and owner-evidenced requests. No authentication or authority grant.
- [`spec/core/build-capability-profile.md`](spec/core/build-capability-profile.md) — DRAFT `seif.application-build.v1` and `seif.build-capability-profile.v1` for exact artifact identities, Build-pinned MCP tools, governed skill/source references, and monotonic host narrowing. No grant, runtime enforcement, release channel, or cryptographic provenance claim.
- [`spec/core/role-ingress.md`](spec/core/role-ingress.md) — Interoperable `seif.role-ingress.v1` role-ingress contract: sorted unique roles, governed skill/profile/onboarding references, bounded templates, production launch gates and no ingress-granted authority.
- [`spec/core/layer2-declaration.md`](spec/core/layer2-declaration.md) — Draft `seif.layer2.declaration.v0`: inert one-team role/prompt declarations, digest-pinned non-confidential prompts, production-labeled skill references, schema and positive/negative vectors; not a Protocol v0.1 acceptance or activation surface.
- [`spec/core/boot.md`](spec/core/boot.md) — Candidate `seif.boot.v1` (`init.seif`) boot manifest contract: closed JSON format at shelter root, adapter/context/room/views/secrets declarations, fail-closed secret and path checks, `{env:VAR}` indirection, human-file preservation, and no granted authority.
- [`spec/core/config-assets.md`](spec/core/config-assets.md) — Candidate `SEIF-CONFIG-ASSETS-v1` (`seif.config-bundle.v1`, `seif.config-resolution.v1`, `seif.config-switch-event.v1`, `SEIF-EXT-SCHEMA-PROFILE-v1`): protocol-defined field classification (`host_hard_limit`, `authority_capacity`, `preference`), dual-plane layered resolution over `seif.default-inheritance.v1` with separate digests and per-field provenance, closed `extensions.{schema_ref, fields}` with offline content-pinned JSON Schema 2020-12 (`RE2 ∩ ECMA-262`), `host-registry` host-tier ceilings, `#13` consent for widening, and shared vocabulary for sibling `config-rules.md`.
- [`spec/core/config-rules.md`](spec/core/config-rules.md) — Candidate `SEIF-CONFIG-RULES-v1` (`seif.config-rule.v1`, `seif.config-rule-set.v1`, `seif.config-facts-snapshot.v1`): closed AST (depth `<= 4`, `<= 32` nodes), Kleene K3 trivalent logic with mandatory `on_unknown` (`skip` required on `select_preset`), closed non-granting effects, declared `cooldown_seconds`, `declared` epistemic origin on `room.agent_count` (narrowing-only), anti-TOCTOU spawn revalidation, and `D4 × D5` `#13` consent binding to `SEIF-CONFIG-ASSETS-v1`.

## Proposals

- [`spec/proposals/identity-trust-snapshot.md`](spec/proposals/identity-trust-snapshot.md) — c20 proposal `seif.trust-snapshot.v1`, revision 1.1: owner-delegated Engine snapshot signer, scoped public identities and key lifecycle, signed offline cache, rollback/fork handling, and Engine/local-keystore boundary. Includes `seif.snapshot-signer-revocation.v1`. Not part of Protocol v0.1 and not yet normative.

## Supporting documents

- [`glossary/terms.md`](glossary/terms.md) — Normative vocabulary
- [`compatibility/v0.1-policy.md`](compatibility/v0.1-policy.md) — Compatibility rules and evidence matrix
- [`releases/v0.1.md`](releases/v0.1.md) — Release candidate binding (machine-contract SHA, schema SHA, corpus digest)
- [`provenance/BASELINE.md`](provenance/BASELINE.md) — Protocol Baseline Candidate reference
- [`provenance/TRACEABILITY.md`](provenance/TRACEABILITY.md) — Per-section provenance ledger

## Machine-contract repositories

This specification defines normative semantics. Mechanical verification is
provided by separate repositories:

| Repository | Role | Pinned revision |
|-----------|------|----------------|
| `seif-schema` | Wire/schema definitions | `3773b9141dfb1b3ff9452fb40ae8e169dff635c7` (bundle 0.1.2) |
| `seif-protocol-contract` | Canonical vectors, conformance harness | `2465979eb08bc43989ca7809ef46a31d10be5c9d` |

## What this release does NOT define

The following are explicitly out of scope for Protocol v0.1:

- Workspace identity / sovereignty semantics in Protocol v0.1 (UNRESOLVED there; v1 semantics are defined by `plain-b/plans/ecossistema/decisions/c20-decision-2026-12-28-sweep-lote-2.md` #9)
- Node and Pod relationship semantics (UNRESOLVED)
- Projection Runtime
- General Federation semantics
- SEIF-INBOX-MESSAGE-v0.5 (DEFERRED — no cross-impl conformance evidence yet)
- sync-manifest-v0.5 (superseded by the decided `sync-manifest-v0.6` minimum corpus; contract artifact and fixture land first in [seif-protocol-contract#115](https://github.com/and2carvalho/seif-protocol-contract/pull/115), then this conformance update; review `2027-01-31`)
- SEIF-LINK-IMPORT-PULL-v1 (DEFERRED)
- Product CLI commands or Engine HTTP endpoints
- Implementation version identity

See [`releases/v0.1.md`](releases/v0.1.md) for the complete exclusion list.

## Provenance

Authorized by: PBC-P2-2026-08-24, owner-accepted 2026-08-24 by and2carvalho.
Bootstrap cycle: c25-protocol-bootstrap (seif-labs workspace `ws_14a4eb99077445a2`).
This workspace: `ws_952801c48bbf7fd9`.

## Headless browsers in tooling

Any headless browser run against this repository's material (tests, captures, conformance tools) on a developer machine
uses `--headless=new --use-mock-keychain --password-store=basic --no-first-run --user-data-dir=<a temporary directory>`
and is closed when the run ends. Without the two Keychain flags Chromium opens a macOS "keychain not found" prompt on
every run.
