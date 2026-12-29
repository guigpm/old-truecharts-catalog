"""On-demand checks against Ollama and Qdrant. Use only disposable test data."""
import json
import os
import socket
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener
from uuid import uuid4


OLLAMA = os.getenv("OLLAMA_URL", "http://ollama-rag.ix-ollama-rag.svc.cluster.local:11434")
QDRANT = os.getenv("QDRANT_URL", "http://qdrant.ix-qdrant.svc.cluster.local:6333")
MODELS = os.getenv("REQUIRED_MODELS", "qwen3:8b,qwen2.5-coder:7b")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, url):
        return None


OPENER = build_opener(ProxyHandler({}), NoRedirect())


def check(ok, label):
    if not ok:
        raise RuntimeError(label)
    print(f"OK {label}", flush=True)


def request(base, path, method="GET", data=None, key=None, expected=(200,)):
    headers = {"Content-Type": "application/json"}
    if key is not None:
        headers["api-key"] = key
    body = None if data is None else json.dumps(data).encode()
    try:
        with OPENER.open(Request(base.rstrip("/") + path, body, headers, method=method), timeout=90) as response:
            status, payload = response.status, response.read()
    except HTTPError as error:
        status, payload = error.code, b""
    if status not in expected:
        raise RuntimeError(f"{method} {path}: HTTP {status}, expected {expected}")
    return json.loads(payload) if payload else None


def embedding(text):
    result = request(OLLAMA, "/api/embed", "POST", {"model": "bge-m3", "input": text})
    vector = result["embeddings"][0]
    check(len(vector) == 1024, "BGE-M3 returned 1024 dimensions")
    return vector


def main():
    admin = os.environ["QDRANT_API_KEY"]
    reader = os.environ["QDRANT_READ_ONLY_API_KEY"]
    check(bool(admin and reader and admin != reader), "distinct Qdrant credentials configured")
    for name, endpoint in (("Ollama", OLLAMA), ("Qdrant", QDRANT)):
        parsed = urlsplit(endpoint)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username:
            raise RuntimeError(f"{name}: invalid internal URL")
        check(socket.getaddrinfo(parsed.hostname, parsed.port), f"{name} DNS resolves")

    installed = {item["id"] for item in request(OLLAMA, "/v1/models")["data"]}
    for model in filter(None, (name.strip() for name in MODELS.split(","))):
        check(model in installed or f"{model}:latest" in installed, f"Ollama model present: {model}")

    request(QDRANT, "/collections", expected=(401, 403))
    request(QDRANT, "/collections", key=reader)
    check(True, "Qdrant rejects unauthenticated requests and accepts the reader")

    relevant = embedding("The Saturn observatory uses a blue telescope to study planets.")
    unrelated = embedding("A baker prepares sourdough bread in a kitchen.")
    query = embedding("Which telescope does the observatory use to study planets?")
    path = f"/collections/rag_diagnostic_{uuid4().hex}"
    definition = {"vectors": {"size": 1024, "distance": "Cosine"}}
    request(QDRANT, path, "PUT", definition, admin)
    try:
        points = [{"id": 1, "vector": relevant, "payload": {"source": "test-astronomy"}},
                  {"id": 2, "vector": unrelated, "payload": {"source": "test-baking"}}]
        request(QDRANT, path + "/points?wait=true", "PUT", {"points": points}, reader, (403,))
        request(QDRANT, path + "/points?wait=true", "PUT", {"points": points}, admin)
        check(True, "writer can insert points and reader cannot write")
        response = request(QDRANT, path + "/points/query", "POST",
                           {"query": query, "limit": 1, "with_payload": True}, reader)
        check(response["result"]["points"][0]["payload"]["source"] == "test-astronomy",
              "semantic retrieval returned the expected test source")
    finally:
        request(QDRANT, path, "DELETE", key=admin)
        print("OK isolated test collection removed", flush=True)


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, ValueError, KeyError, IndexError) as error:
        # Do not print connection details or upstream response bodies.
        message = str(error) if isinstance(error, RuntimeError) else type(error).__name__
        raise SystemExit(f"FAIL {message}") from None
