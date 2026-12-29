"""Focused semantic checks for the Environment Graph runtime-host examples."""

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "spec/core/examples/environment-graph"


def read_example(name):
    return json.loads((EXAMPLES / name).read_text(encoding="utf-8"))


def digest(value):
    canonical = json.dumps(
        value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(canonical).hexdigest()


class RuntimeHostExamplesTest(unittest.TestCase):
    def test_ioc_graph_keeps_the_inner_host_distinct_and_provenanced(self):
        nodes = read_example("runtime-host-ioc-nodes.json")
        edges = read_example("runtime-host-ioc-edges.json")
        refs = {node["ref"]["kind"]: node["ref"] for node in nodes}

        self.assertEqual(refs["nexus"], {"kind": "nexus", "id": "host"})
        self.assertEqual(
            refs["runtime-host"],
            {"kind": "runtime-host", "id": "docker/ns_01/runtime_01"},
        )
        self.assertEqual(refs["workspace"]["id"], "ws_ioc_simulation")
        self.assertEqual(nodes[1]["epistemic"], "OBSERVED")
        self.assertEqual(nodes[1]["state"]["value"], "available")
        self.assertNotEqual(refs["nexus"], refs["runtime-host"])
        provider, namespace, instance = refs["runtime-host"]["id"].split("/")
        self.assertEqual((provider, namespace, instance), ("docker", "ns_01", "runtime_01"))
        self.assertTrue(all(part not in {".", ".."} for part in (provider, namespace, instance)))

        for node in nodes:
            self.assertTrue(node["source"])
            self.assertEqual(node["coord"]["digest"], digest(node["coord"]["path"]))
            self.assertNotIn("/Users/", node["ref"]["id"])

        runs = next(edge for edge in edges if edge["relation"] == "runs")
        self.assertEqual(runs["from"], refs["runtime-host"])
        self.assertEqual(runs["to"], refs["workspace"])
        self.assertFalse(runs["containment"])
        self.assertEqual((runs["basis"], runs["epistemic"]), ("observed", "OBSERVED"))
        self.assertEqual(runs["origin"], "docker inspect")
        self.assertEqual([edge["relation"] for edge in edges if edge["containment"]], ["contains", "contains"])
        known_refs = {json.dumps(node["ref"], sort_keys=True) for node in nodes}
        for edge in edges:
            self.assertIn(json.dumps(edge["from"], sort_keys=True), known_refs)
            self.assertIn(json.dumps(edge["to"], sort_keys=True), known_refs)

    def test_inspect_separates_declaration_from_provider_observation(self):
        inspect = read_example("runtime-host-ioc-inspect.json")
        self.assertEqual(inspect["schema"], "seif.inspect.v2")
        self.assertEqual(inspect["ref"]["kind"], "runtime-host")
        self.assertEqual(inspect["revision"], digest({k: v for k, v in inspect.items() if k not in {"revision", "observed_at"}}))

        declared = {item["key"]: item for item in inspect["declared"]}
        effective_keys = [item["key"] for item in inspect["effective"]]
        self.assertEqual(len(effective_keys), len(set(effective_keys)))
        effective = {item["key"]: item for item in inspect["effective"]}
        self.assertEqual(
            (
                effective["runtime.provider"]["value"],
                effective["runtime.namespace_id"]["value"],
                effective["runtime.instance_id"]["value"],
            ),
            tuple(inspect["ref"]["id"].split("/")),
        )
        self.assertTrue(
            all(
                item["epistemic"] == "OBSERVED" and item["origin"] == "docker inspect"
                for item in (
                    effective["runtime.provider"],
                    effective["runtime.namespace_id"],
                    effective["runtime.instance_id"],
                )
            )
        )
        self.assertEqual(declared["runtime.workspace_id"]["value"], "ws_ioc_simulation")
        self.assertEqual(declared["runtime.workspace_id"]["origin"], "project.seif.json#workspaces/simulation")
        self.assertEqual(effective["runtime.workspace_id"]["value"], "ws_ioc_simulation")
        self.assertEqual(effective["runtime.workspace_id"]["origin"], "docker inspect")
        self.assertEqual(effective["runtime.workspace_id"]["epistemic"], "OBSERVED")
        self.assertEqual(inspect["related"][0]["relation"], "runs")
        self.assertEqual(inspect["related"][0]["basis"], "observed")
        self.assertEqual(inspect["persisted"], [])
        self.assertIn({"field": "persisted", "code": "ENGINE_NOT_QUERIED"}, inspect["unknowns"])

    def test_unavailable_and_unobserved_do_not_invent_identity(self):
        unavailable = read_example("runtime-host-unavailable-inspect.json")
        self.assertEqual(unavailable["ref"]["kind"], "runtime-host")
        self.assertEqual(unavailable["epistemic"], "UNAVAILABLE")
        self.assertIsNone(unavailable["state"])
        unavailable_declared = {item["key"]: item for item in unavailable["declared"]}
        self.assertEqual(
            unavailable_declared["runtime.image"],
            {
                "key": "runtime.image",
                "label": "Declared image",
                "value": "ioc-simulation@sha256:1111111111111111111111111111111111111111111111111111111111111111",
                "origin": "project.seif.json#runtime.services/ioc",
            },
        )
        unavailable_effective = {item["key"]: item for item in unavailable["effective"]}
        self.assertEqual(
            (
                unavailable_effective["runtime.provider"]["value"],
                unavailable_effective["runtime.namespace_id"]["value"],
                unavailable_effective["runtime.instance_id"]["value"],
            ),
            tuple(unavailable["ref"]["id"].split("/")),
        )
        self.assertTrue(
            all(
                item["epistemic"] == "KNOWN" and item["origin"] == "runtime registry"
                for item in unavailable_effective.values()
            )
        )
        self.assertIn(
            {"field": "availability", "code": "MOTOR_UNAVAILABLE"},
            unavailable["unknowns"],
        )
        self.assertEqual(unavailable["revision"], digest({k: v for k, v in unavailable.items() if k not in {"revision", "observed_at"}}))

        unobserved = read_example("runtime-host-unobserved-unknown.json")
        self.assertEqual(set(unobserved), {"ref", "field", "code"})
        self.assertEqual(unobserved["ref"], {"kind": "workspace", "id": "ws_ioc_simulation"})
        self.assertEqual((unobserved["field"], unobserved["code"]), ("runtime_host", "NO_OBSERVATION_CHANNEL"))
        self.assertEqual(unobserved["ref"]["kind"], "workspace")


if __name__ == "__main__":
    unittest.main()
