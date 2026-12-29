# SEIF Host Registry

**Status** — Candidate contract for the host index document `SEIF-REGISTRY-v1`.

The host registry is the JSON document at `$SEIF_HOME/registry.json`, defaulting
to `~/.seif/registry.json`. This contract specifies that document and the
cooperating write operations over it. It does not change the document protocol
identifier `SEIF-REGISTRY-v1`.

The keywords MUST, MUST NOT and MAY are used as described in BCP 14.

## R. Document format

### R1. Top-level shape

The document MUST be a JSON object with `protocol`, `created_at`,
`updated_at`, and `contexts`. `protocol` MUST equal `SEIF-REGISTRY-v1`;
timestamps are strings. `contexts` MUST be an array. `workspaces` and
`pending_modules` are optional on read: when absent they are equivalent to an
empty array, so documents written by older writers remain valid. When present
they MUST be arrays; a present value of any other type is `invalid_registry`.
A successful write leaves both collections present (see Compatibility and R7).
`generation` is an optional non-negative interoperable
integer. `current_workspace`, when present, is an object. `host_hard_limits` is
an optional object carrying host-tier execution ceilings (see R8). Unknown
members are permitted at every object level and are extensions.

### R2. Interoperable integers

Every JSON integer MUST be in the inclusive range
`[-9007199254740991, 9007199254740991]`. `generation` MUST be an integer in
`[0, 9007199254740991]`. Booleans are not integers for this rule. A reader
MUST reject an out-of-range integer before writing.

### R3. Context entries

Each `contexts` item MUST be an object with string `name`, `path`, `visibility`,
`created_at`, and `updated_at`. The observed optional members are string
`workspace_id`, nullable-string `remote`, nullable-string `last_sync`,
string `last_seen_at`, array `previous_locations`, and object `source_identity`.
Extensions are allowed. This contract does not constrain the contents of
`previous_locations`, `source_identity`, or `current_workspace` beyond their
stated JSON types.

### R4. Workspace entries

Each `workspaces` item MUST be an object with string `workspace_id`,
`workspace_type`, `root`, `store`, `registered_at`, and `registered_via`.
Extensions are allowed.

### R5. Pending module entries

Each `pending_modules` item MUST be an object with string `module_id`,
`visibility`, `workspace_relative_path`, `target_consumer`,
`target_cycle_pattern`, `discovered_at`, and `indexed_at`. `stored_in_workspace`
and `target_workspace`, when present, are either strings or null. Extensions
are allowed. The `workspace_relative_path` is relative to its store; vectors
MUST use fictitious relative paths or markers and MUST NOT contain absolute
paths.

### R6. Strict JSON input

A writer MUST parse the existing bytes as strict UTF-8 JSON, rejecting duplicate
object keys, invalid JSON, integers outside R2, a non-object document, a
protocol other than `SEIF-REGISTRY-v1`, and a non-array known collection
(`contexts`, or a present `workspaces` or `pending_modules`; an absent
`workspaces` or `pending_modules` is not a failure, see R1). Failures MUST return `invalid_registry`; a writer MUST NOT treat invalid input
as an empty registry. A missing registry can be initialized only by an
explicit create operation. The size limit, when one is imposed by an
implementation, MUST be checked before reading or parsing.

## I. Pending identity

### I1. Composite identity

The identity of a pending entry is `(store, module_id)`, where `store` is the
canonical form of the workspace ID in `stored_in_workspace`. The canonical form
of a workspace ID removes exactly one trailing `-umbrella` suffix when the ID
is longer than that suffix, and is otherwise the ID itself: `ws-a` and
`ws-a-umbrella` have the same canonical form `ws-a`, and `ws-a-umbrella-umbrella`
has the canonical form `ws-a-umbrella`. Every comparison of stores (duplicate
detection, `index` matching, and the `store` of a full-key lookup) MUST use the
canonical form. The value in `stored_in_workspace` is preserved exactly as
written and is never rewritten to its canonical form. `target_workspace` is not
the store. The same `module_id` in different stores is valid. Two entries with the
same composite identity make the registry invalid for a write and return
`invalid_registry`.

### I2. Legacy store value

