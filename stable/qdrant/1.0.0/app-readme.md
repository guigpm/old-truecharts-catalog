# Qdrant

Install `qdrant` from the `stable` train. The REST API and web dashboard are
published on port **6333** and gRPC on port **6334** by default. Open
**Web Portal** from Installed Apps to reach the dashboard at `/dashboard`.

Set a long random **API key** when other machines can reach the service.
Clients send it in the `api-key` header. A separate **Read-only API key** can
be used for queries without granting write access. Qdrant expects API keys
over TLS on untrusted networks, so terminate HTTPS in a reverse proxy in front
of the service.

Collections are stored in the **Collections** volume mounted at
`/qdrant/storage`. Snapshots use a separate persistent volume at
`/qdrant/snapshots`. The chart runs one Qdrant instance and disables telemetry
by default.

The daily updater follows stable **1.x** releases from
[GitHub](https://github.com/qdrant/qdrant/releases) and the official
`docker.io/qdrant/qdrant` image. It verifies the image and pins its digest.
