# Production Build Capability Profile

**Status** — DRAFT candidate; separate from role declarations and runtime authority. This profile is not part of Protocol v0.1 conformance.

**Wire schemas** — `seif.build-capability-profile.v1`, `seif.application-build.v1`

This contract addresses `seif-protocol#15`. It uses the stable identifier and digest conventions of `SEIF-ROLE-CAPABILITIES-v1` and the Layer 2 declaration candidate (`seif-protocol#43`) but does not depend on #43 for validity or resolution. It defines two linked objects: the exact MCP tools, governed skill versions, and context-source versions available to one application Build; and the outer Build manifest that binds those inputs to behavior, visual, Context Build, and composition-lock identities. A role declaration does not add capabilities to a Build, and neither object authenticates a role or grants resource authority.

## 1. Profile and identity

The capability profile is a closed JSON object with `schema`, `build`, `composition_lock`, `tools`, `skills`, `context_sources`, and `digest`. Its JSON Schema is `seif-schema/experiments/build-capability-profile/SEIF-BUILD-CAPABILITY-PROFILE-v1.schema.json`. The outer Build manifest has its own closed schema at `seif-schema/experiments/build-capability-profile/SEIF-APPLICATION-BUILD-v1.schema.json`. Candidate semantic vectors for both are in `seif-protocol-contract/corpus/071-build-capability-profile/`.

`build` identifies the application and immutable Build version. `composition_lock.digest` is `"sha256:"` plus lowercase SHA-256 over RFC 8785 JCS of the complete `seif.runtime.source-composition-lock.v1` JSON object (not the profile field wrapper). That lock remains the sole source of runtime-code and build-recipe pins. `context_sources` below pins content inputs consumed by the Build; it does not override code/runtime pins in the lock.

The profile's `digest` is `sha256:` plus lowercase SHA-256 over RFC 8785 JCS of the complete profile with `digest` omitted. A tool `descriptor_digest` is `sha256:` plus lowercase SHA-256 over JCS of exactly `{server_id,name,version,input_schema}`, where `input_schema` is the resolved MCP tool's JSON Schema object. A context-source `digest` hashes the exact resolved content bytes. A skill `version_digest` uses the asset `version_digest` defined by `asset-versioning.md` (JCS of the admitted version manifest). Readers MUST enforce the 1 MiB limit on raw UTF-8 document bytes before parsing, strict JSON (including duplicate-key rejection), the closed schema, and digest equality before use. Digests bind content; they do not authenticate, sign, approve, or prove provenance.

The outer `seif.application-build.v1` manifest binds `application_id`, `build_id`, and `version` to the profile's matching `build` identity and exact profile digest. It also pins exact `schema`, `id`, `version`, and digest for `behavior_release` and `visual_package` (`seif.view-app.v1`, whose `version` is the positive integer `1..1000000` defined by `view-manifest.md`), and `id`, `version`, and digest for every applicable Context Build in `context_builds` (emitted even when empty, sorted by `id` in UTF-8 byte order with unique `id`s), plus the exact composition-lock schema and digest. Its own `digest` is computed by the same JCS rule with that field omitted. A consumer MUST reject any mismatch between the manifest, profile, lock, or resolved artifact bytes. Changing `visual_package.digest` changes the outer manifest digest but MUST leave `behavior_release.digest` unchanged unless behavior source itself changed. Compatibility is exact in v1: a consumer MUST support every referenced artifact schema/version and reject any unsupported schema/version before materialization; no wildcard compatibility is implied.

Each Build manifest MUST pin this profile digest together with its behavior-release identity, visual-package identity, applicable Context Build identities, and composition-lock digest. Those artifact identities remain separate: changing a visual package MUST NOT change or rebuild the behavior release. A Context Build is the product-level immutable object described by the Workstation contract; this profile only pins its authorized source references and does not redefine Context Build semantics.

## 2. Declared inputs

`tools` is the complete set of MCP tools exposed by this Build. Each entry pins a logical `server_id` (never a URL), exact tool name and version, and the digest of the resolved descriptor/schema. The profile contains no endpoint URL or transport credential. At runtime the host resolves the server identity to a configured HTTP MCP endpoint, obtains the descriptor, and compares the exact descriptor digest before dispatch. Tool names are unique within a server; duplicate or conflicting pins are invalid.

