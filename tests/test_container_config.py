import re
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


class ContainerConfigTests(unittest.TestCase):
    def setUp(self):
        self.compose = yaml.safe_load((ROOT / "compose.yaml").read_text())
        self.service = self.compose["services"]["wizard-api"]
        self.dockerfile = (ROOT / "Dockerfile").read_text()

    def test_external_network_only_no_public_ports(self):
        self.assertEqual(set(self.compose["services"]), {"wizard-api"})
        self.assertEqual(self.service["networks"], ["wizard-net"])
        self.assertEqual(self.compose["networks"],
                         {"wizard-net": {"name": "wizard-net", "external": True}})
        self.assertNotIn("ports", self.service)
        self.assertNotIn("network_mode", self.service)
        self.assertEqual(self.service["expose"], ["8000"])

    def test_runtime_hardening(self):
        self.assertEqual(self.service["user"], "10001:10001")
        self.assertIn("USER 10001:10001", self.dockerfile)
        self.assertTrue(self.service["read_only"])
        self.assertTrue(self.service["init"])
        self.assertEqual(self.service["cap_drop"], ["ALL"])
        self.assertIn("no-new-privileges:true", self.service["security_opt"])
        self.assertNotIn("privileged", self.service)
        self.assertEqual(self.service["restart"], "no")

    def test_external_mounts_read_only(self):
        mounts = {mount["target"]: mount for mount in self.service["volumes"]}
        self.assertEqual(set(mounts), {"/run/secrets", "/run/config"})
        for target, variable in (("/run/secrets", "WIZARD_SECRETS_DIR"),
                                 ("/run/config", "WIZARD_CONFIG_DIR")):
            mount = mounts[target]
            self.assertEqual(mount["type"], "bind")
            self.assertTrue(mount["read_only"])
            self.assertFalse(mount["bind"]["create_host_path"])
            self.assertTrue(mount["source"].startswith("${" + variable + ":?"))
        self.assertNotIn("environment", self.service)
        self.assertNotIn("env_file", self.service)

    def test_pins(self):
        self.assertRegex(self.dockerfile, r"(?m)^FROM python:3\.12\.16-slim-trixie@sha256:[0-9a-f]{64}$")
        self.assertIn("s3270=4.3ga10-5", self.dockerfile)
        self.assertIn("3270-common=4.3ga10-5", self.dockerfile)
        snapshots = re.findall(r"https://snapshot\.debian\.org/archive/[^/]+/(\d{8}T\d{6}Z)/", self.dockerfile)
        self.assertEqual(snapshots, ["20261216T000000Z"] * 3)
        for line in (ROOT / "requirements.txt").read_text().splitlines():
            if line and not line.startswith("#"):
                self.assertRegex(line, r"^[\w-]+==[\d.]+$")
        self.assertIn("--no-deps", self.dockerfile)
        self.assertIn("pip check", self.dockerfile)

    def test_build_context_allowlist(self):
        entries = [line for line in (ROOT / ".dockerignore").read_text().splitlines()
                   if line and not line.startswith("#")]
        self.assertEqual(entries, ["**", "!Dockerfile", "!requirements.txt", "!app/", "app/**",
                                  "!app/__init__.py", "!app/main.py", "!app/healthcheck.py"])
        self.assertNotIn("COPY . .", self.dockerfile)
        self.assertIn("COPY app/__init__.py app/main.py app/healthcheck.py ./app/", self.dockerfile)

    def test_healthcheck_and_single_worker(self):
        self.assertIn('CMD ["python", "-m", "app.healthcheck"]', self.dockerfile)
        self.assertIn('"--workers", "1"', self.dockerfile)
        self.assertIn('"--no-access-log"', self.dockerfile)


if __name__ == "__main__":
    unittest.main()
