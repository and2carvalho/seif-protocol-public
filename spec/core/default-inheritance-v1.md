# SEIF default inheritance v1

**Status** — DRAFT candidate for interoperable implementation. Outside the Protocol v0.1 conformance baseline. This draft is not a promotion, authorization or runtime instruction.

The keywords MUST, MUST NOT, SHOULD and MAY are used as described in BCP 14.

`seif.default-inheritance.v1` describes how a consumer resolves generic defaults and context policies down an inheritance chain. It carries immutable source references and restrictions. It does not load files, grant capabilities, promote assets, authenticate a source, or prescribe a runtime.

## 1. Conventions and identity

- `J(x)` is RFC 8785 JSON Canonicalization Scheme encoded as UTF-8, without a BOM or trailing LF.
- `H(x)` is `sha256:` followed by the lowercase hexadecimal SHA-256 of `J(x)`. Source digests therefore pin parsed JSON values independently of insignificant whitespace.
- A source reference is `{ "kind": <closed kind>, "id": <stable id> }`. It is an identity, not a path or credential. Resolution MUST use the exact `(kind, id)` pair; matching only by layer position, version or digest is invalid.
- Every source reference carries a non-empty `version` and a `digest`. The version identifies the source's immutable release/version label; the digest pins the canonical JSON value. Neither field proves authority or authenticity.
- A reader MUST reject a document larger than 262144 UTF-8 bytes before opening or parsing it. A validator given an in-memory value MUST measure `J(x)` against the same limit before schema or semantic validation.
- Default item identity includes its reference, origin, version, digest and classification. Matching only by display name or item id is insufficient.
- Objects are closed. Producers MUST NOT emit undefined fields. Consumers MUST reject duplicate JSON keys, malformed input, integers outside ±(2^53−1), invalid digests and unsupported versions before resolving a chain.
- The document's `schema` is `seif.default-inheritance.v1`. An incompatible wire change requires a new schema version. This candidate is not in the Protocol v0.1 baseline.

### Normative rules

- **R1 — Size and parsing:** enforce the 262144-byte limit before parsing; reject duplicate keys and unsafe integers.
- **R2 — Pinning:** resolve the exact `(kind, id)` identity and verify source `version` and `H(value)` before using any source. `H(value)` hashes JCS bytes, not raw source-file bytes.
- **R3 — Closed identity:** only exact, fully pinned item identities may pass through an inheritance layer.
- **R4 — Narrowing:** each descendant default set and policy is an intersection; each layer below `host` (`workspace`, `session`, and `child`) MUST strictly narrow at least one of those axes relative to its immediate parent. `product` and `host` MAY be equal; the host-level GURU profile may receive the full recognized set. A layer below `host` with no effective narrowing, addition or widening is invalid.
- **R5 — Fail closed:** an invalid or unavailable declared source invalidates the entire resolution; no ancestor fallback is allowed.
- **R6 — No authority:** this document never grants tools, capabilities, trust, promotion or execution.

## 2. Document

```json
{
  "schema": "seif.default-inheritance.v1",
  "defaults_source": {
    "ref": {"kind": "default-collection", "id": "product/defaults"},
    "version": "1.0.0",
    "digest": "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "items": [
      {
        "ref": {"kind": "tool", "id": "search"},
        "origin": {"workspace_id": "ws_product", "asset_id": "search"},
        "version": "1.2.0",
        "digest": "sha256:cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc",
        "classification": "INTERNAL"
      }
    ]
  },
  "layers": [
    {"level": "product", "context_policy": {
      "ref": {"kind": "context-policy", "id": "product/default-policy"},
      "version": "1.0.0",
      "digest": "sha256:dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd"
    }},
    {"level": "host"},
    {"level": "workspace"},
    {"level": "session"},
    {"level": "child"}
  ]
}
```

The five `layers` entries MUST appear exactly once and in order: `product`, `host`, `workspace`, `session`, `child`. They are the full path from the broadest source to the consumer. An omitted override inherits unchanged on that axis. Equality from `product` to `host` is permitted; each layer after `host` must strictly narrow the combined result. The `product` layer MUST identify the base context policy. A missing base policy is invalid; an unresolved policy makes the whole result unavailable.

