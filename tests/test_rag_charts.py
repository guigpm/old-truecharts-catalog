import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]
HELM = shutil.which("helm")


@unittest.skipUnless(HELM, "Helm is required to render the RAG charts")
class RagChartsTest(unittest.TestCase):
    versions = {"ollama-rag": "1.0.1", "open-webui": "1.0.1"}

    def render(self, app, *options, version=None):
        chart = ROOT / "stable" / app / (version or self.versions[app])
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

    def test_ollama_advanced_defaults(self):
        docs = self.render("ollama-rag")
        env = docs["Deployment"]["spec"]["template"]["spec"]["containers"][0]["env"]
        values = {item["name"]: item["value"] for item in env}
        self.assertEqual(values["OLLAMA_FLASH_ATTENTION"], "false")
        self.assertEqual(values["OLLAMA_NUM_PARALLEL"], "1")
        self.assertEqual(values["OLLAMA_KEEP_ALIVE"], "5m")
        self.assertEqual(values["OLLAMA_DEBUG"], "false")
        for name in ("OLLAMA_KV_CACHE_TYPE", "OLLAMA_MAX_LOADED_MODELS", "GGML_VK_VISIBLE_DEVICES"):
            self.assertNotIn(name, values)

    def test_ollama_advanced_and_custom_values(self):
        docs = self.render(
            "ollama-rag", "--set",
            "settings.profile=vulkan,advanced.flashAttention=true,advanced.kvCacheType=q8_0,"
            "advanced.numParallel=2,advanced.maxLoadedModels=3,advanced.keepAlive=0,"
            "advanced.vulkanVisibleDevices=0,advanced.debug=true",
            "--set-json", 'extraEnv=[{"name":"OLLAMA_MAX_QUEUE","value":128},'
            '{"name":"NO_PROXY","value":"localhost,127.0.0.1"},{"name":"EMPTY","value":""}]',
        )
        env = docs["Deployment"]["spec"]["template"]["spec"]["containers"][0]["env"]
        values = {item["name"]: item["value"] for item in env}
        self.assertEqual(len(env), len(values))
        self.assertEqual(
            {name: values[name] for name in (
                "OLLAMA_FLASH_ATTENTION", "OLLAMA_KV_CACHE_TYPE", "OLLAMA_NUM_PARALLEL",
                "OLLAMA_MAX_LOADED_MODELS", "OLLAMA_KEEP_ALIVE", "GGML_VK_VISIBLE_DEVICES",
                "OLLAMA_DEBUG", "OLLAMA_MAX_QUEUE", "NO_PROXY", "EMPTY",
            )},
            {"OLLAMA_FLASH_ATTENTION": "true", "OLLAMA_KV_CACHE_TYPE": "q8_0",
             "OLLAMA_NUM_PARALLEL": "2", "OLLAMA_MAX_LOADED_MODELS": "3",
             "OLLAMA_KEEP_ALIVE": "0", "GGML_VK_VISIBLE_DEVICES": "0",
             "OLLAMA_DEBUG": "true", "OLLAMA_MAX_QUEUE": "128",
             "NO_PROXY": "localhost,127.0.0.1", "EMPTY": ""},
        )

    def test_vulkan_override_preserves_gpu_allocation(self):
        docs = self.render(
            "ollama-rag", "--set",
            "settings.profile=vulkan,advanced.vulkan=disabled,advanced.vulkanVisibleDevices=0",
        )
        container = docs["Deployment"]["spec"]["template"]["spec"]["containers"][0]
        values = {item["name"]: item["value"] for item in container["env"]}
        self.assertEqual(values["OLLAMA_VULKAN"], "0")
        self.assertNotIn("GGML_VK_VISIBLE_DEVICES", values)
        self.assertEqual(container["resources"]["limits"]["amd.com/gpu"], "1")

    def test_rejects_invalid_duplicate_and_managed_environment_names(self):
        for entries, error in (
            ([{"name": "bad-name"}], "Invalid custom environment variable"),
            ([{"name": "OLLAMA_MAX_LOADED_MODELS"}], "managed by the chart"),
            ([{"name": "EXTRA"}, {"name": "EXTRA"}], "Duplicate custom environment variable"),
        ):
            with self.subTest(entries=entries):
                with self.assertRaises(subprocess.CalledProcessError) as failure:
                    self.render("ollama-rag", "--set-json", f"extraEnv={json.dumps(entries)}")
                self.assertIn(error, failure.exception.stderr)

    def test_model_job_only_renders_when_configured(self):
        self.assertNotIn("Job", self.render("ollama-rag"))
        options = ("--set-json", 'models=[{"name":"bge-m3"},{"name":"qwen3:8b"},{"name":"bge-m3"}]')
        job = self.render("ollama-rag", *options)["Job"]
        self.assertEqual(job, self.render("ollama-rag", "--is-upgrade", *options)["Job"])
        pod = job["spec"]["template"]["spec"]
        container = pod["containers"][0]
        self.assertEqual(container["args"], ["bge-m3", "qwen3:8b"])
        self.assertEqual(container["env"][0]["value"], "http://ollama-rag:11434")
        self.assertNotIn("volumes", pod)
        prune_job = self.render("ollama-rag", *options, "--set", "pruneModels=true")["Job"]
        self.assertNotEqual(job["metadata"]["name"], prune_job["metadata"]["name"])

    def test_model_job_script(self):
        scenarios = [
            (False, False, False, 0, ["pull qwen3:8b"]),
            (True, False, False, 0, ["pull qwen3:8b", "rm old:latest"]),
            (True, True, False, 1, ["pull qwen3:8b"]),
            (True, False, True, 1, ["pull qwen3:8b"]),
        ]
        for prune, fail_pull, missing_model, status, mutations in scenarios:
            with self.subTest(prune=prune, fail_pull=fail_pull, missing_model=missing_model):
                job = self.render(
                    "ollama-rag", "--set", f"pruneModels={str(prune).lower()}",
                    "--set-json", 'models=[{"name":"registry.ollama.ai/library/bge-m3"},{"name":"qwen3:8b"}]',
                )["Job"]
                container = job["spec"]["template"]["spec"]["containers"][0]
                with tempfile.TemporaryDirectory() as directory:
                    binary = Path(directory) / "ollama"
                    binary.write_text(
                        '#!/bin/sh\n'
                        'case "$1" in\n'
                        '  list) echo "NAME ID SIZE MODIFIED"; echo "bge-m3:latest id 1 now";\n'
                        '        if [ "$MISSING_MODEL" != 1 ]; then echo "qwen3:8b id 1 now"; fi;\n'
                        '        echo "old:latest id 1 now" ;;\n'
                        '  show) [ "$2" = registry.ollama.ai/library/bge-m3 ] ;;\n'
                        '  pull|rm) echo "$1 $2" >> "$LOG";\n'
                        '           [ "$1" != pull ] || [ "$FAIL_PULL" != 1 ] ;;\n'
                        'esac\n'
                    )
                    binary.chmod(0o755)
                    log = Path(directory) / "log"
                    result = subprocess.run(
                        [*container["command"], *container["args"]],
                        env=dict(os.environ, PATH=f"{directory}:{os.environ['PATH']}",
                                 LOG=str(log), FAIL_PULL=str(int(fail_pull)),
                                 MISSING_MODEL=str(int(missing_model))),
                        capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, status, result.stderr)
                    self.assertEqual(log.read_text().splitlines(), mutations)

    def test_ollama_upgrade_from_previous_chart_keeps_service_and_volume(self):
        previous = self.render("ollama-rag", version="1.0.0")
        upgrade = self.render("ollama-rag", "--is-upgrade")
        for kind in ("Service", "PersistentVolumeClaim"):
            with self.subTest(kind=kind):
                self.assertEqual(previous[kind], upgrade[kind])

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
                version = self.versions[app]
                questions = yaml.safe_load((folder / version / "questions.yaml").read_text())
                self.assertEqual(index[version]["schema"], questions)
                self.assertEqual(catalog["stable"][app]["latest_version"], version)
