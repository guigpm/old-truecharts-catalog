# Harbor

Harbor is a container and OCI artifact registry. This chart uses the official
Harbor Helm package and provisions PostgreSQL and Valkey for a single-node
TrueNAS SCALE 24.04 installation.

Set the external URL clients will use, the initial admin password, an encryption
key, and separate passwords for the internal database and registry. Keep these
values across upgrades. Sign in as `admin`. The default HTTP NodePort is
`30080`. For HTTPS, terminate TLS at a reverse proxy and use its HTTPS URL
as the external URL. Use plain HTTP only on a trusted test network.

Leave **Registry Host Path** empty to use a PVC. To store images on the NAS,
create a dedicated dataset or directory such as `/mnt/tank/harbor/images`,
grant the registry process (UID 10000, filesystem group 10000) write access, and
enter its path in the form. The chart uses the existing directory and does not
change ownership. Keep the same storage mode and path across upgrades.
The Host Path holds image blobs. Database and other state use separate PVCs.
The size field does not set a ZFS quota for a Host Path.
