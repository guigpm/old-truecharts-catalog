import base64
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]
HELM = shutil.which("helm")


@contextmanager
def kube_lookup(secret, deployment):
    group = {"groupVersion": "apps/v1", "version": "v1"}
    resources = {
        "/api": {"kind": "APIVersions", "versions": ["v1"]},
        "/apis": {"kind": "APIGroupList", "groups": [{
            "name": "apps", "versions": [group], "preferredVersion": group
        }]},
        "/api/v1": {"kind": "APIResourceList", "groupVersion": "v1", "resources": [
            {"name": "secrets", "namespaced": True, "kind": "Secret", "verbs": ["get"]},
        ]},
        "/apis/apps/v1": {"kind": "APIResourceList", "groupVersion": "apps/v1", "resources": [
            {"name": "deployments", "namespaced": True, "kind": "Deployment", "verbs": ["get"]},
        ]},
        "/api/v1/namespaces/ix-rag-gateway/secrets/rag-gateway-auth": secret,
        "/apis/apps/v1/namespaces/ix-rag-gateway/deployments/rag-gateway": deployment,
        "/version": {"major": "1", "minor": "29", "gitVersion": "v1.29.0"},
    }

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            value = resources.get(self.path.split("?")[0])
            self.send_response(200 if value else 404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(value or {
                "apiVersion": "v1", "kind": "Status", "reason": "NotFound", "code": 404
            }).encode())

        def log_message(self, *args):
            pass

    try:
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    except PermissionError as error:
        raise unittest.SkipTest("Loopback sockets are unavailable") from error
    with server, TemporaryDirectory() as temporary:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            config = Path(temporary) / "kubeconfig"
            config.write_text(yaml.safe_dump({
                "apiVersion": "v1", "kind": "Config", "current-context": "fixture",
                "contexts": [{"name": "fixture", "context": {"cluster": "fixture", "user": "fixture"}}],
                "clusters": [{"name": "fixture", "cluster": {"server": f"http://127.0.0.1:{server.server_port}"}}],
                "users": [{"name": "fixture", "user": {}}],
            }))
            yield ("--dry-run=server", "--kubeconfig", str(config))
        finally:
            server.shutdown()
            thread.join()


