# Proposal: report reindex outcomes through perception

**Status: ACCEPTED (promoted additive extension) — `c20-decision-2026-12-28-sweep-lote-1` #1 (rules 20 and 32).**
Promotes `vigilant_reindex_status` (`seif.perception-reindex-outcomes.v1`) as an
additive extension alongside `seif.perception-profile.v1` and
`seif.perception-resolution.v1` without altering their closed envelopes or
adding authorization behavior.

## Problem

`seif daemon status` can report a last reindex outcome, but a consumer using the
perception resolution has no typed, scoped way to observe that report. A daemon
heartbeat or a reachable daemon does not prove that an embedding index is fresh.
An outcome of `noop` also does not mean that a reindex occurred.

## Proposed candidate extension

Add a requestable signal named `vigilant_reindex_status`. A standalone status
projection item (`seif.perception-reindex-outcomes.v1`) keeps `effective` as the
freshness of the **status observation channel** alongside boolean `allowed`,
`enabled`, nullable `reason`, and a sibling `reindex_outcomes` report with one
record per `memory`, `context`, and `chunk` leg (without altering the closed
`seif.perception-resolution.v1` envelope itself):

```json
{
  "id": "reindex-status",
  "signal": "vigilant_reindex_status",
  "allowed": true,
  "enabled": true,
  "reason": null,
  "effective": {
    "state": "fresh",
    "source": "daemon-process",
    "observed_at": "2026-12-14T12:05:00Z",
    "validity_from": "reader",
    "valid_until": "2026-12-14T12:10:00Z",
    "reason": null
  },
  "reindex_outcomes": {
    "memory": {
      "outcome": "noop",
      "observed_at": "2026-12-14T12:04:50Z",
      "age_seconds": 10,
      "model": "embed-v2",
      "embedding_digest": "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "detail_code": "NO_DRIFT"
    },
    "context": {
      "outcome": "skipped",
      "observed_at": "2026-12-14T12:04:50Z",
      "age_seconds": 10,
      "model": null,
      "embedding_digest": null,
      "detail_code": "ENGINE_UNREACHABLE"
    },
    "chunk": {
      "outcome": null,
      "observed_at": null,
      "age_seconds": null,
      "model": null,
      "embedding_digest": null,
      "detail_code": "NO_OBSERVATION"
    }
  }
}
```

The signal request would use the existing cadence, validity, scope, stop, and
failure vocabulary. The signal reports observations only. It cannot request,
cause, or authorize a reindex, and it cannot affect grants, policy, access, or
resource eligibility.

## Semantic rules proposed for review

1. `effective.state` describes only whether the host's **status observation**
   is fresh, stale, or unknown under the granted validity window. It never
   describes embedding freshness.
2. Each leg reports its own last outcome (`noop`, `reindexed`, `skipped`,
   `error`, `deferred`, or `dry_run`), the operation's observation time and
   elapsed age, and metadata when available. `noop` means no rebuild was needed;
   it is not a success claim about data quality or repeatability.
3. A missing leg observation has `outcome`, time, age, model, and digest set to
   `null` with `detail_code: NO_OBSERVATION`. It is not `fresh`.
4. If the daemon cannot be reached, the status channel is `unknown` with
   `DAEMON_NOT_REACHABLE`; cached leg outcomes, if carried, remain last-known
   records and cannot be used to label the channel fresh.
5. `embedding_digest` is the digest of the declared embedding manifest bytes as
   defined by the producer contract. It is not a signature, provenance proof,
   or content-quality score.
6. `detail_code` is a closed, non-secret vocabulary. Free-form exception text,
   URLs, paths, credentials, and payloads are not transported.
7. A host that does not allow or enable the requested signal follows the
   existing `NOT_ALLOWED` / `CAPABILITY_ABSENT` behavior and reads no report.
8. **Normative window.** When `effective.state` is `fresh`, `valid_until` MUST be
   strictly later than `observed_at` (same rule as `seif.perception-profile.v1`
   §7 and §10, Q7). Equal or inverted windows are rejected even though the JSON
   Schema accepts their shape: JSON Schema 2020-12 cannot compare two fields, so
   conformance is checked by the reader (see `effective_window_ok` in the test
   suite and vectors PRO-028 to PRO-030).
9. **Model name.** `model` is a closed tag, not a URI or host. Each path
   segment is lowercase, starts with a letter, and allows at most one numeric
   version suffix. Tags are limited to `latest`, `v<version>` (the `v` prefix is
   required, so no unprefixed number can be read as IPv4), or `<n>[bBmM]`, with
   ASCII digits only. Consumers MUST NOT strip the `v` prefix or the unit suffix
   before a host-like parse. Schemes in any path segment, `localhost`, `0x`,
   secret stems (with optional separators or leet digits), known credential
   prefixes, and 24+ hex runs (with optional single separators) are rejected
   anywhere in the value. Known limits: the scheme list is a denylist, so an
   unlisted scheme in `scheme:<closed tag>` form is accepted; a high-entropy token
   without a known prefix is not detectable by grammar.

## Conformance cases proposed

| Case | Expected result |
|---|---|
| Current status observation; memory `reindexed` | Channel may be `fresh`; memory outcome is `reindexed`; no claim about quality. |
| Current status observation; memory `noop` | Channel may be `fresh`; outcome remains `noop`, never rewritten as `reindexed`. |
| Engine connection refused for chunk leg | Chunk is `skipped` with a closed reason code; status channel freshness is evaluated independently. |
| Embedder raises an error | Memory outcome is `error`; only a safe code is returned. |
| No run has been observed | Leg outcome is null/`NO_OBSERVATION`; no positive freshness claim. |
| Daemon unreachable | Channel is `unknown`/`DAEMON_NOT_REACHABLE`; heartbeat absence does not become stale-index evidence. |
| Denied signal | `effective.state` is unknown/`NOT_ALLOWED`, with no reindex report. |
| Extra property or free-form secret detail | Reject the resolution as schema-invalid. |

## Work needed after owner acceptance

The current v1 is closed and must not silently accept these fields. If the owner
accepts the shape, update the candidate perception spec and schema in their
own governed changes, add positive and negative corpus vectors in
`seif-protocol-contract`, then add the producer/projection in `seif-cli` and a
reader round-trip against the real writer. The G13/G14 final evidence remains
conditioned on the accepted integration pins.
