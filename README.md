# TrueCharts Archive

[![Daily App Updates](https://github.com/guigpm/old-truecharts-catalog/actions/workflows/weekly-update.yaml/badge.svg)](https://github.com/guigpm/old-truecharts-catalog/actions/workflows/weekly-update.yaml)

A maintained fork of the [TrueCharts](https://github.com/truecharts/charts) Helm chart catalog for TrueNAS SCALE (23.10 / 24.04).

## Background

TrueCharts was a community-maintained catalog of Helm charts for TrueNAS SCALE's Kubernetes-based app system. When iX-Systems announced the move from Kubernetes to Docker in SCALE 25.10, TrueCharts deprecated their catalog — leaving users on SCALE 23.10/24.04 with no way to update their apps.

[v3DJG6GL](https://github.com/v3DJG6GL) forked the archive and manually maintained updates for over a year. This repo is a fork of that fork, now with **fully automated daily updates** via GitHub Actions.

## How it works

A daily GitHub Actions cron job ([`update_apps.py`](update_apps.py)):

1. Checks upstream GitHub releases / container registries for new versions
2. Creates new chart version folders with updated `Chart.yaml` and `ix_values.yaml` (digest-pinned images)
3. Rebuilds `app_versions.json` (per-app version index) and `catalog.json` (master TrueNAS catalog index)
4. Commits and pushes — your TrueNAS picks up the changes on catalog refresh

### Tracked apps

| App | Source |
|-----|--------|
| Qdrant (1.x) | docker.io/qdrant/qdrant |
| GitLab CE (19.7.x) | docker.io/gitlab/gitlab-ce, gitlab-runner and Docker DinD |
| Rundeck Community (6.x) | docker.io/rundeck/rundeck |
| Harbor | Official Harbor Helm chart from helm.goharbor.io |
| AdGuard Home (0.x) | docker.io/adguard/adguardhome |
| Cloudflare DDNS (3.x) | oci.trueforge.org/containerforge/cloudflareddns |
| Cloudflared | docker.io/cloudflare/cloudflared |
| Jellyfin (10.x) | ghcr.io/jellyfin/jellyfin |
| Navidrome | docker.io/deluan/navidrome |
| Immich (2.x) | ghcr.io/immich-app/immich-server + immich-machine-learning (CPU/CUDA/OpenVINO) |
| Immich 3 (separate app) | ghcr.io/immich-app/immich-server + immich-machine-learning (CPU/CUDA) |
| Plex | ghcr.io/home-operations/plex |
| Jackett | linuxserver/jackett |
| Syncthing | docker.io/syncthing/syncthing |
| Tautulli | ghcr.io/tautulli/tautulli |
| Tailscale | docker.io/tailscale/tailscale |
| Overseerr | ghcr.io/sct/overseerr |
| Bazarr | ghcr.io/home-operations/bazarr |
| Ombi | linuxserver/ombi |
| SABnzbd | ghcr.io/home-operations/sabnzbd |
| FlareSolverr | ghcr.io/flaresolverr/flaresolverr |
| Sonarr | linuxserver/sonarr |
| Seerr | seerr/seerr |
| Threadfin | fyb3roptik/threadfin |
| qBittorrent | oci.trueforge.org/containerforge/qbittorrent |

These four apps track stable releases and require image availability to be confirmed
before a new chart is generated. AdGuard Home stays on 0.x. Jellyfin stays on 10.x
pending review of the [database changes in Jellyfin 12](https://github.com/jellyfin/jellyfin/releases/tag/v12.0).

Radarr, Sonarr, Prowlarr, and Lidarr use `rolling` image tags and auto-update via container restart.

The catalog also contains **740+ other stable apps** from the original TrueCharts archive (not auto-updated).

### Harbor registry storage

Install `harbor` from the `stable` train. Set the registry's external URL and
credentials. The default HTTP NodePort is `30080`. Use a TLS reverse proxy for
HTTPS access.

In **Registry Host Path**, select a dedicated directory such as
`/mnt/tank/harbor/images`, with write access for UID/GID 10000. Leave the
field empty to use a PVC. The chosen path stores image blobs and separate
PVCs store PostgreSQL, Valkey, and other state. Keep the same path and
credentials across upgrades.

The daily workflow updates the bundled upstream chart as a unit, renders it,
and checks its container images before publishing a new catalog version.
The [Harbor app guide](stable/harbor/1.0.0/app-readme.md) describes the form.

## Setup

Add this repo as a catalog in TrueNAS SCALE:

1. Go to **Apps** > **Discover Apps** > **Manage Catalogs**
2. Delete your existing (deprecated) TrueCharts catalog if present
3. **Add Catalog** > **Continue**:
   - **Catalog Name:** `TrueCharts`
   - **Repository:** `https://github.com/guigpm/old-truecharts-catalog`
   - **Preferred Trains:** `stable, incubator, premium, system`
   - **Branch:** `main`

## Repository structure

```
├── stable/                  # 740+ production apps (plex, radarr, jackett, etc.)
├── incubator/               # Experimental apps
├── system/                  # System charts (cert-manager, prometheus, traefik)
├── premium/                 # Premium apps (authelia, nextcloud, vaultwarden)
├── catalog.json             # Master index — TrueNAS reads this to discover apps
├── update_apps.py           # Automated updater — checks upstream, creates new versions
├── build_catalog.py         # Rebuilds catalog.json from chart data on disk
├── build_app_versions.py    # Rebuilds per-app app_versions.json
├── cleanup_versions.py      # Prunes old chart versions (keeps 3 latest)
└── .github/workflows/
    ├── weekly-update.yaml   # Daily cron: runs update_apps.py
    └── build-catalog.yaml   # Rebuilds indexes on push
```

Each app follows this structure:
```
stable/{app-name}/
├── item.yaml              # Icon, categories
├── app_versions.json      # Version index (auto-generated)
└── {chart-version}/       # e.g., 18.3.8
    ├── Chart.yaml          # appVersion + chart version
    ├── ix_values.yaml      # Image repo, tag, config defaults
    ├── questions.yaml      # TrueNAS UI form
    ├── charts/common-23.0.10.tgz  # Shared dependency
    └── templates/
```

## Manual usage

```bash
# Check for updates without making changes
python3 update_apps.py --dry-run

# Update all tracked apps
python3 update_apps.py

# Update specific apps only
python3 update_apps.py --apps plex jackett

# Rebuild catalog.json from disk
python3 build_catalog.py

# Clean up old versions (keep 3 latest per app)
python3 cleanup_versions.py
```

## Adding more apps to auto-update

Edit the `APPS` list in [`update_apps.py`](update_apps.py). Each entry needs:

```python
{
    "name": "app-name",
    "path": "stable/app-name",
    "image_repo": "ghcr.io/org/image",
    "tag_format": "{version}",          # or "v{version}" if image tags have v prefix
    "version_source": "github_release", # or "github_tags" or "ghcr_tags"
    "github_repo": "org/repo",
}
```

## Credits

- [TrueCharts](https://truecharts.org) — original chart catalog
- [v3DJG6GL](https://github.com/v3DJG6GL/truecharts_archive) — maintained the fork for 1.5 years

### Immich 2 automatic updates

Immich tracks stable GitHub releases in the **2.x** series. The existing chart uses
pgvecto.rs; [Immich v3 removed support for it](https://immich.app/blog/v3-migration).
Migrate and validate the chart database configuration before changing `version_major`.

The updater checks all four images (server, CPU ML, CUDA ML, OpenVINO ML) before
creating a chart version, updates their tags together, and resolves each digest
separately. If any image is missing or its availability cannot be confirmed, the
update is skipped. Templates and bundled dependencies are preserved.

```bash
python3 update_apps.py --dry-run --apps immich
python3 update_apps.py --apps immich
```

The existing daily workflow includes Immich automatically once these changes reach
the default branch. This updates the catalog; installing the update on TrueNAS is
a separate step.

### Install Immich 3 alongside Immich 2

Install `immich-v3` from the `stable` train as a separate app. On TrueNAS
SCALE 24.04, enable the `system` train and make sure `prometheus-operator`
and `cloudnative-pg` are running. Use new PVCs or dedicated host paths,
keep PostgreSQL 16 in standalone mode, and set a unique database password.
The chart provisions a fresh VectorChord database and exposes the web UI
on port **10324** by default. Choose CPU for the first install. CUDA is
also available.

The daily workflow tracks stable 3.x releases for this chart. To preview updates:

```bash
python3 update_apps.py --dry-run --apps immich-v3
```

For existing data, plan a separate migration before reusing any v2 storage or
restoring its database. See the [Immich v3 migration guide](https://immich.app/blog/v3-migration).

### Qdrant vector database

Install `qdrant` from the `stable` train. The REST API and web dashboard use
port **6333** and gRPC uses port **6334** by default; **Web Portal** opens
`/dashboard`. Set an optional API key and read-only API key in the form, and
terminate HTTPS in a reverse proxy before exposing the API keys on untrusted
networks. Collections and snapshots use separate PVCs, and telemetry is
disabled by default.

The daily workflow tracks stable 1.x releases and the official
`docker.io/qdrant/qdrant` image, confirms the image exists, and pins its
digest. To preview updates:

```bash
python3 update_apps.py --dry-run --apps qdrant
```
