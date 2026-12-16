# Rundeck Community

Install `rundeck` from the `stable` train on TrueNAS SCALE 24.04. Set **External
URL** to the address used by your browser, such as
`http://192.168.1.10:4440`, and choose a long random **Admin password**.
Sign in as `admin`. For an HTTPS reverse proxy, enter its public URL and
enable **Behind a reverse proxy**.

This chart runs one instance with an embedded H2 database for small or
test deployments. The database, projects, and execution logs have separate persistent
volumes. Back up the data before upgrading. The app executes jobs with
the permissions of the container user, so restrict access to the UI.

The daily updater follows stable numbered images from
[the official Docker Hub repository](https://hub.docker.com/r/rundeck/rundeck/tags)
within the 6.x series. It verifies the image and pins its digest.
