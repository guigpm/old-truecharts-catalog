#!/usr/bin/env python3
"""
Automated TrueCharts app updater.

Checks upstream releases for each configured app, creates new chart versions
with updated image tags and digests, and runs build_app_versions.py.

Usage:
  python3 update_apps.py              # Update all apps
  python3 update_apps.py --dry-run    # Check without making changes
  python3 update_apps.py --apps plex jackett  # Update specific apps only
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from urllib.parse import urljoin
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent

# ── App configurations ───────────────────────────────────────────────────────
# version_source: how to find the latest upstream version
#   "github_release" - GitHub Releases API (most common)
#   "github_tags"    - GitHub Tags API (for repos without releases)
#   "ghcr_tags"      - GHCR container registry tag listing
#
# tag_format: how the Docker image tag relates to the app version
#   "{version}"  -> tag is just the version (e.g. "1.5.6")
#   "v{version}" -> tag has a v prefix (e.g. "v2.16.1")
#
# skip_digest: if True, don't attempt to fetch an image digest

APPS = [
    {
        "name": "anythingllm",
        "path": "stable/anythingllm",
        "image_repo": "docker.io/mintplexlabs/anythingllm",
        "tag_format": "{version}",
        "version_source": "github_release",
        "github_repo": "Mintplex-Labs/anything-llm",
        "version_major": 1,
        "version_minor": 21,
        "require_image_confirmation": True,
        "refresh_digest": True,
    },
    {
        "name": "ragflow",
        "path": "stable/ragflow",
        "image_repo": "docker.io/infiniflow/ragflow",
        "tag_format": "v{version}",
        "version_source": "github_release",
        "github_repo": "infiniflow/ragflow",
        "version_major": 1,
        "version_minor": 1,
        "require_image_confirmation": True,
        "refresh_digest": True,
    },
    {
        "name": "ollama-rag",
        "path": "stable/ollama-rag",
        "image_repo": "docker.io/ollama/ollama",
        "tag_format": "{version}",
        "version_source": "github_release",
        "github_repo": "ollama/ollama",
        "version_major": 0,
        "additional_images": [
            {"key": "rocmImage", "image_repo": "docker.io/ollama/ollama", "tag_format": "{version}-rocm"},
        ],
        "require_image_confirmation": True,
        "refresh_digest": True,
    },
    {
        "name": "open-webui",
        "path": "stable/open-webui",
        "image_repo": "ghcr.io/open-webui/open-webui",
        "tag_format": "v{version}",
        "version_source": "github_release",
        "github_repo": "open-webui/open-webui",
        "version_major": 0,
        "require_image_confirmation": True,
        "refresh_digest": True,
    },
    {
        "name": "qdrant",
        "path": "stable/qdrant",
        "image_repo": "docker.io/qdrant/qdrant",
        "tag_format": "v{version}",
        "version_source": "github_release",
        "github_repo": "qdrant/qdrant",
        # Stay on the 1.x release line for storage compatibility.
        "version_major": 1,
        "require_image_confirmation": True,
        "refresh_digest": True,
    },
    {
        "name": "gitlab",
        "path": "stable/gitlab",
        "image_repo": "docker.io/gitlab/gitlab-ce",
        # GitLab has required upgrade stops. Track patches within the installed minor line.
        "version_source": "dockerhub_tags",
        "dockerhub_repo": "gitlab/gitlab-ce",
        "tag_pattern": r"^19\.7\.\d+-ce\.0$",
        "version_tag_suffix": "-ce.0",
        "tag_format": "{version}-ce.0",
        "refresh_digest": True,
        "additional_images": [
            {"key": "runnerImage", "image_repo": "docker.io/gitlab/gitlab-runner",
             "tag_format": "alpine-v{version}"},
            {"key": "dindImage", "image_repo": "docker.io/library/docker",
             "version_source": "dockerhub_tags", "dockerhub_repo": "library/docker",
             "tag_pattern": r"^29\.10\.\d+-dind$", "tag_format": "{version}"},
        ],
    },
    {
        "name": "rundeck",
        "path": "stable/rundeck",
        "image_repo": "docker.io/rundeck/rundeck",
        "version_source": "dockerhub_tags",
        "dockerhub_repo": "rundeck/rundeck",
        "tag_pattern": r"^6\.\d+\.\d+$",
        "require_image_confirmation": True,
        "refresh_digest": True,
    },
    {
        "name": "harbor",
        "path": "stable/harbor",
        "version_source": "github_release",
        "github_repo": "goharbor/harbor-helm",
        "helm_repository": "https://helm.goharbor.io",
    },
    {
        "name": "adguard-home",
        "path": "stable/adguard-home",
        "image_repo": "docker.io/adguard/adguardhome",
        "tag_format": "v{version}",
        "version_source": "github_release",
        "github_repo": "AdguardTeam/AdGuardHome",
        "require_image_confirmation": True,
        "version_major": 0,
    },
    {
        "name": "cloudflareddns",
        "path": "stable/cloudflareddns",
        "image_repo": "oci.trueforge.org/containerforge/cloudflareddns",
        "version_source": "oci_tags",
        "tag_pattern": r"^3\.\d+\.\d+\.\d+$",
        "require_image_confirmation": True,
        "refresh_digest": True,
    },
    {
        "name": "cloudflared",
        "path": "stable/cloudflared",
        "image_repo": "docker.io/cloudflare/cloudflared",
        "tag_format": "{version}",
        "version_source": "github_release",
        "github_repo": "cloudflare/cloudflared",
        "require_image_confirmation": True,
    },
    {
        "name": "jellyfin",
        "path": "stable/jellyfin",
        "image_repo": "ghcr.io/jellyfin/jellyfin",
        "tag_format": "{version}",
        "version_source": "github_release",
        "github_repo": "jellyfin/jellyfin",
        "require_image_confirmation": True,
        # Jellyfin 12 introduces a database migration that needs review.
        "version_major": 10,
    },
    {
        "name": "navidrome",
        "path": "stable/navidrome",
        "image_repo": "docker.io/deluan/navidrome",
        "tag_format": "{version}",
        "version_source": "github_release",
        "github_repo": "navidrome/navidrome",
        "require_image_confirmation": True,
    },
    {
        "name": "immich",
        "path": "stable/immich",
        "image_repo": "ghcr.io/immich-app/immich-server",
        "tag_format": "v{version}",
        "version_source": "github_release",
        "github_repo": "immich-app/immich",
        # v3 removed pgvecto.rs, which this chart still uses.
        "version_major": 2,
        "additional_images": [
            {"key": "mlImage", "image_repo": "ghcr.io/immich-app/immich-machine-learning", "tag_format": "v{version}"},
            {"key": "mlCudaImage", "image_repo": "ghcr.io/immich-app/immich-machine-learning", "tag_format": "v{version}-cuda"},
            {"key": "mlOpenvinoImage", "image_repo": "ghcr.io/immich-app/immich-machine-learning", "tag_format": "v{version}-openvino"},
        ],
    },
    {
        "name": "immich-v3",
        "path": "stable/immich-v3",
        "image_repo": "ghcr.io/immich-app/immich-server",
        "tag_format": "v{version}",
        "version_source": "github_release",
        "github_repo": "immich-app/immich",
        "version_major": 3,
        "additional_images": [
            {"key": "mlImage", "image_repo": "ghcr.io/immich-app/immich-machine-learning", "tag_format": "v{version}"},
            {"key": "mlCudaImage", "image_repo": "ghcr.io/immich-app/immich-machine-learning", "tag_format": "v{version}-cuda"},
        ],
    },
    {
        "name": "plex",
        "path": "stable/plex",
        "require_image_confirmation": True,
        "image_repo": "ghcr.io/home-operations/plex",
        "tag_format": "{version}",
        "version_source": "ghcr_tags",
        "ghcr_repo": "home-operations/plex",
        "tag_pattern": r"^\d+\.\d+\.\d+\.\d+$",
    },
    {
        "name": "jackett",
        "path": "stable/jackett",
        "image_repo": "linuxserver/jackett",
        "tag_format": "{version}",
        "version_source": "github_release",
        "github_repo": "Jackett/Jackett",
    },
    {
        "name": "syncthing",
        "path": "stable/syncthing",
        "image_repo": "docker.io/syncthing/syncthing",
        "tag_format": "{version}",
        "version_source": "github_release",
        "github_repo": "syncthing/syncthing",
    },
    {
        "name": "tautulli",
        "path": "stable/tautulli",
        "image_repo": "ghcr.io/tautulli/tautulli",
        "tag_format": "v{version}",
        "version_source": "github_release",
        "github_repo": "Tautulli/Tautulli",
    },
    {
        "name": "tailscale",
        "path": "stable/tailscale",
        "image_repo": "docker.io/tailscale/tailscale",
        "tag_format": "v{version}",
        "version_source": "github_release",
        "github_repo": "tailscale/tailscale",
    },
    {
        "name": "overseerr",
        "path": "stable/overseerr",
        "image_repo": "ghcr.io/sct/overseerr",
        "tag_format": "{version}",
        "version_source": "github_release",
        "github_repo": "sct/overseerr",
    },
    {
        "name": "bazarr",
        "path": "stable/bazarr",
        "image_repo": "ghcr.io/home-operations/bazarr",
        "tag_format": "{version}",
        "version_source": "github_release",
        "github_repo": "morpheus65535/bazarr",
    },
    {
        "name": "ombi",
        "path": "stable/ombi",
        "image_repo": "linuxserver/ombi",
        "tag_format": "{version}",
        "version_source": "github_release",
        "github_repo": "Ombi-app/Ombi",
    },
    {
        # home-operations publishes its own sabnzbd tags; query the registry
        # directly (same as sonarr/qbittorrent) instead of the GitHub release.
        "name": "sabnzbd",
        "path": "stable/sabnzbd",
        "image_repo": "ghcr.io/home-operations/sabnzbd",
        "tag_format": "{version}",
        "version_source": "ghcr_tags",
        "ghcr_repo": "home-operations/sabnzbd",
        "tag_pattern": r"^\d+\.\d+\.\d+$",
    },
    {
        "name": "flaresolverr",
        "path": "stable/flaresolverr",
        "image_repo": "ghcr.io/flaresolverr/flaresolverr",
        "tag_format": "v{version}",
        "version_source": "github_release",
        "github_repo": "FlareSolverr/FlareSolverr",
    },
    {
        # Sonarr's chart is the rootless generation (uses SONARR__* env), so it
        # needs the rootless ghcr.io/home-operations image, NOT linuxserver (which
        # must start as root and breaks the chart's non-root securityContext).
        # home-operations tags by its own build number, so query the registry
        # directly (same approach as plex) instead of the GitHub release version.
        # NOTE: tracks home-operations' build tags, which follow Sonarr's v5
        # pre-release line (the install's DB is already migrated to v5, so a
        # stable-only v4 source would be a downgrade).
        "name": "sonarr",
        "path": "stable/sonarr",
        "image_repo": "ghcr.io/home-operations/sonarr",
        "tag_format": "{version}",
        "version_source": "ghcr_tags",
        "ghcr_repo": "home-operations/sonarr",
        "tag_pattern": r"^\d+\.\d+\.\d+\.\d+$",
    },
    {
        "name": "seerr",
        "path": "stable/seerr",
        "image_repo": "seerr/seerr",
        "tag_format": "v{version}",
        "version_source": "github_release",
        "github_repo": "seerr-team/seerr",
    },
    {
        "name": "threadfin",
        "path": "stable/threadfin",
        "image_repo": "fyb3roptik/threadfin",
        "tag_format": "{version}",
        "version_source": "github_release",
        "github_repo": "Threadfin/Threadfin",
    },
    {
        "name": "home-assistant",
        "path": "stable/home-assistant",
        "image_repo": "docker.io/homeassistant/home-assistant",
        "tag_format": "{version}",
        "version_source": "github_release",
        "github_repo": "home-assistant/core",
    },
    {
        # Stable channel only: home-operations' ghcr tags also include
        # develop/pre-release builds (e.g. radarr 7.x, prowlarr 3.x betas), so
        # take the version from the latest *stable* GitHub release; the
        # image_exists() guard then confirms home-operations published it.
        "name": "prowlarr",
        "path": "stable/prowlarr",
        "image_repo": "ghcr.io/home-operations/prowlarr",
        "tag_format": "{version}",
        "version_source": "github_release",
        "github_repo": "Prowlarr/Prowlarr",
    },
    {
        # Stable channel only: home-operations' ghcr tags also include
        # develop/pre-release builds (e.g. radarr 7.x, prowlarr 3.x betas), so
        # take the version from the latest *stable* GitHub release; the
        # image_exists() guard then confirms home-operations published it.
        "name": "radarr",
        "path": "stable/radarr",
        "image_repo": "ghcr.io/home-operations/radarr",
        "tag_format": "{version}",
        "version_source": "github_release",
        "github_repo": "Radarr/Radarr",
    },
    {
        "name": "homebridge",
        "path": "stable/homebridge",
        "image_repo": "docker.io/homebridge/homebridge",
        "tag_format": "{version}",
        "version_source": "dockerhub_tags",
        "dockerhub_repo": "homebridge/homebridge",
        "tag_pattern": r"^\d{4}-\d{2}-\d{2}$",
    },
    {
        # qBittorrent's chart runs the rootless ghcr.io/home-operations image
        # (that's what the working install uses). The old oci.trueforge.org
        # registry lags upstream (e.g. missing 5.2.2), so upgrading to the latest
        # GitHub release ErrImagePulls and the pod fails to start. Query
        # home-operations' own published tags instead (same approach as plex).
        "name": "qbittorrent",
        "path": "stable/qbittorrent",
        "require_image_confirmation": True,
        "image_repo": "ghcr.io/home-operations/qbittorrent",
        "tag_format": "{version}",
        "version_source": "ghcr_tags",
        "ghcr_repo": "home-operations/qbittorrent",
        "tag_pattern": r"^\d+\.\d+\.\d+$",
    },
]


# ── Logging ──────────────────────────────────────────────────────────────────

def log(msg, level="INFO"):
    print(f"[{level}] {msg}")


# ── Version fetching ─────────────────────────────────────────────────────────

def github_api(url):
    """Make a GitHub API request with optional token auth."""
    headers = {"Accept": "application/vnd.github.v3+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"token {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        log(f"GitHub API error for {url}: {e.code}", "ERROR")
        return None
    except Exception as e:
        log(f"GitHub API error for {url}: {e}", "ERROR")
        return None


def get_latest_github_release(repo, major=None, minor=None):
    """Get latest release version from GitHub (strips 'v' prefix)."""
    if major is not None:
        series = rf"{major}\.\d+" if minor is None else rf"{major}\.{minor}"
        versions = []
        for page in range(1, 11):
            releases = github_api(f"https://api.github.com/repos/{repo}/releases?per_page=100&page={page}")
            if releases is None:
                return None
            for release in releases:
                if release.get("draft") or release.get("prerelease"):
                    continue
                version = release.get("tag_name", "").removeprefix("v")
                if re.fullmatch(rf"{series}\.\d+", version):
                    versions.append(version)
            if len(releases) < 100:
                return max(versions, key=lambda v: tuple(map(int, v.split(".")))) if versions else None
        log(f"Release pagination limit reached for {repo}; skipping", "WARN")
        return None
    data = github_api(f"https://api.github.com/repos/{repo}/releases/latest")
    if data and "tag_name" in data:
        return data["tag_name"].lstrip("v")
    return None


def get_latest_github_tag(repo, prefix=""):
    """Get latest version from GitHub tags with optional prefix stripping."""
    data = github_api(f"https://api.github.com/repos/{repo}/tags?per_page=20")
    if not data:
        return None
    for tag_info in data:
        name = tag_info["name"]
        if prefix and name.startswith(prefix):
            return name[len(prefix):]
        elif not prefix and re.match(r"^v?\d+\.\d+", name):
            return name.lstrip("v")
    return None


def get_latest_registry_tag(repo, pattern, registry="ghcr.io"):
    """Get the highest matching version tag from an OCI registry."""
    try:
        headers = {}
        if registry == "ghcr.io":
            token_url = f"https://{registry}/token?scope=repository:{repo}:pull"
            with urllib.request.urlopen(token_url, timeout=15) as resp:
                headers["Authorization"] = f"Bearer {json.loads(resp.read())['token']}"

        tags = []
        url = f"https://{registry}/v2/{repo}/tags/list?n=1000"
        for _ in range(50):
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as resp:
                tags += json.loads(resp.read()).get("tags", []) or []
                link = resp.headers.get("Link", "")
            m = re.search(r"<([^>]+)>;\s*rel=\"next\"", link)
            if not m:
                break
            url = urljoin(url, m.group(1))
            if not url.startswith(f"https://{registry}/v2/"):
                raise ValueError("invalid registry pagination URL")
        else:
            raise ValueError("registry tag pagination limit exceeded")

        regex = re.compile(pattern)
        version_tags = [t for t in tags if regex.match(t)]
        if not version_tags:
            return None

        version_tags.sort(
            key=lambda v: [int(x) for x in re.findall(r"\d+", v)],
            reverse=True,
        )
        return version_tags[0]
    except Exception as e:
        log(f"Registry tag lookup failed for {registry}/{repo}: {e}", "ERROR")
        return None


def get_latest_dockerhub_tag(repo, pattern):
    """Newest Docker Hub tag matching pattern (sorted numerically)."""
    try:
        regex = re.compile(pattern)
        tags, url = [], f"https://hub.docker.com/v2/repositories/{repo}/tags?page_size=100&ordering=last_updated"
        for _ in range(3):
            with urllib.request.urlopen(url, timeout=15) as resp:
                data = json.loads(resp.read())
            tags += [t["name"] for t in data.get("results", []) if regex.match(t["name"])]
            url = data.get("next")
            if not url:
                break
        if not tags:
            return None
        return max(tags, key=lambda v: [int(x) for x in re.findall(r"\d+", v)])
    except Exception as e:
        log(f"Docker Hub tag lookup failed for {repo}: {e}", "ERROR")
        return None


def get_latest_version(app_config):
    """Get the latest upstream version for an app."""
    source = app_config.get("version_source", "github_release")

    if source == "github_release":
        repo, major = app_config["github_repo"], app_config.get("version_major")
        if "version_minor" in app_config:
            return get_latest_github_release(repo, major, app_config["version_minor"])
        return get_latest_github_release(repo, major)
    elif source == "github_tags":
        prefix = app_config.get("github_tag_prefix", "")
        return get_latest_github_tag(app_config["github_repo"], prefix)
    elif source == "ghcr_tags":
        return get_latest_registry_tag(app_config["ghcr_repo"], app_config["tag_pattern"])
    elif source == "oci_tags":
        registry, repo = app_config["image_repo"].split("/", 1)
        return get_latest_registry_tag(repo, app_config["tag_pattern"], registry)
    elif source == "dockerhub_tags":
        tag = get_latest_dockerhub_tag(app_config["dockerhub_repo"], app_config["tag_pattern"])
        return tag.removesuffix(app_config.get("version_tag_suffix", "")) if tag else None
    return None


# ── Image digest fetching ────────────────────────────────────────────────────

def get_digest_docker(image_repo, tag):
    """Get image digest via docker CLI."""
    try:
        result = subprocess.run(
            ["docker", "buildx", "imagetools", "inspect", f"{image_repo}:{tag}"],
            capture_output=True, text=True, timeout=60,
        )
        if result.returncode == 0:
            for line in result.stdout.splitlines():
                line = line.strip()
                if line.startswith("Digest:"):
                    return line.split("Digest:", 1)[1].strip()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    return None


def get_digest_registry(image_repo, tag):
    """Get image digest via container registry HTTP API."""
    try:
        token_url = None
        if image_repo.startswith("ghcr.io/"):
            repo_path = image_repo[len("ghcr.io/"):]
            token_url = f"https://ghcr.io/token?scope=repository:{repo_path}:pull"
            manifest_url = f"https://ghcr.io/v2/{repo_path}/manifests/{tag}"
        elif image_repo.startswith("docker.io/"):
            repo_path = image_repo[len("docker.io/"):]
            token_url = f"https://auth.docker.io/token?service=registry.docker.io&scope=repository:{repo_path}:pull"
            manifest_url = f"https://registry-1.docker.io/v2/{repo_path}/manifests/{tag}"
        elif not image_repo.startswith(("oci.", "http")):
            # Assume Docker Hub (e.g. linuxserver/jackett)
            repo_path = image_repo
            token_url = f"https://auth.docker.io/token?service=registry.docker.io&scope=repository:{repo_path}:pull"
            manifest_url = f"https://registry-1.docker.io/v2/{repo_path}/manifests/{tag}"
        elif image_repo.startswith("oci."):
            host, repo_path = image_repo.split("/", 1)
            manifest_url = f"https://{host}/v2/{repo_path}/manifests/{tag}"
        else:
            return None

        accept = ", ".join([
            "application/vnd.oci.image.index.v1+json",
            "application/vnd.docker.distribution.manifest.list.v2+json",
            "application/vnd.docker.distribution.manifest.v2+json",
            "application/vnd.oci.image.manifest.v1+json",
        ])
        headers = {"Accept": accept}
        if token_url:
            with urllib.request.urlopen(token_url, timeout=15) as resp:
                headers["Authorization"] = f"Bearer {json.loads(resp.read())['token']}"
        req = urllib.request.Request(manifest_url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.headers.get("docker-content-digest")
    except Exception as e:
        log(f"Registry digest lookup failed for {image_repo}:{tag}: {e}", "WARN")
        return None


def get_image_digest(image_repo, tag):
    """Get image digest, trying docker CLI first then registry API."""
    digest = get_digest_docker(image_repo, tag)
    if not digest:
        digest = get_digest_registry(image_repo, tag)
    return digest


def image_exists(image_repo, tag):
    """Check that image_repo:tag is actually published.

    Returns True (exists), False (definitively missing / 404), or None (lookup
    error). Guards against bumping a chart to a version the image registry has
    not published yet (upstream release out before the container image, a
    registry that lags, or a registry/repo mismatch) -- which produces an
    ErrImagePull and a pod that never starts.
    """
    accept = ", ".join([
        "application/vnd.oci.image.index.v1+json",
        "application/vnd.docker.distribution.manifest.list.v2+json",
        "application/vnd.docker.distribution.manifest.v2+json",
        "application/vnd.oci.image.manifest.v1+json",
    ])
    try:
        if image_repo.startswith("ghcr.io/"):
            path = image_repo[len("ghcr.io/"):]
            tok = json.loads(urllib.request.urlopen(
                f"https://ghcr.io/token?scope=repository:{path}:pull", timeout=15).read())["token"]
            url = f"https://ghcr.io/v2/{path}/manifests/{tag}"
            hdr = {"Authorization": f"Bearer {tok}", "Accept": accept}
        elif image_repo.startswith(("oci.", "http")):
            host = image_repo.split("/")[0]
            path = image_repo[len(host) + 1:]
            url = f"https://{host}/v2/{path}/manifests/{tag}"
            hdr = {"Accept": accept}
        else:  # docker hub (docker.io/x or bare owner/image)
            path = image_repo[len("docker.io/"):] if image_repo.startswith("docker.io/") else image_repo
            if "/" not in path:
                path = "library/" + path
            tok = json.loads(urllib.request.urlopen(
                f"https://auth.docker.io/token?service=registry.docker.io&scope=repository:{path}:pull",
                timeout=15).read())["token"]
            url = f"https://registry-1.docker.io/v2/{path}/manifests/{tag}"
            hdr = {"Authorization": f"Bearer {tok}", "Accept": accept}
        urllib.request.urlopen(urllib.request.Request(url, method="GET", headers=hdr), timeout=15)
        return True
    except urllib.error.HTTPError as e:
        return False if e.code in (404, 401) else None
    except Exception:
        return None


# ── Chart manipulation ───────────────────────────────────────────────────────

def get_current_version_info(app_path):
    """Find the latest chart version folder and read its appVersion."""
    app_dir = REPO_ROOT / app_path
    if not app_dir.exists():
        return None, None, None

    versions = []
    for item in app_dir.iterdir():
        if item.is_dir() and (item / "Chart.yaml").exists():
            try:
                parts = tuple(int(x) for x in item.name.split("."))
                versions.append((parts, item.name))
            except ValueError:
                continue

    if not versions:
        return None, None, None

    versions.sort(reverse=True)
    latest_version = versions[0][1]
    version_dir = app_dir / latest_version

    chart_text = (version_dir / "Chart.yaml").read_text()
    m = re.search(r"^appVersion:\s*(.+)$", chart_text, re.MULTILINE)
    app_version = m.group(1).strip().strip("'\"") if m else None

    return latest_version, app_version, version_dir


def increment_patch(version):
    """Increment the last segment of a dotted version string."""
    parts = version.split(".")
    parts[-1] = str(int(parts[-1]) + 1)
    return ".".join(parts)


def update_image_block(text, key, repository, tag):
    """Update an explicit top-level image block, preserving other YAML values."""
    pattern = rf"^{re.escape(key)}:[ \t]*\n(?:[ \t]+[^\n]*\n|[ \t]*\n)*"
    matches = list(re.finditer(pattern, text, re.MULTILINE))
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one image block: {key}")
    match = matches[0]
    block = match.group()
    for field, value in (("repository", repository), ("tag", tag)):
        block, count = re.subn(
            rf"^(  {field}:[ \t]*)[^\n]*$",
            lambda m: m.group(1) + json.dumps(value),
            block, flags=re.MULTILINE,
        )
        if count != 1:
            raise ValueError(f"Expected exactly one {key}.{field}")
    return text[:match.start()] + block + text[match.end():]


# ── Main update logic ────────────────────────────────────────────────────────

def update_helm_dependency(app_config, chart_version, current_app_version, version_dir,
                           upstream_version, dry_run):
    """Update the bundled upstream chart as a unit, including its image tags."""
    name = app_config["name"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", upstream_version):
        raise ValueError(f"{name}: unexpected upstream chart version {upstream_version!r}")

    chart_text = (version_dir / "Chart.yaml").read_text()
    dependency_pattern = rf"(?m)(^  - name: {re.escape(name)}\n    version: )(\d+\.\d+\.\d+)$"
    dependency = re.search(dependency_pattern, chart_text)
    if dependency is None:
        raise ValueError(f"{name}: bundled Helm dependency missing from Chart.yaml")
    def version_key(version):
        return tuple(map(int, version.split(".")))

    if version_key(upstream_version) <= version_key(dependency[2]):
        log(f"{name}: up to date ({current_app_version}, upstream chart {dependency[2]})")
        return None, None

    new_chart_version = increment_patch(chart_version)
    # Stage outside the catalog's version directories until validation succeeds.
    with tempfile.TemporaryDirectory(prefix=f"{name}-update-", dir=None if dry_run else version_dir.parent) as temp:
        staging = Path(temp)
        subprocess.run(
            ["helm", "pull", name, "--repo", app_config["helm_repository"],
             "--version", upstream_version, "--destination", str(staging)],
            check=True, timeout=90,
        )
        package = staging / f"{name}-{upstream_version}.tgz"
        metadata = subprocess.run(
            ["helm", "show", "chart", str(package)],
            check=True, capture_output=True, text=True, timeout=30,
        ).stdout
        app_match = re.search(r'^appVersion:\s*["\']?(\d+\.\d+\.\d+)["\']?$', metadata, re.MULTILINE)
        if not app_match:
            raise ValueError(f"{name}: unexpected appVersion in upstream Helm chart")
        app_version = app_match[1]
        if version_key(app_version) < version_key(current_app_version):
            raise ValueError(f"{name}: refusing application downgrade to {app_version}")

        draft = staging / new_chart_version
        shutil.copytree(version_dir, draft)
        (draft / "charts" / f"{name}-{dependency[2]}.tgz").unlink()
        shutil.move(package, draft / "charts" / package.name)
        chart_text = re.sub(dependency_pattern, lambda match: match[1] + upstream_version, chart_text)
        chart_text = re.sub(r"(?m)^version: .*$", f"version: {new_chart_version}", chart_text)
        chart_text = re.sub(r"(?m)^appVersion: .*$", f'appVersion: "{app_version}"', chart_text)
        (draft / "Chart.yaml").write_text(chart_text)

        rendered = subprocess.run(
            ["helm", "template", name, str(draft), "--namespace", f"ix-{name}",
             "--kube-version", "1.29.0",
             "--set", "harbor.externalURL=https://harbor.example.invalid",
             "--set-string", "harbor.harborAdminPassword=validation-only-admin",
             "--set-string", "harbor.secretKey=XxYyZz1234567890",
             "--set-string", "harbor.database.internal.password=validation-only-db",
             "--set-string", "harbor.registry.credentials.password=validation-only-registry"],
            check=True, capture_output=True, text=True, timeout=60,
        ).stdout
        images = set(re.findall(r"""(?m)^\s+image: *["']?([^ "'\n]+)["']? *$""", rendered))
        if not images:
            raise ValueError(f"{name}: upstream chart rendered no container images")
        for image in sorted(images):
            repository, tag = image.rsplit(":", 1)
            if image_exists(repository, tag) is not True:
                log(f"{name}: cannot confirm image {image}; skipping", "WARN")
                return None, None

        if not dry_run:
            draft.rename(version_dir.parent / new_chart_version)
        log(f"{name}: upstream chart {upstream_version}, application {app_version}")
        return name, app_version


def update_app(app_config, dry_run=False):
    """
    Check and update a single app.
    Returns (app_name, new_app_version) if updated, or (None, None).
    """
    name = app_config["name"]
    path = app_config["path"]

    chart_version, current_app_version, version_dir = get_current_version_info(path)
    if not chart_version:
        log(f"{name}: could not find current version", "WARN")
        return None, None

    latest_version = get_latest_version(app_config)
    if not latest_version:
        log(f"{name}: could not determine latest upstream version", "WARN")
        return None, None

    if "helm_repository" in app_config:
        return update_helm_dependency(app_config, chart_version, current_app_version,
                                      version_dir, latest_version, dry_run)

    refresh_digest = app_config.get("refresh_digest", False)
    if latest_version == current_app_version and not refresh_digest:
        log(f"{name}: up to date ({current_app_version})")
        return None, None

    def _num(v):
        return [int(x) for x in re.findall(r"\d+", str(v))]
    if _num(latest_version) < _num(current_app_version):
        log(f"{name}: upstream {latest_version} is older than current {current_app_version}; not downgrading", "WARN")
        return None, None

    if latest_version != current_app_version:
        log(f"{name}: {current_app_version} -> {latest_version}")

    images = [{"key": "image", **app_config}] + app_config.get("additional_images", [])
    # Require positive registry confirmation for all variants of multi-image apps
    # and for apps that opt into strict checks.
    require_confirmation = len(images) > 1 or app_config.get("require_image_confirmation", False)
    image_tags = []
    for image in images:
        version = latest_version
        if image["key"] != "image" and "version_source" in image:
            version = get_latest_version(image)
        if not version:
            log(f"{name}: could not determine version for {image['image_repo']}; skipping", "WARN")
            return None, None
        tag = image.get("tag_format", "{version}").format(version=version)
        image_tags.append((image, tag))
        exists = image_exists(image["image_repo"], tag)
        if exists is False or (require_confirmation and exists is not True):
            log(f"{name}: image {image['image_repo']}:{tag} unavailable or lookup failed; skipping", "WARN")
            return None, None

    original_ix = (version_dir / "ix_values.yaml").read_text()
    ix_text = original_ix
    for image, tag in image_tags:
        digest = None
        if refresh_digest or (not dry_run and not image.get("skip_digest", False)):
            log(f"{name}: fetching digest for {image['image_repo']}:{tag}...")
            digest = get_image_digest(image["image_repo"], tag)
            if refresh_digest and not re.fullmatch(r"sha256:[0-9a-f]{64}", digest or ""):
                log(f"{name}: could not verify digest for {tag}; skipping", "WARN")
                return None, None
            if not digest:
                log(f"{name}: no digest found, using tag only", "WARN")
        value = f"{tag}@{digest}" if digest else tag
        if require_confirmation:
            ix_text = update_image_block(ix_text, image["key"], image["image_repo"], value)
        else:
            # Preserve the existing single-image updater behavior.
            ix_text = re.sub(
                r"^(\s*tag:\s*)[^\n]*$",
                lambda m: m.group(1) + json.dumps(value),
                ix_text, count=1, flags=re.MULTILINE,
            )

    if refresh_digest and latest_version == current_app_version:
        if ix_text == original_ix:
            log(f"{name}: up to date ({current_app_version}, image digest unchanged)")
            return None, None
        log(f"{name}: refreshed image digest for {current_app_version}")

    if dry_run:
        return name, latest_version

    # Create new chart version folder
    new_chart_version = increment_patch(chart_version)
    app_dir = REPO_ROOT / path
    new_version_dir = app_dir / new_chart_version
    shutil.copytree(version_dir, new_version_dir)

    # Update Chart.yaml
    chart_file = new_version_dir / "Chart.yaml"
    chart_text = chart_file.read_text()
    chart_text = re.sub(
        r"^(appVersion:\s*).*$", rf'\g<1>"{latest_version}"',  # quoted: date-like versions (homebridge) must stay strings
        chart_text, count=1, flags=re.MULTILINE,
    )
    chart_text = re.sub(
        r"^(version:\s*).*$", rf"\g<1>{new_chart_version}",
        chart_text, count=1, flags=re.MULTILINE,
    )
    chart_file.write_text(chart_text)

    (new_version_dir / "ix_values.yaml").write_text(ix_text)

    log(f"{name}: created chart {new_chart_version} (appVersion={latest_version})")
    return name, latest_version


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Auto-update TrueCharts apps to latest upstream versions")
    parser.add_argument("--dry-run", action="store_true", help="Check for updates without making changes")
    parser.add_argument("--apps", nargs="*", help="Specific app names to check (default: all)")
    args = parser.parse_args()

    from update_rag_extras import APPS as OWNED_RAG_APPS, update_owned_rag

    apps_to_check = APPS
    check_owned_rag = not args.apps or any(name in OWNED_RAG_APPS for name in args.apps)
    if args.apps:
        apps_to_check = [a for a in APPS if a["name"] in args.apps]
        if not apps_to_check and not check_owned_rag:
            available = [a["name"] for a in APPS] + list(OWNED_RAG_APPS)
            log(f"No matching apps found. Available: {', '.join(available)}", "ERROR")
            sys.exit(1)

    log(f"Checking {len(apps_to_check) + (len(OWNED_RAG_APPS) if check_owned_rag else 0)} app(s) for updates...")
    updated = []
    updated_paths = []

    for app in apps_to_check:
        try:
            name, version = update_app(app, dry_run=args.dry_run)
            if name:
                updated.append((name, version))
                updated_paths.append(app["path"])
        except Exception as e:
            log(f"{app['name']}: unexpected error - {e}", "ERROR")

    if check_owned_rag:
        try:
            for name, version in update_owned_rag(REPO_ROOT, args.dry_run, github_api, get_image_digest):
                updated.append((name, version))
                updated_paths.append(f"stable/{name}")
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            log(f"Charts-Extras: {error}", "WARN")

    # Run build_app_versions.py and build_catalog.py for updated apps
    if updated_paths and not args.dry_run:
        log(f"Updating app_versions.json for {len(updated_paths)} app(s)...")
        try:
            subprocess.run(
                [sys.executable, str(REPO_ROOT / "build_app_versions.py")] + updated_paths,
                cwd=REPO_ROOT, check=True,
            )
        except subprocess.CalledProcessError as e:
            log(f"build_app_versions.py failed: {e}", "ERROR")

        log("Updating catalog.json...")
        try:
            subprocess.run(
                [sys.executable, str(REPO_ROOT / "build_catalog.py")],
                cwd=REPO_ROOT, check=True,
            )
        except subprocess.CalledProcessError as e:
            log(f"build_catalog.py failed: {e}", "ERROR")

    # Summary
    print()
    if updated:
        action = "would update" if args.dry_run else "updated"
        summary_parts = [f"{name.capitalize()} {ver}" for name, ver in updated]
        log(f"{'DRY RUN: ' if args.dry_run else ''}{action.capitalize()} {len(updated)} app(s): {', '.join(summary_parts)}")
    else:
        log("All apps are up to date. No changes needed.")


if __name__ == "__main__":
    main()
