"""Contract schema and conformance vector tests for vigilant_reindex_status."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "spec/core/schemas/seif.perception-reindex-outcomes.v1.schema.json"
VECTORS_PATH = ROOT / "spec/core/vectors/perception-reindex-outcomes-v1/vectors.json"


def test_perception_reindex_outcomes_schema_and_vectors():
    schema = json.loads(SCHEMA_PATH.read_text())
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    vectors = json.loads(VECTORS_PATH.read_text())

    ids = [vector["id"] for vector in vectors]
    assert len(ids) == len(set(ids))
    assert len(vectors) >= 10

    for vector in vectors:
        assert validator.is_valid(vector["document"]) is vector["schema_valid"], vector["id"]

    by_id = {vector["id"]: vector for vector in vectors}
    assert by_id["PRO-001"]["document"]["reindex_outcomes"]["context"]["outcome"] == "noop"
    assert by_id["PRO-001"]["document"]["reindex_outcomes"]["chunk"]["detail_code"] == "NO_OBSERVATION"
    assert by_id["PRO-004"]["document"]["effective"]["state"] == "unknown"
    assert "reindex_outcomes" not in by_id["PRO-005"]["document"]


def test_perception_reindex_outcomes_rejects_trailing_newlines_and_negative_age():
    schema = json.loads(SCHEMA_PATH.read_text())
    validator = Draft202012Validator(schema)
    vectors = {vector["id"]: vector for vector in json.loads(VECTORS_PATH.read_text())}
    base = json.loads(json.dumps(vectors["PRO-001"]["document"]))

    bad_digest = json.loads(json.dumps(base))
    bad_digest["reindex_outcomes"]["memory"]["embedding_digest"] += "\n"
    assert not validator.is_valid(bad_digest)

    bad_time = json.loads(json.dumps(base))
    bad_time["reindex_outcomes"]["memory"]["observed_at"] += "\n"
    assert not validator.is_valid(bad_time)

    bad_age = json.loads(json.dumps(base))
    bad_age["reindex_outcomes"]["memory"]["age_seconds"] = -1
    assert not validator.is_valid(bad_age)

    bad_model = json.loads(json.dumps(base))
    bad_model["reindex_outcomes"]["memory"]["model"] = "embed-v2\n"
    assert not validator.is_valid(bad_model)

    noop_rewritten = json.loads(json.dumps(base))
    noop_rewritten["reindex_outcomes"]["context"]["detail_code"] = "NO_OBSERVATION"
    assert not validator.is_valid(noop_rewritten)

    bad_id = json.loads(json.dumps(base))
    bad_id["id"] += "\n"
    assert not validator.is_valid(bad_id)

    bad_eff_source = json.loads(json.dumps(base))
    bad_eff_source["effective"]["source"] += "\n"
    assert not validator.is_valid(bad_eff_source)

    bad_eff_obs = json.loads(json.dumps(base))
    bad_eff_obs["effective"]["observed_at"] += "\n"
    assert not validator.is_valid(bad_eff_obs)

    bad_eff_until = json.loads(json.dumps(base))
    bad_eff_until["effective"]["valid_until"] += "\n"
    assert not validator.is_valid(bad_eff_until)

    bad_eff_reason = json.loads(json.dumps(vectors["PRO-004"]["document"]))
    bad_eff_reason["effective"]["reason"] += "\n"
    assert not validator.is_valid(bad_eff_reason)

    bad_item_reason = json.loads(json.dumps(vectors["PRO-005"]["document"]))
    bad_item_reason["reason"] += "\n"
    assert not validator.is_valid(bad_item_reason)

    reindexed_nodrift = json.loads(json.dumps(base))
    reindexed_nodrift["reindex_outcomes"]["memory"]["detail_code"] = "NO_DRIFT"
    assert not validator.is_valid(reindexed_nodrift)

    fresh_with_reason = json.loads(json.dumps(base))
    fresh_with_reason["effective"]["reason"] = "NO_DRIFT"
    assert not validator.is_valid(fresh_with_reason)

    c1_nel_model = json.loads(json.dumps(base))
    c1_nel_model["reindex_outcomes"]["memory"]["model"] = "embed\u0085v2"
    assert not validator.is_valid(c1_nel_model)

    missing_reason = json.loads(json.dumps(base))
    del missing_reason["reason"]
    assert not validator.is_valid(missing_reason)

    denied_null_reason = json.loads(json.dumps(vectors["PRO-005"]["document"]))
    denied_null_reason["reason"] = None
    assert not validator.is_valid(denied_null_reason)

    bad_validity_from = json.loads(json.dumps(base))
    bad_validity_from["effective"]["validity_from"] = "host"
    assert not validator.is_valid(bad_validity_from)

    for bad_model_val in (
        "C:/Users/alice/.ssh/id_rsa",
        "C:Users",
        "file:/etc/passwd",
        "https:evil.com",
        "HTTPS:evil.com",
        "HTTP:evil.com",
        "FILE:etc",
        "http:localhost",
        "bearer:tok",
        "Bearer:tok",
        "grpc:foo",
        "ldap:foo",
        "apikey:foo",
        "password:foo",
        "ns/https:foo",
        "localhost",
        "LOCALHOST",
        "localhost/embed",
        "LOCALHOST:11434",
        "localhost.localdomain:latest",
        "s3:my-bucket",
        "redis:6379",
        "postgres:db",
        "urn:x",
        "https:127.0.0.1:11434/embed",
        "127.0.0.1:11434/api/embeddings",
        "127.0.0.1:11434",
        "localhost:11434",
        "evil.com",
        "evil.com/v1",
        "evil.com:8080",
        "evil.io:latest",
        "api.openai.com:443",
        "api/127.0.0.1",
        "127.0.0.1/v1:80",
        "127.0.0.1",
        "127.0.0.1/api",
        "127.1",
        "0x7f000001",
        "0x7f.0.0.1",
        "0x7f.0x0.0x0.0x1",
        "0x7f.1",
        "127.0x0.0.1",
        "api/0x7f.0.0.1",
        "0x7f.0.0.1:latest",
        "embed-v2:localhost",
        "embed-v2:LOCALHOST",
        "evil.com.br",
        "evil.org.uk",
        "evil.gov.uk:latest",
        "evil.ai",
        "evil.co",
        "my.host.xyz:v1",
        "127.0.0.1.nip.ai",
        "a.:b",
        "a-b.:c",
        "nomic-embed-text:latest.",
        "2130706433:11434",
        "a./b",
    ):
        m = json.loads(json.dumps(base))
        m["reindex_outcomes"]["memory"]["model"] = bad_model_val
        assert not validator.is_valid(m), bad_model_val

    for bad_date in ("2026-02-29T12:00:00Z", "2100-02-29T12:00:00Z", "2026-04-31T12:00:00Z"):
        d = json.loads(json.dumps(base))
        d["effective"]["observed_at"] = bad_date
        assert not validator.is_valid(d), bad_date

    leap_date = json.loads(json.dumps(base))
    leap_date["effective"]["observed_at"] = "2024-02-29T12:00:00Z"
    assert validator.is_valid(leap_date)

    for ok_model_val in (
        "nomic-embed-text:latest",
        "llama3.2:latest",
        "openai/text-embedding-3-small",
        "ollama/nomic-embed-text:v1.5",
    ):
        m = json.loads(json.dumps(base))
        m["reindex_outcomes"]["memory"]["model"] = ok_model_val
        assert validator.is_valid(m), ok_model_val

    contradictory_disabled = json.loads(json.dumps(vectors["PRO-013"]["document"]))
    contradictory_disabled["effective"]["reason"] = "FAILURE_LIMIT_REACHED"
    assert not validator.is_valid(contradictory_disabled)

    no_obs_with_outcomes = json.loads(json.dumps(vectors["PRO-012"]["document"]))
    no_obs_with_outcomes["effective"]["reason"] = "NO_OBSERVATION"
    assert not validator.is_valid(no_obs_with_outcomes)

    enabled_not_allowed_eff = json.loads(json.dumps(vectors["PRO-004"]["document"]))
    enabled_not_allowed_eff["effective"]["reason"] = "NOT_ALLOWED"
    assert not validator.is_valid(enabled_not_allowed_eff)


def test_model_name_grammar_rejects_host_ip_and_secret_shapes():
    # Closed grammar: lowercase name[/name][:tag], at most one dot-digit suffix per name segment. Every shape below was a
    # schema-valid bypass in adversarial review (dotted/hex IPs, localhost after ':',
    # multi-label domains, trailing dots, secret-like "key:value" pairs, uppercase schemes).
    schema = json.loads(SCHEMA_PATH.read_text())
    model_validator = Draft202012Validator(
        {"$schema": schema["$schema"], "$defs": schema["$defs"], "$ref": "#/$defs/model_name"}
    )
    for valid in ["embed-v2", "nomic-embed-text:latest", "library/embed-v2:v2", "mxbai_embed_large"]:
        assert model_validator.is_valid(valid), valid
    rejected = [
        "0x7f.0.0.1", "0x7f.0x0.0x0.0x1", "127.0.0.0x1", "0177.0.0.0x1", "a/0x7f.0.0.1",
        "0x7f.0.0.1:latest", "embed-v2:localhost", "embed-v2:LOCALHOST", "localhost",
        "evil.com.br", "evil.org.uk", "evil.ai", "evil.co/v1", "my.host.xyz:v1",
        "127.0.0.1.nip.ai", "a.:b", "nomic-embed-text:latest.", "x-api-key:secret",
        "auth-token:abc", "http://evil.com", "HTTPS:evil.com", "file:/etc/passwd",
        "C:/Windows", "../embed", "a/../b", "", "embed\n",
    ]
    for bad in rejected:
        assert not model_validator.is_valid(bad), repr(bad)


def _model_validator():
    schema = json.loads(SCHEMA_PATH.read_text())
    return Draft202012Validator(
        {"$schema": schema["$schema"], "$defs": schema["$defs"], "$ref": "#/$defs/model_name"}
    )


def test_model_name_closed_tag_rejects_every_review_bypass():
    # Each value below was a schema-valid bypass reported in adversarial review (REQ-6).
    model_validator = _model_validator()
    bypasses = [
        # hex/octal/dotted IPv4 smuggled through the tag
        "embed:0x7f000001", "embed:0x7f.0.0.1",
        # unprefixed numeric tags are inet_aton-parsable IPv4 (127 == 0.0.0.127)
        "embed:127", "embed:127.1", "embed:1.2.3", "embed:0177",
        # prefixed dotted-quad shapes
        "embed:v1.2.3.4", "embed:v1.2.3.4.5",
        # URI schemes with arbitrary tags
        "gopher:evil", "ftps:evil", "sftp:host", "mailto:x@y", "a/http:evil",
        # secret stems anywhere in the value, with or without a boundary
        "passwd:x", "mykey:abc", "clientsecret:x", "auth0:x", "x-cred:v1",
        # 24+ hex run used as a token shape
        "0123456789abcdef0123456789abcdef", "a0123456789abcdef0123456789abc",
        "abcdef0123456789abcdef01:latest",
        # tag shapes outside the closed list
        "embed:LATEST", "embed:7x", "embed:v", "embed:latest-1", "evil:8080",
        "localhost:8080", "embed:v1.2.3-rc1",
        # REQ-6 review round 1 (both Haiku reviewers): hex run anywhere, not only at start
        "embed-0123456789abcdef01234567", "a0123456789abcdef01234567-x", "xa0123456789abcdef0123456789abc",
        # ASCII digits only in tags (\d would accept Arabic-Indic digits)
        "embed:v١٢٧", "embed:١٢٧b",
        # 0x anywhere in the value
        "embed0x7f", "box0x1", "x0x7f000001", "embed/x0x7f",
        # scheme names in any path segment, and common schemes outside the first list
        "a/http/b", "embed/http:x", "git:latest", "rtsp:v1", "tel:7b", "magnet:latest",
        "view-source:latest", "about:latest", "nntp:latest", "sip:v2",
        # secret stems with separators or leet digits
        "to-ken:v1", "pa-ss:latest", "sec-ret:latest", "x-api-k3y:latest", "t0ken:latest",
        "s3cr3t:v1", "p4ss:latest", "k3y:v1", "pwd:latest", "mykey:latest", "key-v2",
        "http:latest",
        # credential prefixes
        "sk_live_4ec39hqlyjwdarjtt1zdp7dc", "ghp_abcdefghijklmnopqrstuvwxyz12",
        "xoxb-1234567890-abcdefghij",
        # REQ-6 review round 2
        "x0123456789ab-cdef0123456789ab:latest", "x0123456789ab/cdef0123456789ab",
        "embed/smb:latest", "http.5:latest", "embed/http.1:latest", "http-.5:latest",
        "jdbc:latest", "tftp:latest", "imap:v1", "xmpp:1b", "http+x:latest",
        "t-0-k-3-n:v1", "5ecr3t:v1", "s3cr3t:v1", "p4s5:latest",
        "github_pat_abcdef1234", "glpat-abcdef1234", "hf_abcdefghijklmnop",
        "whsec_abcdef", "rk_live_abcdef", "pk_live_abcdef", "npm_abcdef", "pypi-abcdef",
        "xai-abcdef", "xapp-1-abcdef", "xoxe-1-abcdef",
    ]
    for bad in bypasses:
        assert not model_validator.is_valid(bad), repr(bad)


def test_model_name_closed_tag_accepts_documented_shapes():
    model_validator = _model_validator()
    for valid in [
        "embed-v2", "nomic-embed-text:latest", "library/embed-v2:v2", "mxbai_embed_large",
        "llama3.2:7b", "bge-m3:567M", "all-minilm:v1.5", "embed:v1.2.3",
        # v-prefixed dotted tags stay accepted; consumers must not strip the v (see $comment)
        "embed:v127.1",
        # scheme-looking prefixes that are ordinary names must keep working
        "data-embed:latest", "mistral-nemo:12b", "file-tools:v2",
        # ordinary names with a version dot before a suffix, and decimal size tags
        "llama3.2-vision", "qwen2.5-coder:1.5b", "qwen3-embedding:0.6b",
    ]:
        assert model_validator.is_valid(valid), valid
    # Rule 9: at most one numeric version suffix per name segment (no repeated dot-digit runs)
    for invalid in ["embed.1.2.3", "a.1.2.3.4.5", "lib/embed.1.2", "lib.1/embed.2.3"]:
        assert not model_validator.is_valid(invalid), invalid


def effective_window_ok(document):
    """Normative rule (proposal, rule 8): fresh requires valid_until strictly after observed_at.

    JSON Schema 2020-12 cannot compare two fields, so the schema carries this rule only in
    $comment and conformance is checked here.
    """
    effective = document["effective"]
    if effective["state"] != "fresh":
        return True
    observed_whole, observed_frac = _exact_instant(effective["observed_at"])
    valid_whole, valid_frac = _exact_instant(effective["valid_until"])
    if valid_whole != observed_whole:
        return valid_whole > observed_whole
    # Compare fractions exactly (no truncation to microseconds): pad to the same width.
    width = max(len(observed_frac), len(valid_frac))
    return valid_frac.ljust(width, "0") > observed_frac.ljust(width, "0")


def _exact_instant(timestamp):
    body = timestamp[:-1] if timestamp.endswith("Z") else timestamp
    whole, _, frac = body.partition(".")
    return datetime.fromisoformat(whole + "+00:00"), frac


def test_effective_window_fraction_precision():
    def doc(observed, valid):
        return {"effective": {"state": "fresh", "observed_at": observed, "valid_until": valid}}

    cases = [
        ("2026-12-14T12:00:00.1234567Z", "2026-12-14T12:00:00.1234568Z", True),
        ("2026-12-14T12:00:00.1234568Z", "2026-12-14T12:00:00.1234567Z", False),
        ("2026-12-14T12:00:00.5Z", "2026-12-14T12:00:00.500Z", False),
        ("2026-12-14T12:00:00.000001Z", "2026-12-14T12:00:00Z", False),
        ("2026-12-14T12:00:00.999999999Z", "2026-12-14T12:00:01Z", True),
        ("2026-12-14T12:00:00.123456789Z", "2026-12-14T12:00:00.123456790Z", True),
        ("2026-02-28T23:59:59.999Z", "2026-03-01T00:00:00Z", True),
    ]
    for observed, valid, expected in cases:
        assert effective_window_ok(doc(observed, valid)) is expected, (observed, valid)


def test_effective_window_rule_vectors():
    schema = json.loads(SCHEMA_PATH.read_text())
    validator = Draft202012Validator(schema)
    vectors = json.loads(VECTORS_PATH.read_text())
    for vector in vectors:
        if vector["schema_valid"] and vector["document"]["effective"]["state"] == "fresh":
            expected = vector.get("window_valid", True)
            assert effective_window_ok(vector["document"]) is expected, vector["id"]
    by_id = {vector["id"]: vector for vector in vectors}
    # The schema alone accepts equal and inverted windows; the normative rule rejects them.
    for vid in ("PRO-028", "PRO-029"):
        assert validator.is_valid(by_id[vid]["document"]) is True, vid
        assert not effective_window_ok(by_id[vid]["document"]), vid
    assert effective_window_ok(by_id["PRO-030"]["document"])
