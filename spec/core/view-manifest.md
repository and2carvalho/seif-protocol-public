# SEIF view manifest

**Status** — Candidate for interoperable implementation.

The keywords MUST, MUST NOT, SHOULD and MAY are used as described in
[BCP 14](https://www.rfc-editor.org/info/bcp14).

This profile defines four portable formats that let a player (the SEIF
Workstation, or any other renderer) present data that typed sources provide:

| Format | What it is | Who publishes it |
|---|---|---|
| `seif.view.v1` | A view manifest: views, panels, layout, variables, sources by type, interactions and references to operations | The producer of an application (a project, the lab, the Studio) |
| `seif.view-components.v1` | A component catalog: what a player can render, with the closed schema of each component's options | The player |
| `seif.view-source-type.v1` | A source type: parameters, response schema, data shapes, freshness and declared operations of one data producer | The producer of the data. A player uses it only after an operator installs it in the player's trusted registry (section 6.1) |
| `seif.view-app.v1` | An app package: an importable directory of views, the source types they require by id, version and digest, each file bound by digest | The producer of an application |

Candidate JSON Schemas live in `seif-schema/experiments/view/`. Conformance
vectors live in `seif-protocol-contract/corpus/059-view-manifest/`, outside
the conformance baseline.

The manifest is a presentation artifact. It describes what to show and where.
It never carries code, an address, a credential, a command or an absolute
path, and it never grants authority. A player that renders it reads data
through local bindings that an operator configured, and it executes nothing
that the manifest asks for by itself. What a source offers, and what an
operation does, comes only from the player's trusted registry of source types
and from the live response of the source (R24); a manifest or a package can
require a source type, never supply one. A schema check alone does not establish
these properties: the semantic rules of section 9 are normative and a
validator MUST implement them.

## 1. Conventions

- `H(b) = "sha256:" + lowercase_hex(SHA-256(b))`, with 64 hex digits.
- `J(x)` is the UTF-8 encoding of
  [RFC 8785 JCS](https://www.rfc-editor.org/rfc/rfc8785.html), with no BOM
  and no trailing LF.
- A file of any of the four formats is JSON, or YAML read as the JSON value it
  denotes under the rules of R1. `*.view.yaml` and `*.view.json` are view
  manifests. The JSON value is what the schemas and the rules apply to.
- An *id* is `^[a-z0-9][a-z0-9.-]{0,63}$`. Views, panels, sources,
  operations, variables, perspectives, interactions, tabs and regions use ids.
- A *version* of a component, a catalog or a renderer is `MAJOR.MINOR.PATCH`
  without pre-release or build metadata. Version `a` *satisfies* a required
  version `r` when both have the same major and `a >= r`, compared number by
  number.
- A *field path* is `name(.segment)*` (`catalog.dataset_preparation`,
  `ref.id`). It addresses a value inside a JSON response. It is never a JSON
  Pointer and never a file path.
- A *typed reference* is `kind:id` as in
  [`environment-graph.md`](environment-graph.md) section 2. This profile uses
  three kinds for `project.ref`: `project:<projectId>` (for a langchain-seif
  release, `project:lcs:<projeto>`), `workspace:<workspace_id>` and
  `external:<ns>/<id>` for a project that is not a SEIF resource.
- Epistemic states are the vocabulary of the environment graph: `KNOWN`,
  `OBSERVED`, `PROVEN`, `DERIVED`, `UNKNOWN`, `NOT_PROVEN`, `UNAVAILABLE`. The
  evidence envelope (`MEASURED`, ...) is a different layer. A panel that shows
  evidence MUST map it explicitly and MUST NOT mix the two vocabularies.

## 2. Three planes

An application has three independent planes:

1. **Application**: the project, its policy, authority and effective context.
2. **Execution**: releases, runs and operations, owned by the services that
   perform them.
3. **Presentation**: this profile.

A change to a view never changes policy, authority, context or a release. A
view has its own `id` and `version` and is outside the digest of any release.
When a view is made for one release it says so with `release.digest`, an
explicit link that the release does not know about.

## 3. `seif.view.v1`

```yaml
schema: seif.view.v1
id: carimbo.operations          # stable across versions
version: 3                      # integer, grows with each published change
title: Carimbó · operação editorial
compat: {renderer: 1.0.0, components: {resource-graph: 1.0.0, table: 1.0.0}}
project: {ref: "project:lcs:carimbo"}
release: {digest: "sha256:…"}   # optional link; the view is not in the release digest
provenance: {producer: langchain-seif-studio, generated_at: "2026-12-05T12:00:00Z"}
perspectives: [...]
variables: [...]
sources: {graph: {type: langchain-seif.project-graph.v1, binding: carimbo-lcs}}
views: [...]
panels: [...]
interactions: [...]
operations: [...]
exposure: {evidence: summary, redact: [payload]}
```

Required: `schema`, `id`, `version`, `title`, `compat`, `project`, `views`,
`panels`. A property that this section does not define MUST NOT appear,
except an extension key `x-<ns>` at the top level and in a panel (section
3.13).

### 3.1 Identity and compatibility

- `id` is stable for the life of the view. `version` is an integer from 1
  that the producer increases for each published change.
- `compat.renderer` is the renderer version the view needs. It is compared
  with `renderer.version` of the catalog (R16).
- `compat.components` maps each component type that a panel uses to the
  highest `version` among the panels of that type (R12). A player reads it to
  tell, before binding any data, which components it lacks.

### 3.2 Project, release, provenance

- `project.ref` is a typed reference (section 1). It names the project the
  view is about. It does not prove that the data belongs to that project.
- `release.digest` is optional. It links the view to one release. The release
  digest does not cover the view, and a view change never requires a new
  release.
- `provenance` is `{producer, producer_version?, source_revision?,
  generated_at?}`. It is a declaration, not an authenticated claim.
  `generated_at` is an RFC 3339 UTC timestamp with `Z`. `source_revision` is a
  git commit or a sha256 digest.

### 3.3 Perspectives

A perspective is `{id, title, views}`: a named group of views that a player
offers as one entry (Pesquisa, Operação editorial). A manifest adds
specialized perspectives. The universal perspective of the environment
(world, tree, graph, inspector) belongs to the player and is not described by
a manifest.

### 3.4 Variables

A variable is `{id, type, label?, default?, options?}`. `type` is closed:

| `type` | Value | Rules |
|---|---|---|
| `project` | A typed reference | `default` is a typed reference |
| `consumer`, `objective`, `run` | An identifier of that resource | |
| `time-range` | A relative window | `default` matches `^[1-9][0-9]{0,3}(m\|h\|d)$` |
| `enum` | One of `options` | `options` required; `default` is one of them (R14) |

`options` is allowed only for `enum`. A variable feeds a value only where the
manifest writes `{var: <id>}`: in a source parameter that the source type
declares bindable (R11), and in the `value` of a `filter` transformation. The
player holds the current value. It is not part of the manifest.

### 3.5 Sources and bindings

`sources` maps a source id to `{type, binding, params?}`.

- `type` is the id of a source type (section 6).
- `binding` is a local alias. The operator of the player maps the alias to an
  adapter, an address and a credential, outside the manifest. The manifest
  never carries any of them. Two manifests that use the same alias on two
  machines may read two different instances, which is the point.
- `params` are scalar values, lists of scalars, or `{var: <id>}`. When the
  context of validation has the source type (section 8), they MUST satisfy
  its `params` schema (R11).

The browser never talks to a source. The player's resolver reads the binding,
uses an allowed adapter, validates the response against the response schema of
the source type, stamps the read with `observed_at` and its origin, and hands
each panel only its output.

### 3.6 Views and layout

A view is `{id, title, description?, layout}`.

```yaml
layout:
  columns: 24
  regions: [{id: main, role: main}, {id: side, role: side, title: Inspector}]
  tabs: [{id: overview, title: Visão operacional}, {id: review, title: Revisão}]
  items:
    - {panel: team-graph, region: main, tab: overview, col: 0, row: 0, width: 14, height: 8}
    - {panel: project-inspector, region: side, col: 0, row: 0, width: 24, height: 18}
```

- The grid has exactly 24 columns. `col` is 0 to 23, `width` 1 to 24, `row`
  0 to 512 and `height` 1 to 64, in grid rows.
- The cell keys are `col`, `row`, `width` and `height`. They are not `x` and
  `y`, because `y` is a boolean in YAML 1.1 and R1 forbids it as a key.
- `regions` is optional. Each region has a `role` among `header`, `main`,
  `side`, `footer`, at most once each. Each region is its own 24-column grid.
- `tabs` is optional and applies to the `main` region (or to the whole grid
  when there are no regions). Cells in other regions persist across tabs.
- Coherence is mandatory (R6).

A layout is presentation. A cell position carries no topology, no identity and
no authority. A resource graph panel derives its own drawing from the data,
never from the manifest.

### 3.7 Panels

```yaml
- id: blind-spots
  title: Temas com menor cobertura
  component: table          # a type of the catalog
  version: 1.0.0            # the component version the options were written for
  source: coverage          # a source id
  output: themes            # an output of the source type
  transform: [{type: sort, field: coverage, order: asc}, {type: limit, count: 10}]
  options: {columns: [{field: theme, label: Tema}]}
  operations: [decide-approval]   # only for components that list operations
  fallback: {message: Fonte ainda não publicada., component: table}
```

- `component` is a core type (section 5.1) or a vendor type
  `x-<ns>.<type>`. `version` is required.
- `source` and `output` come together. `transform` requires a source.
- `options` MUST satisfy the options schema of the component when the catalog
  knows it (R9). The options schema of every component is closed, so an
  unexpected option, including one that carries an address, is refused.
- `operations` lists operation ids of the view that the panel shows. Only a
  component with `operations: true` in the catalog MAY have it (R9).
- `fallback` is `{message, component?}`. `message` is plain text that the
  player shows when the panel is `UNAVAILABLE`. `component`, when present, is
  a core component that can render the same output (R13). The fallback is
  never code and never a download.

### 3.8 Transformations

`transform` is applied in order to the output, by the player, after the
response was validated. The vocabulary is closed:

| `type` | Properties |
|---|---|
| `filter` | `field`, `op` (`eq`, `ne`, `lt`, `lte`, `gt`, `gte`, `in`, `contains`), `value` (scalar, list, or `{var}`) |
| `sort` | `field`, `order` (`asc`, `desc`) |
| `group` | `by`, `aggregate` (`count`, `sum`, `min`, `max`, `avg`, `last`), `field` (absent for `count`, required otherwise) |
| `pick` | `fields` |
| `limit` | `count`, 1 to 1000 |
| `format-unit` | `field`, `unit`, `decimals?` (0 to 6) |

Units: `none`, `count`, `percent`, `ratio`, `seconds`, `milliseconds`,
`bytes`, `steps`, `tokens`, `brl`, `usd`, `points`. A transformation changes
how data is shown, never its epistemic state: an aggregate of `OBSERVED`
items is `DERIVED`.

### 3.9 Interactions

An interaction is `{id, panel, trigger, do, ...}`. `trigger` is an event the
component of `panel` emits, `select` or `activate`. `do` is closed:

| `do` | Required | Effect |
|---|---|---|
| `navigate` | `view` | Open another view of the manifest |
| `select` | `target` | Select the same item in another panel |
| `filter` | `variable`, `from` | Set a variable to the field `from` of the selected item |
| `inspect` | `target?` | Open the inspector (the given inspector panel, or the player's own) on the selected resource |
| `invoke-operation` | `operation` | Ask the player to run a referenced operation, subject to section 10.2 |

A property that the row does not list MUST NOT appear. There is no free
target string, no URL and no script.

### 3.10 Operations

An operation is `{id, label?, ref: {source, id}}`. `ref.source` is a source
of the manifest and `ref.id` is an operation that the **source type**
declares (section 6) or, for a source type with `dynamic_operations`, that
the response lists. The manifest never grants authority: it has no field for
a role, a credential, a confirmation level or an effect. The effect, the gate
and the availability come from the entry of the source type in the player's
trusted registry and from the live response of the source (its
`operations[]`, for `seif.inspect.v2`), never from the manifest and never
from a package (R17, R24). Section 10.2 says what a player does with them.

### 3.11 Exposure

`exposure` is `{evidence?, redact?}`. `evidence` is `none`, `summary` or
`full`. `redact` lists field paths whose values the player replaces with
`REDACTED`. Exposure only restricts (R20).

### 3.12 Data shapes

A source type offers outputs, each of one shape. A component accepts shapes.
The set is closed:

| Shape | Data |
|---|---|
| `record` | One object. A component picks fields from it by option |
| `series` | A list of objects with an ordering field and numeric fields |
| `table` | A list of objects |
| `events` | A list of objects with a time field |
| `graph` | An object with a node list and an edge list |
| `tree` | A graph whose edges include containment |
| `resource` | One descriptor in the form of `seif.inspect.v2` |
| `queue` | A list of items with an id and a status |
| `evidence` | A list of evidence entries |
| `operations` | A list of operations with effect and availability |

An output names, in `fields`, which response fields play the roles of the
shape (`id`, `label`, `kind`, `time`, `value`, `max`, `status`, `epistemic`,
`nodes`, `edges`, `edge_from`, `edge_to`, `edge_relation`, `containment`).
This is how one component renders `langchain-seif.project-graph.v1`
(`de`, `para`) and `seif.graph.v1` (`from`, `to`) without code for either.

### 3.13 Extensions

A key `x-<ns>` MAY appear at the top level and in a panel, and a vendor
component type is `x-<ns>.<type>`. An extension key is valid only when the
catalog registers `<ns>` with a schema and the value satisfies it (R8). A
vendor component does not need a registered key to be referenced: an unknown
component resolves `UNAVAILABLE` (R16). No extension carries code.

## 4. Local personalization

A player MAY let a user move, resize or hide panels, choose tabs and keep
variable values. That personalization is local state of the player, keyed by
`(id, version, H(J(manifest)))`. It MUST NOT be written into the manifest,
MUST NOT be part of its digest, and MUST NOT be exported in an app package.
Exporting a view after an edit in the designer produces a new manifest with a
new `version`. Moving a panel locally changes no digest of the view and no
digest of a release.

## 5. `seif.view-components.v1`

```json
{ "schema": "seif.view-components.v1", "id": "seif-workstation.core", "version": "1.0.0",
  "renderer": {"name": "seif-workstation", "version": "1.0.0"},
  "components": [ { "type": "table", "version": "1.0.0", "title": "Tabela",
      "accepts": ["table"], "events": ["select", "activate"],
      "states": ["loading", "empty", "error", "unknown", "stale", "unavailable"],
      "operations": false,
      "options": {"type": "object", "additionalProperties": false, "properties": {…}} } ],
  "extensions": [ {"ns": "x-lab", "version": "1.0.0", "schema": {…}} ] }
```

- A component is `{type, version, title, description?, accepts, events,
  states, operations, options}`. A catalog lists one version per type.
- `accepts` is a list of shapes. An empty list means the component takes no
  source (`text`, `operation-launcher`).
- `events` is a subset of `select` and `activate`.
- `states` lists all six panel states: `loading`, `empty`, `error`,
  `unknown`, `stale`, `unavailable`. Every component MUST render each of them
  distinctly. `unknown` is a source value the source does not record; it is
  never filled. `stale` is data older than the freshness rule (R18).
  `unavailable` is a panel that cannot bind (R16) or a source that did not
  answer.
- `options` is an embedded JSON Schema, dialect 2020-12 implied, for a closed
  object (`type: object`, `additionalProperties: false`). It has no `$schema`
  and no `$id`, and every `$ref` is local (R21).
- `extensions` registers vendor namespaces with the schema of their value.

### 5.1 Initial catalog (normative example)

The initial catalog of the Workstation renderer (slice D) has exactly these
core types, version `1.0.0`, with the options schemas in the corpus file
`valid/components/seif-workstation-core.view-components.json`:

| Type | Accepts | Events | Operations | Options (closed) |
|---|---|---|---|---|
| `text` | none | none | no | `content` (plain text, up to 4000), `tone` |
| `metric` | `record` | `activate` | no | `field`, `label`, `unit`, `decimals` |
| `status` | `record` | `activate` | no | `field`, `label`, `tones[]` |
| `progress` | `record` | `activate` | no | `value_field`, `max_field`, `marker_fields`, `unit` |
| `table` | `table` | `select`, `activate` | no | `columns[]`, `row_key`, `page_size` |
| `timeseries` | `series` | `select` | no | `x_field`, `series[]`, `scale` |
| `timeline` | `events` | `select` | no | `time_field`, `label_field`, `kind_field` |
| `event-log` | `events` | `select` | no | `time_field`, `message_field`, `level_field`, `max_rows` |
| `resource-graph` | `graph` | `select`, `activate` | no | `layout`, `max_nodes` |
| `resource-tree` | `tree` | `select`, `activate` | no | `max_depth`, `show_counts` |
| `inspector` | `resource` | none | yes | `sections[]` |
| `review-queue` | `queue` | `select`, `activate` | yes | `id_field`, `title_field`, `status_field`, `priority_field` |
| `evidence-viewer` | `evidence` | `select` | no | `mode` |
| `operation-launcher` | none | `activate` | yes | `layout` |

These fourteen are the *core* types. Only a core type may be a `fallback`
component. `operation-launcher` lists the operations of its panel with their
state and reason. An operation that is not `AVAILABLE` has no active control.

## 6. `seif.view-source-type.v1`

A source type is what a data producer publishes. It carries no address and no
credential.

```json
{ "schema": "seif.view-source-type.v1", "id": "legal-training-lab.snapshot.v1",
  "version": "1.0.0", "title": "…", "producer": {"name": "legal-training-lab", "adapter": "http-json"},
  "params": {"type": "object", "additionalProperties": false, "properties": {}},
  "variables": {},
  "response": {"format": "legal-training-lab.snapshot.v1", "schema": {…}},
  "outputs": { "training-progress": { "shape": "record",
      "fields": {"value": "step_observed", "max": "horizon"},
      "epistemic": {"default": "OBSERVED"},
      "freshness": {"observed_at": {"from": "response", "field": "last_event.time"}, "max_age_seconds": 900} } },
  "freshness": {"observed_at": {"from": "response", "field": "generated_at"}, "max_age_seconds": 300},
  "operations": [ {"id": "training.pause", "label": "Pausar treino", "effect": "write_remote"} ] }
```

- `id` is `<ns>.<name>.v<n>`. The major version is part of the id; an
  incompatible change of the response is a new id.
- `version` is the `MAJOR.MINOR.PATCH` of this definition. `MAJOR` equals the
  `<n>` of the id (R22). A compatible change (a new output, a new declared
  operation, a clarified description) raises `MINOR` or `PATCH`. The digest of
  a definition is `H(J(value))` (R19); `(id, version, digest)` identifies it.
- `producer.adapter` is the adapter class the resolver uses: `seif.graph`,
  `seif.inspect`, `http-json`, `file-json` or `langchain-seif`. The address
  is in the binding.
- `params` is a closed embedded schema. `variables` maps a parameter name to
  the variable types that may feed it.
- `response.format` names the wire format. `response.schema` embeds its
  schema, or `response.registry` names a wire schema of a SEIF schema
  registry (`wire_schemas` of a `registry.json`). Exactly one of the two.
- `outputs` maps an output id to `{shape, title?, path?, fields?, epistemic,
  freshness?}`. `path` is a field path into the response; absent means the
  whole response. `epistemic.default` is the state of the output's data;
  `epistemic.field`, when present, is where each item carries its own state.
- `freshness` is `{observed_at, max_age_seconds}`. `observed_at` is
  `{from: response, field}` or `{from: resolver}`, when the response has no
  timestamp and the resolver stamps the read. An output MAY override it.
- `operations` lists `{id, label, description?, effect, gate?}`. `effect` is
  the class of `seif.inspect.v2`: `read`, `write_local`, `write_remote`,
  `account`, `unknown`. `gate` is the identifier of the gate the producer
  enforces before the effect (an approver role, an operator token). It is
  never a command. A `read` operation has no gate.
- `dynamic_operations: {path}` says that the response lists its own
  operations (as `seif.inspect.v2` does). Operations of the view that refer to
  such a source are resolved at read time.

The corpus has four example source types, built from what the producers emit
today:

| Id | Producer | Notes |
|---|---|---|
| `seif.graph.v1` | seif-cli `seif graph` | Response schema by registry; outputs `graph`, `tree`, `nodes`, `unknowns` |
| `seif.inspect.v2` | seif-cli `seif inspect` | `ref` bindable to `project`, `consumer`, `objective`, `run` variables; dynamic operations |
| `legal-training-lab.snapshot.v1` | `scripts/lab_observability.py` of the lab | Embedded response schema of the real snapshot; snapshot stale after 300 s, observed progress after 900 s (the constants of the lab); pause, continue and new experiment declared without gate |
| `langchain-seif.project-graph.v1` | `projeto grafo --json` of langchain-seif | Database node ids and free-text unknowns as of today; no operation; stamped by the resolver |

The default context of the corpus installs these four in the trusted registry
(section 6.1), each with its version and digest. The realistic examples of the
corpus use only these four: the lab console, and an editorial view of
Carimbó built from its langchain-seif project graph and the SEIF read model.
Source types that Carimbó itself would publish (coverage, indicators,
approvals) are not among them; they come with the Carimbó views of a later
slice, and the corpus uses their working names only in a vector of unknown
source types.

### 6.1 Trusted registry

A player has a **trusted registry** of source types. An entry is
`(id, version, digest, definition)`, where `definition` is a valid source type
with that `id` and `version` and `digest` is `H(J(definition))`. The key of
the registry is `id`: it holds at most one entry per `id`, whatever the
version or the digest (R25).

Only the operator of the player changes the registry, by one of two explicit
acts. Neither is part of any format of this profile: no manifest, package,
proposal, import or response can request, carry or trigger them.

- **Install** `(definition)` adds an entry. It is refused (R25) when the
  registry already has an entry with the definition's `id`, even with another
  version or digest, and the registry stays as it was. A second definition of
  an installed id never replaces, shadows or merges with the first.
- **Reinstall** `(id, replaces, definition)` is the only way to replace an
  entry. `replaces` is the digest of the entry the operator means to replace.
  It is refused (R25), and the registry stays as it was, unless the registry
  has an entry with that `id` and that digest, and `definition` is valid and
  has that `id`. Otherwise, in one step, the old entry is removed and the new
  one takes its place. A reinstall whose `replaces` does not match the current
  entry (a stale or forged replacement) changes nothing.

Installing or reinstalling a definition is a decision of the operator to trust
what it declares, including the effect class of each operation. So a player
SHOULD show the declared operations and their effects before an install, and,
before a reinstall, every operation whose effect or gate differs from the
entry it replaces.

The player checks the registry each time it loads it (R25). A registry that
fails is refused as a whole: the player uses none of its entries, so every
source type resolves as `SOURCE_TYPE_UNKNOWN` until the operator repairs it.
A player MUST NOT keep one of two entries with the same id, whether the
first, the last or the newest.

The registry is the only place where a player looks up a source type to
validate a standalone view (section 8), to bind a panel (R16) or to resolve an
operation (R17). A definition that arrives any other way (inside an app
package, in a manifest, from a source's response) is not in the registry and
gives nothing. The storage format of the registry is local to the player and
out of scope; its content, the two acts and its use are normative (R24, R25).

## 7. `seif.view-app.v1`

An app package is a directory. Its index is `seif-app.json`:

```json
{ "schema": "seif.view-app.v1", "id": "legal-training-lab.app", "version": 1,
  "title": "…", "project": {"ref": "external:legal-training-lab/legal-llm-training"},
  "provenance": {"producer": "legal-training-lab", "generated_at": "…"},
  "views": [ {"path": "views/console.view.yaml", "digest": "sha256:…"} ],
  "source_types": [
    {"id": "legal-training-lab.snapshot.v1", "version": "1.0.0", "digest": "sha256:…",
     "proposal": "source-types/legal-training-lab.snapshot.v1.source-type.json"},
    {"id": "seif.graph.v1", "version": "1.0.0", "digest": "sha256:…"} ] }
```

- A view `path` and a `proposal` are relative, lowercase, with no `.` or `..`
  segment. A view path ends in `.view.json` or `.view.yaml`; a proposal in
  `.source-type.json`.
- `digest` of a file is `H(J(value))`, where `value` is the JSON value the file
  denotes (R1). The same view in JSON and in YAML has one digest.
- `source_types` lists every source type the views use as a **requirement**
  `{id, version, digest}`: the exact definition the views were written for.
  A package can only require a source type. It never supplies one.
- `proposal`, when present, is the path of a bundled definition with that id,
  version and digest. A proposal is shown in the preview, so that the operator
  can read it and, as a separate act, decide to install it (section 6.1). A
  player MUST NOT use a proposal to bind a panel, to resolve an operation, to
  read an effect or to tell whether an operation is available (R24).
- The package carries no credential, no binding target, no absolute path, no
  personalization and no code. The digest of the package is
  `H(J(seif-app.json))`; it covers the files through their digests. The
  package as a whole is at most 1 MiB (R2).
- Import is a proposal too: the player shows a preview, the diff against what
  is installed, unknown components, and each requirement with its state
  against the trusted registry (satisfied, unknown, or installed with another
  version or digest), and opens the views only after an explicit acceptance.
  Import never installs a source type, never creates a binding, never stores
  a credential and never runs an operation.

## 8. Validation order and codes

A validator reports a set of codes. It checks, in order, and stops at the
first step that fails:

1. size (R2), before anything else: a file over the limit is reported as `R2`
   alone, and a validator neither reads nor matches any of its content;
2. reading (R1);
3. the JSON Schema of the format: failure is the code `SCHEMA`;
4. every semantic rule that applies to the format, reporting each rule that
   fails.

A view is validated in a context: the component catalog of the player and a
set of source type definitions. The trusted registry of that context has
passed R25; a registry that fails gives no definition. For a standalone view
the definitions are those of the trusted registry (section 6.1). For a view
of an app package they are the definitions its requirements pin (R23): a proposal of the package
whose id, version and digest match its requirement, or a registry entry with
the same id, version and digest. Using a proposal here only checks that the
package is coherent with what it proposes; it makes nothing trusted. Rules
that depend on a component or a source type apply only when the context has
it (in R9 to R13 *known* means present in this context); an unknown one is not an error, it is resolved by section 10, and
resolution always uses the trusted registry alone (R24).

## 9. Semantic rules

These rules are normative in addition to the schemas. R1 to R15 and R21 to
R23 refuse a file (R2 also refuses a package). R16 to R20 and R24 say what a
player does with a valid file. R25 refuses a trusted registry, or an act of
the operator on it.

**R1 · Reading.** A file is UTF-8 without a byte order mark. In any of the
four formats a validator MUST refuse:
- a duplicate key in an object;
- a number outside the interoperable profile of
  [`asset-versioning.md`](asset-versioning.md): a non-finite value, a nonzero
  literal that underflows to zero, or a value outside
  `[-9007199254740991, 9007199254740991]`;
- a key that is `on`, `off`, `yes`, `no`, `y` or `n` in any letter case,
  at any depth (they are booleans in YAML 1.1, so two readers disagree).

YAML is read as YAML 1.2 with the core schema, as one document, and a
validator MUST also refuse an anchor, an alias, an explicit tag, a merge key
`<<`, a key that is not a string, and `.inf` or `.nan`. A plain scalar that is
not null, a boolean, an integer or a float of the core schema is a string, so
`2026-12-05` is a string.

**R2 · Size.** A file is at most 262144 bytes (256 KiB) as supplied. An app
package is at most 1048576 bytes (1 MiB) as supplied: the sum of the sizes of
every file in its directory, `seif-app.json` included. A validator checks the
package total before it reads any file of the package, and reports `R2` alone
when the total is exceeded. R2 is evaluated before every other rule: a
validator measures the bytes as supplied before it reads, parses or matches
anything in them, so that the cost of every later rule is bounded by this
limit. An implementation that validates a value it did not read from a file
(an editor, a route that receives a manifest) measures the size of the file it
would write, or of the canonical form of the value, and applies R2 first.

**R3 · Limits.** A file nests objects and arrays at most 16 levels deep. The
schemas enforce the counts: views 32; panels 256; cells per view 48; sources
32; operations 64; variables 24; perspectives 12; interactions 128;
transformations per panel 16; tabs per view 12; regions per view 4; operations
per panel 16; components in `compat` 64. In a catalog: components 128,
extensions 32. In a source type: outputs 32, operations 64. In a package:
views 32, source types 32. Text: title 120, label 80, description 1000,
fallback message 300 characters.

**R4 · Unique identifiers.** Ids are unique within their scope: views,
panels, operations, variables, perspectives and interactions within a view
manifest; tabs and regions within a view; component types and extension
namespaces within a catalog; operations within a source type; source type ids
and file paths within a package. Source ids and output ids are object keys,
which R1 already makes unique.

**R5 · Referential integrity.** In a view manifest every reference resolves:
a perspective's views; a cell's panel, tab and region (of the same view); a
panel's source and operations; a variable named by `{var}` in a parameter or a
transformation; an interaction's panel, view, target, variable and operation;
an operation's `ref.source`. Every panel is placed in at least one view.

**R6 · Grid and layout coherence.** In every view:
- `col + width <= 24`;
- if the view declares `regions`, every cell names a region, and no role
  appears twice; otherwise no cell names a region;
- if the view declares `tabs`, every cell of the main region (every cell,
  without regions) names a tab, no cell of another region names one, and with
  regions there is a `main` region; without `tabs` no cell names a tab;
- no two cells with the same region and tab overlap;
- a panel is placed at most once in a view.

**R7 · Inert strings.** No string anywhere in a file, values and keys
included (also inside `options`, `params`, embedded schemas and `x-*`), may:
- contain a control character other than LF, or DEL;
- contain an absolute URL (`<scheme>://`) or the scheme `javascript:`,
  `vbscript:`, `data:`, `file:` or `blob:` (case-insensitive, at the start or
  after a character that cannot be part of a scheme);
- start, after leading spaces, with `/`, `\`, `~` or a drive prefix such as
  `C:\`; or contain an absolute user path (`/Users/`, `/home/`, `/root/`,
  `/etc/`, `/var/`, `/tmp/`, `/private/`, `/Volumes/`, `/opt/`, `/usr/`, `X:\`)
  after a character that cannot be part of a name;
- contain a `..` path segment;
- look like a command, by any of these structural patterns:
  - a shell operator anywhere: `;`, `|`, `&&`, `` ` ``, `$(`, `${`, `>` or
    `<(` (this covers `||`, `|&`, `>>` and `2>`);
  - a line that starts, after spaces or tabs, with `#!` (a shebang);
  - an option after a program token: a word of ASCII letters, digits, `_`,
    `.`, `+` or `-` that starts with an ASCII letter, at the start of the
    string or after white space (a line break included), then spaces or tabs,
    then `-` or `--` followed by an ASCII letter (`node -e`, `python -c`,
    `sh -c`, `bash -lc`, `ls --all`);
  - a line that starts, after spaces or tabs, with a listed program, in any
    letter case, followed by spaces or tabs and any argument (`deno eval …`,
    `CMD /c …`). The list: shells `sh`, `bash`, `zsh`, `fish`, `dash`, `ksh`,
    `csh`, `tcsh`, `cmd`, `powershell`, `pwsh`; interpreters `node`, `deno`,
    `bun`, `python`, `python3`, `perl`, `ruby`, `php`, `lua`, `osascript`;
    package and container runners `npx`, `npm`, `pnpm`, `yarn`, `pip`, `pip3`,
    `uv`, `docker`, `kubectl`; network and system programs `curl`, `wget`,
    `nc`, `ncat`, `ssh`, `scp`, `rm`, `dd`, `sudo`, `su`, `chmod`, `chown`,
    `kill`, `xargs`, `eval`, `exec`;
- contain markup: `<` followed by a letter, `!`, `/` or `?`.

In an embedded schema (the `options` of a component and the `schema` of an
extension in a catalog; `params` and `response.schema` of a source type), the
value of the keyword `pattern` and each key of `patternProperties` is a
regular expression. There `|` is alternation and is not a shell operator;
every other check of this rule applies to it.

No key may name a credential: `token`, `access_token`, `refresh_token`,
`id_token`, `api_key`, `apikey`, `password`, `passwd`, `secret`,
`client_secret`, `authorization`, `cookie`, `credential`, `credentials`,
`private_key`, `bearer`, `session`, or a name ending in `_token`, `_secret`,
`_password`, `_api_key` or `_apikey` (case-insensitive, `-` read as `_`).
The rule is lexical and structural on purpose: it refuses what looks like an
invocation instead of listing every program that could run one. It has known
false positives, which a producer avoids by writing the text another way:
- `Base data: 2026` (a scheme);
- `Treino > Loss`, `Perda; validação`, `Entrada | Saída` (shell operators);
- `Modo -rápido` (a word, a space and `-` with a letter read as an option);
- `Node pool`, `Docker images`, `Kill switch` at the start of a line (a
  listed program followed by an argument).

`Treino - etapa 2`, `Custo -5%`, `pré-treino`, `P&D`, `x < 5` and a title
that is only `node` or `Python` are inert. The corpus lists these cases one
by one (`inert_strings` of `059-view-manifest/index.json`). The rule does not
detect every secret value. A producer MUST NOT put one in any file of this
profile.

**Evaluation of the lexical checks.** A validator MUST evaluate every lexical
check of R7 on a string in time linear in the length of the string. The
patterns below are the normative form of those checks. Each one starts at the
start of a token: the start of the string (`^`), a character that cannot be
part of the token (`[^A-Za-z0-9+.-]`, `[^A-Za-z0-9_.~-]`, `\s`, `[/\\]`), or
the start of a line (flag `m`). None uses a backreference, a lookaround or a
lazy quantifier, so an automaton-based engine (RE2) and a backtracking one
(ECMAScript, Python `re`, PCRE) take linear time on them. Flag `i` makes the
pattern case-insensitive and `m` makes `^` match at the start of every line;
without `m`, `^` is the start of the string and `$` is its end (not before a
final line break). A validator MAY use another way to compute the same
result, such as a scanner, if it is linear too.

```r7-patterns
url         -   (^|[^A-Za-z0-9+.-])[A-Za-z][A-Za-z0-9+.-]*://
scheme      i   (^|[^A-Za-z0-9+.-])(javascript|vbscript|data|file|blob):
root        -   ^\s*[/\\~]
drive       -   ^\s*[A-Za-z]:[\\/]
path        -   (^|[^A-Za-z0-9_.~-])(/Users/|/home/|/root/|/etc/|/var/|/tmp/|/private/|/Volumes/|/opt/|/usr/|[A-Za-z]:\\)
dot-segment -   (^|[/\\])\.\.([/\\]|\n?$)
shebang     m   ^[ \t]*#!
option      -   (^|\s)[A-Za-z][A-Za-z0-9_.+-]*[ \t]+--?[A-Za-z]
program     im  ^[ \t]*(sh|bash|zsh|fish|dash|ksh|csh|tcsh|cmd|powershell|pwsh|node|deno|bun|python|python3|perl|ruby|php|lua|osascript|npx|npm|pnpm|yarn|pip|pip3|uv|docker|kubectl|curl|wget|nc|ncat|ssh|scp|rm|dd|sudo|su|chmod|chown|kill|xargs|eval|exec)[ \t]+\S
markup      -   <[A-Za-z!/?]
```

`url` finds an absolute URL: a scheme that is a whole token (it starts at a
letter, after a separator or at the start of the string) followed by `://`. A
run of characters that starts with a digit, `+`, `.` or `-` is not a scheme
(RFC 3986), as in `scheme`, so `1abc://` is not a URL for this rule. `root`
and `drive` apply to the string after its leading white space. The control
character check, the shell operators and the credential keys are not
patterns: they are a scan of the characters, a search for the listed
substrings and a comparison of a whole key.

The pattern `[A-Za-z][A-Za-z0-9+.-]*://` without the start anchor is not
conforming. It tries every position of a long run of token characters, and
the time it takes grows with the square of the length: 80 000 characters
without `://` took about 10 s in Python `re` and in V8. Because R2 limits a
file to 256 KiB and is evaluated first, a text of about 200 KB inside the limit
is the worst case a validator has to handle, and it MUST validate in less than
one second (`view-long-text` in the corpus `059-view-manifest`).

**R8 · Extensions.** Every `x-<ns>` key of a view manifest, at the top level
or in a panel, names a namespace that the catalog registers, and its value
satisfies the registered schema.

**R9 · Component binding.** For a panel whose component the catalog has in a
version that satisfies the panel's `version`: `options` (an absent `options`
is `{}`) satisfies the component's options schema; the panel lists
`operations` only if the component has `operations: true`; every interaction
on the panel uses a trigger in the component's `events`.

**R10 · Data binding.** For a panel whose component is known as in R9: a
component that accepts no shape has no source, and a component that accepts
shapes has one. For a panel whose source type is known: `output` is an
output of the source type. When both are known, the output's shape is one the
component accepts.

**R11 · Parameters.** For a source whose type is known: every parameter
written `{var: <id>}` is listed in the source type's `variables` and the
variable's type is one of those listed for it; the other parameters satisfy
the `params` schema, where a parameter bound to a variable counts as present.

**R12 · Compatibility summary.** `compat.components` has exactly the
component types of the panels as keys, and each value is the highest
`version` among the panels of that type.

**R13 · Fallback.** A `fallback.component` is a core type of section 5.1,
present in the catalog, and different from the panel's component. For a panel
without a source it accepts no shape. For a panel whose source type is known,
it accepts the shape of the panel's output.

**R14 · Variables.** The `options` of a variable are distinct. The `default`
of an `enum` variable is one of its `options`.

**R15 · Interactions.** At most one interaction per pair `(panel, trigger)`.
A `select` interaction targets another panel. An `invoke-operation`
interaction invokes an operation that its panel lists in `operations`.

**R16 · Resolution of components and source types.** A player resolves a
valid manifest against its catalog and its trusted registry (R24) without
running anything from the manifest:
- if the catalog's `renderer.version` does not satisfy `compat.renderer`, the
  view is `RENDERER_INCOMPATIBLE` and the player shows that instead of the
  view; otherwise it is `COMPATIBLE`;
- each panel is `BOUND`, or `UNAVAILABLE` with the first reason that applies:
  `COMPONENT_UNKNOWN` (the catalog has no such type), `COMPONENT_VERSION` (the
  catalog version does not satisfy the panel's), `SOURCE_TYPE_UNKNOWN` (the
  trusted registry has no entry for the panel's source type),
  `SOURCE_TYPE_MISMATCH` (the view comes from a package whose requirement for
  that source type does not match the registry entry's version and digest);
  see R24;
- an `UNAVAILABLE` panel shows its `fallback.message`, or a fixed placeholder
  without one. Its `fallback.component` renders the output instead when the
  panel has no source or its source type is trusted; otherwise the fallback
  is the message alone.
  A player MUST NOT fetch, load or evaluate code for an unknown component.

**R17 · Resolution of operations.** Each operation of the view is
`AVAILABLE`, `DEFERRED`, or `UNAVAILABLE` with a reason, by the first row that
applies. "The entry" is the trusted registry entry of the operation's source
type (R24); the manifest and the package are never consulted.

| Condition | State | Reason |
|---|---|---|
| The registry has no entry for the source type | `UNAVAILABLE` | `SOURCE_TYPE_UNKNOWN` |
| The view comes from a package whose requirement does not match the entry | `UNAVAILABLE` | `SOURCE_TYPE_MISMATCH` |
| The entry does not declare `ref.id` and has `dynamic_operations` | `DEFERRED` | resolved at read time, see below |
| The entry does not declare `ref.id` | `UNAVAILABLE` | `OPERATION_UNKNOWN` |
| `effect` is `read` | `AVAILABLE` | |
| `effect` is `unknown` | `UNAVAILABLE` | `EFFECT_NOT_CURATED` |
| No `gate` | `UNAVAILABLE` | `GATE_MISSING` |
| Any other effect with a `gate` | `UNAVAILABLE` | `WRITE_NOT_ENABLED` |

A `DEFERRED` operation is resolved when the resolver reads the source, from
the list at `dynamic_operations.path` of the live response, after the
response was validated against the response schema of the entry. For
`seif.inspect.v2` that list is `operations[]` (`environment-graph.md` section
6.2). By the first row that applies:

| Live response | State | Reason |
|---|---|---|
| Does not list `ref.id` | `UNAVAILABLE` | `OPERATION_UNKNOWN` |
| `effect` is `read` and `availability` is `OK` | `AVAILABLE` | |
| `effect` is `read`, any other `availability` | `UNAVAILABLE` | `SOURCE_UNSUPPORTED` |
| `effect` is `unknown`, absent, or not one of the five classes | `UNAVAILABLE` | `EFFECT_NOT_CURATED` |
| No `gate` | `UNAVAILABLE` | `GATE_MISSING` |
| Any other effect with a `gate` | `UNAVAILABLE` | `WRITE_NOT_ENABLED` |

The `gate` of `seif.inspect.v2` is a command. The player shows that a gate
exists and never runs or offers it.

In this version a player executes only `AVAILABLE` operations, and only
through the source's own surface. Every other operation stays visible with its
reason and has no active control. Enabling writes behind a human gate is a
later profile. A declared operation that is `AVAILABLE` by its entry MAY still
be reported unavailable by the source at read time, and then the player shows
that; the live response can only restrict what the entry allows.

**R18 · Freshness and epistemic state.** The resolver stamps every read
with `observed_at` (from the response field the source type names, or its own
clock for `from: resolver`) and the origin. A panel is `stale` when
`now - observed_at` exceeds the `max_age_seconds` of its output, or of the
source type when the output has none; the boundary itself is fresh. Data
carries the epistemic state of its output (per item when `epistemic.field`
is given). A player MUST show the state and the age, MUST NOT present stale
data as current, and MUST NOT turn a value the source does not record into
anything other than `UNKNOWN`.

**R19 · Digest.** The digest of a file of this profile is `H(J(value))` of
the JSON value it denotes. It is the identity of that exact content. Local
personalization (section 4) is not part of the value. A view is not part of
the digest of a release, and `release.digest` does not make it so.

**R20 · Exposure only restricts.** The effective exposure is the more
restrictive of the manifest and the player's policy: `none` before `summary`
before `full`, and the union of the redacted fields. A manifest can hide what
the player would show; it can never reveal what the player hides.

**R21 · Catalog.** Every embedded schema of a catalog (component options and
extension values) is valid JSON Schema 2020-12 and every `$ref` in it is local
(starts with `#`). A vendor component `x-<ns>.<type>` of a catalog has its
namespace in `extensions`.

**R22 · Source type.** The embedded `params` and `response.schema` are valid
JSON Schema 2020-12 with local `$ref` only. Every key of `variables` is a
property of `params`. The `MAJOR` of `version` equals the `<n>` of the id.
When the response schema is embedded, every output `path`,
`dynamic_operations.path` and every `observed_at.field` is **declared** in it,
segment by segment:
- start at the root of the response schema;
- for each segment, the candidates of the current schema are the schema
  itself, what a local `$ref` points to, every branch of `allOf`, `anyOf` and
  `oneOf`, and, when the schema has `items`, the item schema, so that a
  segment after an array applies to its items; this applies again to every
  candidate;
- the segment is declared when at least one candidate has it as a key of
  `properties`; the schemas of those properties are the current schema of the
  next segment;
- a name that only `additionalProperties` or `patternProperties` would accept
  is not declared, and neither is a segment below a schema without
  `properties` (an open object).

When the response is named by `response.registry`, a validator that holds
that registry schema MUST apply the same check to it, following its `$ref`
inside the registry.

**R23 · Package.** Every listed file exists; the directory holds no file
that `seif-app.json` does not list; every proposal is a valid source type and
every view is valid in the context of section 8 (their own codes are reported
too); each view `digest` is `H(J(value))` of its file; a proposal has exactly
the `id`, `version` and `digest` of its requirement; every view has the
package's `project.ref`; every source type a view uses is required in
`source_types`.

**R24 · Trusted source types.** A player resolves a source type only from its
trusted registry (section 6.1):
- a source type is *trusted* for a standalone view when the registry has an
  entry with its id, and for a view of a package when, in addition, the
  entry's `version` and `digest` equal the package's requirement;
- a panel or an operation whose source type has no entry is `UNAVAILABLE`
  with `SOURCE_TYPE_UNKNOWN`; one whose requirement does not match the entry
  is `UNAVAILABLE` with `SOURCE_TYPE_MISMATCH` (R16, R17). A player MUST NOT
  fall back to the entry it has when the requirement differs;
- the effect, the gate and the availability of an operation come from the
  trusted entry and from the live response of the source, never from a
  manifest and never from a package. A proposal (section 7) is never used to
  bind a panel or to resolve an operation, even when the registry has no
  entry for its id;
- importing a package never installs, replaces or changes a registry entry;
  only the operator's install and reinstall do (section 6.1, R25).

So a package that proposes `evil.control.v1` with an operation
`delete.production` declared `effect: read` gets that operation
`UNAVAILABLE` with `SOURCE_TYPE_UNKNOWN`, and a package that proposes another
definition of a trusted id, with a write reclassified as `read`, gets
`SOURCE_TYPE_MISMATCH`. The corpus has both cases.

**R25 · Registry.** A trusted registry (section 6.1), when the player loads
it, has at most one entry per `id`, whatever their versions and digests; every
entry's definition is a source type valid by sections 6 and 8, with no code;
and every entry's `id`, `version` and `digest` equal the `id`, the `version`
and `H(J(definition))` of its definition. A registry that fails is refused as
a whole and gives no entry. An install whose `id` is already in the registry
is refused, whatever its version. A reinstall is refused unless the registry
has an entry with its `id` and its `replaces` digest and the new definition is
valid with that `id`. A refused act leaves the registry unchanged.

So an operator registry that lists `legal-training-lab.snapshot.v1` twice,
the second time as `1.1.0` with `training.pause` declared `read`, is refused,
and its `pause-training` operation is `UNAVAILABLE` with
`SOURCE_TYPE_UNKNOWN`, never `AVAILABLE`. The corpus has this case, the same
collision with one version, and the install and reinstall acts.

## 10. States a player shows

### 10.1 Panel

| Resolution (R16) | Data state | Shown |
|---|---|---|
| `BOUND` | `loading`, `empty`, `error`, `unknown`, `stale` or the data | the component |
| `UNAVAILABLE` | none | the fallback, and the reason |

### 10.2 Operation

A player shows every operation that a panel lists, with its label, its state
and its reason (R17). It never draws an active control for an operation that
is not `AVAILABLE`.

## 11. What this profile does not assert

- **Authority.** A manifest grants nothing, and neither does a package. A
  reference to an operation is not a permission; the source and its gate
  decide. A source type a package bundles is a proposal, not a trusted
  definition (R24).
- **Authenticity.** `provenance` is a declaration. A digest identifies
  content; it does not say who made it. Signatures are a separate profile.
- **Consumption.** That a view was imported, opened or seen is not recorded
  by this profile.
- **Truth of the data.** A view shows what its sources say, with their
  epistemic state and age. It does not make a measurement valid, a benchmark
  meaningful or a result scientific. A panel title is not a claim about the
  data.

## 12. Out of scope

- The listener that serves a player, its session and its authentication.
- The adapters of the resolver and the format of a local binding.
- The storage format of the trusted registry and the user interface of
  installing or reinstalling an entry (their content, the two acts and their
  use are in section 6.1, R24 and R25).
- Execution of any operation other than `AVAILABLE` ones, and writes of any
  kind.
- The designer that edits a manifest, and the storage of local
  personalization.
- Signatures over a manifest or a package.