For a legacy entry whose `stored_in_workspace` is absent, null, or empty, its
deterministic comparison key is the reserved sentinel
`legacy:unspecified-store`. This sentinel is an index key only and MUST NOT be
written as a workspace ID or treated as proof of where the module is stored.
An implementation MUST preserve the legacy field's absence/null/empty value
unless an operation owns that field. Because the actual store cannot be
derived, a full-key operation for the same `module_id` in a concrete store
MUST return `ambiguous_module_id` when a legacy entry for that ID exists.

### I3. ID-only lookup

An operation MAY accept `module_id` without a store only when exactly one entry
with that ID exists. If more than one exists, it MUST return
`ambiguous_module_id` and make no change. Any operation that mutates, consumes,
or removes a pending item MUST otherwise receive the complete `(store,
module_id)` key.

## W. Write protocol and operations

### W1. Generation and planning

An absent `generation` reads as zero. A plan records the generation it read.
After acquiring the lock, a writer MUST reread and strictly validate the
document. If the observed generation differs from the plan's expected
generation, it MUST return `stale_generation` without applying any part of the
operation. Every successful write increments generation exactly once. If the
current generation is already `9007199254740991`, a write that would increment
it MUST return `invalid` and leave the document unchanged.

### W2. Shared advisory lock

All writers MUST acquire an exclusive advisory lock on the stable adjacent
file `registry.json.lock` before reading and hold it through the directory
`fsync` after rename. POSIX implementations use `flock` or `fcntl`. Lock-file
contents, including a PID, are diagnostic only and MUST NOT establish lock
ownership or expiry. Each implementation MUST define its bounded wait
duration; an expired wait returns `lock_timeout`. If the platform or
filesystem has no equivalent advisory lock, a writer MUST return
`lock_unavailable` without writing.

### W3. Atomic durable replacement

Under the lock, a writer MUST create a temporary file in the registry's
directory, preserve the registry mode, write the complete output, `fsync` the
temporary file, atomically rename it over the registry, and `fsync` the
directory. A crash before rename leaves the prior registry authoritative.
Orphan temporary files are ignored; an implementation MAY remove them under
the lock. A backup MUST NOT be restored automatically.

### W4. Ownership and preservation

A writer MUST change only fields it owns and only on the item it operates on.
It MUST NOT replace an entire existing entry object. Unknown members on the
document and entries, and array items and order outside the operation, MUST be
preserved. For a changed entry, all unknown members and all known members not
owned by the operation MUST survive. An operation with no semantic change
MUST perform no write: file bytes and generation remain exactly unchanged.

### W5. `index` operation

`index` takes one or more complete pending entries and their expected
generation. It inserts only entries whose `(stored_in_workspace, module_id)`
key is absent. Identity metadata for comparison consists of `module_id`,
`stored_in_workspace` (interpreted under I2 and compared in canonical form
under I1), `workspace_relative_path`,
`visibility`, `target_workspace`, `target_consumer`, and
`target_cycle_pattern`. `target_cycle_pattern` is included because
`seif-cli/internal/registry/write.go:BuildPendingEntry` records the module
header's target cycle pattern (defaulting it to `any`), so it affects how the
pending module is addressed by its consumer. Differences in `discovered_at`,
`indexed_at`, or any unknown
member (extension) do not change identity. Thus a matching key and matching
identity metadata is a no-op even when timestamps or extensions differ; the
existing entry MUST remain intact, including its timestamps and extensions.
If the whole batch is no-op, the writer MUST NOT write and MUST leave bytes and
generation unchanged. A key with different identity metadata returns
`collision`. An invalid entry returns `invalid`. If any item collides or is
invalid, the entire batch is rejected and no item is applied. If at least one
entry is inserted, the operation performs one atomic write and increments
generation once. In a mixed batch, matching existing entries stay intact
while only new entries are appended. `index` does not alter `created_at` or
`updated_at`.

### W6. Error codes

Writers expose these stable codes: `invalid_registry` (strict document or
duplicate composite key failure), `stale_generation` (plan generation
mismatch), `lock_timeout`, `lock_unavailable`, `collision` (existing key has
different identity metadata), `invalid` (operation payload violates its shape or
semantics), and `ambiguous_module_id` (ID-only lookup is not unique or a legacy
store prevents resolving a full key). An error MUST leave registry bytes and
generation unchanged.

