# Rundeck Community

Install `rundeck` from the `stable` train on TrueNAS SCALE 24.04 and choose
a long random **Admin password**. Open **Web Portal** from Installed Apps and sign in as `admin`.

Leave **External URL** blank for direct IPv4 access over HTTP. Rundeck uses
the node IP reported by Kubernetes and the service port you configured
(`4440` by default). If your NAS uses another interface, an IPv6 address, or
a reverse proxy, enter the full URL you use in the browser. For an HTTPS
reverse proxy, enable **Behind a reverse proxy**.

This chart runs one instance with an embedded H2 database for small or
test deployments. The database, projects, and execution logs have separate persistent
volumes. Back up the data before upgrading. The app executes jobs with
the permissions of the container user, so restrict access to the UI.

The daily updater follows stable numbered images from
[the official Docker Hub repository](https://hub.docker.com/r/rundeck/rundeck/tags)
within the 6.x series. It verifies the image and pins its digest.
