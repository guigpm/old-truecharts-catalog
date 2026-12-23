import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import yaml

import build_app_versions
import update_apps
import update_rag_extras


ROOT = Path(__file__).resolve().parents[1]
HELM = shutil.which("helm")


@unittest.skipUnless(HELM, "Helm is required to validate the pilot charts")
class RagPilotChartsTest(unittest.TestCase):
    def render(self, app, *options):
        chart = ROOT / "stable" / app / "1.0.0"
        output = subprocess.run(
            [HELM, "template", app, str(chart), "-f", str(chart / "ix_values.yaml"), *options],
            text=True, capture_output=True, check=True,
        ).stdout
        return {(item["kind"], item["metadata"]["name"]): item
                for item in yaml.safe_load_all(output) if item}

    def test_anythingllm_uses_local_storage_and_optional_qdrant_secret(self):
        docs = self.render("anythingllm")
        self.assertIn(("PersistentVolumeClaim", "anythingllm-storage"), docs)
        self.assertNotIn(("Secret", "anythingllm-qdrant"), docs)
        container = docs["Deployment", "anythingllm"]["spec"]["template"]["spec"]["containers"][0]
        self.assertIn({"name": "VECTOR_DB", "value": "lancedb"}, container["env"])
        self.assertTrue(any(item.get("subPath") == ".env" for item in container["volumeMounts"]))
        docs = self.render(
            "anythingllm", "--set", "application.vectorDb=qdrant,application.qdrantUrl=http://dedicated:6333,"
            "application.qdrantSecret=write-key,storage.hostPath=/mnt/SSD/NAS-AI/anythingllm,identity.gid=568",
        )
        pod = docs["Deployment", "anythingllm"]["spec"]["template"]["spec"]
        self.assertEqual(pod["securityContext"]["fsGroup"], 568)
        self.assertNotIn(("PersistentVolumeClaim", "anythingllm-storage"), docs)
        key = next(entry for entry in pod["containers"][0]["env"] if entry["name"] == "QDRANT_API_KEY")
        self.assertEqual(key["valueFrom"]["secretKeyRef"]["name"], "write-key")

    def test_ragflow_dependencies_and_scope(self):
        docs = self.render("ragflow", "--set", "application.adminPassword=fictitious12345")
        dependencies = ("mysql", "infinity", "minio", "kvrocks", "nats")
        for node in dependencies:
            with self.subTest(node=node):
                key = f"ragflow-{node}"
                self.assertIn(("PersistentVolumeClaim", key), docs)
                self.assertNotIn("nodePort", docs["Service", key]["spec"]["ports"][0])
                pod = docs["Deployment", key]["spec"]["template"]["spec"]
                self.assertIn("@sha256:", pod["containers"][0]["image"])
                self.assertFalse(pod["automountServiceAccountToken"])
        self.assertEqual(docs["Service", "ragflow"]["spec"]["ports"][0]["nodePort"], 30902)
        self.assertIn(("NetworkPolicy", "ragflow-dependencies"), docs)
        self.assertIn(("Secret", "ragflow-auth"), docs)

    def test_ragflow_rejects_reusing_one_dataset_for_two_dependencies(self):
        with self.assertRaises(subprocess.CalledProcessError) as error:
            self.render("ragflow", "--set",
                        "application.adminPassword=fictitious12345,storage.mysqlPath=/mnt/SSD/same,"
                        "storage.infinityPath=/mnt/SSD/same/")
        self.assertIn("needs its own dataset", error.exception.stderr)

    def test_indices_match_the_pilot_forms(self):
        catalog = json.loads((ROOT / "catalog.json").read_text())["stable"]
        for app in ("ragflow", "anythingllm"):
            with self.subTest(app=app):
                folder = ROOT / "stable" / app
                chart = (folder / catalog[app]["latest_version"])
                entries = json.loads((folder / "app_versions.json").read_text())
                self.assertEqual(entries[chart.name]["schema"], yaml.safe_load((chart/"questions.yaml").read_text()))


class RagPromotionTest(unittest.TestCase):
    def test_patch_selection_keeps_a_supported_minor(self):
        records = [{"tag_name": "v1.1.1"}, {"tag_name": "v1.2.0"},
                   {"tag_name": "v1.1.2", "prerelease": True}]
        with patch.object(update_apps, "github_api", return_value=records):
            self.assertEqual(update_apps.get_latest_github_release("infiniflow/ragflow", 1, 1), "1.1.1")

    def test_promotion_verifies_both_pins_and_regenerates_the_form_index(self):
        catalog = json.loads((ROOT / "catalog.json").read_text())
        installed = catalog["stable"]["rag-gateway"]["latest_app_version"]
        major, minor, patch_number = update_rag_extras.semver(installed)
        version = f"{major}.{minor}.{patch_number + 1}"
        tag = f"rag-services-v{version}"
        commit = "c" * 40
        tag_sha = "a" * 40
        old = "b" * 40
        digest = "sha256:" + "d" * 64
        release = {
            "tag_name": tag,
            "body": "\n".join(f"{update_rag_extras.REGISTRY}/{app}:v{version}@{digest}"
                              for app in update_rag_extras.APPS),
        }

        def api(url):
            if "releases?" in url:
                return [release]
            if "/git/ref/tags/" in url:
                return {"object": {"type": "tag", "sha": tag_sha}}
            return {"object": {"type": "commit", "sha": commit}}

        def git(path, *args):
            return {("rev-parse", "HEAD"): old, ("rev-parse", "HEAD:.extras"): old,
                    ("rev-parse", "FETCH_HEAD^{commit}"): commit}.get(args, "")

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name in update_rag_extras.APPS:
                current = ROOT / "stable" / name
                shutil.copytree(current, root / "stable" / name)
            with self.assertRaisesRegex(ValueError, "digest does not match"):
                update_rag_extras.update_owned_rag(root, True, api, lambda *_: "wrong")
            with patch.object(update_rag_extras, "git", side_effect=git) as git_calls, \
                 patch.object(update_rag_extras.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)):
                self.assertEqual(update_rag_extras.update_owned_rag(root, False, api, lambda *_: digest),
                                 [(app, version) for app in update_rag_extras.APPS])
                git_calls.assert_any_call(root / ".extras", "checkout", "--detach", commit)

            for app in update_rag_extras.APPS:
                folder = root / "stable" / app
                success, created = build_app_versions.process_app(folder, "stable")
                self.assertTrue(success)
                self.assertEqual(len(created), 1)
                entries = json.loads((folder / "app_versions.json").read_text())
                entry = entries[created[0]]
                self.assertEqual(entry["chart_metadata"]["annotations"]["catalog.extras/commit"], commit)
                image = next(q for q in entry["schema"]["questions"] if q["variable"] == "image")
                fields = {q["variable"]: q["schema"]["default"] for q in image["schema"]["attrs"]}
                self.assertEqual(fields["source"], "chart")
                self.assertEqual(fields["customRef"], "")
                self.assertNotIn("ref", fields)
                pin = (folder / created[0] / "files/image.txt").read_text().strip()
                self.assertEqual(pin, f"{update_rag_extras.REGISTRY}/{app}:v{version}@{digest}")
