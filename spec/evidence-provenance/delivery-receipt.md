# SEIF-DELIVERY-RECEIPT-v1

Candidate profile carried by [SEIF-EVIDENCE-v1](evidence.md).

A delivery receipt binds a single outbound call attempt to its pinned Build,
selection trace, and driver observation. The verifier evaluates deterministic
selection (a), observed delivery (b), and transparency-log inclusion (c)
independently. Emitter authorization and asset attribution have their own
results. Implementations MUST apply the requirements below to claim
conformance to this candidate profile.

## 1. Signed core and call identity

Let `J(x)` be the UTF-8 bytes of RFC 8785 JCS with no BOM or trailing
newline. Let `H(b)` be `sha256:` followed by the 64 lowercase hexadecimal
digits of SHA-256 over bytes `b`. Implementations MUST reject duplicate
JSON names and invalid Unicode. The receipt uses the interoperable number
profile of `spec/core/asset-versioning.md` for JCS inputs and for the JSON
delivery profile in §3. Numbers MUST parse to finite IEEE 754 binary64
values within `[-9007199254740991, 9007199254740991]`, regardless of spelling.
Readers MUST reject nonzero numbers that underflow to zero. Writers MUST
reject values outside this range before serializing them with RFC 8785.

The closed core contains `protocol = SEIF-DELIVERY-RECEIPT-v1`,
`workspace_id`, `request_id`, `turn_id`, `call_id`, `attempt`,
`observed_at`, `emitter_id`, `driver`, `driver_version`, `boundary`,
`build_digest`, `selection`, `selection_digest` and `delivery`.
IDs are opaque and nonempty. `attempt` is a positive integer and
`observed_at` is an RFC 3339 UTC timestamp with a trailing `Z`.
The emitter MUST allocate a new `call_id` for each outbound send attempt
even when its body equals that of another attempt. Retransmitting an already
issued frame MUST preserve that frame and its identity.

Use the nested Evidence frame with `protocol = SEIF-EVIDENCE-v1` and
`kind = delivery_receipt`, `content_type = application/json`,
`content_encoding = utf-8`, and `content` equal to the UTF-8 text of
`J(core)`. The Evidence classification applies to the signed core. Its
`workspace_id` MUST equal the core's workspace ID and MUST be a
single-line value. The verifier MUST recompute the standard Evidence
canonical hash and `evidence_id` and verify Ed25519 over the raw 32-byte
hash. The nested frame carries `canonical_hash`, `signature` (lowercase
hex), `signature_public_key` (standard base64), and `signed_at`. The
signed observation time is `observed_at`. `signed_at` belongs to the
outer Evidence frame. Emitter authorization MUST use a local key binding
for `(workspace_id, driver, emitter_id)`.

## 2. Deterministic selection (a)

`build_digest` identifies the Build's canonical `definition`. A verifier
MUST use the Build's definition and embedded-material algorithms and
validate the embedded bytes. The digest of the entire Build artifact is a
separate identity.

`selection` contains `profile = build-selection/1`, the same
`build_digest` as the core, `selector_version`, `policy_digest`,
`input_digest`, `materials[]` and `excluded[]`.
`selection_digest = H(J(selection))`. For this profile, `policy_digest`
and `input_digest` are `H(J(policy))` and `H(J(inputs))`, respectively.
Replay inputs fix task parameters, profile, budget and tie-breaking order
and MUST be provided separately when replaying.

Each selected or excluded occurrence has `ref`, `material_digest`,
`reason` and `rule_ref`. A selected occurrence derived from a governed
asset carries `asset = {kind, asset_id, version_digest, part}` when its
Build has that binding. `kind` is `skill` or `prompt`. `part` identifies
the skill file or section, or the prompt template/message and dependencies
used by the part. Use `asset.version_digest` from `spec/core/asset-versioning.md`.
A Build can pin that asset identity and part in an `asset` field of the
material index covered by `definition`.

Producers MUST preserve selection order and sort exclusions by the UTF-8
bytes of the occurrence ID. Both lists MUST have unique and disjoint IDs
and account for the entire universe admitted by the Build for those replay
inputs. A verifier MUST reproduce the selector result with the pinned
Build, policy, selector and inputs and compare both complete lists, including
the exclusion reasons and rule references. A historical Build without a pin
can still verify its selection and material bytes. The absent association
yields `asset_lineage=unknown`, reported with reason `asset_lineage_unknown`.
A current label supplies no historical association.

## 3. Observed delivery (b)

`boundary` records `transport` (`http` or `mcp`) and `destination` (a
non-secret logical destination). `driver` and `driver_version` identify
the component observing that boundary. A driver may record
`state = observed` only for the final outbound request of the identified
send attempt. It MUST capture the serialized HTTP request body or
serialized MCP message after the last content transformation and before
transport framing. The serialization profile MUST identify the exact
capture point and content encoding. Transport credentials and authorization
headers are outside the capture. Capture interrupted, limited to a
pre-send representation, or lacking a defined boundary MUST be recorded
as `{state: "unobserved", reason: ...}` with no measured fields.

An observed delivery contains `state = observed`, `media_type`,
`serialization_profile`, `byte_length`, `payload_digest` and `parts[]`.
`payload_digest = H(captured_bytes)`. The verifier MUST compare the length
and hash of those bytes before any parse, normalization or reserialization.

