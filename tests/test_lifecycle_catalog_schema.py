"""Schema validation tests for the core seif.lifecycle-catalog.v1 schema."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
CATALOG_SCHEMA = ROOT / "spec/core/schemas/seif.lifecycle-catalog.v1.schema.json"
LIFECYCLE_DOC = ROOT / "spec/core/contracts/lifecycle-v1.md"
CONTRACTS_README = ROOT / "spec/core/contracts/README.md"


def _sample_catalog() -> dict:
    digest = "sha256:" + "c" * 64
    return {
        "schema": "seif.lifecycle-catalog.v1",
        "catalog_id": "example-internal-catalog",
        "version": 1,
        "updated_at": "2026-12-28T20:10:00Z",
        "publisher": "lifecycle-build",
        "authority_transfer": False,
        "assets": [
            {
                "id": "asset-lifecycle-checklist-v1",
                "artifact_type": "reusable_asset",
                "version": "1.0.0",
                "digest": digest,
                "source": "example-workspace:knowledge/lifecycle-checklist.md",
                "created_at": "2026-12-28T20:05:00Z",
                "reviewer": "curator-agent",
                "secret_free": True,
                "path": "assets/lifecycle-checklist-v1.md",
                "source_cycle_digest": "sha256:" + "d" * 64,
            }
        ],
        "consumers": [
            {
                "workspace": "workspace-a",
                "consumed_assets": [
                    {
                        "asset_id": "asset-lifecycle-checklist-v1",
                        "digest": digest,
                        "target_path": "knowledge/shared-lifecycle-checklist.md",
                    }
                ],
                "verified_at": "2026-12-28T20:10:00Z",
            },
            {
                "workspace": "workspace-b",
                "consumed_assets": [
                    {
                        "asset_id": "asset-lifecycle-checklist-v1",
                        "digest": digest,
                        "target_path": "knowledge/shared-lifecycle-checklist.md",
                    }
                ],
                "verified_at": "2026-12-28T20:10:00Z",
            },
        ],
    }


def _assert_all_objects_closed(node: object, path: str = "$") -> None:
    if isinstance(node, dict):
        if node.get("type") == "object":
            assert node.get("additionalProperties") is False, f"{path} must set additionalProperties: false"
        for key, value in node.items():
            _assert_all_objects_closed(value, f"{path}.{key}")
    elif isinstance(node, list):
        for idx, value in enumerate(node):
            _assert_all_objects_closed(value, f"{path}[{idx}]")


def test_core_lifecycle_catalog_schema_is_valid_and_closed() -> None:
    schema = json.loads(CATALOG_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    assert schema["$id"] == "https://seifprotocol.com/schemas/seif.lifecycle-catalog.v1.schema.json"
    _assert_all_objects_closed(schema)


def test_lifecycle_catalog_valid_and_rejects_invariants() -> None:
    schema = json.loads(CATALOG_SCHEMA.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)

    good = _sample_catalog()
    assert validator.is_valid(good)

    without_cycle_digest = copy.deepcopy(good)
    del without_cycle_digest["assets"][0]["source_cycle_digest"]
    assert validator.is_valid(without_cycle_digest)

    bad_cycle_digest = copy.deepcopy(good)
    bad_cycle_digest["assets"][0]["source_cycle_digest"] = "sha256:bad"
    assert not validator.is_valid(bad_cycle_digest)

    bad_auth = copy.deepcopy(good)
    bad_auth["authority_transfer"] = True
    assert not validator.is_valid(bad_auth)

    bad_missing_auth = copy.deepcopy(good)
    del bad_missing_auth["authority_transfer"]
    assert not validator.is_valid(bad_missing_auth)

    bad_version = copy.deepcopy(good)
    bad_version["version"] = 0
    assert not validator.is_valid(bad_version)

    bad_secret = copy.deepcopy(good)
    bad_secret["assets"][0]["secret_free"] = False
    assert not validator.is_valid(bad_secret)

    for bad_digest_val in ("sha256:short", "sha256:" + "A" * 64, "md5:" + "0" * 32):
        bad_digest = copy.deepcopy(good)
        bad_digest["assets"][0]["digest"] = bad_digest_val
        assert not validator.is_valid(bad_digest), f"should reject digest {bad_digest_val!r}"

    for bad_id in ("-x", "has space", ""):
        bad = copy.deepcopy(good)
        bad["catalog_id"] = bad_id
        assert not validator.is_valid(bad), f"should reject id {bad_id!r}"

    bad_artifact_type = copy.deepcopy(good)
    bad_artifact_type["assets"][0]["artifact_type"] = "prompt_raw"
    assert not validator.is_valid(bad_artifact_type)

    bad_extra_root = copy.deepcopy(good)
    bad_extra_root["unexpected"] = True
    assert not validator.is_valid(bad_extra_root)

    bad_extra_asset = copy.deepcopy(good)
    bad_extra_asset["assets"][0]["unexpected"] = True
    assert not validator.is_valid(bad_extra_asset)

    bad_extra_consumer_obj = copy.deepcopy(good)
    bad_extra_consumer_obj["consumers"][0]["unexpected"] = True
    assert not validator.is_valid(bad_extra_consumer_obj)

    bad_extra_consumer_asset = copy.deepcopy(good)
    bad_extra_consumer_asset["consumers"][0]["consumed_assets"][0]["unexpected"] = True
    assert not validator.is_valid(bad_extra_consumer_asset)

    bad_missing_asset_field = copy.deepcopy(good)
    del bad_missing_asset_field["assets"][0]["reviewer"]
    assert not validator.is_valid(bad_missing_asset_field)

    bad_missing_consumer_field = copy.deepcopy(good)
    del bad_missing_consumer_field["consumers"][0]["verified_at"]
    assert not validator.is_valid(bad_missing_consumer_field)

    bad_empty_assets = copy.deepcopy(good)
    bad_empty_assets["assets"] = []
    assert not validator.is_valid(bad_empty_assets)

    bad_empty_consumers = copy.deepcopy(good)
    bad_empty_consumers["consumers"] = []
    assert not validator.is_valid(bad_empty_consumers)

    for bad_time in ("2026-12-28T20:10:00+02:00", "2026-12-00T00:00:00Z", "2026-00-10T00:00:00Z", "2026-12-28T20:10:00Z\n"):
        bad = copy.deepcopy(good)
        bad["updated_at"] = bad_time
        assert not validator.is_valid(bad), f"should reject timestamp {bad_time!r}"

    bad_trailing_id = copy.deepcopy(good)
    bad_trailing_id["catalog_id"] += "\n"
    assert not validator.is_valid(bad_trailing_id)

    bad_trailing_digest = copy.deepcopy(good)
    bad_trailing_digest["assets"][0]["digest"] += "\n"
    assert not validator.is_valid(bad_trailing_digest)


@pytest.mark.parametrize(
    "valid_path",
    [
        "assets/lifecycle-checklist-v1.md",
        "context/knowledge/shared-lifecycle-checklist.md",
        "a",
        ".hidden/file.md",
        "notes/foo..bar.md",
        "notes/..leading.md",
    ],
)
def test_lifecycle_catalog_accepts_safe_relative_paths(valid_path: str) -> None:
    schema = json.loads(CATALOG_SCHEMA.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)

    doc = _sample_catalog()
    doc["assets"][0]["path"] = valid_path
    doc["consumers"][0]["consumed_assets"][0]["target_path"] = valid_path
    assert validator.is_valid(doc)


@pytest.mark.parametrize(
    "bad_path",
    [
        "",
        "/",
        "/etc/passwd",
        "../secret",
        "../../.ssh/authorized_keys",
        "a/../../b",
        "a/..",
        "./a",
        "a/./b",
        "a//b",
        "a/b/",
        "C:/Windows/System32",
        "C:\\Windows\\System32",
        "a\\b",
        "a\x00b",
        "a\nb",
        "a\n",
        "a/b\n",
    ],
)
def test_lifecycle_catalog_rejects_unsafe_paths(bad_path: str) -> None:
    schema = json.loads(CATALOG_SCHEMA.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)

    bad_asset_path = _sample_catalog()
    bad_asset_path["assets"][0]["path"] = bad_path
    assert not validator.is_valid(bad_asset_path), f"should reject asset path {bad_path!r}"

    bad_target_path = _sample_catalog()
    bad_target_path["consumers"][0]["consumed_assets"][0]["target_path"] = bad_path
    assert not validator.is_valid(bad_target_path), f"should reject target_path {bad_path!r}"


def test_core_docs_index_lifecycle_catalog_schema() -> None:
    readme = CONTRACTS_README.read_text(encoding="utf-8")
    doc = LIFECYCLE_DOC.read_text(encoding="utf-8")
    assert "seif.lifecycle-catalog.v1.schema.json" in readme
    assert "seif.lifecycle-catalog.v1" in doc
    assert "source_cycle_digest" in doc
    assert "assets[].id" in doc
