# GitLab Community Edition

Install **GitLab** from the `stable` train. Set **External URL** to the address
used by your browser and reachable from runners, for example
`http://192.168.10.10:18080`. The default web port is `18080` and the Git SSH
port is `2224`. For HTTPS, put the HTTP service behind a TLS reverse proxy and
use its public HTTPS URL. Allow time for the initial setup.

Open **Web Portal** in Installed Apps and sign in as `root` using the password in `/etc/gitlab/initial_root_password` in
the GitLab container. Change it after signing in. GitLab removes the initial
password file after the first 24 hours on a subsequent reconfigure.

## Use additional networks and custom ports

In **Networking → Add External Interfaces**, add each NAS interface, then
select DHCP or Static IP. For example, add `enp7s0` with `192.168.10.138/32`
and `br123` with `10.10.10.138/32`. Add routes if your networks require them.
TrueNAS supplies the network definitions and attaches both interfaces to the
GitLab server. Each address must be available on its network.

In **Networking → Port forwarding**, use **HTTP port on the NAS** `33080` and
**Git SSH port on the NAS** `33022` to forward TCP to port 80 and 22 in the
GitLab container. These published ports are accessed on the NAS address.
Direct access through an additional interface IP uses ports 80 and 22.
Set **External URL** to the address that clients and runners can reach. If
you use an additional interface for direct SSH, set **SSH port shown in clone
URLs** to 22. Otherwise, leave it at 0 to advertise the NAS SSH port.

## Reuse existing GitLab folders

In **Storage → Existing folders on the NAS**, choose the NAS folders for the volumes you
want to reuse. Leave any field blank to use a PVC for that volume.

| Field | Example NAS directory | Container path |
| --- | --- | --- |
| Configuration Host Path | `/mnt/SSD/NAS-DEV/gitlab/config` | `/etc/gitlab` |
| Data Host Path | `/mnt/SSD/NAS-DEV/gitlab/data` | `/var/opt/gitlab` |
| Logs Host Path | `/mnt/SSD/NAS-DEV/gitlab/logs` | `/var/log/gitlab` |

For a migration, keep configuration and data together to preserve GitLab
secrets. Check the previous edition and version against the [GitLab upgrade
path](https://docs.gitlab.com/update/upgrade_paths/), back up the existing
installation, and stop it before starting this chart on those directories.
The chart mounts the directories in place and does not copy files between a
PVC and a Host Path. The selected directories must already exist and be
writable by GitLab.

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
