# SEIF Candidate v1 Contracts — Compatibility and Deprecation Policy

**Status:** ratified policy (`c20-decision-2026-12-28-sweep-lote-1` #8, rules 20 and 32; covers the seven generic ecosystem contracts plus `member-control.v1`)

## 1. Compatibility Boundary

1. **Closed v1 wire schemas:** every v1 schema (`seif.object-ref.v1`, `seif.observation.v1`, `seif.typed-relation.v1`, `seif.operation.v1`, `seif.perspective.v1`, `seif.package.v1`, `seif.package-lifecycle.v1`, `seif.composition.v1`, `seif.composition-lifecycle.v1`, `seif.member-control.v1`) sets `additionalProperties: false` on root objects and typed variants. Unknown members MUST be rejected.
2. **Additive changes:** only explicitly documented optional additions in a minor revision may be accepted by a compatible reader. No consumer may silently reinterpret, coerce, or drop unknown fields.
3. **Breaking changes:** renaming a field, tightening a type/pattern, changing digest canonicalization, or altering required semantics requires a new major identifier (`*.v2`). The previous major version MUST remain readable for the published support window.
4. **Canonical identifiers:** wire identifiers MUST match the exact dot-separated schema `const` values (e.g., `seif.composition.v1`, not `seif-composition.v1`).

## 2. Deprecation Window and Removal Gate

A deprecation requires all three before any removal is permitted:

1. **Dated notice:** written entry in this file naming the deprecated path/identifier, replacement, and minimum support window end date (default: one full release cycle or 90 days after the replacement is promoted, whichever is longer).
2. **Migration mapping:** exact 1:1 mapping from old location/identifier to new location/identifier, with automated equivalence/conformance tests while both coexist.
3. **Consumer inventory:** verified list of all known consumers updated to the replacement (zero remaining active references before deletion).

## 3. Active Deprecation and Migration Notices

| Notice date | Deprecated path / identifier | Replacement | Status | Support window | Known consumers |
|---|---|---|---|---|---|
| 2026-12-21 | `seif-schema/experiments/perspective/` (`https://seifprotocol.com/schema/experiments/perspective/*`) | `seif-schema/schemas/perspective/` (`https://seifprotocol.com/schema/perspective/*`) | Active (equivalent bundle; checked by `seif-schema/tests/test_perspective_stable.py`) | Until all consumers migrate and one full release cycle or 90 days post-ratification completes, whichever is longer (concrete end date recorded at ratification) | `seif-protocol-contract` (`test_perspective.py`, `test_perception_profile.py`, `test_spatial_profile.py`) |
| 2026-12-21 | `seif-composition.v1` (non-conformant hyphenated string) | `seif.composition.v1` | Defect correction (never a valid wire ID) | Immediate | `langchain-seif` (`src/langchain_seif/seif_editor/project.py:1082` — tracked in lane `c19-pe-editor-player-sdk`, L03) |

## 4. Consumer Inventory (v1 Contracts)

| Consumer | Contracts consumed / validated |
|---|---|
| `seif-protocol-contract` | `060-perspective`, `072`–`078` conformance corpora and negative tests |
| `seif-core` | JCS digest kernel + TypeScript validators/round-trips (`object-ref`, `typed-relation`, `perspective`, `package`, `composition`) |
| `seif-cli` | `perspective`, `observation`, `operation`, `object-ref`, `composition`, `member-control` + read-only validators (`typed-relation`, `package`) |
| `seif-engine` | Sync/auth/scope enforcement (domain-owned; adoption of candidate v1 wire schemas tracked outside L01) |
| `seif-workstation` / `seif-editor` | Perspective/observation/operation UI surfaces (tracked in lane `c19-pe-editor-player-sdk`) |
| `langchain-seif` | SDK declarations/exports (L03 tracked in lane `c19-pe-editor-player-sdk`) |

This policy is ratified under brief rules 20 and 32 (`c20-decision-2026-12-28-sweep-lote-1` #8); it does not by itself activate drafts or grant authority.