`skills` pins governed asset IDs and exact version digests. A listed reference is a build input, not a grant and not a claim that a current production label is valid. Before governed use, the host obtains `workspace_id` and `environment` from the authenticated, currently selected workspace and active runtime configuration (never from the profile or manifest), replays the skill asset's append-only amendment history in inclusion order within that workspace/environment, and verifies that the current `production` label head equals the pinned `version_digest`, the version and transitive dependencies are unrevoked, and the `label_set` ratified decision reference and revision verify against the governed decision record. Missing, stale, revoked, unratified, or unavailable records fail closed. These checks follow `asset-versioning.md` and match the governed skill-resolution rules of `layer2-declaration.md` (`seif-protocol#43`), while `#43` remains a separate role/prompt declaration and is not a prerequisite to reading this profile.

`context_sources` pins source IDs, versions, digests, and `PUBLIC` or `INTERNAL` classification. Confidential material, credentials, secret values, host paths, and environment-variable values MUST NOT be embedded. A digest may identify content stored elsewhere; it does not authorize access to that content. Resolution remains subject to the source owner's grant and host policy.

All three arrays are emitted even when empty, sorted by stable identifier, and contain no duplicate IDs. Unknown fields, unknown tool identities, mismatched versions/digests, unresolved references, or malformed content fail closed.

## 3. Development and Build boundary

The development capability inventory and this Build profile are distinct inputs. A capability available during development MUST NOT be inferred into a Build. An accepted Build uses exactly its pinned profile; the runtime MUST NOT fall back to the development inventory when a profile is missing, malformed, stale, or unavailable.

The Build artifact and its runtime MUST NOT contain the SEIF CLI, host credentials, bearer tokens, API keys, or credential values. The application calls only the declared MCP tools over HTTP. The host-side MCP server may use its own credential references and runs under host policy; those references and values remain outside the Build artifact. The CLI, when required by an MCP server, runs only on the host side.

The host policy is external to the Build profile. Its tools, skills, and context sources MUST each be subsets of the corresponding exact profile entries, including versions and digests. The host MUST reject a policy that attempts to add an undeclared item; it MUST NOT silently widen, substitute a similarly named tool, or treat a declaration as authorization. Independently authorized capabilities are a separate set. The effective set is the intersection of profile, host policy, and authorization. Narrowing is monotonic: each layer may remove entries, never add entries absent from its parent set. Unknown, missing, stale, or unresolved inputs yield no capability.

At runtime, the host MUST match the full `(server_id,name,version,descriptor_digest)` tuple against the effective set before dispatch. An absent or mismatched tuple MUST fail closed before calling the MCP endpoint, with zero tool side effects. The runtime exposes no undeclared MCP tool from the development catalog or host registry.

## 4. Conformance

A producer MUST emit the exact closed shape, pin the composition lock and each capability input by digest/version, sort and deduplicate declarations, and compute the canonical profile digest. A reader MUST enforce strict JSON, raw UTF-8 byte limits, schema, digest, and cross-reference validity. Wire conformance vectors (`071-build-capability-profile`) and consumer runtime conformance MUST together prove all of the following with negative as well as positive cases:

1. The outer Build manifest binds the exact profile, lock, behavior-release, visual-package, and Context Build digests; changing only visual bytes leaves the behavior-release digest unchanged.
2. A declared MCP tool resolves through the host's HTTP MCP server only when its exact descriptor digest matches and it is independently authorized.
3. An undeclared or host-policy-removed tool is rejected before dispatch, even when it exists in the development inventory or host registry; the test records zero calls/effects.
4. Host-policy narrowing is tested independently for tools, skills, and context sources; any attempted widening is rejected.
5. Missing, stale, revoked, unratified, unavailable, or digest-mismatched skill/source/tool references fail closed.
6. Wire documents exclude inline credentials and URLs in `server_id`, and packaged Build/runtime artifacts contain no CLI binary or credential value and execute without the IDE.

## 5. Non-claims

This draft defines no authentication, approval, permission grant, production release channel, R2 publication, `stable/latest.json`, `seif-editor` distribution, or cryptographic provenance. A profile or manifest digest proves only canonical content equality. A separate governed consumer implementation must establish enforcement before a Build can claim conformance.
