"""Extra HTTPS roots on macOS: only System-keychain certificates with admin "trust" settings are added."""
import hashlib
import plistlib
import ssl
import subprocess
import unittest
from pathlib import Path
from unittest import mock

import tests.support  # noqa: F401
from cpjudge.infra.remote import tls


def sample_certs(n):
    ders = ssl.create_default_context(cafile=ssl.get_default_verify_paths().cafile).get_ca_certs(binary_form=True)
    if len(ders) < n:
        raise unittest.SkipTest("no CA bundle to borrow sample certificates from")
    return [ssl.DER_cert_to_PEM_cert(d) for d in ders[:n]]


class TlsTest(unittest.TestCase):
    def test_trust_settings(self):
        self.assertTrue(tls.is_trusted({}))
        self.assertTrue(tls.is_trusted({"trustSettings": [{"kSecTrustSettingsResult": 1}]}))
        self.assertFalse(tls.is_trusted({"trustSettings": [{"kSecTrustSettingsResult": 3}]}))
        self.assertFalse(tls.is_trusted({"trustSettings": [{"kSecTrustSettingsResult": 4}]}))

    def test_only_admin_trusted_keychain_certs(self):
        always, denied, unlisted = sample_certs(3)
        sha = lambda pem: hashlib.sha1(ssl.PEM_cert_to_DER_cert(pem)).hexdigest().upper()  # noqa: E731
        trust = {"trustList": {sha(always): {}, sha(denied): {"trustSettings": [{"kSecTrustSettingsResult": 3}]}}}

        def fake_run(cmd):
            if cmd[1] == "trust-settings-export":
                Path(cmd[-1]).write_bytes(plistlib.dumps(trust))
                return subprocess.CompletedProcess(cmd, 0, "", "")
            return subprocess.CompletedProcess(cmd, 0, always + denied + unlisted, "")

        with mock.patch.object(tls.platform, "system", return_value="Darwin"), \
                mock.patch.object(tls.shutil, "which", return_value="/usr/bin/security"), \
                mock.patch.object(tls, "_run", side_effect=fake_run):
            self.assertEqual([c.strip() for c in tls.admin_trusted_certs()], [always.strip()])

    def test_nothing_added_off_macos(self):
        with mock.patch.object(tls.platform, "system", return_value="Linux"):
            self.assertEqual(tls.admin_trusted_certs(), [])


if __name__ == "__main__":
    unittest.main()
