# SEIF-PROJECT-v1

**Status:** normative v1 (`c20-decision-2026-12-28-sweep-lote-1` #5, rules 20 and 32). A project document joins project identity and
workspace composition with a declarative runtime. It is not a SEIF workspace
marker, Pod manifest, host registry, Compose file, or health report.

The keywords MUST, MUST NOT, and MAY are used as described in BCP 14.

## P. Document format

**P1.** A document MUST be a JSON object with `schema`, `profile`, `project`,
`workspaces`, and `runtime`. `schema` MUST equal `SEIF-PROJECT-v1`; `profile`
MUST be `default` or `full`. The project has a stable `slug` and a human-readable
`name`; `owner` and `purpose` MAY be declared.

**P2.** A reader MUST reject duplicate JSON keys, invalid UTF-8, non-JSON
numbers, and integers outside the interoperable range
`[-9007199254740991, 9007199254740991]`. A file validator MUST reject a file
larger than 1,048,576 bytes before reading or parsing it. An in-memory
validator MUST measure the RFC 8785 JCS form before schema or semantic
validation and reject a canonical form larger than 1,048,576 bytes.

**P3.** Unknown members MUST be rejected in this candidate version. Relative
identifiers and container paths MAY be used where their field says so. A
document MUST NOT contain an absolute host path, a secret value, or a credential
value.

## W. Workspaces and composition

**W1.** `workspaces` MUST contain one or more workspace declarations. Each has
a unique `key`, a `role`, an `identity`, a `store`, `access`, `room`, and
`context`. `role` describes the workspace's function in this project and does
not grant capabilities.

**W2.** `identity` MUST either name a non-empty `workspace_id`, or set
`generate_on_first_start` to `true`. A generated identity is created at the
first successful start and MUST be persisted for later starts. An identity
MUST NOT be inferred from a source repository, path, Pod membership, or role.

**W3.** A store MUST declare one of `local`, `volume`, or `clone-pull` as its
`kind`. A `local` store is the workspace's own store. A `volume` store names a
runtime volume. A `clone-pull` store declares the source workspace ID and the
engine URL/token environment-variable names used to clone on first
materialization and pull thereafter. None of these declarations proves that a
store exists or is reachable. A lite workspace MAY use a local marker and store
without Git.

**W4.** `access` MUST be `read` or `read-write`. Room and context scopes MUST be
workspace-local; one workspace declaration MUST NOT imply that another
workspace's room, context, or store is shared. These values describe intended
runtime behavior and do not authorize access.

**W5.** A `workspace_ref` relation MUST name existing source and target
`workspace_id` values declared by workspace identities and use one of
`CONTROL_OF`, `IMPLEMENTATION_TARGET`, or `PEER`, as in the SEIF CLI
workspace-ref vocabulary. A relation to a missing identity, or duplicate
workspace keys or identities, MUST be rejected. A generated identity can be
referenced after the first start assigns it. Relations preserve the distinction
in SEIF Compose between Pod
membership/materialization and governance-semantic `WorkspaceRef`: neither is a
grant, and a project relation does not materialize a workspace.

This is a project-specific relation contract. Generic directed relation
envelopes and the v1 ecosystem predicates are defined by
[`contracts/typed-relation.v1.md`](contracts/typed-relation.v1.md); W5's closed
vocabulary and project validation remain unchanged. No implicit conversion
between the two wire shapes is permitted.

## R. Runtime

**R1.** `runtime` MUST declare services, a private or trusted-tailnet network
mode, and credential declarations. Every service MUST have a stable name, a
role, an image reference pinned to a source commit, placement, ports, volumes,
and environment declarations. A service's environment values are either
non-secret literals or names of runtime environment variables; secret values
MUST never be embedded. `command`, when present, MUST be an argv array whose
first token is a non-empty executable; it MUST NOT be interpreted through a
shell or permit shell interpolation. Later argv tokens MAY be empty when that
is a meaningful argument value.

**R2.** A port exposed to the host MUST bind to loopback unless the document
declares `network.mode` as `trusted-tailnet` and names the tailnet trust basis.
The trusted-tailnet declaration records the owner's network mode; it does not
assert reachability, firewall behavior, client identity, or service health.

**R3.** Volume sources MUST be named volumes or logical workspace references.
Container targets MAY be absolute paths inside the declared image. Host bind
mounts and absolute host paths MUST NOT appear in a project document.

**R4.** A build credential MUST be declared by environment-variable name,
purpose, scope, and whether it is optional. The user supplies its value through
the process environment or a local ignored dotenv file. The generator MUST
pass a declared build credential to BuildKit as a secret and MUST NOT bake it
into an image or place its value in generated output. Every credential used by
a build or registry operation MUST have a declaration. A public base image may
make its credential optional.

**R5.** Image references MUST be tied to a source commit. The commit pin
identifies the declared build input; it does not prove the image was built from
that input or that a registry returned that image.

**R6.** A k8s placement MUST declare only a DNS-1123 namespace, a k3s image
reference fixed by `@sha256:<64 lowercase hex digits>`, and, for each machine
resource profile using a cluster, its DNS-1123 cluster name and host port from
1 through 65535. It MUST NOT declare a host path: the generator resolves the
cluster volume path at generation time. The host port MUST follow R2 and bind
to loopback unless the trusted-tailnet exception applies. This declaration is
available only to the `full` profile.

## F. Profiles

**F1. `default`.** The project MUST declare one runtime image containing the
CLI, daemon, Workstation, Studio, and LangChain SEIF API. It MAY declare one or
more services from that image. Every default service MUST use the same
`image.reference` and `image.pin`, MUST use container placement, and MUST have
a non-empty `command` argv that selects its entrypoint mode (for example,
`api`, `studio`, or `workstation`). The required components are the union of
the components declared by the default services; optional modes such as
`monitor` and `sandbox` are not required by this profile. Equality of image
reference and pin across services is a semantic validation requirement in
addition to JSON Schema validation.

The Workstation MUST run inside the image and listen on loopback. A proxy
inside the container MUST accept the published port and forward to that
loopback listener using the Workstation trusted-hosts control. A service mode
MUST NOT weaken these network boundaries. Restart, health checks, and signal
forwarding are the orchestrator's responsibility; the image is not required to
run an internal supervisor. Persistent state MUST use named volumes. The
profile MUST NOT declare a host daemon, a `~/.seif` mount, or a host bind mount.
The profile MUST NOT declare k8s placement while a `default` k8s renderer is
unavailable.

**F2. `full`.** The project MUST declare separate PostgreSQL and MinIO
services, SEIF Engine, SEIF Log, ingress, LangChain SEIF API, Studio, and a
Workstation placed on the host. Engine, Log, LangChain SEIF, and ingress MUST
be represented as services with commit-pinned images. Host-exposed ports MUST
follow R2. This profile describes the plain-b service topology; it does not
claim that the services have started or are healthy.

**F3.** A document MUST satisfy every requirement of its selected profile and
MUST NOT mix profile-exclusive placement or service requirements. Profile
validation is semantic and applies in addition to the JSON Schema. K8s
placement is permitted only in `full`; it is prohibited in `default` until a
`default` k8s renderer exists.

## C. Compatibility

**C1. `seif.runtime.v0` → `SEIF-PROJECT-v1`.** The source `project` becomes
`project.slug`; `workspace_id` becomes a workspace identity; `pins.file` is a
relative source reference, and the referenced workspace marker's member names,
Git URLs, relative paths, commit pins, and pin policies become
`runtime.source_pins.members`. Source `k8s` maps to
`runtime.orchestration.k8s`; `machines.<m>.k8s` maps to
`runtime.resource_profiles.<m>.k8s`. Commit-derived image tags MUST be retained with
their source commit. `registry` and `registry_auth` become runtime image
registry and a named build credential; `env` becomes named runtime/build input
references; `ingress`, `ollama`, `postgres`, `object_store`, services, machine
resource limits, ports, dependencies, health paths, volumes, build secrets,
commands, and migrations map to the corresponding runtime declarations. Each
source service field MUST either have a target field or be explicitly marked as
unsupported by a later contract revision; a conversion MUST NOT silently drop
it. The E38 vector records the source values and their target paths.

**C2. `seif.project-runtime.v1` → `SEIF-PROJECT-v1`.** The source `project`
maps to project identity; each `workspaces[]` item maps to a workspace
declaration including generated or fixed identity, store, access, room, and
context; `build` maps to the runtime image and build inputs/outputs; the source
network mode `project-private` is normalized to `private`; runtime sync,
networking, home/state volumes, host-daemon and host-mount flags map to
runtime declarations; `monitor` maps to a service and its workspace
references, measures, publication target, and interval. The vector records
each source value and target path. A conversion MUST preserve all source
information or report it as unsupported; it MUST NOT silently discard fields.

**C3.** These mappings document compatibility only. This candidate does not
rewrite either source document or prescribe when an implementation migrates.

## Scope and non-claims

The declaration does not grant authority or access, create a Pod or workspace,
prove a build's provenance, prove that any service is running or healthy, or
attest to a network peer. It contains no secret values and no absolute host
paths. Runtime observations and owner-controlled grants remain separate.
