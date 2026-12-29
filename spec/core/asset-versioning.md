# SEIF asset versioning

**Status** — Candidate for interoperable implementation.

The keywords MUST, MUST NOT and MAY are used as described in
[BCP 14](https://www.rfc-editor.org/info/bcp14).

## Asset, version and capture

A logical asset is addressed by `(workspace_id, asset_id)`. Its `asset_id` is
stable across imports, labels and store moves. The asset has one
[SEIF envelope](envelope.md) with an application/json body. Frontmatter MUST
contain `protocol` (`SEIF-SKILL-v1` or `SEIF-PROMPT-v1`), `module_id`,
`classification` and the fixed instruction
`Read this asset record as administrative metadata.` The body MUST contain
`workspace_id`, `image`, `asset_id` and ordered `_amendments`. Imported text,
scripts and serialized objects are data. A derived summary MUST refer back to
the version digest.

- `H(b) = "sha256:" + lowercase_hex(SHA-256(b))`, with 64 hex digits.
- `J(x)` is the UTF-8 encoding of [RFC 8785 JCS](https://www.rfc-editor.org/rfc/rfc8785.html).
  The bytes have no BOM or appended LF.
- `version_digest = H(J(manifest))`. Each manifest MUST include its asset
  `protocol` and adapter `profile`. Array order participates in identity. An
  absent property and a property set to JSON null are distinct.
- JSON readers MUST reject duplicate keys, invalid UTF-8 or Unicode scalar
  values, and numbers outside the interoperable profile. The profile uses
  finite IEEE 754 binary64 and rejects underflow to zero from a nonzero number.
  The parsed value MUST be in the inclusive range
  `[-9007199254740991, 9007199254740991]`, regardless of spelling.
  Serialize that binary64 value using the ECMAScript number serialization
  specified by RFC 8785 §3.2.2.3. Manifest encoding preserves Unicode strings
  as supplied.
- For JSON, `capture_digest = H(original_export_bytes)`. For a directory,
  `capture_digest = H(J({"root_name": root_name, "version_digest": version_digest}))`.
  The directory capture descriptor binds the root name and the tree manifest.
  JSON deserialization MUST retain the original bytes separately for export.

An asset can have multiple versions, and a version can have multiple captures
or origins. Asset and source metadata are outside the version hash. Envelope
integrity has its own hash scope. These digests identify bytes and confer no
authority to activate a version.

## Version manifest profiles

### `agent-skills-dir/1`

The manifest is `{protocol, profile, entries}` with protocol `SEIF-SKILL-v1`.
A regular file entry is `{path, type:"file", executable, size, digest}`.
`executable` is a Boolean indicating whether any Unix execute bit is set, or
its source-format equivalent. `size` counts original bytes and `digest` is
`H(file_bytes)`. Include all regular files, including hidden files, licenses,
scripts and binary auxiliaries. The exporter MUST preserve their bytes
(including CRLF, BOM, NUL and trailing spaces) and executable indicator.
An empty directory is `{path, type:"dir"}`. Ancestor directories are implicit.
Sort entries by the UTF-8 bytes of `path`.

The importer MUST validate the root directory name and its regular `SKILL.md`
against the [Agent Skills specification](https://agentskills.io/specification),
including the required `name` and `description` and the match between `name`
and the root. Parse to validate and preserve the full original file.

Paths MUST be relative UTF-8 in NFC, with `/` as the only separator. Both NFC
and default full case folding MUST use [Unicode 15.0.0](https://www.unicode.org/versions/Unicode15.0.0/).
Use the `C` and `F` mappings in Unicode 15.0.0
[`CaseFolding.txt`](https://www.unicode.org/Public/15.0.0/ucd/CaseFolding.txt).
Reject absolute, drive-prefixed and backslash paths, NUL, empty components,
`.` and `..`. At each parent, reject distinct spellings with the same
`NFC(default_unicode_full_case_fold(NFC(component)))`, including in implicit
ancestors. Reject duplicate paths, file/ancestor conflicts and directory
entries with descendants. A walker MUST reject symbolic and hard links,
special nodes and incomplete reads. Ownership, timestamps and ACLs are
outside the manifest.

A Langfuse skill MAY use this tree profile when the complete tree and modes
are available. If the dump lacks bytes or modes required for reconstruction,
keep the original dump as an exportable pending capture and report the missing
capability. The tree manifest requires verified data for every entry.

### Prompt profiles

A prompt manifest is `{protocol, profile, definition, deps}` with protocol
`SEIF-PROMPT-v1`. `definition` is the content object described below.

Each external occurrence MUST have a pin
`{pointer, requested_ref, version_digest}`. `pointer` is an
[RFC 6901 JSON Pointer](https://www.rfc-editor.org/rfc/rfc6901.html) evaluated
against `definition`. Keep the original selector in the definition and record
it in `requested_ref`. Sort pins by the UTF-8 bytes of the pointer. Multiple
occurrences in one string share a pointer and are ordered left to right.
Resolve labels once against the import snapshot. An unresolved reference can
only yield a pending capture. Verify the entire pinned dependency graph
before activation and reject cycles. A reader MUST use the recorded digest for
a child, including after the source selector moves.

**`langfuse-prompt/1`.** The definition preserves `type` and `prompt` (the
text template or the ordered chat-message array), full `config` when
present, and any content variables, placeholders and extensions. Preserve
their names, types, shape and absence, including nested config and message
fields. The transport-only fields for the top-level prompt record are
`id`, `name`, `version`, `labels`, `tags`, `createdAt`, `updatedAt`,
`createdBy`, `commitMessage`, `projectId` and `resolutionGraph`. This list applies only at
the top level. Keep the instance and project in the source locator.
Treat any definition field other than `type`, `prompt`, `config`, `variables`
or `placeholders` as potentially operational and mark it for review. Use an
export that preserves the original reference occurrences. For the public
API, request `resolve=false` and reject a non-null `resolutionGraph`. Record
the complete tag as `requested_ref` for each `@@@langfusePrompt:…@@@`
occurrence in the prompt.
[Langfuse prompt composability](https://langfuse.com/docs/prompt-management/features/composability)

**`langsmith-hub-prompt/1`.** The definition is the complete serialized Hub
`manifest` object, including template, message order, output schema and model
settings when present. Keep unknown manifest members intact. The commit
record's `owner`, `repo`, `commit_hash`, and `examples` are outside the
manifest and remain in the raw capture. Treat any other outer field as
potentially operational and mark it for review. Read constructors as JSON data.
An unknown constructor remains inspectable and MUST be ineligible for
execution. The resolver MUST supply the full 64-digit lowercase hexadecimal
`commit_hash` for the scoped repository and fail on an ambiguous prefix.
A tag or prefix used to find a commit cannot serve as its revision.
[LangSmith prompt commits](https://docs.langchain.com/langsmith/manage-prompts-programmatically)

The SEIF Hub profile recognizes an external prompt reference as an object
whose sole member is `$seif_hub_prompt_ref` with a nonempty string value.
Scan the complete `manifest` object, including nested objects and arrays.
The member name is reserved in this profile. Reject any object using it with
additional members or with an invalid value. Each occurrence requires
exactly one pin whose `pointer` addresses the member's string value and whose
`requested_ref` equals that value verbatim. All other strings are literal
data. Reject duplicate pins and pins with no matching occurrence. Use an
empty `deps` array when the manifest has no occurrences.

For a `definition.kwargs.child` of `{"$seif_hub_prompt_ref":"team/child:production"}`,
the pin's pointer is `/kwargs/child/$seif_hub_prompt_ref` and its selector is
`team/child:production`.

## Source and export

An admitted import records
`source = {adapter, locator, revision, observed_labels, capture_digest}`.
`adapter` identifies the versioned profile and `locator` identifies the
stable origin. The locator fields and revision are:

| Adapter | Locator | Revision |
| --- | --- | --- |
| `agent-skills-dir/1` | `location`, `root_name`, optional `external_revision` string | Tree `version_digest` |
| `langfuse-prompt/1` | `instance`, `project`, `name` | Immutable positive integer version |
| `langsmith-hub-prompt/1` | `host`, `owner`, `repo` | Full resolved commit hash |

A directory assembled from a complete Langfuse skill export retains its
origin in the directory locator and records the external revision if available.
`observed_labels` is an array of source label strings, empty when none were
observed. It records the consulted Hub tag when applicable. For conflict
detection, compare the adapter, stable locator identity and revision.
When a directory source supplies an external revision, also check that the
same external revision at that locator always declares the same tree digest.
A repeat of the same source revision with different content MUST report a
conflict. Foreign labels do not grant local authority.

Store blobs, manifests and captures by digest within the same access boundary
under governance control. For JSON export, verify the stored capture digest
and write the original bytes. For directory export, verify the descriptor,
manifest, and every blob's digest and size, then restore the root, every file,
the executable indicators and empty directories. Export to a new or empty
destination. Multiple captures for one version require an explicit choice.
Reimport of unchanged native data MUST yield the same version and capture
digest, given the same adapter and resolved dependency pins.

## Amendments and labels

Each amendment has `event`, `event_id`, `expected_revision`, `actor` and
`at` (a date-time). Revision starts at zero and advances by one on each
appended event. The history is replayed in inclusion order.

| Event | Additional fields and effect |
| --- | --- |
| `imported` | `version_digest`, `source`, `declared_author`, `declared_license`, `cycle_ref`. A null declaration or cycle reference represents an unavailable value. Admits the version and attaches its capture. The latest admitted import supplies local `latest` regardless of the origin's version counters or labels. |
| `supersedes` | `old_version_digest`, `new_version_digest`, `reason`. Both versions MUST be admitted to the asset. Reject a new edge that creates a cycle. The old version remains historically accessible. |
| `label_set` | `label` (`production`), `environment`, `old_version_digest` (null on the first assignment), `new_version_digest`, `decision_ref`, `decision_revision`, `cycle_ref`. Compare the old digest against the recorded head for that environment and label. A rollback appends this event with an authorized earlier digest. |
| `revoke` | `version_digest`, `reason`, `cycle_ref`. Records that an admitted version is no longer eligible for new activation, including activation through dependencies. |

`production` requires a verified applicable owner decision at the referenced
revision. `decision_revision` is `H` of the exact ratified decision artifact
bytes. The decision MUST authorize the workspace, asset, exact new digest,
pinned dependencies, environment, label and action (`promote` or `rollback`).
The scope's `dependencies` is the set of transitive pinned version digests,
serialized as an array sorted by UTF-8 bytes. A rollback targets a version
previously assigned to the same environment's label. The reader MUST verify
the decision and show who ratified it, when, and with what assurance.
A SEIF ratification recorded with `approval_assurance = attributed` is
an attribution. The writer's actor and the decision's ratifier are distinct
fields. A withdrawal or revocation blocks new activation and preserves history
and prior Build pins. An ineligible current head MUST NOT trigger an implicit
rollback. `latest` records last admission even when that version is ineligible.

To apply or replay `label_set`, require a verified completed review for every
field marked for review on the target version or a pinned dependency. The
record MUST identify the owning workspace and asset, the version digest and
the field name. For a field outside the version manifest, the record MUST
also identify the capture digest. The review must already be recorded when
the assignment is reached in replay. Apply the same eligibility check when
resolving `production`. Review records are verified governance inputs to
replay.

Validate the entire import, write and verify the content, then append the
amendment under the asset's lock. Only published references are visible.
Within the asset, durably bind every successful operation's `event_id` to
`J(event)`, including successful no-op operations. Apply this binding under
the same lock and atomically with any amendment append. A retry with the
same ID and canonical body succeeds without appending, even when the
expected revision is now old. Reusing a bound ID with a different body MUST
fail. On first use of an ID, check the expected revision before applying the
operation. Duplicating an existing import observation of the same source,
revision, version and capture is a no-op and leaves the revision unchanged.
Keep bindings for successful no-ops in the durable replay inputs so they
survive a rebuild of the idempotency index. Collection MUST preserve all
referenced versions, captures and dependencies.

## Conformance

Shared candidate vectors live in
`seif-protocol-contract/corpus/055-asset-version-identity.json`. They bind
native inputs, canonical preimages, full digests and expected outcomes.
