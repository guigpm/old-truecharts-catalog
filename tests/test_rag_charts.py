import json
from pathlib import Path
import shutil
import subprocess
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]
HELM = shutil.which("helm")


@unittest.skipUnless(HELM, "Helm is required to render the RAG charts")
class RagChartsTest(unittest.TestCase):
    def render(self, app, *options):
        chart = ROOT / "stable" / app / "1.0.0"
        result = subprocess.run(
            [HELM, "template", app, str(chart), "-n", f"ix-{app}",
             "-f", str(chart / "ix_values.yaml"), "--kube-version", "1.29.0",
             *options],
            check=True, capture_output=True, text=True,
        )
        return {doc["kind"]: doc for doc in yaml.safe_load_all(result.stdout) if doc}

    def test_ollama_profiles(self):
        resources = {"cpu": set(), "cuda": {"nvidia.com/gpu"},
                     "vulkan": {"amd.com/gpu"}, "rocm": {"amd.com/gpu"}}
        for profile, gpu in resources.items():
            with self.subTest(profile=profile):
                docs = self.render("ollama-rag", "--set", f"settings.profile={profile}")
                pod = docs["Deployment"]["spec"]["template"]["spec"]
                container = pod["containers"][0]
                limits = container["resources"]["limits"]
                self.assertEqual(set(limits) - {"cpu", "memory"}, gpu)
                self.assertEqual("-rocm@" in container["image"], profile == "rocm")
                env = {item["name"]: item["value"] for item in container["env"]}
                self.assertEqual(env["OLLAMA_VULKAN"], "1" if profile == "vulkan" else "0")
                self.assertEqual(docs["Service"]["spec"]["type"], "ClusterIP")

    def test_upgrade_preserves_data_and_resource_names(self):
        for app in ("ollama-rag", "open-webui"):
            with self.subTest(app=app):
                install = self.render(app)
                self.assertEqual(install, self.render(app, "--is-upgrade"))
                pvc = install["PersistentVolumeClaim"]["metadata"]["name"]
                pod = install["Deployment"]["spec"]["template"]["spec"]
                self.assertEqual(pod["volumes"][0]["persistentVolumeClaim"]["claimName"], pvc)
                host = self.render(app, "--is-upgrade", "--set", "storage.hostPath=/mnt/tank/rag")
                self.assertNotIn("PersistentVolumeClaim", host)
                pod = host["Deployment"]["spec"]["template"]["spec"]
                self.assertEqual(pod["volumes"][0]["hostPath"]["type"], "Directory")

    def test_webui_default_and_qdrant_connection(self):
        default = self.render("open-webui")
        self.assertEqual(default["ConfigMap"]["data"]["port"], "30880")
        spec = default["Deployment"]["spec"]["template"]["spec"]
        env = {item["name"]: item.get("value") for item in spec["containers"][0]["env"]}
        self.assertEqual(env["VECTOR_DB"], "chroma")
        self.assertEqual(env["WEBUI_SECRET_KEY_FILE"], "/app/backend/data/.webui_secret_key")
        docs = self.render(
            "open-webui", "--set",
            "settings.vectorDb=qdrant,settings.qdrantUrl=http://qdrant:6333,"
            "settings.qdrantSecret=vector-key,service.type=ClusterIP",
        )
        self.assertNotIn("ConfigMap", docs)
        env = docs["Deployment"]["spec"]["template"]["spec"]["containers"][0]["env"]
        key = next(item for item in env if item["name"] == "QDRANT_API_KEY")
        self.assertEqual(key["valueFrom"]["secretKeyRef"]["name"], "vector-key")
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            self.render("open-webui", "--set", "settings.vectorDb=qdrant")
        self.assertIn("Qdrant requires", failure.exception.stderr)

    def test_catalog_schema_matches_questions(self):
        catalog = json.loads((ROOT / "catalog.json").read_text())
        for app in ("ollama-rag", "open-webui"):
            with self.subTest(app=app):
                folder = ROOT / "stable" / app
                index = json.loads((folder / "app_versions.json").read_text())
                questions = yaml.safe_load((folder / "1.0.0" / "questions.yaml").read_text())
                self.assertEqual(index["1.0.0"]["schema"], questions)
                self.assertEqual(catalog["stable"][app]["latest_version"], "1.0.0")
