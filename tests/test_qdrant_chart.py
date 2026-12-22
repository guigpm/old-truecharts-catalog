import json
from pathlib import Path
import shutil
import subprocess
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]
HELM = shutil.which("helm")


@unittest.skipUnless(HELM, "Helm is required to render the Qdrant chart")
class QdrantChartTest(unittest.TestCase):
    def render(self, *options, version="1.0.3"):
        chart = ROOT / "stable/qdrant" / version
        result = subprocess.run(
            [HELM, "template", "qdrant", str(chart), "-n", "ix-qdrant",
             "-f", str(chart / "ix_values.yaml"), "--kube-version", "1.29.0", *options],
            capture_output=True, text=True, check=True,
        )
        return {(doc["kind"], doc["metadata"]["name"]): doc
                for doc in yaml.safe_load_all(result.stdout) if doc}

    def test_default_and_legacy_upgrade(self):
        current = self.render()
        service = ("Service", "qdrant")
        self.assertEqual(current[service]["spec"]["type"], "ClusterIP")
        self.assertNotIn(("ConfigMap", "qdrant-portal"), current)
        previous = self.render(version="1.0.0")
        upgrade = self.render("--is-upgrade")
        self.assertEqual(upgrade[service], previous[service])
        for name in ("qdrant-data", "qdrant-snapshots"):
            key = ("PersistentVolumeClaim", name)
            self.assertEqual(upgrade[key]["spec"], previous[key]["spec"])
            self.assertEqual(upgrade[key]["metadata"]["annotations"]["helm.sh/resource-policy"], "keep")

    def test_storage_modes_are_independent(self):
        for mode in ("data", "snapshots"):
            with self.subTest(mode=mode):
                other = "snapshots" if mode == "data" else "data"
                docs = self.render("--set", f"storage.{mode}Type=hostPath,storage.{mode}HostPath=/mnt/tank/{mode}")
                self.assertNotIn(("PersistentVolumeClaim", f"qdrant-{mode}"), docs)
                self.assertIn(("PersistentVolumeClaim", f"qdrant-{other}"), docs)
                volumes = docs["Deployment", "qdrant"]["spec"]["template"]["spec"]["volumes"]
                by_name = {volume["name"]: volume for volume in volumes}
                self.assertEqual(by_name[mode]["hostPath"], {"type": "Directory", "path": f"/mnt/tank/{mode}"})
                self.assertEqual(by_name[other]["persistentVolumeClaim"]["claimName"], f"qdrant-{other}")

    def test_external_ports_and_portal(self):
        for mode in ("NodePort", "LoadBalancer"):
            with self.subTest(mode=mode):
                docs = self.render("--set", f"service.type={mode}")
                external = docs["Service", "qdrant-external"]["spec"]
                self.assertEqual(external["type"], mode)
                self.assertEqual([port["name"] for port in external["ports"]], ["http"])
                self.assertEqual(docs["Service", "qdrant"]["spec"]["type"], "ClusterIP")
                self.assertEqual(docs["ConfigMap", "qdrant-portal"]["data"]["port"],
                                 "31633" if mode == "NodePort" else "6333")
        docs = self.render("--set", "service.type=NodePort,service.publishRest=false,service.publishGrpc=true")
        self.assertNotIn(("ConfigMap", "qdrant-portal"), docs)
        self.assertEqual(docs["Service", "qdrant-external"]["spec"]["ports"][0]["nodePort"], 31634)

    def test_secrets_tls_policy_and_extra_environment(self):
        docs = self.render(
            "--set", "qdrant.apiKeySecret=admin,qdrant.readOnlyApiKeySecret=reader,"
            "tls.enabled=true,tls.secret=certificate,service.type=NodePort,"
            "networkPolicy.enabled=true,networkPolicy.namespace=ix-rag,"
            "networkPolicy.labelKey=app,networkPolicy.labelValue=gateway",
            "--set-json", 'advanced.extraEnv=[{"name":"EXTRA","source":"configMap","reference":"config","key":"key"}]',
        )
        pod = docs["Deployment", "qdrant"]["spec"]["template"]["spec"]
        container = pod["containers"][0]
        env = {entry["name"]: entry for entry in container["env"]}
        self.assertEqual(env["QDRANT__SERVICE__API_KEY"]["valueFrom"]["secretKeyRef"],
                         {"name": "admin", "key": "QDRANT_API_KEY"})
        self.assertEqual(env["QDRANT__SERVICE__READ_ONLY_API_KEY"]["valueFrom"]["secretKeyRef"],
                         {"name": "reader", "key": "QDRANT_READ_ONLY_API_KEY"})
        self.assertEqual(env["EXTRA"]["valueFrom"]["configMapKeyRef"]["name"], "config")
        self.assertEqual(container["readinessProbe"]["httpGet"]["scheme"], "HTTPS")
        self.assertEqual(docs["ConfigMap", "qdrant-portal"]["data"]["protocol"], "https")
        self.assertEqual(pod["volumes"][-1]["secret"]["secretName"], "certificate")
        ingress = docs["NetworkPolicy", "qdrant"]["spec"]["ingress"][0]
        self.assertEqual(ingress["from"][0]["podSelector"]["matchLabels"], {"app": "gateway"})

    def test_network_policy_accepts_independent_workloads(self):
        docs = self.render(
            "--set", "networkPolicy.enabled=true",
            "--set-json", 'networkPolicy.rules=[{"namespace":"ix-rag-gateway","labelKey":"app","labelValue":"gateway"},{"namespace":"ix-rag-indexer","labelKey":"app","labelValue":"indexer"}]',
        )
        sources = docs["NetworkPolicy", "qdrant"]["spec"]["ingress"][0]["from"]
        self.assertEqual(
            [(peer["namespaceSelector"]["matchLabels"]["kubernetes.io/metadata.name"],
              peer["podSelector"]["matchLabels"]["app"]) for peer in sources],
            [("ix-rag-gateway", "gateway"), ("ix-rag-indexer", "indexer")],
        )

    def test_invalid_combinations(self):
        for settings, message in [
            ("qdrant.apiKey=example,qdrant.apiKeySecret=admin", "Choose a direct value"),
            ("qdrant.apiKey=example,qdrant.readOnlyApiKey=example", "must differ"),
            ("storage.dataType=hostPath,storage.dataHostPath=/mnt/local/../invalid", "existing dataset"),
            ("service.type=NodePort,service.restNodePort=29999", "between 30000 and 32767"),
            ("tls.enabled=true", "tls.secret is required"),
            ("advanced.extraEnv[0].name=QDRANT__SERVICE__ENABLE_TLS", "managed or duplicate"),
        ]:
            with self.subTest(settings=settings):
                with self.assertRaises(subprocess.CalledProcessError) as failure:
                    self.render("--set", settings)
                self.assertIn(message, failure.exception.stderr)

    def test_index_schema(self):
        app = ROOT / "stable/qdrant"
        versions = json.loads((app / "app_versions.json").read_text())
        catalog = json.loads((ROOT / "catalog.json").read_text())
        published = catalog["stable"]["qdrant"]["latest_version"]
        self.assertIn(published, versions)
        self.assertGreaterEqual(tuple(map(int, published.split("."))), (1, 0, 3))
        self.assertEqual(versions["1.0.3"]["schema"], yaml.safe_load((app / "1.0.3/questions.yaml").read_text()))
