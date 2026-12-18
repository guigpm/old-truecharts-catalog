import re
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import update_apps as updater


class ImmichUpdateTests(unittest.TestCase):
    def setUp(self):
        self.app = next(app for app in updater.APPS if app['name'] == 'immich')
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.old = self.root / 'stable/immich/15.22.2'
        shutil.copytree(updater.REPO_ROOT / 'stable/immich/15.22.2', self.old)
        self.new = self.old.parent / '15.22.3'
        self.original = {str(p.relative_to(self.old)): p.read_bytes()
                         for p in self.old.rglob('*') if p.is_file()}
        root_patch = patch.object(updater, 'REPO_ROOT', self.root)
        root_patch.start()
        self.addCleanup(root_patch.stop)

    def run_update(self, availability=True, dry_run=False):
        with patch.object(updater, 'get_latest_version', return_value='2.5.0'), \
             patch.object(updater, 'image_exists', return_value=availability), \
             patch.object(updater, 'get_image_digest', side_effect=[
                 'sha256:' + str(i) * 64 for i in range(4)]) as digest:
            result = updater.update_app(self.app, dry_run=dry_run)
            return result, digest.call_count

    def test_updates_all_variants_and_preserves_other_files(self):
        result, calls = self.run_update()
        self.assertEqual(result, ('immich', '2.5.0'))
        self.assertEqual(calls, 4)
        values = (self.new / 'ix_values.yaml').read_text()
        for i, suffix in enumerate(('', '', '-cuda', '-openvino')):
            self.assertIn('v2.5.0' + suffix + '@sha256:' + str(i) * 64, values)
        self.assertIn('appVersion: "2.5.0"', (self.new / 'Chart.yaml').read_text())
        self.assertIn('version: 15.22.3', (self.new / 'Chart.yaml').read_text())
        for path, content in self.original.items():
            self.assertEqual((self.old / path).read_bytes(), content)
            if path not in ('Chart.yaml', 'ix_values.yaml'):
                self.assertEqual((self.new / path).read_bytes(), content)

    def test_missing_or_unknown_image_does_not_create_chart(self):
        for availability in (False, None):
            with self.subTest(availability=availability):
                self.assertEqual(self.run_update(availability), ((None, None), 0))
                self.assertFalse(self.new.exists())

    def test_missing_secondary_image_blocks_update(self):
        with patch.object(updater, 'get_latest_version', return_value='2.5.0'), \
             patch.object(updater, 'image_exists', side_effect=[True, True, False]):
            self.assertEqual(updater.update_app(self.app), (None, None))
        self.assertFalse(self.new.exists())

    def test_dry_run_checks_without_writing_or_fetching_digests(self):
        self.assertEqual(self.run_update(dry_run=True), (('immich', '2.5.0'), 0))
        self.assertFalse(self.new.exists())

    def test_invalid_image_block_does_not_leave_partial_chart(self):
        values = self.old / 'ix_values.yaml'
        values.write_text(values.read_text().replace('mlCudaImage:', 'unexpectedImage:'))
        with self.assertRaisesRegex(ValueError, 'mlCudaImage'):
            self.run_update()
        self.assertFalse(self.new.exists())

    def test_strict_single_image_requires_registry_confirmation(self):
        self.app = {k: v for k, v in self.app.items() if k != 'additional_images'}
        self.app['require_image_confirmation'] = True
        self.assertEqual(self.run_update(availability=None), ((None, None), 0))
        self.assertFalse(self.new.exists())
        self.assertEqual(self.run_update(availability=True)[0], ('immich', '2.5.0'))
        self.assertIn('tag: v2.4.1-cuda', (self.new / 'ix_values.yaml').read_text())

    def test_single_image_behavior_is_preserved(self):
        self.app = {k: v for k, v in self.app.items() if k != 'additional_images'}
        self.assertEqual(self.run_update()[1], 1)
        values = (self.new / 'ix_values.yaml').read_text()
        self.assertIn('tag: v2.4.1-cuda', values)
        self.assertIn('v2.5.0@sha256:', values)


