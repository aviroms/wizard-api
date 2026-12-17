import http.client
import unittest
from unittest.mock import patch

import httpx

from app.healthcheck import main as healthcheck
from app.main import app


class HealthTests(unittest.IsolatedAsyncioTestCase):
    async def test_health_is_local_without_credentials(self):
        with (
            patch("socket.getaddrinfo", side_effect=AssertionError("DNS not allowed")),
            patch("socket.socket.connect", side_effect=AssertionError("TCP not allowed")),
            patch("subprocess.Popen", side_effect=AssertionError("Process not allowed")),
        ):
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                         base_url="http://local.invalid") as client:
                response = await client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    async def test_no_other_routes(self):
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://local.invalid") as client:
            for path in ("/", "/docs", "/redoc", "/openapi.json", "/terminal", "/command"):
                with self.subTest(path=path):
                    self.assertEqual((await client.get(path)).status_code, 404)
                    self.assertEqual((await client.post(path)).status_code, 404)
            self.assertEqual((await client.post("/health")).status_code, 405)

    def test_route_allowlist(self):
        self.assertEqual([(route.path, route.methods) for route in app.routes],
                         [("/health", {"GET"})])


class HealthcheckTests(unittest.TestCase):
    @patch("app.healthcheck.http.client.HTTPConnection")
    def test_success_only_for_expected_response(self, connection):
        response = connection.return_value.getresponse.return_value
        for status, body, expected in (
            (200, b'{"status":"ok"}', 0),
            (503, b'{"status":"ok"}', 1),
            (200, b'{"status":"not-ok"}', 1),
            (200, b'invalid json', 1),
        ):
            with self.subTest(status=status, body=body):
                response.status = status
                response.read.return_value = body
                self.assertEqual(healthcheck(), expected)
        connection.assert_called_with("127.0.0.1", 8000, timeout=2)

    @patch("app.healthcheck.http.client.HTTPConnection")
    def test_connection_error(self, connection):
        for error in (OSError("unavailable"), http.client.HTTPException("invalid")):
            connection.return_value.request.side_effect = error
            self.assertEqual(healthcheck(), 1)
        self.assertEqual(connection.return_value.close.call_count, 2)


if __name__ == "__main__":
    unittest.main()
