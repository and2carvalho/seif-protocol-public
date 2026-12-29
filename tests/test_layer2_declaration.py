"""Offline schema and semantic vectors for the draft Layer 2 declaration."""

from __future__ import annotations

import copy
import hashlib
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "spec/core/schemas/seif.layer2.declaration.v0.schema.json"
VECTORS = ROOT / "spec/core/examples/layer2-declaration"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
VALIDATOR = Draft202012Validator(SCHEMA)
MAX_DOCUMENT_BYTES = 1_048_576


def canonical(value):
    """JCS for this closed schema: ASCII property names and string/array/object values only."""
    if isinstance(value, dict):
        if not all(isinstance(key, str) and key.isascii() for key in value):
            raise ValueError("Layer 2 object keys must be ASCII strings")
        ordered = sorted(value, key=lambda key: key.encode("utf-16be"))
        return b"{" + b",".join(canonical(key) + b":" + canonical(value[key]) for key in ordered) + b"}"
    if isinstance(value, list):
        return b"[" + b",".join(canonical(item) for item in value) + b"]"
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")
    raise ValueError("Layer 2 canonical values must be strings, arrays, or objects")


def digest(value):
    return "sha256:" + hashlib.sha256(value).hexdigest()


def validate_document(document, resolve_skill=None, *, resolver_context=None):
    errors = list(VALIDATOR.iter_errors(document))
    if errors:
        return [error.message for error in errors]
    without_digest = {key: value for key, value in document.items() if key != "digest"}
    if document.get("digest") != digest(canonical(without_digest)):
        return ["top-level digest mismatch"]
    prompts = {item["id"]: item for item in document["prompts"]}
    if len(prompts) != len(document["prompts"]):
        return ["duplicate prompt id"]
    for prompt in document["prompts"]:
        prompt_digest = digest(prompt["content"].encode("utf-8"))
        if len(prompt["content"].encode("utf-8")) > 262_144:
            return ["prompt exceeds size limit"]
        if prompt["version"] != prompt_digest or prompt["digest"] != prompt_digest:
            return ["prompt digest mismatch"]
    role_ids = [role["id"] for role in document["roles"]]
    if role_ids != sorted(set(role_ids), key=lambda item: item.encode("utf-8")):
        return ["role IDs are not sorted and unique"]
    for role in document["roles"]:
        reference = role["prompt"]
        prompt = prompts.get(reference["id"])
        if not prompt or any(reference[key] != prompt[key] for key in ("version", "digest")):
            return ["role prompt reference mismatch"]
        skills = [skill["id"] for skill in role["skills"]]
        if skills != sorted(set(skills), key=lambda item: item.encode("utf-8")):
            return ["skill IDs are not sorted and unique"]
        for skill in role["skills"]:
            if resolve_skill is None or resolver_context is None:
                return ["governed skill resolver and trusted context required"]
            try:
                current = resolve_skill(resolver_context, skill["id"])
                current_is_authoritative = (
                    isinstance(current, dict)
                    and current.get("workspace_id") == resolver_context.get("workspace_id")
                    and current.get("environment") == resolver_context.get("environment")
                    and current.get("status") == "active"
                    and current.get("production_label") == "production"
                    and current.get("production_label_head") == skill["version_digest"]
                    and current.get("version_digest") == skill["version_digest"]
                    and current.get("dependencies_revoked") is False
                    and current.get("ratification_verified") is True
                )
            except Exception:
                return ["governed skill lookup failed"]
            if not current_is_authoritative:
                return ["skill is not currently governed production version"]
    prompt_ids = [prompt["id"] for prompt in document["prompts"]]
    if prompt_ids != sorted(set(prompt_ids), key=lambda item: item.encode("utf-8")):
        return ["prompt IDs are not sorted and unique"]
    return []


