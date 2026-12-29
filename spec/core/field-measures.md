# SEIF field measures

**Status** — Candidate for interoperable implementation. Outside the Protocol v0.1 conformance baseline.

The keywords MUST, MUST NOT and MAY are used as described in
[BCP 14](https://www.rfc-editor.org/info/bcp14).

The field measures are numbers about point sets and families of sets that a
caller supplies: the ruler, the planar convex hull perimeter, the mean width,
the incremental cost of adding points, the sunflower test and a baseline
affinity score. This document defines the inputs, the outputs, how exact each
measure is and how an estimate is compared. Reference vectors are in
[`seif-protocol-contract/corpus/058-field-measures.json`](https://github.com/and2carvalho/seif-protocol-contract/blob/main/corpus/058-field-measures.json).

## What this document does not claim

- A measure is not semantics. It does not say that two resources are similar,
  related or close in meaning.
- A measure is not authority. Nothing here grants, widens or withdraws
  membership, eligibility or permission. A convex hull is a number about a
  point set. It is not membership of a resource in a region, and it is not an
  authorization.
- This document defines no spatial scheme. It does not say where a resource
  lives, what the axes of a space are or how a coordinate is assigned. An
  implementation computes over the points and identifiers the caller passes in
  and MUST NOT invent, store or infer positions.
- The layout of a view, the logical SEIF coordinate, a context space and a
  weight space are distinct spaces. A point set belongs to one of them, and the
  caller names which. These measures never convert between them.
- Geometry only orders items that are already eligible and optional. An
  implementation MUST NOT use a measure to decide eligibility.
- An edge derived from a field measure is an inferred edge. A consumer
  that records one MUST mark it `INFERRED` and MUST NOT present it as
  observed.

## Inputs

A **point** is a finite vector of IEEE 754 binary64 numbers. A **point set** is a
non-empty list of points of one dimension *d*. Duplicate points count once.
An implementation MUST refuse, with a distinct error code:

- an empty set, a dimension below 1 or above 256, points of different
  dimensions;
- a coordinate that is not a finite number (JSON has no NaN or infinity; a
  string, null or boolean in place of a number is refused as well);
- a coordinate whose magnitude exceeds `1e150`, which keeps every square,
  cross product and dot product of the supported sizes inside binary64;
- more than 20000 points in one set, which bounds the quadratic diameter.

A **family** is a list of sets of non-empty strings (at most 1024 bytes each),
with at most 100000 sets and 5000000 elements in all. An element repeated inside
one set counts once. Sets are kept as given: repeated sets are not merged.

An implementation MAY accept lower limits only if it reports the limit as an
error code. Its limits MUST NOT exceed these.

## Measures

### Ruler

`distance(a, b)` is the Euclidean distance of two points of one dimension.
`diameter(S)` is the largest distance between two points of `S`, and 0 when `S`
has one distinct point. Both are exact.

### Convex hull perimeter and mean width

For a planar set (`d = 2`) the hull is the convex hull of the distinct points.
Points on an edge are not vertices. One distinct point has one vertex and
perimeter 0. A collinear set has two vertices, its extreme points, and
perimeter twice their distance (the closed polygon runs there and back).

`mean_width(S)` is the normalized mean width

```
w(S) = sqrt(2π) · E[ max_{x in S} <g, x> ],   g ~ N(0, I_d)
```

On the line (`d = 1`) it is exact and equals `max(S) - min(S)`; a single
distinct point gives 0, and repeated points collapse. In the plane it is exact
and equals `perimeter(hull(S)) / 2`. A segment gives its length and a single
point gives 0. Normalized this way, `w` of a segment is
its length in every dimension and `w` of the unit cube of dimension *d* is *d*.
Properties an implementation MUST satisfy up to its tolerance:

- invariance under rotation, reflection and translation (in expectation from
  `d = 3`; exact for `d = 1`, where it is invariance under translation and
  reflection, and for `d = 2`);
- `w(k·S) = k·w(S)` for `k > 0`;
- adding a point never decreases `w`;
- in the plane, `diameter(S) <= w(S) <= (π/2)·diameter(S)`.

For `d >= 3` the value is an estimate (see Exactness).

### Incremental cost

Given a planar initial set and an ordered list of batches of points, step *i*
reports `before` (the mean width of the initial set and batches `0..i-1`),
`after` (adding batch *i*) and `delta = after - before`. An empty batch costs 0.
The total is the last `after` minus the mean width of the initial set. `delta`
is never negative beyond rounding. The measure is planar: other dimensions are
refused.

### Sunflower

A family of sets is a **sunflower** when it has at least two sets, a **core** is
contained in every set, and the **petals** (each set minus the core) are pairwise
disjoint. Petals may be empty. For two or more sets the core of a sunflower is
the intersection of all the sets: an element held by every set and absent from
the core would sit in every petal and so in two of them.

A test answers `is_sunflower` with a `reason`:

| Reason | Meaning |
|--------|---------|
| `SUNFLOWER` | Positive. `petal_sizes` lists the petals in family order. |
| `FAMILY_TOO_SMALL` | Fewer than two sets. There is no core. |
| `CORE_NOT_COMMON` | A candidate core is not contained in every set. |
| `PETALS_OVERLAP` | An element outside the core is held by two or more sets. |

The reasons apply in this order. A negative answer carries a `witness`: the
smallest offending element by UTF-8 byte order, and 0-based indexes into the
family as given: for `CORE_NOT_COMMON` the first set that lacks the element,
for `PETALS_OVERLAP` the first two sets that hold it. Without a candidate the
core is the intersection. With a candidate, the test also fails when the
candidate is smaller than the intersection (`PETALS_OVERLAP`) or not common
(`CORE_NOT_COMMON`).

The test is exact and takes time linear in the total size of the family. An
implementation MUST NOT enumerate subfamilies to answer it. Searching a
subfamily of a requested size is a different problem and is not part of this
profile.

### Affinity baseline

For one located item:

```
score = gravity / (1 + d(location, actor)) + magnetism / (1 + d(location, agent))
```

rounded to 12 decimal places (the exact binary value, correctly rounded). `d` is
the Euclidean distance. Positions are finite with `|x| <= 100` and `|z| <= 100`
and weights are finite in `[0, 100]`, the limits of the context engine's
spatial selector. The weights are explicit: the historical engine defaults a
missing weight to 1 and the langchain-seif selector to 0, so this profile
applies no default and refuses an item without them.

A ranking orders located items by descending rounded score; equal scores keep
the input order. Items without a position are not scored and follow the located
ones in input order. A ranking contains every input identifier exactly once.
Identifiers MUST be unique and non-empty. The score is a baseline for comparison
with other measures. It only reorders items the caller already holds as eligible
and optional.

## Exactness

Every measure above is **exact** except the mean width of a set with `d >= 3`,
which is **statistical**. The mean width is exact for `d = 1` and `d = 2`; an
implementation MUST NOT estimate it by Monte Carlo there. The result for `d = 1`
carries no `hull` object.

**Exact** results are IEEE 754 binary64 computations. An implementation matches
the vectors with `|actual - expected| <= absolute + relative·|expected|`, with
`absolute = relative = 1e-12`. Integers, strings, booleans and lists compare
exactly. An implementation SHOULD avoid fused multiply-add where it changes a
sign (hull orientation) or a tie.

**Statistical** results are the estimate

```
w_hat = sqrt(2π) · mean_s( max_{x in S} <g_s, x> ),   g_s ~ N(0, I_d), s = 1..n
standard_error = stdev_{n-1}( sqrt(2π) · max_x <g_s, x> ) / sqrt(n)
```

reported with `samples` (n, at least 2, at most 10000000; default 100000), `seed`
(an unsigned 64-bit integer; default 0) and `standard_error`. The directions are
not centered on the set, so a translation changes the standard error and not
the expectation. An implementation MAY refuse an estimate whose
`samples × distinct points × dimension` exceeds 2·10⁹, with its own error code.

The generator is the implementation's own. A seed fixes the stream of one
generator on one platform. It does not fix another implementation's stream:
NumPy's generator is not reproducible elsewhere, and the standard library
functions that make normal deviates are not specified to the last bit across
architectures. Estimates are therefore compared statistically, never bit for bit:

- against an analytic value, `|w_hat - analytic| <= k · standard_error`;
- two independent estimates agree when `|a - b| <= k · sqrt(se_a² + se_b²)`;

with `k = 5`. This is a descriptive tolerance. It is not a stochastic
confidence guarantee, and a fixed seed gives a fixed outcome, not a probability.
The vectors provide analytic values where they exist (a segment, the unit cube,
the standard simplex).

## Results and errors

A result is a JSON object with `schema` (`seif.field.<measure>.v1`), `measure`
and `exactness` (`exact` or `statistical`), and the fields of the measure.
Estimates carry `estimate: {samples, seed, standard_error}`. The vectors fix the
field names. A refused input has a stable code (`FIELD_POINTS_EMPTY`,
`FIELD_DIMENSION_MISMATCH`, `FIELD_NOT_FINITE`, `FIELD_COORDINATE_RANGE`,
`FIELD_DIMENSION_UNSUPPORTED`, `FIELD_SAMPLES_INVALID`, `FIELD_WORK_LIMIT`,
`FIELD_POSITION_RANGE`, `FIELD_WEIGHT_RANGE`, `FIELD_ITEM_INVALID`,
`FIELD_ELEMENT_INVALID`, `FIELD_INPUT_INVALID` and the size limits). An error
detail names the position of a value and MUST NOT echo input text or a path.

## Vectors

`058-field-measures.json` pins inputs, expected outputs and tolerances. Each
vector carries `source: {laboratory_commit, geometry_py_sha256, exactness}`: the
laboratory revision and the SHA-256 of the `geometry.py` copy that produced the
expected values, and `exact` or `statistical`. A vector may declare a `relation`
to another (`invariant`, or `scaled` by a factor). Reasons, witnesses, hull
vertex counts and ranking order are defined by this profile and derived next to
the oracle. A vector with `lab_raises` records that the laboratory raises
`ValueError` and that this profile answers with the stated code instead.

## Differences from the laboratory oracle

- `is_sunflower` compares the petals pairwise, quadratic in the number of sets.
  This profile counts occurrences in one pass, and the verdict is the same
  (checked against a brute-force definition on random families). It adds the
  reason, the witness and the candidate core.
- `find_sunflower` (subfamily search by brute force over combinations, after
  de-duplicating sets) is not part of this profile.
- The laboratory takes any hashable element. This profile takes strings.
- The laboratory finds the hull with SciPy Qhull, treats a set of affine rank
  1 as its extreme segment (singular value threshold `1e-12`) and falls back to
  the distinct points if Qhull fails. This profile uses an exact orientation
  test on the distinct points and has no threshold and no fallback. The two
  agree to within the vector tolerance on every vector, including a triangle of
  height `1e-6`.
- The laboratory's exact `mean_width` raises `ValueError` for `d != 2` and leaves
  the estimate to a separate function, `mean_width_mc`. This profile has one
  measure: exact for `d = 1` (`max - min`, derived analytically) and `d = 2`, and
  an estimate for `d >= 3`, with `exactness` saying which. The incremental cost
  stays planar and refuses other dimensions.

## Sources

- The `legal-llm-training` laboratory, `src/legal_lab/research/geometry.py`
  (the sha256 and revision are in each vector) and its report
  `reports/RESEARCH-002.md`, section "Probes geométricos CPU".
- The laboratory's own vectors for the same functions,
  `registry/research/field-vectors-v1.json` (legal-llm-training#2, CC0-1.0).
- The references that RESEARCH-002 lists in
  `registry/research/RESEARCH-002-sources-v1.json` are inspiration for choosing
  these measures, not evidence for them: the OpenAI preprints "Euclidean
  Geometry in the Asymptotic Spectrum of Tensors" and "An Exponential Bound for
  Sunflowers" (2026-11-24; the report records no independent review), Strassen's
  "The asymptotic spectrum of tensors" (1988) and the Bryant and Tupper papers
  on diversities, whose authors dispute the attribution of the mean width
  result. This profile adjudicates none of that. It defines computations, and
  none of those papers shows that a measure means anything for a store, an agent
  or a context.
- The historical spatial affinity of `seif-context-workstation` commit `4b7676d`
  and the langchain-seif selector (`docs/publico/espacial.md`), for the formula
  and its limits only.