@unittest.skipUnless(HELM, "Helm is required to render the service charts")
class RagServiceChartsTest(unittest.TestCase):
    def render(self, name, *options):
        chart = ROOT / "stable" / name / ("0.1.10" if name == "rag-indexer" else "0.1.6")
        output = subprocess.run(
            [HELM, "template", name, str(chart), "-n", f"ix-{name}", "--kube-version", "1.29.0", *options],
            check=True, text=True, capture_output=True,
        ).stdout
        return {doc["kind"]: doc for doc in yaml.safe_load_all(output) if doc}

    def test_indexer_uses_read_only_sources_and_writable_state(self):
        app = self.render(
            "rag-indexer", "--set",
            "credentials.mode=existing,storage.knowledgeHostPath=/mnt/SSD/NAS-AI/knowledge,"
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

    def test_anime_export_is_optional_read_only_scoped_source(self):
        base = ("--set", "credentials.mode=existing,storage.knowledgeHostPath=/mnt/SSD/knowledge")
        docs = self.render("rag-indexer", *base, "--set", "storage.animeHostPath=/mnt/SSD/animes")
        container = docs["Deployment"]["spec"]["template"]["spec"]["containers"][0]
        mounts = {item["name"]: item for item in container["volumeMounts"]}
        self.assertTrue(mounts["animes"]["readOnly"])
        sources = next(item["value"] for item in container["env"] if item["name"] == "SOURCES_JSON")
        self.assertIn({"id": "animes", "path": "/animes", "scope": "animes"}, json.loads(sources))
        with self.assertRaises(subprocess.CalledProcessError):
            self.render("rag-indexer", *base, "--set", "storage.animeHostPath=/mnt/SSD/knowledge/animes")
        gateway = self.render("rag-gateway", "--set",
                              "credentials.scopes=animes,credentials.gatewayKey=test,credentials.qdrantKey=reader")
        self.assertEqual(json.loads(gateway["Secret"]["stringData"]["GATEWAY_KEYS_JSON"])["test"]["scopes"], ["animes"])

    def test_anime_export_upgrade_tolerates_empty_selector_and_keeps_valid_dataset(self):
        base = ("--is-upgrade", "--set", "credentials.mode=existing,storage.knowledgeClaim=docs")
        for values in ("", "storage.animeHostPath=/mnt/SSD/", "storage.animeHostPath=/mnt//",
                       "storage.animeMode=disabled,storage.animeHostPath=/mnt/SSD/NAS-AI/animes"):
            with self.subTest(values=values):
                options = ("--set", values) if values else ()
                docs = self.render("rag-indexer", *base, *options)
                pod = docs["Deployment"]["spec"]["template"]["spec"]
                self.assertNotIn("animes", {volume["name"] for volume in pod["volumes"]})
                env = next(e["value"] for e in pod["containers"][0]["env"] if e["name"] == "SOURCES_JSON")
                self.assertEqual([source["scope"] for source in json.loads(env)], ["knowledge"])
        docs = self.render("rag-indexer", *base, "--set", "storage.animeHostPath=/mnt/SSD/NAS-AI/animes/")
        pod = docs["Deployment"]["spec"]["template"]["spec"]
        path = next(v["hostPath"]["path"] for v in pod["volumes"] if v["name"] == "animes")
        self.assertEqual(path, "/mnt/SSD/NAS-AI/animes")
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            self.render("rag-indexer", *base, "--set", "storage.animeMode=hostPath,storage.animeHostPath=/mnt/SSD/")
        self.assertIn("Anime export source is Host Path dataset", failure.exception.stderr)

    def test_gateway_defaults_to_clusterip_and_can_publish_nodeport(self):
        app = self.render("rag-gateway", "--set", "credentials.mode=existing")
        self.assertEqual(app["Service"]["spec"]["type"], "ClusterIP")
        container = app["Deployment"]["spec"]["template"]["spec"]["containers"][0]
        refs = {env["name"]: env["valueFrom"]["secretKeyRef"]["key"]
                for env in container["env"] if "valueFrom" in env}
        self.assertEqual(refs, {"QDRANT_READ_ONLY_API_KEY": "QDRANT_READ_ONLY_API_KEY",
                                "GATEWAY_KEYS_JSON": "GATEWAY_KEYS_JSON"})
        self.assertEqual(container["readinessProbe"]["httpGet"]["path"], "/ready")
        published = self.render("rag-gateway", "--set", "credentials.mode=existing,service.type=NodePort")
        self.assertEqual(published["Service"]["spec"]["ports"][0]["nodePort"], 31800)

    def test_gateway_model_defaults_and_first_install_grants(self):
        docs = self.render("rag-gateway", "--set",
                           "credentials.qdrantKey=reader,credentials.gatewayKey=test,credentials.scopes=knowledge")
        container = docs["Deployment"]["spec"]["template"]["spec"]["containers"][0]
        env = {e["name"]: e.get("value") for e in container["env"]}
        routes = json.loads(env["MODELS_JSON"])
        self.assertEqual({alias: row["model"] for alias, row in routes.items()}, {
            "mattioli-assistant": "qwen3:8b", "mattioli-dev": "qwen2.5-coder:7b",
            "mattioli-infra": "qwen3:8b", "mattioli-reasoning": "gpt-oss:20b",
        })
        self.assertNotIn("url", routes["mattioli-reasoning"])
        self.assertEqual(routes["mattioli-reasoning"]["context"], 8192)
        self.assertEqual(env["CONTEXT_LENGTH"], "16384")
        self.assertEqual(env["MAX_OUTPUT_TOKENS"], "2048")
        self.assertEqual(env["COLLECTION"], "mattioli_knowledge_v1")
        self.assertEqual(env["EMBEDDING_MODEL"], "bge-m3")
        self.assertEqual(env["EMBEDDING_DIMENSIONS"], "1024")
        self.assertEqual(set(json.loads(env["IMPLICIT_MODEL_ALIASES"])), {"mattioli-dev", "mattioli-infra"})
        self.assertEqual(set(json.loads(docs["Secret"]["stringData"]["GATEWAY_KEYS_JSON"])["test"]["models"]),
                         set(routes))

    def test_gateway_form_routes_and_legacy_grant_boundary(self):
        row = {"alias": "reason", "model": "gpt-oss:20b", "endpoint": "http://zorin:11434",
               "context": 32768, "output": 1024}
        options = ("--set", "credentials.mode=existing,settings.context=8192",
                   "--set-json", "settings.models=" + json.dumps('{"legacy":{"model":"qwen3:8b"}}'))
        legacy = self.render("rag-gateway", *options)
        custom = self.render("rag-gateway", *options, "--set-json", f"settings.routes={json.dumps([row])}")
        env = lambda docs: {item["name"]: item.get("value") for item in
                            docs["Deployment"]["spec"]["template"]["spec"]["containers"][0]["env"]}
        self.assertIn("legacy", json.loads(env(legacy)["MODELS_JSON"]))
        self.assertEqual(json.loads(env(custom)["IMPLICIT_MODEL_ALIASES"]), ["legacy"])
        self.assertEqual(json.loads(env(custom)["MODELS_JSON"])["reason"], {
            "model": "gpt-oss:20b", "url": "http://zorin:11434", "context": 32768, "output": 1024,
        })
        with self.assertRaises(subprocess.CalledProcessError) as error:
            self.render("rag-gateway", *options, "--set-json", f"settings.routes={json.dumps([row, row])}")
        self.assertIn("Duplicate model alias", error.exception.stderr)

    def test_managed_indexer_creates_namespaced_secret(self):
        docs = self.render(
            "rag-indexer", "--set",
            "storage.knowledgeClaim=docs,credentials.qdrantKey=fictitious-indexer-key",
        )
        secret = docs["Secret"]
        self.assertEqual(secret["metadata"]["namespace"], "ix-rag-indexer")
        self.assertEqual(secret["metadata"]["name"], "rag-indexer-auth")
        self.assertEqual(secret["stringData"], {"QDRANT_API_KEY": "fictitious-indexer-key"})
        pod = docs["Deployment"]["spec"]["template"]
        self.assertIn("checksum/auth", pod["metadata"]["annotations"])
        self.assertNotIn("fictitious-indexer-key", json.dumps(pod))
        container = pod["spec"]["containers"][0]
        ref = next(item for item in container["env"] if item["name"] == "QDRANT_API_KEY")
        self.assertEqual(ref["valueFrom"]["secretKeyRef"]["name"], "rag-indexer-auth")

    def test_managed_gateway_creates_grant_and_rotates_checksum(self):
        options = ("--set-json", 'credentials={"qdrantKey":"reader","gatewayKey":"client",'
                   '"scopes":"knowledge, repositories","aliases":"mattioli-infra,mattioli-dev"}')
        docs = self.render("rag-gateway", *options)
        data = docs["Secret"]["stringData"]
        self.assertEqual(data["QDRANT_READ_ONLY_API_KEY"], "reader")
        self.assertEqual(json.loads(data["GATEWAY_KEYS_JSON"]), {
            "client": {"scopes": ["knowledge", "repositories"], "models": ["mattioli-infra", "mattioli-dev"]}
        })
        updated = self.render("rag-gateway", *options, "--set", "credentials.gatewayKey=rotated")
        self.assertEqual(set(json.loads(updated["Secret"]["stringData"]["GATEWAY_KEYS_JSON"])), {"rotated"})
        def checksum(resources):
            return resources["Deployment"]["spec"]["template"]["metadata"]["annotations"]["checksum/auth"]
        self.assertNotEqual(checksum(docs), checksum(updated))

    def test_existing_and_legacy_modes_emit_no_secret(self):
        for app in ("rag-indexer", "rag-gateway"):
            extra = ("--set", "storage.knowledgeClaim=docs") if app == "rag-indexer" else ()
            for options in (("--set", "credentials.mode=existing,credentials.existingSecret=external"),
                            ("--is-upgrade", "--set", "endpoints.authSecret=external")):
                with self.subTest(app=app, options=options):
                    docs = self.render(app, *extra, *options)
                    self.assertNotIn("Secret", docs)
                    deployment = docs["Deployment"]
                    self.assertEqual(deployment["metadata"]["annotations"]["rag.catalog/credential-mode"], "existing")
                    env = deployment["spec"]["template"]["spec"]["containers"][0]["env"]
                    refs = [item["valueFrom"]["secretKeyRef"]["name"] for item in env if "valueFrom" in item]
                    self.assertEqual(set(refs), {"external"})

    def test_managed_validation_rejects_missing_credentials_or_unknown_alias(self):
        for app, options, message in (
            ("rag-indexer", "storage.knowledgeClaim=docs", "Qdrant API key is required"),
            ("rag-gateway", "credentials.qdrantKey=reader", "Gateway API key is required"),
            ("rag-gateway", "credentials.qdrantKey=reader,credentials.gatewayKey=client", "Authorized scopes"),
            ("rag-gateway", "credentials.qdrantKey=reader,credentials.gatewayKey=client,credentials.scopes=knowledge,"
             "credentials.aliases=missing", "must match configured Gateway aliases"),
            ("rag-indexer", "credentials.mode=existing,storage.knowledgeClaim=docs,endpoints.authSecret=",
             "existing application Secret name is required"),
        ):
            with self.subTest(app=app, message=message):
                with self.assertRaises(subprocess.CalledProcessError) as failure:
                    self.render(app, "--set", options)
                self.assertIn(message, failure.exception.stderr)

    def test_upgrade_reuses_lookup_data_and_rotates_only_changed_fields(self):
        grant = {"initial-client": {"scopes": ["knowledge"], "models": ["mattioli-infra"]}}
        data = {"QDRANT_READ_ONLY_API_KEY": "saved-reader", "GATEWAY_KEYS_JSON": json.dumps(grant)}
        secret = {
            "apiVersion": "v1", "kind": "Secret",
            "metadata": {"name": "rag-gateway-auth", "namespace": "ix-rag-gateway", "annotations": {
                "meta.helm.sh/release-name": "rag-gateway",
                "meta.helm.sh/release-namespace": "ix-rag-gateway",
                "rag.catalog/managed-credentials": "true",
            }},
            "data": {key: base64.b64encode(value.encode()).decode() for key, value in data.items()},
        }
        deployment = {
            "apiVersion": "apps/v1", "kind": "Deployment",
            "metadata": {"name": "rag-gateway", "annotations": {"rag.catalog/credential-mode": "managed"}},
        }
        with kube_lookup(secret, deployment) as options:
            unchanged = self.render("rag-gateway", "--is-upgrade", *options)
            rotated = self.render("rag-gateway", "--is-upgrade", *options, "--set", "credentials.gatewayKey=new-client")
            enabled = self.render("rag-gateway", "--is-upgrade", *options,
                                  "--set-string", r"credentials.aliases=mattioli-infra\,mattioli-reasoning")
        self.assertEqual(unchanged["Secret"]["stringData"]["QDRANT_READ_ONLY_API_KEY"], "saved-reader")
        self.assertEqual(json.loads(unchanged["Secret"]["stringData"]["GATEWAY_KEYS_JSON"]), grant)
        self.assertEqual(json.loads(enabled["Secret"]["stringData"]["GATEWAY_KEYS_JSON"]), {
            "initial-client": {"scopes": ["knowledge"], "models": ["mattioli-infra", "mattioli-reasoning"]},
        })
        self.assertEqual(json.loads(rotated["Secret"]["stringData"]["GATEWAY_KEYS_JSON"]),
                         {"new-client": grant["initial-client"]})

    def test_managed_mode_refuses_external_secret_collision(self):
        secret = {"apiVersion": "v1", "kind": "Secret", "metadata": {"name": "rag-gateway-auth"}}
        settings = ("credentials.qdrantKey=reader,credentials.gatewayKey=client,"
                    "credentials.scopes=knowledge,credentials.aliases=mattioli-infra")
        with kube_lookup(secret, None) as options:
            with self.assertRaises(subprocess.CalledProcessError) as failure:
                self.render("rag-gateway", *options, "--set", settings)
            self.assertIn("managed Secret name is already in use", failure.exception.stderr)
            existing = self.render("rag-gateway", *options, "--set", "credentials.mode=existing")
            self.assertNotIn("Secret", existing)

    def test_multiple_grants_and_optional_secondary_key(self):
        docs = self.render(
            "rag-gateway", "--set",
            "settings.secondary=http://desktop:11434,credentials.qdrantKey=reader,"
            "credentials.gatewayKey=primary,credentials.scopes=knowledge,credentials.aliases=mattioli-infra,"
            "credentials.secondaryKey=secondary-only",
            "--set-json",
            'credentials.additional=[{"gatewayKey":"dev","scopes":"repositories","aliases":"mattioli-reasoning"}]',
        )
        data = docs["Secret"]["stringData"]
        self.assertEqual(json.loads(data["GATEWAY_KEYS_JSON"])["dev"],
                         {"scopes": ["repositories"], "models": ["mattioli-reasoning"]})
        self.assertEqual(data["SECONDARY_OLLAMA_API_KEY"], "secondary-only")
        for grant in ('{"gatewayKey":"primary","scopes":"knowledge","aliases":"mattioli-infra"}',
                      '{"gatewayKey":"test","scopes":"unknown","aliases":"mattioli-infra"}'):
            with self.subTest(grant=grant):
                with self.assertRaises(subprocess.CalledProcessError):
                    self.render("rag-gateway", "--set",
                                "credentials.qdrantKey=reader,credentials.gatewayKey=primary,"
                                "credentials.scopes=knowledge,credentials.aliases=mattioli-infra",
                                "--set-json", f"credentials.additional=[{grant}]")

    def test_indexer_renders_json_integer_values_in_decimal_notation(self):
        expected = {
            "EMBEDDING_DIMENSIONS": "1024", "CHUNK_SIZE": "1024", "CHUNK_OVERLAP": "150",
            "SCAN_INTERVAL": "60", "EMBEDDING_BATCH_SIZE": "16", "READINESS_MAX_AGE": "600",
            "MAX_FILE_BYTES": "1048576",
        }
        resources = self.render(
            "rag-indexer", "--set", "storage.knowledgeClaim=docs,credentials.qdrantKey=fictitious",
            "--set-json", 'settings={"dimensions":1024,"chunkSize":1024,"chunkOverlap":150,'
            '"scanInterval":60,"batch":16,"readinessMaxAge":600,"maxFileBytes":1048576}',
        )
        container = resources["Deployment"]["spec"]["template"]["spec"]["containers"][0]
        rendered = {item["name"]: item["value"] for item in container["env"] if item["name"] in expected}
        self.assertEqual(rendered, expected)
        self.assertEqual(int(rendered["MAX_FILE_BYTES"]), 1048576)

    def test_indexer_can_use_truenas_apps_identity_without_changing_default(self):
        base = "storage.knowledgeClaim=docs,credentials.qdrantKey=writer"
        for identity, expected in (("", 10001), (",identity.uid=568,identity.gid=568", 568)):
            docs = self.render("rag-indexer", "--set", base + identity)
            security = docs["Deployment"]["spec"]["template"]["spec"]["securityContext"]
            for field in ("runAsUser", "runAsGroup", "fsGroup"):
                self.assertEqual(security[field], expected)
            self.assertTrue(security["runAsNonRoot"])
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            self.render("rag-indexer", "--set", base + ",identity.uid=0")
        self.assertIn("must be non-root", failure.exception.stderr)

    def test_repository_mode_can_ignore_stale_invalid_host_path(self):
        base = ("--set", "storage.knowledgeClaim=docs,storage.knowledgeHostPath=/mnt,storage.stateHostPath=/mnt,credentials.qdrantKey=fictitious")
        for placeholder in ("/mnt", "/mnt/"):
            docs = self.render("rag-indexer", *base, "--set", f"storage.repositoriesHostPath={placeholder}")
            self.assertEqual(docs["PersistentVolumeClaim"]["metadata"]["name"], "rag-indexer-state")
            self.assertNotIn("repositories", [
                volume["name"] for volume in docs["Deployment"]["spec"]["template"]["spec"]["volumes"]
            ])
        root = ("--set", "storage.repositoriesHostPath=/mnt/SSD")
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            self.render("rag-indexer", *base, *root)
        self.assertIn("Repositories Host Path", failure.exception.stderr)
        docs = self.render("rag-indexer", *base, *root, "--set", "storage.repositoriesMode=disabled")
        pod = docs["Deployment"]["spec"]["template"]["spec"]
        self.assertNotIn("repositories", [volume["name"] for volume in pod["volumes"]])
        docs = self.render("rag-indexer", *base, *root, "--set",
                           "storage.repositoriesMode=pvc,storage.repositoriesClaim=repo-docs")
        pod = docs["Deployment"]["spec"]["template"]["spec"]
        volumes = {volume["name"]: volume for volume in pod["volumes"]}
        self.assertEqual(volumes["repositories"]["persistentVolumeClaim"]["claimName"], "repo-docs")

    def test_indexer_diagnostics_is_opt_in_and_has_no_source_mounts(self):
        options = ("--set", "storage.knowledgeClaim=docs,credentials.qdrantKey=writer")
        self.assertNotIn("Job", self.render("rag-indexer", *options))
        docs = self.render("rag-indexer", *options, "--set", "diagnostics.runID=demo,diagnostics.readerKey=reader")
        pod = docs["Job"]["spec"]["template"]["spec"]
        self.assertFalse(pod["automountServiceAccountToken"])
        self.assertEqual([volume["name"] for volume in pod["volumes"]], ["source"])
        self.assertEqual(docs["Secret"]["stringData"]["QDRANT_READ_ONLY_API_KEY"], "reader")
        self.assertIn("finally:", docs["ConfigMap"]["data"]["rag_check.py"])

    def test_upgrade_ignores_saved_image_ref_and_custom_is_explicit(self):
        catalog = json.loads((ROOT / "catalog.json").read_text())["stable"]
        matrix = {
            "rag-gateway": "credentials.mode=existing",
            "rag-indexer": ("credentials.mode=existing,storage.knowledgeClaim=docs,"
                            "diagnostics.runID=demo,diagnostics.readerSecret=reader"),
        }
        for app, options in matrix.items():
            with self.subTest(app=app):
                path = ROOT / "stable" / app / catalog[app]["latest_version"]
                pinned = (path / "files/image.txt").read_text().strip()
                stale = "ghcr.io/guigpm/charts-extras/rag-old:v0.1.3"
                custom = "harbor.example.test/rag/" + app + ":v0.1.4"
                base = ("--is-upgrade", "--set", options + ",image.ref=" + stale)
                for extra, expected in [((), pinned), (("--set", "image.source=custom,image.customRef=" + custom), custom)]:
                    objects = self.render(app, *base, *extra)
                    for kind in ["Deployment"] + (["Job"] if app == "rag-indexer" else []):
                        pod = objects[kind]["spec"]["template"]["spec"]
                        self.assertEqual(pod["containers"][0]["image"], expected)

    def test_catalog_links_a_verified_image_and_matches_questions(self):
        catalog = json.loads((ROOT / "catalog.json").read_text())["stable"]
        for app in ("rag-indexer", "rag-gateway"):
            with self.subTest(app=app):
                path = ROOT / "stable" / app
                versions = json.loads((path / "app_versions.json").read_text())
                version = catalog[app]["latest_version"]
                entry = versions[version]
                defaults = yaml.safe_load((path / version / "values.yaml").read_text())
                self.assertEqual(defaults["image"]["source"], "chart")
                self.assertRegex((path / version / "files/image.txt").read_text().strip(),
                                 rf"^ghcr\.io/guigpm/charts-extras/{app}:v[0-9.]+@sha256:[0-9a-f]{{64}}$")
                self.assertEqual(entry["schema"], yaml.safe_load((path / version / "questions.yaml").read_text()))