def reject_duplicates(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("duplicate JSON key")
        value[key] = item
    return value


def reject_non_finite(value):
    raise ValueError(f"non-finite JSON number: {value}")


def read_document(raw: bytes, *, resolve_skill=None, resolver_context=None):
    """Strict fixture reader: bound wire bytes before decoding or parsing."""
    if len(raw) > MAX_DOCUMENT_BYTES:
        raise ValueError("document exceeds encoded size limit")
    text = raw.decode("utf-8", errors="strict")
    document = json.loads(
        text,
        object_pairs_hook=reject_duplicates,
        parse_constant=reject_non_finite,
    )
    errors = validate_document(document, resolve_skill=resolve_skill, resolver_context=resolver_context)
    if errors:
        raise ValueError("invalid Layer 2 declaration: " + "; ".join(errors))
    return document


def write_document(path: Path, document):
    """Fixture writer used by the reader round-trip test."""
    payload = copy.deepcopy(document)
    payload.pop("digest", None)
    payload["digest"] = digest(canonical(payload))
    path.write_bytes(canonical(payload))


def dependency_closure(store, root_digest):
    """Return transitive pins, or None when the pinned graph contains a cycle."""
    states = {}
    closure = set()

    def visit(version_digest):
        state = states.get(version_digest, 0)
        if state == 1:
            return False
        if state == 2:
            return True
        states[version_digest] = 1
        for child_digest in store["version_dependencies"].get(version_digest, []):
            closure.add(child_digest)
            if not visit(child_digest):
                return False
        states[version_digest] = 2
        return True

    return closure if visit(root_digest) else None


def resolve_fixture_skill(store, context, skill_id):
    """Replay a small governed-store fixture using asset-versioning event order."""
    if context != {"workspace_id": store["workspace_id"], "environment": store["environment"]}:
        return None
    asset = store["assets"].get(skill_id)
    if asset is None:
        return None
    admitted = set()
    revoked = set()
    heads = {}
    revision = 0
    event_ids = set()
    supersedes = {}
    label_history = {}
    for event in asset["amendments"]:
        event_id = event.get("event_id")
        if (
            type(event.get("expected_revision")) is not int
            or event.get("expected_revision") != revision
            or not isinstance(event_id, str)
            or not event_id
            or event_id in event_ids
        ):
            return None
        event_ids.add(event_id)
        if event["event"] == "imported":
            admitted.add(event["version_digest"])
        elif event["event"] == "label_set":
            if event.get("label") != "production":
                return None
            key = (event["environment"], event["label"])
            if event.get("old_version_digest") != heads.get(key) or event["new_version_digest"] not in admitted:
                return None
            pinned_dependencies = dependency_closure(store, event["new_version_digest"])
            if pinned_dependencies is None:
                return None
            decision = store["decisions"].get(event["decision_ref"])
            if (
                decision is None
                or decision.get("verified") is not True
                or decision.get("reviews_verified") is not True
                or decision.get("revision") != event["decision_revision"]
                or decision.get("workspace_id") != context["workspace_id"]
                or decision.get("asset_id") != skill_id
                or decision.get("version_digest") != event["new_version_digest"]
                or decision.get("environment") != event["environment"]
                or decision.get("label") != event["label"]
                or decision.get("action") not in ("promote", "rollback")
                or decision.get("dependencies") != sorted(pinned_dependencies, key=lambda value: value.encode("utf-8"))
            ):
                return None
            if decision["action"] == "rollback" and event["new_version_digest"] not in label_history.get(key, set()):
                return None
            heads[key] = event["new_version_digest"]
            label_history.setdefault(key, set()).add(event["new_version_digest"])
        elif event["event"] == "supersedes":
            old_digest = event["old_version_digest"]
            new_digest = event["new_version_digest"]
            if old_digest not in admitted or new_digest not in admitted:
                return None
            pending = [new_digest]
            seen = set()
            while pending:
                candidate = pending.pop()
                if candidate == old_digest:
                    return None
                if candidate in seen:
                    continue
                seen.add(candidate)
                pending.extend(supersedes.get(candidate, []))
            supersedes.setdefault(old_digest, set()).add(new_digest)
        elif event["event"] == "revoke":
            if event["version_digest"] not in admitted:
                return None
            revoked.add(event["version_digest"])
        else:
            return None
        revision += 1

    production_head = heads.get((context["environment"], "production"))
    if production_head not in admitted:
        return None

    seen_dependencies = dependency_closure(store, production_head)
    if seen_dependencies is None:
        return None

    for dependency_digest in seen_dependencies:
        history = store["dependency_histories"].get(dependency_digest)
        if not isinstance(history, list):
            return None
        dependency_admitted = False
        dependency_revision = 0
        dependency_event_ids = set()
        for event in history:
            event_id = event.get("event_id")
            if (
                type(event.get("expected_revision")) is not int
                or event.get("expected_revision") != dependency_revision
                or not isinstance(event_id, str)
                or not event_id
                or event_id in dependency_event_ids
            ):
                return None
            dependency_event_ids.add(event_id)
            if event["event"] == "imported" and event["version_digest"] == dependency_digest:
                dependency_admitted = True
            elif event["event"] == "revoke":
                if not dependency_admitted or event["version_digest"] != dependency_digest:
                    return None
                revoked.add(dependency_digest)
            else:
                return None
            dependency_revision += 1
        if not dependency_admitted:
            return None

    dependencies_revoked = any(digest in revoked for digest in seen_dependencies)
    return {
        "workspace_id": context["workspace_id"],
        "environment": context["environment"],
        "version_digest": production_head,
        "production_label_head": production_head,
        "production_label": "production",
        "status": "revoked" if production_head in revoked else "active",
        "dependencies_revoked": dependencies_revoked,
        "ratification_verified": True,
    }


class Layer2DeclarationTest(unittest.TestCase):
    def read(self, name):
        return json.loads((VECTORS / name).read_text(encoding="utf-8"))

    @staticmethod
    def trusted_fixture_skill(document):
        version_digest = "sha256:be60b15c35233295145bd2f9759841d94577231b2cc0c262fbb89c480290297a"
        context = {"workspace_id": "workspace-1", "environment": "development"}
        store = {
            "workspace_id": context["workspace_id"],
            "environment": context["environment"],
            "assets": {
                "seif-review": {
                    "amendments": [
                        {"event": "imported", "event_id": "event-1", "expected_revision": 0, "version_digest": "sha256:" + "a" * 64},
                        {"event": "label_set", "event_id": "event-2", "expected_revision": 1, "label": "production", "environment": "development", "old_version_digest": None, "new_version_digest": "sha256:" + "a" * 64, "decision_ref": "decision-1", "decision_revision": "sha256:" + "1" * 64},
                        {"event": "imported", "event_id": "event-3", "expected_revision": 2, "version_digest": version_digest},
                        {"event": "label_set", "event_id": "event-4", "expected_revision": 3, "label": "production", "environment": "development", "old_version_digest": "sha256:" + "a" * 64, "new_version_digest": version_digest, "decision_ref": "decision-2", "decision_revision": "sha256:" + "d" * 64},
                    ]
                }
            },
            "decisions": {
                "decision-1": {"verified": True, "reviews_verified": True, "revision": "sha256:" + "1" * 64, "workspace_id": "workspace-1", "asset_id": "seif-review", "version_digest": "sha256:" + "a" * 64, "environment": "development", "label": "production", "action": "promote", "dependencies": []},
                "decision-2": {"verified": True, "reviews_verified": True, "revision": "sha256:" + "d" * 64, "workspace_id": "workspace-1", "asset_id": "seif-review", "version_digest": version_digest, "environment": "development", "label": "production", "action": "promote", "dependencies": ["sha256:" + "e" * 64, "sha256:" + "f" * 64]},
            },
            "version_dependencies": {
                version_digest: ["sha256:" + "e" * 64],
                "sha256:" + "e" * 64: ["sha256:" + "f" * 64],
            },
            "dependency_histories": {
                "sha256:" + "e" * 64: [{"event": "imported", "event_id": "dep-e1", "expected_revision": 0, "version_digest": "sha256:" + "e" * 64}],
                "sha256:" + "f" * 64: [{"event": "imported", "event_id": "dep-f1", "expected_revision": 0, "version_digest": "sha256:" + "f" * 64}],
            },
        }
        resolver = lambda resolver_context, skill_id: resolve_fixture_skill(store, resolver_context, skill_id)
        return context, store, resolver

    def test_positive_vector_passes_schema_and_semantics(self):
        document = self.read("valid-basic.json")
        context, _store, resolver = self.trusted_fixture_skill(document)
        self.assertEqual(validate_document(document, resolve_skill=resolver, resolver_context=context), [])

    def test_negative_vectors_fail_for_the_documented_reason(self):
        candidate = self.read("invalid-candidate-skill.json")
        self.assertTrue(list(VALIDATOR.iter_errors(candidate)))
        with self.assertRaisesRegex(ValueError, "invalid Layer 2 declaration"):
            read_document(json.dumps(candidate).encode("utf-8"))
        candidate = self.read("invalid-unknown-field.json")
        self.assertTrue(list(VALIDATOR.iter_errors(candidate)))
        with self.assertRaisesRegex(ValueError, "invalid Layer 2 declaration"):
            read_document(json.dumps(candidate).encode("utf-8"))
        candidate = self.read("invalid-prompt-digest.json")
        self.assertEqual(validate_document(candidate), ["prompt digest mismatch"])
        with self.assertRaisesRegex(ValueError, "invalid Layer 2 declaration"):
            read_document(json.dumps(candidate).encode("utf-8"))

    def test_writer_reader_round_trip_and_tampering(self):
        document = self.read("valid-basic.json")
        context, _store, resolver = self.trusted_fixture_skill(document)
        target = Path(self._testMethodName + ".json")
        try:
            write_document(target, document)
            actual = read_document(target.read_bytes(), resolve_skill=resolver, resolver_context=context)
            self.assertEqual(actual, document)
            actual["prompts"][0]["content"] += " Changed."
            target.write_text(json.dumps(actual), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "top-level digest mismatch"):
                read_document(target.read_bytes(), resolve_skill=resolver, resolver_context=context)
        finally:
            target.unlink(missing_ok=True)

    def test_duplicate_json_keys_are_rejected(self):
        raw = b'{"schema":"seif.layer2.declaration.v0","schema":"other"}'
        with self.assertRaises(ValueError):
            read_document(raw)

    def test_reader_rejects_oversize_wire_before_json_parsing(self):
        raw = b" " * (MAX_DOCUMENT_BYTES + 1)
        with self.assertRaisesRegex(ValueError, "encoded size limit"):
            read_document(raw)

    def test_reader_rejects_invalid_utf8_and_non_finite_numbers(self):
        with self.assertRaises(UnicodeDecodeError):
            read_document(b"\xff")
        with self.assertRaisesRegex(ValueError, "non-finite"):
            read_document(b'{"value":NaN}')

    def test_reader_resolves_skill_status_and_exact_digest_live(self):
        document = self.read("valid-basic.json")
        raw = json.dumps(document).encode("utf-8")
        context, store, resolver = self.trusted_fixture_skill(document)
        self.assertEqual(read_document(raw, resolve_skill=resolver, resolver_context=context), document)

        revoked_version = copy.deepcopy(store)
        revoked_version["assets"]["seif-review"]["amendments"].append(
            {"event": "revoke", "event_id": "event-5", "expected_revision": 4, "version_digest": document["roles"][0]["skills"][0]["version_digest"]}
        )
        revoked_dependency = copy.deepcopy(store)
        revoked_dependency["dependency_histories"]["sha256:" + "f" * 64].append(
            {"event": "revoke", "event_id": "dep-f2", "expected_revision": 1, "version_digest": "sha256:" + "f" * 64}
        )
        stale_head = copy.deepcopy(store)
        stale_head["assets"]["seif-review"]["amendments"][-1]["new_version_digest"] = "sha256:" + "0" * 64
        candidate_label = copy.deepcopy(store)
        candidate_label["assets"]["seif-review"]["amendments"][-1]["label"] = "candidate"
        bad_decision = copy.deepcopy(store)
        bad_decision["decisions"]["decision-1"]["verified"] = False
        bad_reviews = copy.deepcopy(store)
        bad_reviews["decisions"]["decision-2"]["reviews_verified"] = False
        bad_decision_label = copy.deepcopy(store)
        bad_decision_label["decisions"]["decision-2"]["label"] = "candidate"
        bad_decision_action = copy.deepcopy(store)
        bad_decision_action["decisions"]["decision-2"]["action"] = "delete"
        rollback_to_unassigned = copy.deepcopy(store)
        rollback_to_unassigned["decisions"]["decision-2"]["action"] = "rollback"
        bad_decision_dependencies = copy.deepcopy(store)
        bad_decision_dependencies["decisions"]["decision-2"]["dependencies"] = ["sha256:" + "e" * 64]
        bad_revision = copy.deepcopy(store)
        bad_revision["decisions"]["decision-1"]["revision"] = "sha256:" + "0" * 64
        label_before_import = copy.deepcopy(store)
        history = label_before_import["assets"]["seif-review"]["amendments"]
        history.pop(2)
        history[-1]["expected_revision"] = 2
        bad_old_head = copy.deepcopy(store)
        bad_old_head["assets"]["seif-review"]["amendments"][-1]["old_version_digest"] = None
        duplicate_event_id = copy.deepcopy(store)
        duplicate_event_id["assets"]["seif-review"]["amendments"][-1]["event_id"] = "event-3"
        wrong_event_revision = copy.deepcopy(store)
        wrong_event_revision["assets"]["seif-review"]["amendments"][-1]["expected_revision"] = 2
        foreign_workspace = copy.deepcopy(store)
        foreign_workspace["workspace_id"] = "workspace-foreign"
        missing_dependency_history = copy.deepcopy(store)
        del missing_dependency_history["dependency_histories"]["sha256:" + "f" * 64]
        mismatched_dependency_history = copy.deepcopy(store)
        mismatched_dependency_history["dependency_histories"]["sha256:" + "f" * 64][0]["version_digest"] = "sha256:" + "e" * 64
        empty_dependency_event_id = copy.deepcopy(store)
        empty_dependency_event_id["dependency_histories"]["sha256:" + "f" * 64][0]["event_id"] = ""
        boolean_dependency_revision = copy.deepcopy(store)
        boolean_dependency_revision["dependency_histories"]["sha256:" + "f" * 64][0]["expected_revision"] = False
        boolean_amendment_revision = copy.deepcopy(store)
        boolean_amendment_revision["assets"]["seif-review"]["amendments"][0]["expected_revision"] = False
        cyclic_dependencies = copy.deepcopy(store)
        skill_digest = document["roles"][0]["skills"][0]["version_digest"]
        cyclic_dependencies["version_dependencies"]["sha256:" + "f" * 64] = [skill_digest]
        unsupported_amendment = copy.deepcopy(store)
        unsupported_amendment["assets"]["seif-review"]["amendments"].append(
            {"event": "future_event", "event_id": "event-5", "expected_revision": 4}
        )
        unsupported_label = copy.deepcopy(store)
        unsupported_label["assets"]["seif-review"]["amendments"].append(
            {"event": "label_set", "event_id": "event-5", "expected_revision": 4, "label": "candidate", "environment": "development", "old_version_digest": None, "new_version_digest": "sha256:" + "a" * 64, "decision_ref": "decision-3", "decision_revision": "sha256:" + "3" * 64}
        )
        unsupported_label["decisions"]["decision-3"] = {"verified": True, "reviews_verified": True, "revision": "sha256:" + "3" * 64, "workspace_id": "workspace-1", "asset_id": "seif-review", "version_digest": "sha256:" + "a" * 64, "environment": "development", "label": "candidate", "action": "promote", "dependencies": []}
        cyclic_supersedes = copy.deepcopy(store)
        cyclic_supersedes["assets"]["seif-review"]["amendments"].extend(
            [
                {"event": "supersedes", "event_id": "event-5", "expected_revision": 4, "old_version_digest": "sha256:" + "a" * 64, "new_version_digest": skill_digest},
                {"event": "supersedes", "event_id": "event-6", "expected_revision": 5, "old_version_digest": skill_digest, "new_version_digest": "sha256:" + "a" * 64},
            ]
        )

        for stale_store, stale_context in (
            (None, context),
            (revoked_version, context),
            (revoked_dependency, context),
            (stale_head, context),
            (candidate_label, context),
            (bad_decision, context),
            (bad_reviews, context),
            (bad_decision_label, context),
            (bad_decision_action, context),
            (rollback_to_unassigned, context),
            (bad_decision_dependencies, context),
            (bad_revision, context),
            (label_before_import, context),
            (bad_old_head, context),
            (duplicate_event_id, context),
            (wrong_event_revision, context),
            (foreign_workspace, context),
            (missing_dependency_history, context),
            (mismatched_dependency_history, context),
            (empty_dependency_event_id, context),
            (boolean_dependency_revision, context),
            (boolean_amendment_revision, context),
            (cyclic_dependencies, context),
            (unsupported_amendment, context),
            (unsupported_label, context),
            (cyclic_supersedes, context),
            (store, {"workspace_id": "workspace-foreign", "environment": "development"}),
            (store, {"workspace_id": "workspace-1", "environment": "production"}),
        ):
            stale_resolver = lambda resolver_context, skill_id, source=stale_store: (
                resolve_fixture_skill(source, resolver_context, skill_id) if source is not None else None
            )
            with self.assertRaisesRegex(ValueError, "currently governed production version"):
                read_document(raw, resolve_skill=stale_resolver, resolver_context=stale_context)

    def test_jcs_canonicalization_vector_and_required_trusted_context(self):
        self.assertEqual(canonical({"z": "é", "a": "x"}), b'{"a":"x","z":"\xc3\xa9"}')
        document = self.read("valid-basic.json")
        self.assertEqual(
            validate_document(document, resolve_skill=lambda _context, _skill_id: {}),
            ["governed skill resolver and trusted context required"],
        )

    def test_reader_enforces_prompt_utf8_byte_limit(self):
        document = self.read("valid-basic.json")
        prompt = document["prompts"][0]
        prompt["content"] = "é" * 131_073
        prompt_digest = digest(prompt["content"].encode("utf-8"))
        prompt["version"] = prompt_digest
        prompt["digest"] = prompt_digest
        unsigned = {key: value for key, value in document.items() if key != "digest"}
        document["digest"] = digest(canonical(unsigned))
        raw = json.dumps(document, ensure_ascii=False).encode("utf-8")
        with self.assertRaisesRegex(ValueError, "prompt exceeds size limit"):
            context, _store, resolver = self.trusted_fixture_skill(document)
            read_document(raw, resolve_skill=resolver, resolver_context=context)

    def test_reader_fails_closed_when_governed_skill_lookup_fails(self):
        document = self.read("valid-basic.json")
        raw = json.dumps(document).encode("utf-8")

        context = {"workspace_id": "workspace-1", "environment": "development"}

        def unavailable(_context, _skill_id):
            raise OSError("registry unavailable")

        with self.assertRaisesRegex(ValueError, "governed skill lookup failed"):
            read_document(raw, resolve_skill=unavailable, resolver_context=context)


if __name__ == "__main__":
    unittest.main()
