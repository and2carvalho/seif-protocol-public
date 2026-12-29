"""Checks for core contract index, candidate deprecation policy, and release-candidate-v1."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS_DIR = ROOT / "spec" / "core" / "contracts"
SCHEMAS_DIR = ROOT / "spec" / "core" / "schemas"
README_PATH = CONTRACTS_DIR / "README.md"
RC_PATH = CONTRACTS_DIR / "release-candidate-v1.md"
DEPRECATION_PATH = ROOT / "compatibility" / "candidate-v1-deprecation.md"

CANDIDATE_CONTRACT_DOCS = (
    "object-ref.v1.md",
    "typed-relation.v1.md",
    "operation-capability.v1.md",
    "perspective.v1.md",
    "package.v1.md",
    "composition-provisioning.v1.md",
    "member-control.v1.md",
)

CANDIDATE_SCHEMAS = (
    "seif.object-ref.v1.schema.json",
    "seif.observation.v1.schema.json",
    "seif.typed-relation.v1.schema.json",
    "seif.operation.v1.schema.json",
    "seif.package.v1.schema.json",
    "seif.package-lifecycle.v1.schema.json",
    "seif.composition.v1.schema.json",
    "seif.composition-lifecycle.v1.schema.json",
    "seif.member-control.v1.schema.json",
)


def _sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def test_contracts_index_points_to_stable_perspective_schema_and_policies():
    readme = README_PATH.read_text(encoding="utf-8")
    assert "seif-schema/schemas/perspective/perspective-v1.schema.json" in readme
    assert "release-candidate-v1.md" in readme
    assert "compatibility/candidate-v1-deprecation.md" in readme
    perspective_doc = (CONTRACTS_DIR / "perspective.v1.md").read_text(encoding="utf-8")
    assert "seif-schema/schemas/perspective/perspective-v1.schema.json" in perspective_doc
    assert "experiments/perspective/" in perspective_doc


def test_deprecation_policy_exists_and_covers_migrations():
    assert DEPRECATION_PATH.is_file()
    text = DEPRECATION_PATH.read_text(encoding="utf-8")
    assert "seif-schema/experiments/perspective/" in text
    assert "seif-schema/schemas/perspective/" in text
    assert "seif-composition.v1" in text
    assert "seif.composition.v1" in text
    assert "support window" in text.lower()
    assert "consumer inventory" in text.lower()


def test_ratified_contracts_record_normative_status_and_decision():
    decision_id = "decision-2026-12-21-contracts-v1-ratification"
    draft_rev = "sha256:de189c37155ecfe914fba3eb64621d378ff9c9a9ced847a54357f026a3e0cbb7"
    for name in CANDIDATE_CONTRACT_DOCS:
        text = (CONTRACTS_DIR / name).read_text(encoding="utf-8")
        assert "**Status:** normative" in text, f"{name} missing normative status"
        assert decision_id in text, f"{name} missing ratification decision_id"
        assert draft_rev in text, f"{name} missing DRAFT revision"
    perception_text = (ROOT / "spec" / "core" / "perception-profile.md").read_text(encoding="utf-8")
    assert "**Status** — Normative" in perception_text
    assert decision_id in perception_text
    assert draft_rev in perception_text


def _assert_object_schemas_closed(node: object, defs: dict, context: str) -> None:
    if isinstance(node, dict):
        if node.get("type") == "object" and "properties" in node:
            assert node.get("additionalProperties") is False, f"{context} must set additionalProperties: false"
        for kw in ("oneOf", "anyOf"):
            if kw in node:
                for idx, branch in enumerate(node[kw]):
                    if isinstance(branch, dict) and "$ref" in branch:
                        ref = branch["$ref"]
                        assert ref.startswith("#/$defs/"), f"{context}.{kw}[{idx}] unsupported ref: {ref}"
                        target_name = ref.removeprefix("#/$defs/")
                        assert target_name in defs, f"{context}.{kw}[{idx}] missing def: {target_name}"
                        _assert_object_schemas_closed(defs[target_name], defs, f"{context}.$defs.{target_name}")
                    else:
                        _assert_object_schemas_closed(branch, defs, f"{context}.{kw}[{idx}]")


def test_candidate_schemas_are_valid_draft_2020_12_and_closed():
    for name in CANDIDATE_SCHEMAS:
        schema = json.loads((SCHEMAS_DIR / name).read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        defs = schema.get("$defs", {})
        assert schema.get("type") == "object" or "oneOf" in schema, f"{name} has unexpected root shape"
        _assert_object_schemas_closed(schema, defs, name)
        for def_name, def_schema in defs.items():
            _assert_object_schemas_closed(def_schema, defs, f"{name}.$defs.{def_name}")


def test_release_candidate_v1_records_ratification_and_schema_digests_match():
    assert RC_PATH.is_file()
    text = RC_PATH.read_text(encoding="utf-8")
    assert "**Status:** normative" in text
    assert "decision-2026-12-21-contracts-v1-ratification" in text
    assert "sha256:de189c37155ecfe914fba3eb64621d378ff9c9a9ced847a54357f026a3e0cbb7" in text
    assert "sha256:53a126acd3e1afc63cfe8785bfdbaaeb684acc83a897881903c43d8653b65fae" in text
    assert "owner:c5fdab2564f735d1" in text
    matches = re.findall(r"`(spec/[^`]+)`\s*\|\s*`(sha256:[0-9a-f]{64})`", text)
    assert len(matches) >= len(CANDIDATE_CONTRACT_DOCS) + len(CANDIDATE_SCHEMAS) + 1
    seen = set()
    for rel, expected in matches:
        path = ROOT / rel
        assert path.is_file(), f"missing file listed in release-candidate-v1.md: {rel}"
        # JSON Schemas stay byte-identical after status promotion; contract Markdown
        # headers changed from candidate to normative and keep pre-ratification RC hashes.
        if rel.endswith(".schema.json"):
            actual = _sha256(path)
            assert actual == expected, f"schema digest mismatch for {rel}: expected {expected}, got {actual}"
        seen.add(rel)
    for name in CANDIDATE_CONTRACT_DOCS:
        assert f"spec/core/contracts/{name}" in seen
    assert "spec/core/perception-profile.md" in seen
    for name in CANDIDATE_SCHEMAS:
        assert f"spec/core/schemas/{name}" in seen


def test_build_manifest_v1_normative_schema_and_spec():
    readme = README_PATH.read_text(encoding="utf-8")
    assert "build-manifest.v1.md" in readme
    assert "seif.build-manifest.v1.schema.json" in readme
    assert "079-build-manifest-v1" in readme
    assert "Normative v1 (`decision-2026-12-25-build-manifest-v1-promotion`)" in readme
    assert "pending ratification" not in readme.lower()
    doc = (CONTRACTS_DIR / "build-manifest.v1.md").read_text(encoding="utf-8")
    assert "**Status:** normative" in doc
    assert "decision-2026-12-25-build-manifest-v1-promotion" in doc
    assert "sha256:43475f303af5d90314a889e8d145be14baf9eb9e780cb28a9d2bc40ff0d81a50" in doc
    assert "owner:c5fdab2564f735d1" in doc
    assert "seif-protocol-contract/corpus/079-build-manifest-v1/" in doc
    schema = json.loads((SCHEMAS_DIR / "seif.build-manifest.v1.schema.json").read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    defs = schema.get("$defs", {})
    assert schema.get("type") == "object"
    _assert_object_schemas_closed(schema, defs, "seif.build-manifest.v1.schema.json")
    for def_name, def_schema in defs.items():
        _assert_object_schemas_closed(def_schema, defs, f"seif.build-manifest.v1.schema.json.$defs.{def_name}")