class QdrantUpdateTests(unittest.TestCase):
    def setUp(self):
        self.app = next(app for app in updater.APPS if app["name"] == "qdrant")
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.old = self.root / "stable/qdrant/1.0.0"
        shutil.copytree(updater.REPO_ROOT / "stable/qdrant/1.0.0", self.old)
        self.new = self.old.parent / "1.0.1"
        self.original = {str(p.relative_to(self.old)): p.read_bytes()
                         for p in self.old.rglob("*") if p.is_file()}
        root_patch = patch.object(updater, "REPO_ROOT", self.root)
        root_patch.start()
        self.addCleanup(root_patch.stop)

    def test_tracks_stable_1x_releases_with_digest_confirmation(self):
        self.assertEqual(self.app["image_repo"], "docker.io/qdrant/qdrant")
        self.assertEqual(self.app["tag_format"], "v{version}")
        self.assertEqual(self.app["version_major"], 1)
        self.assertTrue(self.app["require_image_confirmation"])
        self.assertTrue(self.app["refresh_digest"])

    def test_updates_image_and_preserves_chart_files(self):
        digest = "sha256:" + "b" * 64
        with patch.object(updater, "get_latest_version", return_value="1.21.0"), \
             patch.object(updater, "image_exists", return_value=True), \
             patch.object(updater, "get_image_digest", return_value=digest) as get_digest:
            result = updater.update_app(self.app)
        self.assertEqual(result, ("qdrant", "1.21.0"))
        get_digest.assert_called_once_with("docker.io/qdrant/qdrant", "v1.21.0")
        values = (self.new / "ix_values.yaml").read_text()
        self.assertIn('repository: "docker.io/qdrant/qdrant"', values)
        self.assertIn(f'tag: "v1.21.0@{digest}"', values)
        chart = (self.new / "Chart.yaml").read_text()
        self.assertIn('appVersion: "1.21.0"', chart)
        self.assertIn("version: 1.0.1", chart)
        for path, content in self.original.items():
            self.assertEqual((self.old / path).read_bytes(), content)
            if path not in ("Chart.yaml", "ix_values.yaml"):
                self.assertEqual((self.new / path).read_bytes(), content)

    def test_missing_or_unknown_image_does_not_create_chart(self):
        for availability in (False, None):
            with self.subTest(availability=availability):
                with patch.object(updater, "get_latest_version", return_value="1.21.0"), \
                     patch.object(updater, "image_exists", return_value=availability):
                    self.assertEqual(updater.update_app(self.app), (None, None))
                self.assertFalse(self.new.exists())

    def test_refreshes_digest_for_same_version(self):
        digest = "sha256:" + "c" * 64
        with patch.object(updater, "get_latest_version", return_value="1.20.4"), \
             patch.object(updater, "image_exists", return_value=True), \
             patch.object(updater, "get_image_digest", return_value=digest):
            self.assertEqual(updater.update_app(self.app), ("qdrant", "1.20.4"))
        chart = (self.new / "Chart.yaml").read_text()
        self.assertIn('appVersion: "1.20.4"', chart)
        self.assertIn("version: 1.0.1", chart)
        self.assertIn(f'v1.20.4@{digest}', (self.new / "ix_values.yaml").read_text())

    def test_unchanged_digest_is_up_to_date(self):
        tag = re.search(r'tag: "v1\.20\.4@(sha256:[0-9a-f]+)"',
                        (self.old / "ix_values.yaml").read_text())[1]
        with patch.object(updater, "get_latest_version", return_value="1.20.4"), \
             patch.object(updater, "image_exists", return_value=True), \
             patch.object(updater, "get_image_digest", return_value=tag):
            self.assertEqual(updater.update_app(self.app), (None, None))
        self.assertFalse(self.new.exists())


class GitLabUpdateTests(unittest.TestCase):
    def test_dind_update_keeps_gitlab_and_runner_on_the_same_version(self):
        config = next(app for app in updater.APPS if app["name"] == "gitlab")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = updater.REPO_ROOT / config["path"] / "1.0.0"
            current = root / config["path"] / "1.0.0"
            shutil.copytree(source, current)
            _, app_version, _ = updater.get_current_version_info(config["path"])
            initial = (current / "ix_values.yaml").read_text()
            images = {
                updater_repo: digest
                for updater_repo, digest in re.findall(
                    r'repository: "([^"]+)"\n  tag: "[^"@]+@(sha256:[0-9a-f]+)"', initial
                )
            }
            images["docker.io/library/docker"] = "sha256:" + "a" * 64
            with patch.object(updater, "REPO_ROOT", root), \
                 patch.object(updater, "get_latest_version", side_effect=[app_version, "29.10.999-dind"]), \
                 patch.object(updater, "image_exists", return_value=True), \
                 patch.object(updater, "get_image_digest", side_effect=lambda repo, tag: images[repo]):
                self.assertEqual(updater.update_app(config), ("gitlab", app_version))
            new = current.parent / "1.0.1"
            values = (new / "ix_values.yaml").read_text()
            self.assertIn(f'{app_version}-ce.0@{images["docker.io/gitlab/gitlab-ce"]}', values)
            self.assertIn(f'alpine-v{app_version}@{images["docker.io/gitlab/gitlab-runner"]}', values)
            self.assertIn(f'29.10.999-dind@{images["docker.io/library/docker"]}', values)
            self.assertIn(f'appVersion: "{app_version}"', (new / "Chart.yaml").read_text())


class ReleaseTests(unittest.TestCase):
    def test_stable_major_filter_and_pagination(self):
        first = [{'tag_name': 'v3.4.2'}] * 100
        second = [{'tag_name': 'v2.5.0'}, {'tag_name': 'v2.10.0'},
                  {'tag_name': 'v2.11.0', 'prerelease': True},
                  {'tag_name': 'v2.12.0', 'draft': True},
                  {'tag_name': 'v2.13.0-rc.1'}]
        with patch.object(updater, 'github_api', side_effect=[first, second]) as api:
            self.assertEqual(updater.get_latest_github_release('immich-app/immich', 2), '2.10.0')
            self.assertIn('page=2', api.call_args.args[0])

    def test_unbounded_release_lookup_unchanged(self):
        with patch.object(updater, 'github_api', return_value={'tag_name': 'v3.4.2'}):
            self.assertEqual(updater.get_latest_github_release('org/repo'), '3.4.2')


if __name__ == '__main__':
    unittest.main()
