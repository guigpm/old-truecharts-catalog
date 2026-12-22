import json
from pathlib import Path
import shutil
import subprocess
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]
HELM = shutil.which("helm")


@unittest.skipUnless(HELM, "Helm is required to render the service charts")
class RagServiceChartsTest(unittest.TestCase):
    def render(self, name, *options):
        chart = ROOT / "stable" / name / "0.1.0"
        output = subprocess.run(
            [HELM, "template", name, str(chart), "-n", f"ix-{name}", "--kube-version", "1.29.0", *options],
            check=True, text=True, capture_output=True,
        ).stdout
        return {doc["kind"]: doc for doc in yaml.safe_load_all(output) if doc}

    def test_indexer_uses_read_only_sources_and_writable_state(self):
        app = self.render(
            "rag-indexer", "--set",
            "storage.knowledgeHostPath=/mnt/SSD/NAS-AI/knowledge,"
            "storage.repositoriesHostPath=/mnt/SSD/NAS-AI/repositories,"
            "storage.stateHostPath=/mnt/SSD/NAS-AI/indexer,policy.enabled=true",
        )
        pod = app["Deployment"]["spec"]["template"]["spec"]
        container = pod["containers"][0]
        mounts = {mount["mountPath"]: mount for mount in container["volumeMounts"]}
        self.assertTrue(mounts["/knowledge"]["readOnly"])
        self.assertTrue(mounts["/repositories"]["readOnly"])
        self.assertFalse(mounts["/data"].get("readOnly", False))
        self.assertNotIn("Service", app)
        self.assertNotIn("PersistentVolumeClaim", app)
        self.assertEqual(app["NetworkPolicy"]["spec"]["ingress"], [])

    def test_gateway_defaults_to_clusterip_and_can_publish_nodeport(self):
        app = self.render("rag-gateway")
        self.assertEqual(app["Service"]["spec"]["type"], "ClusterIP")
        container = app["Deployment"]["spec"]["template"]["spec"]["containers"][0]
        refs = {env["name"]: env["valueFrom"]["secretKeyRef"]["key"]
                for env in container["env"] if "valueFrom" in env}
        self.assertEqual(refs, {"QDRANT_READ_ONLY_API_KEY": "QDRANT_READ_ONLY_API_KEY",
                                "GATEWAY_KEYS_JSON": "GATEWAY_KEYS_JSON"})
        self.assertEqual(container["readinessProbe"]["httpGet"]["path"], "/ready")
        published = self.render("rag-gateway", "--set", "service.type=NodePort")
        self.assertEqual(published["Service"]["spec"]["ports"][0]["nodePort"], 31800)

    def test_catalog_links_a_verified_image_and_matches_questions(self):
        catalog = json.loads((ROOT / "catalog.json").read_text())["stable"]
        for app in ("rag-indexer", "rag-gateway"):
            with self.subTest(app=app):
                path = ROOT / "stable" / app
                versions = json.loads((path / "app_versions.json").read_text())
                version = catalog[app]["latest_version"]
                entry = versions[version]
                defaults = yaml.safe_load((path / version / "values.yaml").read_text())
                self.assertRegex(defaults["image"]["ref"],
                                 rf"^ghcr\.io/guigpm/charts-extras/{app}:v[0-9.]+@sha256:[0-9a-f]{{64}}$")
                self.assertEqual(entry["schema"], yaml.safe_load((path / version / "questions.yaml").read_text()))
