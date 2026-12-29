# seif-protocol — Governance and Change Path

seif-protocol is the canonical normative publication surface for the SEIF
Protocol. It is intended to be **small, conservative, and boring** — a stable
reference, not an active research or product workspace.

---

## Minimal Future Change Path

Normative content enters this repository only through the following path:

```
1. Proposal / research
     (elsewhere: seif-labs experiments, research cycles, G-lane)
       ↓
2. Evidence
     (machine-verifiable conformance evidence, bilateral testing)
       ↓
3. Owner / governance promotion
     (ratification in seif-labs via PIR invariant or owner decision)
       ↓
4. Protocol Baseline Candidate (PBC) entry
     (promoted_semantic_ref added to an accepted PBC)
       ↓
5. Protocol release decision
     (owner explicitly accepts the PBC and authorizes publication)
       ↓
6. seif-protocol publication update
     (new section or release document added to this repository)
```

**Research does not occur inside seif-protocol.** The repository does not
host hypotheses, experiments, or unratified semantics.

**Implementations do not author Protocol semantics.** Implementation behavior
supports and verifies normative claims but does not silently create new ones.

---

## What Changes This Repository

Acceptable changes:

- New normative section for a newly promoted_semantic_ref
- New release document binding a new PBC
- Correction of a factual error in traceability, with a governing amendment
  record in seif-labs
- Addition of a newly accepted deferred surface (requires a new PBC)

NOT acceptable without a new PBC and owner acceptance:

- Workspace/Node/Pod identity semantics
- Any currently DEFERRED surface
- Any currently UNRESOLVED semantic
- Research output directly
- Implementation convention elevated to MUST-level norm

---

## Relationship to Product Phases

seif-protocol is not a product phase artifact. Product phases (P0–P7 in
seif-labs) may produce evidence and proposals that feed into a future PBC, but
product phase advancement does NOT automatically change seif-protocol.

P3 and beyond: NOT authorized from Protocol v0.1. Separate owner action required.
