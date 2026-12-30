import json
from pathlib import Path
import shutil
import subprocess
import unittest

import yaml

from build_app_versions import build_version_entry


ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "stable/anime-organizer"
HELM = shutil.which("helm")


class AnimeOrganizerChartTest(unittest.TestCase):
    def test_every_version_contains_required_truenas_metadata(self):
        entries = json.loads((APP / "app_versions.json").read_text())
        for version, entry in entries.items():
            with self.subTest(version=version):
                self.assertIn("app_metadata", entry)
                self.assertIsInstance(entry["app_metadata"], (dict, type(None)))

    def test_title_examples_are_absent_from_install_form_and_workload(self):
        chart = APP / "0.2.6"
        schema = yaml.safe_load((chart / "questions.yaml").read_text())
        triage = next(question for question in schema["questions"] if question["variable"] == "triage")
        self.assertNotIn("excludedTitles", {field["variable"] for field in triage["schema"]["attrs"]})
        self.assertNotIn("EXCLUDED_TITLES", (chart / "templates/workload.yaml").read_text())

    def test_upgrade_summary_can_read_changelog_for_every_version(self):
        entries = json.loads((APP / "app_versions.json").read_text())
        for version, entry in entries.items():
            with self.subTest(version=version):
                self.assertIsInstance(entry["changelog"], str)

    def test_new_entries_supply_changelog_and_preserve_existing_text(self):
        for template, expected in (({}, ""), ({"changelog": "<p>Release notes</p>"}, "<p>Release notes</p>")):
            with self.subTest(template=template):
                entry = build_version_entry(template, "stable", "anime-organizer", "0.2.8", "0.2.4")
                self.assertEqual(entry["changelog"], expected)

    def test_catalog_points_to_verified_app_release_and_matching_form(self):
        entry = json.loads((ROOT / "catalog.json").read_text())["stable"]["anime-organizer"]
        latest = entry["latest_version"]
        chart = APP / latest
        version = yaml.safe_load((chart / "Chart.yaml").read_text())
        indexed = json.loads((APP / "app_versions.json").read_text())[latest]
        self.assertEqual(indexed["schema"], yaml.safe_load((chart / "questions.yaml").read_text()))
        self.assertEqual(version["appVersion"], entry["latest_app_version"])
        self.assertRegex((chart / "files/image.txt").read_text().strip(),
                         r"^(?:harbor\.mattioli\.dev\.br/rag|ghcr\.io/guigpm/charts-extras)/anime-organizer:v[0-9.]+@sha256:[0-9a-f]{64}$")

    @unittest.skipUnless(HELM, "Helm is required to render the app chart")
    def test_required_read_only_mount_and_overlap_rejection(self):
        entry = json.loads((ROOT / "catalog.json").read_text())["stable"]["anime-organizer"]
        command = [HELM, "template", "anime-organizer", str(APP / entry["latest_version"]),
                   "--set", "storage.sources[0].name=sample,storage.sources[0].path=/mnt/Test/downloads,"
                   "storage.library=/mnt/Test/library,storage.knowledge=/mnt/Test/animes,"
                   "credentials.existingSecret=organizer-auth,service.type=NodePort"]
        rendered = subprocess.run(command, check=True, text=True, capture_output=True)
        items = {item["kind"]: item for item in yaml.safe_load_all(rendered.stdout) if item}
        pod = items["Deployment"]["spec"]["template"]["spec"]
        mounts = {entry["name"]: entry for entry in pod["containers"][0]["volumeMounts"]}
        self.assertTrue(mounts["source-sample"]["readOnly"])
        self.assertEqual(mounts["knowledge"]["mountPath"], "/knowledge")
        self.assertIn("PersistentVolumeClaim", items)
        self.assertEqual(items["Service"]["spec"]["ports"][0]["nodePort"], 31821)
        result = subprocess.run([*command, "--set", "storage.library=/mnt/Test/downloads/library"],
                                text=True, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("must not overlap", result.stderr)

    @unittest.skipUnless(HELM, "Helm is required to render the app chart")
    def test_archive_and_qbittorrent_config_do_not_weaken_source_mount(self):
        entry = json.loads((ROOT / "catalog.json").read_text())["stable"]["anime-organizer"]
        chart = APP / entry["latest_version"]
        result = subprocess.run(
            [HELM, "template", "anime", str(chart), "--set",
             "storage.sources[0].name=mixed,storage.sources[0].path=/mnt/Test/downloads,"
             "storage.sources[0].torrentPath=/downloads,storage.library=/mnt/Test/library,"
             "credentials.existingSecret=app-secret,qbittorrent.url=http://qbit:8080,"
             "qbittorrent.authSecret=qbit-login,archive.maxGiB=16", "--set-string", r"archive.formats=.zip\,.tar"],
            check=True, text=True, capture_output=True,
        )
        items = {item["kind"]: item for item in yaml.safe_load_all(result.stdout) if item}
        cfg = items["ConfigMap"]["data"]
        self.assertEqual(cfg["ARCHIVE_MAX_BYTES"], "17179869184")
        self.assertEqual(cfg["ARCHIVE_FORMATS"], ".zip,.tar")
        self.assertEqual(json.loads(cfg["QBIT_MAPPINGS"]), {"/downloads/mixed": "/downloads"})
        self.assertEqual(cfg["QBIT_REQUIRE_COMPLETE"], "true")
        pod = items["Deployment"]["spec"]["template"]["spec"]
        container = pod["containers"][0]
        self.assertTrue(next(m["readOnly"] for m in container["volumeMounts"] if m["name"] == "source-mixed"))
        self.assertEqual(next(env["valueFrom"]["secretKeyRef"]["name"] for env in container["env"]
                              if env["name"] == "QBIT_PASSWORD"), "qbit-login")

    @unittest.skipUnless(HELM, "Helm is required to render the app chart")
    def test_default_test_mode_mounts_both_destinations_read_only(self):
        chart = APP / "0.2.1"
        command = [HELM, "template", "anime", str(chart), "--set",
                   "storage.sources[0].name=mixed,storage.sources[0].path=/mnt/Test/downloads,"
                   "storage.library=/mnt/Test/library,storage.knowledge=/mnt/Test/animes,"
                   "credentials.existingSecret=app-secret"]
        for args, test_enabled in [((), True), (("--set", "policy.dryRun=false"), False)]:
            with self.subTest(test_enabled=test_enabled):
                result = subprocess.run([*command, *args], check=True, text=True, capture_output=True)
                items = {item["kind"]: item for item in yaml.safe_load_all(result.stdout) if item}
                volumes = items["Deployment"]["spec"]["template"]["spec"]["containers"][0]["volumeMounts"]
                by_name = {volume["name"]: volume for volume in volumes}
                self.assertIs(by_name["source-mixed"]["readOnly"], True)
                self.assertIs(by_name["library"]["readOnly"], test_enabled)
                self.assertIs(by_name["knowledge"]["readOnly"], test_enabled)
                self.assertEqual(items["ConfigMap"]["data"]["DRY_RUN"], str(test_enabled).lower())

    @unittest.skipUnless(HELM, "Helm is required to render the app chart")
    def test_dashboard_test_mode_can_switch_without_remounting(self):
        chart = APP / "0.2.12"
        command = [HELM, "template", "anime", str(chart), "--set",
                   "storage.sources[0].name=mixed,storage.sources[0].path=/mnt/Test/downloads,"
                   "storage.library=/mnt/Test/library,storage.knowledge=/mnt/Test/animes,"
                   "credentials.existingSecret=app-secret"]
        result = subprocess.run(command, check=True, text=True, capture_output=True)
        items = {item["kind"]: item for item in yaml.safe_load_all(result.stdout) if item}
        volumes = items["Deployment"]["spec"]["template"]["spec"]["containers"][0]["volumeMounts"]
        mounts = {volume["name"]: volume for volume in volumes}
        self.assertIs(mounts["source-mixed"]["readOnly"], True)
        self.assertIs(mounts["library"]["readOnly"], False)
        self.assertIs(mounts["knowledge"]["readOnly"], False)
        self.assertEqual(items["ConfigMap"]["data"]["DRY_RUN"], "true")

    @unittest.skipUnless(HELM, "Helm is required to render the app chart")
    def test_optional_truenas_selector_roots_keep_storage_fallbacks(self):
        chart = APP / "0.2.2"
        command = [HELM, "template", "anime", str(chart), "--set",
                   "storage.sources[0].name=mixed,storage.sources[0].path=/mnt/Test/downloads,"
                   "storage.library=/mnt/Test/library,credentials.existingSecret=app-secret",
                   "--set", "storage.cache=/mnt,storage.temporary=/mnt/,storage.data=/mnt,storage.knowledge=/mnt/"]
        result = subprocess.run(command, check=True, text=True, capture_output=True)
        items = {item["kind"]: item for item in yaml.safe_load_all(result.stdout) if item}
        pod = items["Deployment"]["spec"]["template"]["spec"]
        volumes = {volume["name"]: volume for volume in pod["volumes"]}
        self.assertIn("emptyDir", volumes["cache"])
        self.assertIn("emptyDir", volumes["temporary"])
        self.assertIn("PersistentVolumeClaim", items)
        self.assertIn("persistentVolumeClaim", volumes["data"])
        self.assertNotIn("knowledge", volumes)
        self.assertEqual(items["ConfigMap"]["data"]["KNOWLEDGE_PATH"], "")
        for override in ("storage.library=/mnt", "storage.cache=/mnt/Test"):
            invalid = subprocess.run([*command, "--set", override], text=True, capture_output=True)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertIn("Select a canonical dataset path", invalid.stderr)

    @unittest.skipUnless(HELM, "Helm is required to render the app chart")
    def test_cache_path_is_used_only_when_dataset_mode_is_selected(self):
        command = [HELM, "template", "anime", str(APP / "0.2.3"), "--set",
                   "storage.sources[0].name=src,storage.sources[0].path=/mnt/Test/source,"
                   "storage.library=/mnt/Test/library,credentials.existingSecret=auth"]
        for mode, path, volume_type in (("temporary", "/mnt/Test/", "emptyDir"),
                                        ("temporary", "/mnt//", "emptyDir"),
                                        ("dataset", "/mnt/Test/cache", "hostPath")):
            with self.subTest(mode=mode, path=path):
                result = subprocess.run([*command, "--set", f"storage.cacheMode={mode},storage.cache={path}"],
                                        check=True, text=True, capture_output=True)
                deployment = next(doc for doc in yaml.safe_load_all(result.stdout) if doc and doc["kind"] == "Deployment")
                cache = next(volume for volume in deployment["spec"]["template"]["spec"]["volumes"] if volume["name"] == "cache")
                self.assertIn(volume_type, cache)
        invalid = subprocess.run([*command, "--set", "storage.cacheMode=dataset,storage.cache=/mnt/Test/"],
                                 text=True, capture_output=True)
        self.assertNotEqual(invalid.returncode, 0)
        self.assertIn("Cache storage is Existing dataset", invalid.stderr)

    @unittest.skipUnless(HELM, "Helm is required to render the app chart")
    def test_optional_selector_pool_roots_fall_back_without_mounts(self):
        command = [HELM, "template", "anime", str(APP / "0.2.4"), "--set",
                   "storage.sources[0].name=src,storage.sources[0].path=/mnt/Test/source,"
                   "storage.library=/mnt/Test/library,credentials.existingSecret=auth"]
        roots = ("/mnt", "/mnt/", "/mnt//", "/mnt/Test", "/mnt/Test/")
        for root in roots:
            with self.subTest(root=root):
                result = subprocess.run(
                    [*command, "--set",
                     f"storage.data={root},storage.temporary={root},storage.knowledge={root}"],
                    check=True, text=True, capture_output=True)
                items = {item["kind"]: item for item in yaml.safe_load_all(result.stdout) if item}
                pod = items["Deployment"]["spec"]["template"]["spec"]
                volumes = {volume["name"]: volume for volume in pod["volumes"]}
                self.assertIn("PersistentVolumeClaim", items)
                self.assertIn("persistentVolumeClaim", volumes["data"])
                self.assertIn("emptyDir", volumes["temporary"])
                self.assertNotIn("knowledge", volumes)
                self.assertEqual(items["ConfigMap"]["data"]["KNOWLEDGE_PATH"], "")

    @unittest.skipUnless(HELM, "Helm is required to render the app chart")
    def test_optional_volumes_never_block_install_with_unexpected_values(self):
        command = [HELM, "template", "anime", str(APP / "0.2.5"), "--set",
                   "storage.sources[0].name=src,storage.sources[0].path=/mnt/Test/source/,"
                   "storage.library=/mnt/Test/library/,credentials.existingSecret=auth"]
        result = subprocess.run(
            [*command, "--set",
             "storage.data=/not-under-mnt,storage.temporary=/mnt/Test,"
             "storage.knowledge=/mnt/Test/knowledge/"],
            check=True, text=True, capture_output=True)
        items = {item["kind"]: item for item in yaml.safe_load_all(result.stdout) if item}
        pod = items["Deployment"]["spec"]["template"]["spec"]
        volumes = {volume["name"]: volume for volume in pod["volumes"]}
        self.assertEqual(volumes["library"]["hostPath"]["path"], "/mnt/Test/library")
        self.assertEqual(volumes["source-src"]["hostPath"]["path"], "/mnt/Test/source")
        self.assertIn("persistentVolumeClaim", volumes["data"])
        self.assertIn("emptyDir", volumes["temporary"])
        self.assertEqual(volumes["knowledge"]["hostPath"]["path"], "/mnt/Test/knowledge")
        self.assertEqual(items["ConfigMap"]["data"]["KNOWLEDGE_PATH"], "/knowledge")

    @unittest.skipUnless(HELM, "Helm is required to render the app chart")
    def test_registry_selection_keeps_the_verified_digest(self):
        chart = APP / "0.2.7"
        source = (chart / "files/image.txt").read_text().strip()
        self.assertTrue(source.startswith("ghcr.io/"))
        command = [HELM, "template", "anime", str(chart), "--set",
                   "storage.sources[0].name=src,storage.sources[0].path=/mnt/Test/source,"
                   "storage.library=/mnt/Test/library,credentials.existingSecret=auth"]
        for args, expected in [((), source), (("--set", "image.registry=harbor,image.pullSecret=registry-auth"),
                                                "harbor.mattioli.dev.br/rag/" + source.rsplit("/", 1)[1])]:
            result = subprocess.run([*command, *args], check=True, text=True, capture_output=True)
            deploy = next(doc for doc in yaml.safe_load_all(result.stdout) if doc and doc["kind"] == "Deployment")
            pod = deploy["spec"]["template"]["spec"]
            self.assertEqual(pod["containers"][0]["image"], expected)
            if args:
                self.assertEqual(pod["imagePullSecrets"], [{"name": "registry-auth"}])
