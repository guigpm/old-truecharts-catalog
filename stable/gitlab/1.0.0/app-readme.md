# GitLab Community Edition

Install **GitLab** from the `stable` train. Set **External URL** to the address
used by your browser and reachable from runners, for example
`http://192.168.10.10:18080`. The default web port is `18080` and the Git SSH
port is `2224`. For HTTPS, put the HTTP service behind a TLS reverse proxy and
use its public HTTPS URL. Allow time for the initial setup.

Sign in as `root` using the password in `/etc/gitlab/initial_root_password` in
the GitLab container. Change it after signing in. GitLab removes the initial
password file after the first 24 hours on a subsequent reconfigure.

## Enable GitLab Runners

1. Install GitLab with **Runner count** set to `0`.
2. In GitLab, create a project, group or instance runner and copy its
   `glrt-` authentication token. Configure tags or allow untagged jobs as needed.
3. Edit the TrueNAS app, paste the token and set **Runner count** to the number
   of replicas you want. Each replica uses the same runner registration but
   has its own manager identity and runs one job at a time.

Each manager uses a dedicated privileged DinD sidecar, with no host Docker
socket and no network listener for Docker. Jobs use the sidecar's Unix socket
and a Docker CLI image by default. A Docker job can run `docker build` directly.
Use these runners only for trusted projects and contributors. Jobs that can
access the socket control a privileged Docker daemon. Docker images and cache
inside the sidecar are temporary. The manager identity persists in its PVC.

## Updates and data

The updater follows patches in GitLab CE 19.7.x with a matching GitLab Runner
release. The Docker DinD image follows patches in 29.10.x. Before changing the
GitLab minor version, review the required upgrade stops and back up the GitLab
data and secrets. See the [GitLab upgrade path](https://docs.gitlab.com/update/upgrade_paths/).
