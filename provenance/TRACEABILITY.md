# Publication Traceability Ledger

For each normative section in seif-protocol v0.1, this ledger answers:
- What accepted semantic claim caused this text to exist?
- What PBC entry admitted it?
- What schema/contract artifact represents it mechanically?
- What Evidence supports it?
- What compatibility rule applies?
- What was explicitly excluded?

---

## Traceability Table

| Normative section | PSR | PBC entry | Machine-contract artifact | Evidence ref | Compatibility rule | Excluded by this section |
|------------------|-----|-----------|--------------------------|-------------|-------------------|--------------------------|
| `spec/evidence-provenance/evidence.md §1` (Canonical Hash Formula) | PSR-1 | amend-pbc-001 §10 [PSR-1] | seif-protocol-contract/corpus/001-050, 051, 052 @ 2465979 | ev_0be8e1855828c04b, ev_62fd15c7a015efe6 | (a) | None |
| `spec/evidence-provenance/evidence.md §2.1` (Open metadata region) | PSR-2 | amend-pbc-001 §10 [PSR-2] | seif-protocol-contract/corpus/004-unknown-payload-field @ 225e9bd | ev_0be8e1855828c04b | (b) | metadata.observation closed region (→ PSR-3) |
| `spec/evidence-provenance/evidence.md §3` (Evidence Identity) | PSR-5 | amend-pbc-001 §10 [PSR-5] | seif-protocol-contract/corpus/001-050 @ 2465979 (all entries) | ev_0be8e1855828c04b | (e) | None |
| `spec/evidence-provenance/evidence.md §4` (Ed25519 Signing) | PSR-6 | amend-pbc-001 §10 [PSR-6] | seif-protocol-contract/corpus/001-050 @ 2465979 (all entries) | ev_0be8e1855828c04b | (f) | None |
| `spec/evidence-provenance/observation-profile.md §2` (Profile structure) | PSR-3 | amend-pbc-001 §10 [PSR-3] | seif-protocol-contract/corpus/051 @ 2465979 | ev_0be8e1855828c04b, ev_62fd15c7a015efe6 | (c), (g) | OPEN region (→ PSR-2) |
| `spec/evidence-provenance/observation-profile.md §3` (Bounded surface) | PSR-3 | amend-pbc-001 §10 [PSR-3] | seif-protocol-contract/corpus/003-unknown-profile-field @ 225e9bd | ev_0be8e1855828c04b | (c) | None |
| `spec/core/envelope.md §2` (Volatile key exclusion) | PSR-4 | amend-pbc-001 §10 [PSR-4] | seif-schema/canonicalization.json @ 3773b9141dfb1b3ff9452fb40ae8e169dff635c7; seif-protocol-contract/corpus/052, envelope_v1_1/004-volatile-status @ 2465979 | ev_62fd15c7a015efe6 | (d) | None |
| `spec/interoperability/conformance.md §1` (Conformance model) | n/a (publication tooling) | amend-pbc-001 §5 (attestations), §7 (surface classification) | seif-protocol-contract @ 2465979 (harness) | ev_0be8e1855828c04b, ev_62fd15c7a015efe6 | All (a–g) apply | Global "SEIF conformant" without scope |
| `spec/interoperability/conformance.md §3` (Known attestations A1–A5) | n/a (evidence summary) | amend-pbc-001 §5; amend-a4-attestation-conformant | ev_0be8e1855828c04b, ev_62fd15c7a015efe6 | ev_0be8e1855828c04b, ev_62fd15c7a015efe6 | n/a | Implementation revisions as Protocol identity |
| `compatibility/v0.1-policy.md rules (a–g)` | PSR-1 – PSR-6 | amend-pbc-001 §11 (compatibility matrix) | seif-protocol-contract @ 2465979 (harness) | ev_0be8e1855828c04b, ev_62fd15c7a015efe6 | (a–g) | Rules (h–j) UNRESOLVED for v0.1 |
| `releases/v0.1.md §2` (Machine-contract binding) | n/a | amend-pbc-001 §12 (final PBC field binding); amend-pbc-002 (schema SHA correction) | seif-schema @ 3773b9141dfb1b3ff9452fb40ae8e169dff635c7; seif-protocol-contract @ 2465979 | ev_62fd15c7a015efe6 | n/a | n/a |
| `releases/v0.1.md §7` (Surface classification) | n/a | amend-pbc-001 §7 (surface classification); amend-pbc-003 (non-promotions) | n/a | n/a | n/a | v0.1 boundaries; later v1 promotions are identified in the table |

---

## Provenance of Promoted Semantic Refs

| PSR | Immediate authority | First appearance in PBC |
|-----|-------------------|------------------------|
| PSR-1 | protocol-spec-v0 §8.1; seif-cli internal/protocol/canonical.go; seif-engine provenance/evidence_store.py | amend-pbc-001 §10 |
| PSR-2 | seif-cli internal/protocol/canonical.go:canonicalizeMetadata; P1 AC 2d-unknown-payload-extension | amend-pbc-001 §10 (region precision added to original PSR-2) |
| PSR-3 | seif-cli internal/protocol/observation_evidence.go; seif-engine provenance/observation_exchange.py:_validate_observation | amend-pbc-001 §10 |
| PSR-4 | seif-schema/canonicalization.json @ 3773b9141dfb1b3ff9452fb40ae8e169dff635c7 | amend-pbc-001 §10 |
| PSR-5 | seif-cli internal/protocol/evidence_id.go | amend-pbc-001 §10 |
| PSR-6 | seif-cli internal/protocol/ed25519.go; protocol-spec-v0 §8.1 | amend-pbc-001 §10 |

