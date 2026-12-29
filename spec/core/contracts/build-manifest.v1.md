# SEIF Build Manifest v1

**Wire schema:** `seif.build-manifest.v1`

**Status:** normative generic contract (ratified via `decision-2026-12-25-build-manifest-v1-promotion`, digest `sha256:43475f303af5d90314a889e8d145be14baf9eb9e780cb28a9d2bc40ff0d81a50`, `owner:c5fdab2564f735d1`, `2026-12-25T14:08:13.96485Z`; outside the Protocol v0.1 conformance baseline)

**Conformance corpus:** `seif-protocol-contract/corpus/079-build-manifest-v1/`

This contract defines the deterministic, digest-addressed build manifest
linking a project, its resolved `seif.composition.v1`, its transitive
`seif.package.v1` dependency closure, its source composition lock, pinned
runtime and optional SDK references, the effective configuration digest, and
requested capabilities. It contains no volatile timestamps, credentials, or
`CONFIDENTIAL`/`SECRET` material.

The keywords MUST, MUST NOT, and MAY are used as described by BCP 14.

## 1. Manifest shape

`seif.build-manifest.v1` is a closed manifest with `schema`, `digest`,
`project_ref`, `composition_ref`, `composition_lock`, `dependency_closure`,
`runtime_ref`, `sdk_ref`, `effective_config_digest`, and
`capabilities_requested`.

- `project_ref` MUST be a pinned `seif.object-ref.v1` with `kind: "project"`.
- `composition_ref` MUST be a pinned `seif.object-ref.v1` with
  `kind: "composition"`.
- `composition_lock` names `seif.runtime.source-composition-lock.v1` and the
  SHA-256 digest of the complete lock object.
- `dependency_closure` MUST contain at least one pinned `seif.object-ref.v1`
  with `kind: "package"`, sorted canonically by the UTF-8 byte tuple
  `(scope.kind, scope.id, kind, id)` with no duplicates.
- `runtime_ref` MUST be a pinned `seif.object-ref.v1`.
- `sdk_ref` is either `null` or a pinned `seif.object-ref.v1`.
- `effective_config_digest` is the SHA-256 digest over RFC 8785 JCS of the
  strict effective configuration JSON object.
- `capabilities_requested` lists requested capability references (may be
  empty), sorted canonically by the UTF-8 byte tuple
  `(scope.kind, scope.id, kind, id)` with no duplicates. A build manifest
  MUST NOT convert requested capabilities into grants.

## 2. Digest and reproducibility

The manifest `digest` MUST be `sha256:<hex>` computed over the RFC 8785 JCS
serialization of the complete manifest with only the top-level `digest` field
removed.

Volatile fields such as wall-clock timestamps, host paths, or random IDs are
excluded. Two builds executed over semantically identical inputs (including
JSON objects that differ only in whitespace or key order) MUST produce the
exact same `digest`.

The digest proves content equality, not approval, signature, provenance, or
deployment authorization.

## 3. Security and authority boundary

A build manifest is inert evidence of build inputs. It does not grant
authority, execute hooks, authorize deployment, or replace a domain executor
or composition lock. Producers MUST reject embedded credentials and
`CONFIDENTIAL`/`SECRET` markers before writing any build output directory or
manifest file, and diagnostics on failure MUST NOT leak secret values.

## 4. Compatibility

The v1 schema is closed (`additionalProperties: false` on all objects).
Unknown members are invalid. A breaking wire change requires a new major
schema identifier. Normative v1 status does not add this contract to the
Protocol v0.1 conformance baseline.
