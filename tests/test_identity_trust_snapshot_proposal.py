import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "spec/proposals/schemas/seif.trust-snapshot.v1.schema.json"
REVOCATION_SCHEMA_PATH = ROOT / "spec/proposals/schemas/seif.snapshot-signer-revocation.v1.schema.json"


def test_trust_snapshot_proposal_schema_is_valid_and_closed():
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    assert schema["additionalProperties"] is False
    for definition in schema["$defs"].values():
        if definition.get("type") == "object":
            assert definition.get("additionalProperties") is False


def test_trust_snapshot_requires_separate_public_records_and_signature():
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    required = set(schema["required"])
    assert {"principals", "keys", "memberships", "grants", "revocations", "signer_delegation", "signature"} <= required
    assert "private_key" not in json.dumps(schema).lower()


def test_snapshot_signer_delegation_is_explicitly_narrow():
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    delegation = schema["$defs"]["signerDelegation"]
    assert delegation["properties"]["purpose"] == {"const": "snapshot-signer"}
    assert "delegate_public_key" in delegation["required"]
    assert "signature" in delegation["required"]
    assert delegation["additionalProperties"] is False
    validator = Draft202012Validator(schema)
    value = _snapshot(1)
    del value["signer_delegation"]
    assert list(validator.iter_errors(value))
    wrong_purpose = _snapshot(1)
    wrong_purpose["signer_delegation"]["purpose"] = "authority-grant"
    assert list(validator.iter_errors(wrong_purpose))
    malformed_public_key = _snapshot(1)
    malformed_public_key["signer_delegation"]["delegate_public_key"] = "bad"
    assert list(validator.iter_errors(malformed_public_key))


