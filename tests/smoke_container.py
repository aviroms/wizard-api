"""Run inside the disposable offline test container, never in production."""
from importlib.metadata import version as package_version
import http.client
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

from app.healthcheck import main as healthcheck


class ContainerSmokeTests(unittest.TestCase):
    def test_runtime_versions(self):
        self.assertEqual(sys.version_info[:3], (3, 12, 16))
        self.assertEqual(package_version("fastapi"), "0.141.1")
        self.assertEqual(package_version("uvicorn"), "0.52.1")
        self.assertIsNotNone(shutil.which("s3270"))
        self.assertIsNotNone(shutil.which("openssl"))
        version = subprocess.check_output(
            ["dpkg-query", "-W", "-f=${Version}", "s3270"], text=True
        )
        self.assertEqual(version, "4.3ga10-5")
        subprocess.run([sys.executable, "-m", "pip", "check"], check=True, timeout=15)

    def test_non_root_and_read_only_mounts(self):
        self.assertEqual((os.getuid(), os.getgid()), (10001, 10001))
        for directory in ("/run/secrets", "/run/config"):
            with self.subTest(directory=directory):
                self.assertTrue((Path(directory) / "fixture.txt").is_file())
                self.assertEqual((Path(directory) / "fixture.txt").read_text().strip(),
                                 "synthetic")
                with self.assertRaises(OSError):
                    (Path(directory) / "must-not-write").touch()
        with self.assertRaises(OSError):
            Path("/app/must-not-write").touch()

    def test_health_over_http(self):
        self.assertEqual(healthcheck(), 0)
        connection = http.client.HTTPConnection("127.0.0.1", 8000, timeout=3)
        try:
            for method, path, status in (
                ("GET", "/health", 200), ("POST", "/health", 405),
                ("GET", "/docs", 404), ("GET", "/openapi.json", 404),
                ("POST", "/terminal", 404),
            ):
                with self.subTest(method=method, path=path):
                    connection.request(method, path)
                    response = connection.getresponse()
                    self.assertEqual(response.status, status)
                    body = response.read()
                    if status == 200:
                        self.assertEqual(json.loads(body), {"status": "ok"})
        finally:
            connection.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
