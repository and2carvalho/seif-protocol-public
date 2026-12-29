# SEIF Identity Registry and Trust Snapshot v1

**Status:** accepted schema v1 (`c20-decision-2026-12-28-sweep-lote-1` #2, rules 20 and 32). **Human authority boundary:** signing the `snapshot-signer` delegation and configuring/rotating the federation trust anchor remain human owner operations (bootstrap); schema promotion grants no authority.
**Schema revision:** 1.1 (snapshot signer delegation).
**Wire identifier:** `seif.trust-snapshot.v1`.

This proposal defines the portable public record needed to resolve key purpose,
scope, lifecycle and offline trust. It does not define private-key storage,
credential issuance APIs, or production enrollment. Those belong to the local
keystore, Engine and CLI implementations after governance approval.

## 1. Identity and scope

The authority hierarchy is federation → organization → tenant → workspace →
principal. A principal is a person, node, role or service. Each object has a
stable opaque identifier and exactly one parent, except a federation root.
Names and hostnames are descriptive attributes, never identity keys. A
workspace is contained by one tenant; a tenant by one organization; an
organization by one federation.

Key purpose is explicit and closed: `owner-signing`, `governance-approval`,
`trust-snapshot-signing`, `role-signing`, `node-heartbeat`,
`service-authentication`, or `provenance-signing`. A key record binds one
public key to one principal, purpose, and narrowest applicable scope. Its
fingerprint is `sha256:` followed by lowercase hex SHA-256 of decoded public
key bytes. One
public key MUST NOT silently
inherit another purpose or scope. Deployments MAY use distinct keys for each
purpose even for the same principal.

An identity record and a key record are separate. The identity names the
subject; a key record states which public key can act for that subject, for
which purpose and scope, during what interval, and with what lifecycle state.
Every key record carries `issuer_principal_id`, `issuer_key_id`, and an
Ed25519 `signature` over the raw SHA-256 digest of
`SEIF-IDENTITY-KEY-RECORD-v1\n` followed by JCS with `signature` omitted.
The issuer must be a human authority for that scope. The initial owner record
is self-signed and accepted only when its public key matches the explicitly
configured trust anchor; later records cannot bootstrap a new root.

Each key record also carries `subject_kind` (`person`, `node`, `role`, or
`service`) so consumers validate public subject mappings without inferring
identity kind from key purpose. Key revocations carry a stable `revocation_id`;
authority grant revocations use the separate `authority_revocations` snapshot
array and also carry stable tombstone IDs. Organization and tenant registration
records are signed and scope-bound with `SEIF-ORGANIZATION-REGISTRATION-v1`
and `SEIF-TENANT-REGISTRATION-v1`, then persisted with issuer key and signature.

## 2. Authority and lifecycle

The human owner is the initial federation trust root. The owner signs every
top-level grant and every change that expands authority at federation scope.
An agent MUST NOT grant, delegate, admit, bind, or issue authority to another
agent. A lower-scope administrator may issue or revoke records only within
authority already granted to that human or service, and cannot widen scope,
purpose, tier, or lifetime beyond the parent grant.

Key states are `active`, `revoked`, `superseded`, and `expired`. Revocation is
monotone and names the key, scope, effective time, issuer and reason code. A
revocation record is an append-only tombstone: every later snapshot for an
overlapping scope MUST retain it. If a key record says `active` while an
applicable revocation tombstone exists, the effective state is revoked and
the snapshot is invalid for authority decisions until reconciled online. A
rotation creates a successor record and an overlap interval; it does not
rewrite prior evidence. The old public key and its immutable record remain
available for historical signature verification. A revoked key cannot be
used for new authorization after the revocation is effective. Historical
signature verification alone does not prove that a signature was made before
revocation; that requires separately trusted time evidence.

Private keys never enter the registry or snapshot. They remain in the local
SEIF_HOME keystore, preferably backed by the operating-system keychain. The
Engine registry stores public keys, fingerprints, lifecycle, grants,
principals, memberships and revocations. Its logical data is isolated by
organization and tenant at the server boundary; a separate physical database
per tenant is not required by this contract.

## 3. Trust snapshot

`seif.trust-snapshot.v1` is a signed, closed JSON object containing:

- a monotonically increasing sequence within its declared scope;
- the exact ordered federation → organization → tenant → workspace scope
  chain (a root snapshot may end at a higher level; no level may repeat or be
  skipped);
- issue time and two expiries: `authority_valid_until` no more than 15 minutes
  after issue, and `read_valid_until` no more than 24 hours after issue;
- the signing key identifier and digest of the canonical unsigned payload;
- an owner-signed delegation that authorizes the Engine service key to sign
  snapshots for this exact scope;
- the scoped public key, principal, membership, grant and revocation records
  needed by a consumer.

`key_statuses`, when present, is a service-signed projection of key tombstones
that are effective at `issued_at`. It is optional for compatibility with
earlier `seif.trust-snapshot.v1` snapshots; a publisher implementing this
proposal emits it, including an empty array when no key tombstone is effective.
Each entry contains `key_id`, `state: "revoked"`,
and the tombstone's `effective_at`. The Engine does not rewrite the `state`
inside an authority-signed key record: that field remains covered by the
record's original signature. Consumers validate `key_statuses` against the
snapshot's key revocation tombstones and use it as the effective status at
snapshot issuance. Consumers reject duplicate `key_id` values in
`key_statuses`; JSON Schema validates the entry shape, while this uniqueness
and tombstone correspondence are semantic checks. A tombstone that becomes
effective after issuance does not retroactively change the signed snapshot's
projection; it still blocks current authority when observed, while preserving
historical verification.

The digest is SHA-256 over the UTF-8 bytes of
`SEIF-TRUST-SNAPSHOT-v1\n` followed by RFC 8785 JCS serialization of the
complete object with `digest` and `signature` omitted. This domain prefix
separates snapshot signatures from other SEIF signed objects. The Ed25519
signature is over the raw 32 digest bytes, following the existing
SEIF-EVIDENCE-v1 PSR-6 signing rule. The signer key must have purpose
`trust-snapshot-signing`, be active, and match the delegate key in
`signer_delegation`. Only `signer_delegation` authorizes a key to sign a
snapshot; grants cannot confer this purpose or capability. A verifier checks
the delegation signature against an
explicitly provisioned owner trust anchor, then checks the snapshot signature
against the delegated service public key. Trust-on-first-use is not
permitted. The schema checks structure
only: implementations MUST independently verify canonicalization, digest,
signature, signer authority, scope containment and time constraints. They
check that both expiry timestamps follow `issued_at`, authority expiry is at
most 15 minutes after issue, read expiry is at most 24 hours after issue, and
authority expiry is no later than read expiry. They parse calendar-valid UTC
timestamps; the schema pattern alone cannot validate calendar dates.

`signer_delegation` is signed once by the human owner during bootstrap. Its
`issuer_key_id` must resolve to an active, non-revoked owner key whose key
purpose is `owner-signing`; `issuer_principal_id` identifies that human owner.
It binds the Engine service principal, service public key, capability purpose
`snapshot-signer`, and exact scope chain. The delegated public key record in
`keys[]` must match its ID and bytes, have purpose `trust-snapshot-signing`,
be active and belong to `service_principal_id`. The snapshot's `signer_key_id`
must equal the delegation's `delegate_key_id`, and its `scope_chain` must
equal the delegation chain exactly. Its Ed25519 signature is over the
raw SHA-256 digest of `SEIF-SNAPSHOT-SIGNER-DELEGATION-v1\n` followed by JCS
of the delegation with `signature` omitted. Its maximum validity is 90 days;
the owner renews or replaces it before expiry. The bootstrap package carries
the owner trust anchor and this delegation together. The Engine's matching
service private key is a runtime secret in the container environment, never
in PostgreSQL, API output, logs, or tracked files. Its only authority is
signing trust snapshots; it cannot issue grants, revoke keys, admit subjects,
or bind principals.

The owner can end a delegation early with a separate
`seif.snapshot-signer-revocation.v1` record signed by the same active owner
key lineage over the raw SHA-256 digest of
`SEIF-SNAPSHOT-SIGNER-REVOCATION-v1\n` followed by JCS without `signature`.
The revocation issuer may be any currently active `owner-signing` key for the
same owner principal, including a successor after owner-key rotation. A
revoked owner key invalidates all delegations it issued; the successor owner
key must issue a new delegation.
The Engine exposes the latest owner-signed revocation through a separate
delegation-status endpoint; clients check it independently of the snapshot
signer. A compromised signer cannot suppress that signed status when a client
is online. Offline authority decisions remain bounded by the 15-minute
snapshot TTL, and stale snapshots cannot establish current trust after their
read TTL. On compromise, the owner revokes the delegation, creates a new
service key/delegation, and consumers reject the old delegate once the signed
revocation is received.

Key and grant revocation records are append-only tombstones. A consumer
persists every verified tombstone and rejects later snapshots that omit one
for an overlapping scope. The Engine also serves the signed revocation feed
independently of snapshots; consumers fetch it for online authority decisions
and compare it with their persisted high-water state. Offline consumers can
use only their persisted tombstones and a snapshot within the authority TTL;
after that TTL, authority decisions fail closed. The feed does not claim to
make a compromised online service trustworthy; cryptographic status records
must be retained by the consumer once received.

Verifier time checks require `issued_at` and both snapshot expiries to fall
inside the delegation's `[not_before, expires_at]` interval, in addition to
the snapshot TTL limits. The owner issuer key must be valid and active at the
delegation's signing time and at verification time; revocation cascades to
delegations issued by that key. The consumer uses its own trusted UTC clock:
`issued_at` may be no more than 60 seconds in the future and no more than 15
minutes in the past at receipt. It records receipt time and enforces authority
and read expiry against that clock, not only against signer-asserted time.
If trusted time is unavailable, authority decisions fail closed.

Grants bind an issuer key, subject principal, scope, purposes, and
`not_before`/`valid_until`. A root grant is marked `root_grant: true` and
signed by the human owner. A non-root grant is marked false and names its
parent grant. The issuer key must be authorized by that parent, and the child
grant must narrow its scope, purposes and validity. Each grant has an Ed25519
signature by its issuer key over the raw SHA-256 digest of
`SEIF-AUTHORITY-GRANT-v1\n` followed by JCS of the grant with `signature`
omitted. Grant verification checks the full parent chain. No principal of
kind `agent` is issuable authority; agents are not a principal kind in this
contract. Tier entitlement is not asserted by this snapshot version; the
Engine applies its separate tier policy when evaluating a grant.

Each grant and revocation must carry its own valid signature from its
authorized human issuer. A consumer MUST reject a snapshot if any included
grant or revocation lacks a valid signature or issuer authority, even when
the enclosing snapshot signature is valid. The service snapshot signer only
attests that registry state was read; it cannot make an unsigned authority
record valid.

Each revocation is individually signed by `issuer_key_id`, over the raw
SHA-256 digest of `SEIF-KEY-REVOCATION-v1\n` followed by JCS of the
revocation with `signature` omitted. The issuer must hold authority to revoke
that key at the stated scope and effective time. A snapshot signature alone
does not substitute for the issuer check.

The 15-minute authority expiry and 24-hour read expiry are initial c20
operational limits, not permission to use stale data. Before authority expiry,
offline consumers may make only decisions supported by the cached signed
records. After `authority_valid_until`, operations that grant, widen, revoke,
admit, bind or otherwise decide current authority require a live registry
check. After `read_valid_until`, cached records are stale and may be displayed
only as stale historical information; they cannot establish current trust.

Sequence is independent for each exact `scope_chain`; its final element is the
snapshot scope. Sequence 1 has no predecessor. Each later snapshot includes
`previous_digest`, equal to the accepted digest at sequence minus one. An
offline consumer bootstraps from sequence 1 or a separately provisioned,
owner-signed checkpoint, and catches up only by validating each link from its
cached sequence. Online recovery obtains an owner/authority-verified current
checkpoint from the Engine and records it as the new high-water mark.
Consumers persist the greatest accepted sequence and digest per exact scope.
They reject a missing or mismatched predecessor, lower sequences, the same
sequence with a different digest,
invalid signatures, malformed scope chains, or expired authority data for
authority decisions. An equal sequence with the same digest is an idempotent
replay. A detected fork or rollback fails closed and requires online
reconciliation against the configured trust anchor.

## 4. Sources of truth and local operation

The Engine is the online source of truth for public identity and authority
state. The signed snapshot is a bounded offline cache, not a second writable
registry. Human owner and authority private keys remain in local
SEIF_HOME/keychain and are never exported. The sole server-side private key
exception is the delegated snapshot signer, held as an Engine runtime secret
only. Rotation publishes a successor public key and obtains a fresh owner
delegation before switching the runtime signer, then revokes the predecessor
through the Engine. Revocation is included in subsequent snapshots and must
invalidate cached authority as soon as a newer signed snapshot is received.

Backup and recovery of the owner key require a separately approved recovery
procedure with human custody and tested restoration. Neither an agent nor an
ordinary tenant administrator can recover or replace the federation root.

## 5. Migration and compatibility

Migration uses expand → backfill → contract. Existing owner, act, role,
heartbeat, service and provenance keys are imported as purpose-tagged legacy
records with immutable aliases. Existing signed decisions, charters and
evidence are not rewritten; old public keys remain resolvable for historical
verification. New issuances use registry identifiers and the narrowest scope.
Removal of a legacy store is allowed only after its consumers have migrated,
rollback has been exercised, and a governance request accepts the retirement.

The existing SEIF-ENVELOPE and SEIF-EVIDENCE formats remain unchanged. This
proposal introduces a separate object and does not claim compatibility or
ratification in Protocol v0.1.

## 6. Proposal revision 1.1 — delegated snapshot signer

Revision 1.1 replaces the earlier owner-per-snapshot signing assumption. It
remains a proposal, not a Protocol v0.1 baseline. An owner signature is
required for bootstrap/renewal of the narrowly scoped
snapshot-signer delegation, not for each 15-minute or 24-hour snapshot. Every
grant and revocation remains signed by its authority issuer. This makes
snapshot publication autonomous without giving the service key authority to
mutate identity or trust state.

## 7. Schema boundary

The accompanying `seif.trust-snapshot.v1.schema.json` rejects unknown fields
and describes public data only. It cannot establish cryptographic validity,
authorization, trust-anchor provisioning, monotonic storage, clock quality,
or revocation propagation. Conformance vectors and cross-implementation
verification are required before promotion to a Protocol Baseline Candidate.
