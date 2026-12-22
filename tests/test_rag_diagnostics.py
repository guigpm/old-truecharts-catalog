import os
import unittest
from unittest.mock import patch

from diagnostics import rag_check


class RagDiagnosticsTest(unittest.TestCase):
    def run_diagnostic(self, fail_query=False):
        operations = []

        def request(base, path, method="GET", data=None, key=None, expected=(200,)):
            operations.append((path, method, key, expected))
            if path == "/v1/models":
                return {"data": [{"id": "qwen3:8b"}, {"id": "qwen2.5-coder:7b"}]}
            if path == "/api/embed":
                return {"embeddings": [[0.0] * 1024]}
            if path.endswith("/points/query"):
                source = "wrong" if fail_query else "test-astronomy"
                return {"result": {"points": [{"payload": {"source": source}}]}}

        with patch.dict(os.environ, QDRANT_API_KEY="writer", QDRANT_READ_ONLY_API_KEY="reader"), \
             patch.object(rag_check.socket, "getaddrinfo", return_value=[True]), \
             patch.object(rag_check, "request", side_effect=request), \
             patch("builtins.print"):
            if fail_query:
                with self.assertRaisesRegex(RuntimeError, "semantic retrieval"):
                    rag_check.main()
            else:
                rag_check.main()
        return operations

    def test_diagnostic_checks_roles_and_removes_only_its_collection(self):
        operations = self.run_diagnostic()
        self.assertIn(("/collections", "GET", None, (401, 403)), operations)
        collection, method, key, _ = operations[-1]
        self.assertRegex(collection, "^/collections/rag_diagnostic_[0-9a-f]{32}$")
        self.assertEqual((method, key), ("DELETE", "writer"))
        self.assertIn((collection + "/points?wait=true", "PUT", "reader", (403,)), operations)
        self.assertIn((collection + "/points?wait=true", "PUT", "writer", (200,)), operations)

    def test_failed_retrieval_still_cleans_up(self):
        self.assertEqual(self.run_diagnostic(fail_query=True)[-1][1:3], ("DELETE", "writer"))