### R7. Output serialization

Every successful write MUST serialize the complete document so that its bytes
equal the UTF-8 encoding of Python
`json.dumps(document, indent=2, ensure_ascii=False)`, where `document` keeps
the member order of the strictly read input (for example `json.loads` with
insertion-ordered dictionaries), plus the following. This is the form the Go
writer produces today (`seif-cli/internal/pyjson`, `Options{Indent: "  "}`).

- Indentation is two spaces per level; the separators are `,` followed by a
  newline between items and `: ` between a key and its value; there is no
  space before a comma or colon.
- Object member order is preserved as read; keys are not sorted. A member that
  the write creates is appended at the end of its object. Members created at
  the top level appear in this order, each only if it was absent: `workspaces`,
  `pending_modules`, `generation`. An existing `generation` keeps its position.
  An inserted pending entry lists the known members it carries in the order
  `module_id`, `visibility`, `workspace_relative_path`, `stored_in_workspace`,
  `target_workspace`, `target_consumer`, `target_cycle_pattern`,
  `discovered_at`, `indexed_at`, followed by its extension members in payload
  order.
- Strings escape only `"` and `\` and the C0 controls (`\b`, `\t`, `\n`,
  `\f`, `\r`, and `\u00xx` with lowercase hexadecimal for the rest). All
  other characters, including non-ASCII characters, U+007F, `/`, `<`, `>` and
  `&`, are written as raw UTF-8.
- Integers are written in decimal without exponent or fraction. An empty array
  is `[]` and an empty object is `{}`.
- There is no trailing newline: the document ends at its final `}`.

A no-op performs no write (W4), so its file bytes are the input bytes and are
not reserialized into this form. The `canonical_bytes_utf8` of the operation
vectors follow this rule for every write.

### R8. Host hard limits (additive host-tier ceiling)

`host_hard_limits` is an optional top-level object on the host registry
(`$SEIF_HOME/registry.json`) used as the single host-layer source of execution
ceilings for `SEIF-CONFIG-ASSETS-v1` (avoiding a separate host configuration
file). When `host_hard_limits` is present:

- It MUST be a JSON object with required integer `max_agents` in the inclusive
  range `[1, 9007199254740991]`.
- Optional `allowed_clients`, when present, MUST be an array of unique,
  non-empty strings.
- Optional `allowed_models`, when present, MUST be an array of unique,
  non-empty strings.
- Optional `reason`, when present, MUST be a non-empty string.
- Unknown members inside `host_hard_limits` remain permitted as extensions and
  MUST be preserved by writers under W4.

When `host_hard_limits` is absent, legacy registry readers and writers MUST
continue to accept the document; consumers that read host ceilings (such as
`SEIF-CONFIG-ASSETS-v1`) MUST treat absence as no host ceiling and record it as
`undeclared` in provenance; a present but malformed `host_hard_limits` still fails closed.

## Scope and non-claims

The host registry is an index. Its presence does not grant authority, prove
that a module exists, prove that it is authentic, or establish that a pending
module is valid or consumed. The governed workspace store remains the source
of truth for pending state. When `host_hard_limits` is present, it records the
operator's declared host-tier capacity ceiling and allowlist preferences; it
does not authenticate an operator, prove host hardware capacity, or grant agent
execution capabilities. This contract specifies serialization and index
operations; it does not migrate or rewrite module files.

## Compatibility

Documents without `workspaces` and/or `pending_modules`, as written by older
writers, remain readable: an absent collection reads as an empty array and does
not make the document invalid, while a present collection of the wrong type is
`invalid_registry`. A successful write against such a document writes both
collections (appended per R7) together with the new generation. A no-op leaves
them absent, exactly as it does not add `generation`.

Documents without `generation` remain readable as generation zero. Their
first successful change writes generation one. A no-op against such a
document MUST leave its bytes unchanged and MUST NOT add `generation`.
Implementations that cannot honor the shared lock or atomic durability
requirements MUST refuse writes. For `index`, an existing key with equal
identity metadata is compatible even when an older writer has different
timestamps or entry extensions. The existing object is preserved and the
operation is a no-op for that key.
