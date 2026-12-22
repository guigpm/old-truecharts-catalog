"""Promote a verified Charts-Extras release and its submodule commit together."""

from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import yaml


APPS = ("rag-indexer", "rag-gateway")
REPO = "guigpm/Charts-Extras"
API = f"https://api.github.com/repos/{REPO}"
REGISTRY = f"ghcr.io/{REPO.lower()}"


def git(path, *args):
    return subprocess.check_output(["git", "-C", str(path), *args], text=True).strip()


def semver(value):
    return tuple(map(int, value.split(".")))


def release_for_series(github_api, series):
    candidates = []
    for page in range(1, 11):
        results = github_api(f"{API}/releases?per_page=100&page={page}")
        if not isinstance(results, list):
            raise ValueError("could not verify release list")
        for release in results:
            name = release.get("tag_name", "")
            match = re.fullmatch(r"rag-services-v(\d+\.\d+\.\d+)", name)
            if not match or release.get("draft") or release.get("prerelease"):
                continue
            version = match[1]
            if semver(version)[:2] == series:
                candidates.append((version, release))
        if len(results) < 100:
            return max(candidates, key=lambda item: semver(item[0])) if candidates else (None, None)
    raise ValueError("release pagination limit reached")


def update_owned_rag(root, dry_run, github_api, get_digest):
    current = {}
    for app in APPS:
        app_path = root / "stable" / app
        charts = [folder for folder in app_path.iterdir() if re.fullmatch(r"\d+\.\d+\.\d+", folder.name)]
        chart = max(charts, key=lambda folder: semver(folder.name))
        current[app] = chart, yaml.safe_load((chart / "Chart.yaml").read_text())

    version = current[APPS[0]][1]["appVersion"]
    if any(data["appVersion"] != version for _, data in current.values()):
        raise ValueError("owned RAG apps must use the same release before automatic promotion")
    new_version, release = release_for_series(github_api, semver(version)[:2])
    if new_version is None or semver(new_version) <= semver(version):
        return []

    refs = {}
    for app in APPS:
        repo = f"{REGISTRY}/{app}"
        tag = f"v{new_version}"
        pattern = rf"{re.escape(repo)}:{re.escape(tag)}@(sha256:[0-9a-f]{{64}})"
        matches = [m[1] for line in (release.get("body") or "").splitlines()
                   if (m := re.fullmatch(pattern, line.strip()))]
        if len(matches) != 1 or get_digest(repo, tag) != matches[0]:
            raise ValueError(f"registry digest does not match verified release for {app}")
        refs[app] = f"{repo}:{tag}@{matches[0]}"

    tag = release["tag_name"]
    annotation = (github_api(f"{API}/git/ref/tags/{tag}") or {}).get("object", {})
    if annotation.get("type") != "tag" or not re.fullmatch(r"[0-9a-f]{40}", annotation.get("sha", "")):
        raise ValueError("release must use an annotated tag")
    target = (github_api(f"{API}/git/tags/{annotation['sha']}") or {}).get("object", {})
    commit = target.get("sha", "")
    if target.get("type") != "commit" or not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("could not resolve verified release commit")

    if dry_run:
        return [(app, new_version) for app in APPS]

    extras = root / ".extras"
    old_commit = git(extras, "rev-parse", "HEAD")
    if git(extras, "status", "--porcelain") or old_commit != git(root, "rev-parse", "HEAD:.extras"):
        raise ValueError("initialize .extras at the catalog gitlink and clean its working tree")
    git(extras, "fetch", "origin", f"refs/tags/{tag}")
    if git(extras, "rev-parse", "FETCH_HEAD^{commit}") != commit:
        raise ValueError("fetched release ref does not match the verified commit")
    if subprocess.run(["git", "-C", str(extras), "merge-base", "--is-ancestor", old_commit, commit]).returncode:
        raise ValueError("verified release does not descend from the catalog gitlink")

    created = []
    with tempfile.TemporaryDirectory(dir=root) as temporary:
        staged = []
        for app, (chart, data) in current.items():
            major, minor, patch = semver(chart.name)
            next_version = f"{major}.{minor}.{patch + 1}"
            destination = chart.parent / next_version
            if destination.exists():
                raise ValueError(f"{destination} already exists")
            copy = shutil.copytree(chart, Path(temporary) / app)
            data["version"] = next_version
            data["appVersion"] = new_version
            data["annotations"].update({"catalog.extras/commit": commit, "catalog.extras/tag": tag})
            (copy / "Chart.yaml").write_text(yaml.safe_dump(data, sort_keys=False))
            for filename in ("values.yaml", "questions.yaml"):
                config_path = copy / filename
                config = yaml.safe_load(config_path.read_text())
                if filename == "values.yaml":
                    config["image"]["ref"] = refs[app]
                else:
                    image = next(item for item in config["questions"] if item["variable"] == "image")
                    field = next(item for item in image["schema"]["attrs"] if item["variable"] == "ref")
                    field["schema"]["default"] = refs[app]
                config_path.write_text(yaml.safe_dump(config, sort_keys=False))
            staged.append((copy, destination))
        git(extras, "checkout", "--detach", commit)
        try:
            for copy, destination in staged:
                copy.rename(destination)
                created.append(destination)
        except OSError:
            for destination in created:
                shutil.rmtree(destination)
            git(extras, "checkout", "--detach", old_commit)
            raise
    return [(app, new_version) for app in APPS]