The `json-utf8-identity/1` profile captures the complete UTF-8 JSON body
of an outbound HTTP request or the single UTF-8 JSON MCP message, with
identity content encoding. It includes whitespace present in the captured
buffer and excludes transport framing such as HTTP chunk framing and
MCP stream delimiters. Use media type `application/json` for this profile.
For example, the bytes of `{"x":"a"}` with no trailing LF hash to
`77667112c6ee9d790a46409d367a920412bdcdba6ef1024be77d8ef11b006643`.
The bytes of `{ "x": "a" }` with no trailing LF hash to
`49d41f3eec64780904b902a35edefd4ac96e21b4d55a58df89458d92e6dfcfc7`.

A part contains `origin` (`build`, `on_demand` or `provider`), a unique
occurrence `ref`, `selector`, `extraction` and `value_digest`. Include
`material_digest` and the asset pin when known. If a part's `material_digest`
identifies a Build material with an asset pin, the part MUST carry a
matching pin from the verified Build. A missing or different pin is an
invalid asset binding. Provider parts carry
`provider_id`, including providers with no SEIF origin. A part with
`origin = build` references a selected occurrence. Provider expansions
and on-demand auxiliaries added after selection are reported in **b** with
their own refs. A selected occurrence removed by later rendering or
budgeting remains in **a**, with no delivered part for that occurrence.

In the JSON profile, `json-pointer-jcs/1` uses `selector = {pointer}`
with an RFC 6901 JSON Pointer and hashes `J(selected_value)`.
`json-pointer-utf8-range/1` uses `selector = {pointer, start, end}`
with a pointer to a JSON string. The zero-based half-open byte interval
`[start, end)` addresses the decoded string's UTF-8 bytes. Hash those
exact bytes. Each known extraction MUST reproduce `value_digest` from
the supplied capture. An unsupported extraction leaves delivery
unverified after the body commitment has been checked.

To verify an attribution to an asset, check its material and pin against
the digest-covered Build index or independent evidence for dynamic parts.
For a rendered template, a private derivation witness supplies the
pinned template, pinned dependencies, render inputs and renderer
version. Replay the derivation and compare the result in the extraction's
byte domain against the signed `value_digest`. Record attribution as
driver-declared when the witness is insufficient. The commitment to the
body and the claim linking a part to a source are separate checks.

## 4. Transparency-log inclusion (c)

A `SEIF-DELIVERY-RECEIPT-PACKAGE-v1` object contains `protocol`, `frame`
and an optional detachable `inclusion` object with `entry_id`, `entry`
and `proof`. The proof uses `SEIF-INCLUSION-PROOF-v1`.
Capture, replay inputs and derivation witnesses may be supplied separately.

`frame_digest = H(J(frame))`, including the Evidence signing fields. A
producer MUST set `entry.primary_content_sha256` to the 64 hex digits
of `frame_digest` without the prefix. Adding, removing or replacing
`inclusion` preserves the frame and its digest.

The log preimage `entry` MUST carry the exact canonical values of
`tenant_id`, `entry_type`, `api_version`,
`workspace_fingerprint`, `classification_ceil`, `primary_content_sha256`,
`body_storage`, `body_ref`, `client_nonce` and `provenance` when present
in that preimage. Preserve nulls and exact values. The log-assigned
`entry_id` is an attachment field outside the preimage. The verifier MUST
compare it with the proof ID, treating the allowed raw and `log_`-prefixed
UUID spellings as equivalent. The cryptographic binding is to the leaf
and root.

Recompute `entry_hash` as SHA-256 of the full canonical entry using
the log encoder (sorted keys by Unicode code point, compact UTF-8 JSON).
Compute the leaf as `SHA-256(0x00 || entry_hash_bytes)` and internal nodes
as `SHA-256(0x01 || left_bytes || right_bytes)`. For an anchored receipt
require `0 <= leaf_index < tree_size` and apply the existing v1 audit-path
rule. Starting at `leaf_index`, each path step MUST give `L` for an odd
index and `R` for an even index. Divide the index by two, rounding down,
after consuming each step. A path whose node promotions cause the side
markers to disagree with this rule fails v1 verification. Verify Ed25519
over the v1 signed tree head preimage (timestamp, reconstructed root and
tree size) and compare the log key to a separately configured local trust
anchor. A valid proof for another entry
or frame fails this binding. A `pending` proof yields an unverified result.

## 5. Offline result and claim

Return separate state and reason for `signature`, `selection`,
`delivery`, `asset_bindings` and `inclusion`. A completed check is
`verified`. A divergence or failed cryptographic check is `invalid`.
Insufficient evidence is `unverified`, including a missing capture
(`missing_payload`), absent inclusion (`missing_proof`), pending proof
(`pending`), unavailable replay data, insufficient attribution and
unauthorized keys. Report asset lineage as unknown when applicable. An
inclusion result may be verified with a failed delivery result.

| Exit | Meaning |
|---|---|
| 0 | All reported checks verified |
| 1 | At least one invalid result |
| 2 | At least one unverified result and no invalid result |

With an authorized emitter and verified delivery, the permitted claim is
that the named emitter observed the matching bytes at its outbound
boundary. Inclusion attests that the corresponding receipt commitment
appears in the signed log tree. Remote reception, model comprehension
and model obedience are outside the observation.

Retain hashes, rules, opaque IDs and states by default. Apply separate
retention and access policy to captures, replay inputs, variable values
and provider material. The classification of a packet must accommodate
all its contents and metadata. Public views use the commitment and
authorized proofs. Even publishing a digest of a low-entropy secret
can disclose it through enumeration.