def test_snapshot_signer_revocation_schema_is_closed_and_owner_signed_shape():
    schema = json.loads(REVOCATION_SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    assert schema["additionalProperties"] is False
    assert {"issuer_principal_id", "issuer_key_id", "delegation_id", "signature"} <= set(schema["required"])
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    record = {
        "schema": "seif.snapshot-signer-revocation.v1",
        "revocation_id": "revoke-1",
        "delegation_id": "delegation-1",
        "issuer_principal_id": "owner-1",
        "issuer_key_id": "key-owner",
        "effective_at": "2026-12-27T10:00:00Z",
        "reason_code": "compromised",
        "signature": "A" * 86 + "==",
    }
    assert list(validator.iter_errors(record)) == []
    assert list(validator.iter_errors({**record, "signature": "short"}))
    assert list(validator.iter_errors({**record, "scope": "workspace"}))


def _snapshot(sequence=1):
    value = {
        "schema": "seif.trust-snapshot.v1",
        "snapshot_id": "snapshot-1",
        "sequence": sequence,
        "scope_chain": [{"kind": "federation", "id": "fed-1"}],
        "issued_at": "2026-12-27T10:00:00Z",
        "authority_valid_until": "2026-12-27T10:15:00Z",
        "read_valid_until": "2026-12-28T10:00:00Z",
        "signer_key_id": "key-snapshot-service",
        "signer_delegation": {
            "delegation_id": "delegation-1",
            "issuer_principal_id": "owner-1",
            "issuer_key_id": "key-owner",
            "service_principal_id": "service-engine",
            "delegate_key_id": "key-snapshot-service",
            "delegate_public_key": "A" * 43 + "=",
            "purpose": "snapshot-signer",
            "scope_chain": [{"kind": "federation", "id": "fed-1"}],
            "not_before": "2026-12-27T10:00:00Z",
            "expires_at": "2027-03-27T10:00:00Z",
            "signature": "A" * 86 + "==",
        },
        "principals": [{"principal_id": "service-engine", "kind": "service", "scope": {"kind": "federation", "id": "fed-1"}}],
        "keys": [{
            "key_id": "key-snapshot-service", "principal_id": "service-engine",
            "issuer_principal_id": "owner-1", "issuer_key_id": "key-owner", "subject_kind": "service",
            "purpose": "trust-snapshot-signing", "scope": {"kind": "federation", "id": "fed-1"},
            "public_key": "A" * 43 + "=", "fingerprint": "sha256:" + "0" * 64,
            "state": "active", "not_before": "2026-12-27T10:00:00Z", "signature": "A" * 86 + "==",
        }],
        "key_statuses": [],
        "memberships": [],
        "grants": [],
        "revocations": [], "authority_revocations": [],
        "digest": "sha256:" + "0" * 64,
        "signature": "A" * 86 + "==",
    }
    if sequence > 1:
        value["previous_digest"] = "sha256:" + "1" * 64
    return value


def _key_status_projection_matches_tombstones(snapshot):
    issued_at = snapshot["issued_at"]
    key_ids = {item["key_id"] for item in snapshot["keys"]}
    declared = {}
    for item in snapshot.get("key_statuses", []):
        key_id = item["key_id"]
        if item["state"] != "revoked" or key_id not in key_ids or key_id in declared:
            return False
        declared[key_id] = item["effective_at"]
    expected = {
        item["key_id"]: item["effective_at"] for item in snapshot["revocations"]
        if item["effective_at"] <= issued_at
    }
    return declared == expected


def test_trust_snapshot_validates_shape_and_sequence_link():
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    assert list(validator.iter_errors(_snapshot(1))) == []
    assert list(validator.iter_errors(_snapshot(2))) == []
    legacy_snapshot = _snapshot(1)
    del legacy_snapshot["key_statuses"]
    assert list(validator.iter_errors(legacy_snapshot)) == []
    projected_status = _snapshot(1)
    projected_status["key_statuses"] = [{
        "key_id": "key-retired", "state": "revoked", "effective_at": "2026-12-27T10:00:00Z",
    }]
    projected_status["keys"].append({
        **projected_status["keys"][0], "key_id": "key-retired", "state": "active",
    })
    projected_status["revocations"] = [{
        "revocation_id": "revoke-retired-key", "key_id": "key-retired",
        "scope": {"kind": "federation", "id": "fed-1"},
        "effective_at": "2026-12-27T10:00:00Z", "issuer_principal_id": "owner-1",
        "issuer_key_id": "key-owner", "reason_code": "compromised", "signature": "A" * 86 + "==",
    }]
    assert list(validator.iter_errors(projected_status)) == []
    assert _key_status_projection_matches_tombstones(projected_status)
    duplicate_status = json.loads(json.dumps(projected_status))
    duplicate_status["key_statuses"].append({
        "key_id": "key-retired", "state": "revoked", "effective_at": "2026-12-27T10:01:00Z",
    })
    assert list(validator.iter_errors(duplicate_status)) == []  # shape alone cannot enforce key uniqueness
    assert not _key_status_projection_matches_tombstones(duplicate_status)
    malformed_status = _snapshot(1)
    malformed_status["key_statuses"] = [{
        "key_id": "key-retired", "state": "active", "effective_at": "2026-12-27T10:00:00Z",
    }]
    assert list(validator.iter_errors(malformed_status))
    value = _snapshot(1)
    delegation = value["signer_delegation"]
    service_key = value["keys"][0]
    service_principal = value["principals"][0]
    assert value["signer_key_id"] == delegation["delegate_key_id"] == service_key["key_id"]
    assert delegation["delegate_public_key"] == service_key["public_key"]
    assert service_key["principal_id"] == delegation["service_principal_id"] == service_principal["principal_id"]
    assert service_key["purpose"] == "trust-snapshot-signing"
    assert value["scope_chain"] == delegation["scope_chain"] == [service_key["scope"]]
    assert _snapshot_signer_binding_valid(value)

    value["signer_key_id"] = "key-owner"
    assert not _snapshot_signer_binding_valid(value)

    missing_link = _snapshot(2)
    del missing_link["previous_digest"]
    assert list(validator.iter_errors(missing_link))

    bad_time = _snapshot(1)
    bad_time["issued_at"] = "yesterday"
    assert list(validator.iter_errors(bad_time))


def _snapshot_signer_binding_valid(value):
    delegation = value["signer_delegation"]
    if value["signer_key_id"] != delegation["delegate_key_id"]:
        return False
    key = next((item for item in value["keys"] if item["key_id"] == value["signer_key_id"]), None)
    principal = next((item for item in value["principals"] if item["principal_id"] == delegation["service_principal_id"]), None)
    return bool(
        key and principal
        and key["public_key"] == delegation["delegate_public_key"]
        and key["principal_id"] == delegation["service_principal_id"]
        and key["purpose"] == "trust-snapshot-signing"
        and key["state"] == "active"
        and key["scope"] == value["scope_chain"][-1]
        and delegation["scope_chain"] == value["scope_chain"]
        and principal["kind"] == "service"
    )


def test_trust_snapshot_schema_rejects_more_than_four_scopes():
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    value = _snapshot(1)
    value["scope_chain"] = [{"kind": "workspace", "id": f"w-{i}"} for i in range(5)]
    assert list(validator.iter_errors(value))

    four_repeated_scopes = _snapshot(1)
    four_repeated_scopes["scope_chain"] = [
        {"kind": "workspace", "id": f"w-{i}"} for i in range(4)
    ]
    assert list(validator.iter_errors(four_repeated_scopes))


def test_trust_snapshot_schema_enforces_scope_order_and_calendar_time():
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    reversed_chain = _snapshot(1)
    reversed_chain["scope_chain"] = [
        {"kind": "workspace", "id": "ws-1"},
        {"kind": "federation", "id": "fed-1"},
    ]
    assert list(validator.iter_errors(reversed_chain))

    invalid_calendar = _snapshot(1)
    invalid_calendar["issued_at"] = "2026-13-45T99:99:99Z"
    assert list(validator.iter_errors(invalid_calendar))


def test_trust_snapshot_expiry_limits_are_explicitly_checkable():
    value = _snapshot(1)
    issued = datetime.fromisoformat(value["issued_at"].replace("Z", "+00:00"))
    authority_until = issued + timedelta(minutes=15)
    read_until = issued + timedelta(hours=24)
    assert issued.tzinfo == timezone.utc

    def valid_expiries(authority, read):
        return (
            issued < authority <= issued + timedelta(minutes=15)
            and issued < read <= issued + timedelta(hours=24)
            and authority <= read
        )

    assert valid_expiries(authority_until, read_until)
    assert not valid_expiries(issued + timedelta(minutes=16), read_until)
    assert not valid_expiries(read_until, authority_until)