---

## Explicit Exclusions — Classified

| Excluded item | Classification |
|--------------|---------------|
| Workspace identity / sovereignty semantics | UNRESOLVED for v0.1; NORMATIVE v1 by c20-decision-2026-12-28-sweep-lote-2 #9 |
| Node semantics | UNRESOLVED (S5 in PBC §8) |
| Pod semantics | UNRESOLVED (S6 in PBC §8) |
| Projection Runtime | PRODUCT_RUNTIME |
| Context Projection exchange | PRODUCT_RUNTIME |
| General Federation | UNRESOLVED |
| SEIF-LINK beyond deferred status | DEFERRED |
| sync-manifest-v0.5 | SUPERSEDED by the decided `sync-manifest-v0.6` minimum corpus; contract artifact/fixture PR [seif-protocol-contract#115](https://github.com/and2carvalho/seif-protocol-contract/pull/115) must merge first (`c20-decision-2026-12-28-sweep-lote-2#7`, review `2027-01-31`) |
| SEIF-INBOX-MESSAGE-v0.5 | DEFERRED |
| Context Trajectory | RESEARCH |
| GSP / graph research | RESEARCH |
| Vertical Kit | PRODUCT |
| Product roadmap | GOVERNANCE/PRODUCT |
| CLI commands | PRODUCT_RUNTIME |
| Engine HTTP endpoints | PRODUCT_RUNTIME |
| close-ritual behavior | GOVERNANCE |
| Research narrative | RESEARCH |
| SEIF-COHERENCE-REPORT-v1 | PROTOCOL_SEMANTIC_ONLY (v0.1; promoted for v1 below) |
| SEIF-INCLUSION-PROOF-v1 | PROTOCOL_SEMANTIC_ONLY (`seif-log`; v0.1; promoted for v1 below) |
| SEIF-WORKSPACE-PROFILE-v1 | PROTOCOL_SEMANTIC_ONLY (deferred) |
| RUNTIME_LOCAL artifact types | RUNTIME_LOCAL |
| GOVERNANCE_ONLY artifact types | GOVERNANCE |
| Implementation version identity | NOT_PROTOCOL |

---

## Post-v0.1 Promoted Decisions

| Surface | Decision source | Supporting implementation / contract | Notes |
|---------|----------------|--------------------------------------|-------|
| Workspace identity (`workspace_id` vs `engine_workspace_id`) | `plain-b/plans/ecossistema/decisions/c20-decision-2026-12-28-sweep-lote-2.md` #9 | `seif-engine/src/seif_engine/auth/identity_registry.py` (`bind_workspace_to_tenant`, `seif-engine#365`) | Distinct IDs; `SEIF-TENANT-WORKSPACE-BINDING-v1` carries no local ID; IDs MUST NOT be substituted |
| SEIF-WORKSPACE-CONFIG-v1 (`routines.composition`) | `plain-b/plans/ecossistema/decisions/c20-decision-2026-12-28-sweep-lote-2.md` #9 | `seif-protocol-contract#116` | Relative paths from umbrella root; no absolute paths or traversal |
| SEIF-COHERENCE-REPORT-v1 | `plain-b/plans/ecossistema/decisions/c20-decision-2026-12-28-sweep-lote-2.md` #10 | `seif-engine` coherence output | Remains outside v0.1 conformance claim |
| SEIF-INCLUSION-PROOF-v1 | `plain-b/plans/ecossistema/decisions/c20-decision-2026-12-28-sweep-lote-2.md` #10 | `seif-log` inclusion proof | Remains outside v0.1 conformance claim |

---

## Unresolved Publication Questions

1. **Protocol-spec-v0 accessibility**: PSR-1 and PSR-6 reference
   `protocol-spec-v0 §8.1`. This document is in seif-labs history. For public
   bootstrap, this reference is sufficient for traceability but the document
   itself is not published. Owner decision needed on whether to excerpt or
   publish protocol-spec-v0.

2. **seif-schema public availability**: The normative schema bundle is pinned
   at a private repository. Public readers cannot resolve
   `seif-schema@3773b9141dfb1b3ff9452fb40ae8e169dff635c7` without access.
   Owner decision needed on publishing seif-schema.

4. **conformance corpus public availability**: Same situation for
   seif-protocol-contract. Harness invocation instructions reference this
   repository. Owner decision needed.

5. **SEIF-ENVELOPE-v1.1 complete wire format**: PSR-4 defines the hash scope
   volatile key exclusion. The full SEIF-ENVELOPE-v1.1 wire format (field
   enumeration, frontmatter structure) is defined by seif-schema but not yet
   extracted to a self-contained `envelope.md` normative prose description
   beyond the volatile key rule. Owner may authorize a fuller extraction for v0.2.
