import json
from pathlib import Path
import shutil
import subprocess
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
HELM = shutil.which("helm")


@unittest.skipUnless(HELM, "Helm is required to render the integrated RAG charts")
class RagStackReviewTest(unittest.TestCase):
    def render(self, name, version, *args):
        chart = ROOT / f"stable/{name}/{version}"
        helm = subprocess.run(
            [HELM, "template", name, str(chart), "-n", f"ix-{name}", "--kube-version", "1.29.0",
             "-f", str(chart / "ix_values.yaml"), *args],
            check=True, text=True, capture_output=True,
        )
        return {(doc["kind"], doc["metadata"]["name"]): doc
                for doc in yaml.safe_load_all(helm.stdout) if doc}

    def test_ollama_and_qdrant_keep_dataset_mounts_and_internal_ports(self):
        ollama = self.render(
            "ollama-rag", "1.0.1", "--set",
            "settings.profile=vulkan,storage.hostPath=/mnt/SSD/NAS-AI/ollama-rag,service.type=NodePort",
        )
        self.assertEqual(ollama["Service", "ollama-rag"]["spec"]["ports"][0]["nodePort"], 31434)
        pod = ollama["Deployment", "ollama-rag"]["spec"]["template"]["spec"]
        self.assertEqual(pod["volumes"][0]["hostPath"]["path"], "/mnt/SSD/NAS-AI/ollama-rag")
        self.assertEqual(pod["containers"][0]["resources"]["limits"]["amd.com/gpu"], "1")
        qdrant = self.render(
            "qdrant", "1.0.4", "--is-upgrade", "--set",
            "service.type=NodePort,qdrant.apiKey=writer,qdrant.readOnlyApiKeyMode=existing,"
            "qdrant.readOnlyApiKeySecret=external-reader,storage.dataType=hostPath,"
            "storage.dataHostPath=/mnt/SSD/NAS-AI/Qdrant/storage,storage.snapshotsType=hostPath,"
            "storage.snapshotsHostPath=/mnt/SSD/NAS-AI/Qdrant/snapshots",
        )
        self.assertEqual(qdrant["Service", "qdrant"]["spec"]["ports"][0]["port"], 6333)
        self.assertEqual(qdrant["Service", "qdrant-external"]["spec"]["ports"][0]["nodePort"], 31633)
        self.assertEqual(qdrant["Secret", "qdrant-auth"]["stringData"], {"api-key": "writer"})
        pod = qdrant["Deployment", "qdrant"]["spec"]["template"]["spec"]
        env = {item["name"]: item for item in pod["containers"][0]["env"]}
        self.assertEqual(env["QDRANT__SERVICE__READ_ONLY_API_KEY"]["valueFrom"]["secretKeyRef"]["name"],
                         "external-reader")

    def test_webui_retains_chromadb_with_optional_gateway(self):
        baseline = self.render("open-webui", "1.0.1")
        self.assertNotIn(("Secret", "open-webui-gateway"), baseline)
        app = self.render("open-webui", "1.0.1", "--set", "gateway.enabled=true,gateway.apiKey=fictitious")
        env = {item["name"]: item for item in
               app["Deployment", "open-webui"]["spec"]["template"]["spec"]["containers"][0]["env"]}
        self.assertEqual(env["VECTOR_DB"]["value"], "chroma")
        self.assertEqual(env["ENABLE_OLLAMA_API"]["value"], "true")
        self.assertEqual(env["OPENAI_API_BASE_URLS"]["value"],
                         "http://rag-gateway.ix-rag-gateway.svc.cluster.local:8000/v1")
        self.assertEqual(env["OPENAI_API_KEYS"]["valueFrom"]["secretKeyRef"]["name"], "open-webui-gateway")
        external = self.render("open-webui", "1.0.1", "--set", "gateway.enabled=true,gateway.existingSecret=external")
        self.assertNotIn(("Secret", "open-webui-gateway"), external)

    def test_current_catalog_schemas_are_identical_to_forms(self):
        catalog = json.loads((ROOT / "catalog.json").read_text())["stable"]
        for name in ("ollama-rag", "qdrant", "open-webui", "rag-indexer", "rag-gateway"):
            with self.subTest(app=name):
                app = ROOT / "stable" / name
                version = catalog[name]["latest_version"]
                schema = yaml.safe_load((app / version / "questions.yaml").read_text())
                self.assertEqual(json.loads((app / "app_versions.json").read_text())[version]["schema"], schema)