`defaults_source` pins one collection and enumerates the exact identities the consumer may resolve from it. The enumerated identities MUST match the collection resolved from `ref`, `version` and `digest`. The list is a closed candidate set; it does not mean that any item is active, trusted, executable or promoted.

Each layer MAY contain `default_items`, an explicit allowlist of identities from the preceding effective set. If absent, the layer inherits that set. If present, the result is its intersection with the preceding set; an empty list denies all defaults. A listed identity MUST match the entire pinned identity, including origin, version, digest and classification. A new, unknown, stale or mismatched identity MUST fail closed and MUST NOT be appended to the parent set.

Each layer after `product` MAY contain a `context_policy` source reference. It adds a constraint to the inherited policy; it never replaces it. An absent reference inherits the prior effective policy. A present reference MUST resolve to the exact pinned reference and canonical value and validate as `SEIF-CONTEXT-POLICY-v1`. A missing, malformed, unavailable or digest-mismatched source makes the effective result unavailable. A consumer MUST NOT fall back to the parent policy when a declared child source fails.

## 3. Monotonic composition

The effective default set at a layer is the intersection of the preceding set and the layer's `default_items` allowlist. Omission means identity intersection on the defaults axis. Addition, replacement by a different origin/version, or widening is invalid. A tool item remains declarative data: this contract grants no tool or capability. Unknown tools and capabilities MUST be denied; no field in this format can grant them.

The effective context policy is the intersection of every resolved policy source in order. For each policy after the base:

- The effective verb set is the intersection of verb names. A later policy that introduces a verb absent from the inherited policy is a widening error and MUST be rejected.
- `expand` is logical AND: it is true only when every source says true.
- `budget` and `max_age_seconds` use the minimum value.
- `min_relevance` uses the maximum value.
- `layer_limits` uses the minimum for each named layer present in either source. A missing limit means no limit from that source; an explicit zero is a zero limit.
- `required_layers` uses set union, emitted in UTF-8 bytewise sorted order. A source cannot remove a parent requirement.

An absent layer override means the prior effective value remains unchanged on that axis. Each layer below `host` MUST produce a proper subset of its immediate parent in the combined defaults and policy constraints: at least one represented axis MUST become strictly narrower at that layer. The `product`→`host` transition may be equal so the host-level GURU profile can receive the full recognized set. An unchanged defaults axis is valid when the policy axis narrows, and vice versa; a layer with no effective narrowing is invalid. This contract measures defaults and context-policy constraints; other E19 axes (such as grants and lineage) remain governed by their owning contracts. An explicit empty default allowlist means no defaults. A policy source with an empty or reduced verb set only removes availability. Consumers MUST reject an attempted widening rather than silently discard it or replace the parent with the child.

No resolution may add capabilities based on a default item, policy field, layer name, or source reference. Authorization and promotion remain with their existing authorities and contracts.

## 4. Resolution and failure

A resolver MUST validate the document schema, resolve each source by its exact `(kind, id)` reference and version, parse it strictly, verify `H(value)` over the parsed value canonicalized with JCS, validate source structure and apply the composition rules above before returning an effective result. Whitespace differences in source JSON do not change its digest; duplicate keys and malformed JSON remain invalid.

If any required source is missing, malformed, unavailable, stale, duplicated, mismatched or unsupported, resolution MUST fail closed with no effective defaults or policy. A consumer MUST NOT continue with a broader ancestor, local built-in default or partially resolved chain. A caller MAY receive an error code and diagnostic that do not disclose inaccessible source contents.

Schema acceptance proves only shape. It does not prove that a reference is trusted, that a source owner approved it, that a digest was obtained from an authentic channel, or that an item is authorized for execution. Those checks remain outside this candidate.

## 5. Compatibility and conformance

Unknown properties and unknown `level` or source kinds are invalid. This keeps v1 deterministic across languages. A future incompatible field, level or merge rule requires a new wire version and explicit migration; consumers MUST NOT guess a fallback.

Conformance vectors cover inherited values on an unchanged axis alongside strict narrowing on another axis, product/host equality, strict narrowing below host, and no-op rejection at workspace, session and child, deterministic effective output, expansion attempts, unknown tools/capabilities, missing and unavailable policies, malformed sources, exact-reference mismatch, whitespace-independent JCS pinning, and origin/version/digest mismatches. These vectors and this draft remain outside the conformance baseline until separately reviewed and promoted.
