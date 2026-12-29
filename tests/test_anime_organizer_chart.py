import json
from pathlib import Path
import shutil
import subprocess
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "stable/anime-organizer"
HELM = shutil.which("helm")


class AnimeOrganizerChartTest(unittest.TestCase):
    def test_catalog_points_to_verified_app_release_and_matching_form(self):
        entry = json.loads((ROOT / "catalog.json").read_text())["stable"]["anime-organizer"]
        latest = entry["latest_version"]
        chart = APP / latest
        version = yaml.safe_load((chart / "Chart.yaml").read_text())
        indexed = json.loads((APP / "app_versions.json").read_text())[latest]
        self.assertEqual(indexed["schema"], yaml.safe_load((chart / "questions.yaml").read_text()))
        self.assertEqual(version["appVersion"], entry["latest_app_version"])
        self.assertRegex((chart / "files/image.txt").read_text().strip(),
                         r"^harbor\.mattioli\.dev\.br/rag/anime-organizer:v[0-9.]+@sha256:[0-9a-f]{64}$")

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
