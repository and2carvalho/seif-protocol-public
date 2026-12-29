# SEIF Package v1

**Wire schemas:** `seif.package.v1` and `seif.package-lifecycle.v1`

**Status:** normative generic contract (ratified via `decision-2026-12-21-contracts-v1-ratification`, DRAFT rev `sha256:de189c37155ecfe914fba3eb64621d378ff9c9a9ced847a54357f026a3e0cbb7`, ratified rev `sha256:53a126acd3e1afc63cfe8785bfdbaaeb684acc83a897881903c43d8653b65fae`, `owner:c5fdab2564f735d1`, `2026-12-21T21:49:39.31775Z`); outside the Protocol v0.1
conformance baseline

**Conformance corpus:** `seif-protocol-contract/corpus/076-package-v1/`

This contract defines a portable, declarative package manifest and a separate
lifecycle observation. The manifest describes identity, provenance/license,
dependencies, requirements, requested capabilities, content pins, and named
composition points. It never grants a capability or activates its content.
Importing a package means storing or making its bytes available as inert data;
it does not load code, run hooks, resolve authority, or alter runtime state.

The keywords MUST, MUST NOT, and MAY are used as described by BCP 14.

## 1. Package manifest

`seif.package.v1` is a closed JSON object with `schema`, `id`, `scope`,
`version`, `digest`, `origin`, `dependencies`, `requirements`,
`capabilities_requested`, `content`, and `composition_points`, plus the
optional additive member `provides` (section 1.1). The pair
`(scope.kind, scope.id)` is the namespace for the stable package `id`; it is
not an ownership or authority claim. `version` is a package version string.
`origin.source`
is a typed Object Reference to the source/issuer record; `origin.license` is
the license identifier or expression applicable to the package. A license
string records a declaration and does not prove that the source had the right
to grant it.

`dependencies` pin each required package by version and digest in a typed
Object Reference. `requirements` pin each runtime, platform, or resource
prerequisite in the same way. A reader MUST resolve the exact references and
check their bytes before composition; a missing, ambiguous, or conflicting
dependency or requirement leaves the package unvalidated. Neither dependency
nor requirement resolution may silently substitute another identity.

`capabilities_requested` is the set of capabilities the package asks its
consumer to consider. Each entry is a `seif.object-ref.v1`. The array is not a
grant, an effective capability set, a host policy, or an authorization
decision. Readers MUST keep requested capabilities separate from available,
authorized, and effective capabilities. A package manifest MUST NOT contain
capability grants, tokens, credentials, executable lifecycle hooks, or a
claim that a request was approved.

`content` pins each content object by Object Reference, media type, digest,
and byte size. The digest is SHA-256 over the exact content bytes and proves
only byte equality. No consumer may execute, load, or interpret content merely
because it is listed or imported. `composition_points` names stable extension
points with a typed reference and cardinality; it is descriptive and does not
install or bind a package into a composition.

The manifest `digest` is `sha256:` followed by lowercase SHA-256 over RFC 8785
JCS of the complete manifest with only `digest` removed. A digest is not a
signature or cryptographic provenance. Producers MUST emit arrays in UTF-8
byte order of their stable IDs and MUST reject duplicate IDs. Readers MUST
recompute the digest, validate every nested reference and content pin, and
reject unknown fields.

### 1.1 Provided ids (`provides`)

`provides` is an optional array of package ids (the `id` form in section 1)
that the package serves in place of a package of its own. Example: a component
package that runs a player inside itself declares `player`. When present, it
MUST be sorted in UTF-8 byte order, MUST NOT repeat an id, MUST NOT exceed 32
entries, and MUST NOT contain the package's own `id`. The member is covered by
the manifest `digest`. Omitting it is equivalent to an empty list.

`provides` is a declaration, not a grant. It never authorizes, activates, or
installs anything, and it confers no capability. A requirement that names a
provided id is judged against the providing package's exact version and digest,
never against a copy of the declaration. A reader that does not know this
member rejects the manifest (section 4), so a producer that adds `provides`
ships it together with a reader that accepts it.

## 2. Lifecycle observation

`seif.package-lifecycle.v1` is a separate snapshot that names the exact
package Object Reference and its manifest digest, the current lifecycle
`state`, its `previous_state`, and `observed_at`. States form this ordered
sequence:

`discovered → imported → validated → activated`

- `discovered`: a producer observed a package reference.
- `imported`: package bytes were copied or made locally available as inert
  data. No package code or hook ran.
- `validated`: manifest schema, digest, references, dependency constraints,
  content digests, and consumer requirements were checked successfully.
- `activated`: a consumer reports that a separate, owning authority accepted
  this exact package digest for a named composition.

Each lifecycle snapshot records one transition from the immediately preceding
state; it MUST NOT skip or reverse a state. A `discovered` snapshot has no
previous state. An `activated` snapshot requires `activation_decision` and
`composition_ref`, typed Object References to the domain decision and exact
composition. Consumers MUST resolve that decision through its owning
authority and confirm it binds the same package digest and composition before
treating activation as effective. Both references are null for earlier
states. The lifecycle snapshot alone, its digest, or an `activated` label
does not grant authority.

The manifest does not carry lifecycle state. This separation lets lifecycle
observations change without changing the identity digest of package content.
Lifecycle data is an observation supplied by its producer, not a signed
attestation unless a separate signature contract says so.

## 3. Reuse and boundaries

`layer2-declaration.md` (`seif.layer2.declaration.v0`, #43) remains the owner
of team/role/prompt declarations and governed skill-resolution rules. This
contract neither changes that wire format nor replaces its current label-head,
revocation, and workspace/environment checks. `build-capability-profile.md`
(`#15`) remains the owner of exact Build inputs, composition-lock pins, and
runtime host-policy narrowing. A package may reference those domain records;
this generic package shape does not redefine their resolution or enforcement.

Package manifests are data. A user interface, SDK, importer, registry, or
package manager MUST NOT become a second authority, persistent source of
truth, or executor by interpreting this contract. Activation and runtime use
remain with the existing domain authority and consumer path. Missing or
unknown information remains unresolved; it never widens access.

## 4. Compatibility and deprecation

The v1 schemas are closed. A compatible reader accepts only changes
explicitly documented as additive. Unknown v1 members are invalid; unresolved
or missing references remain unresolved and MUST NOT be substituted. A
breaking wire change requires a new major schema identifier. Deprecation
requires a dated notice, migration mapping, and consumer inventory before
removal. Candidate status does not activate the contract or add it to the
Protocol v0.1 baseline.
