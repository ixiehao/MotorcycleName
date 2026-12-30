"""Regression checks for the public Pages response and retry contract."""

import contextlib
import hashlib
import io
from pathlib import Path
import tempfile
import subprocess
import unittest
from unittest.mock import patch

import check_pages


class PagesReadbackTests(unittest.TestCase):
    def test_manifest_covers_every_file_and_root(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_bytes(b"homepage")
            (root / "data").mkdir()
            (root / "data" / "models.json").write_bytes(b"{}")
            manifest = check_pages.site_manifest(root)
            self.assertEqual(set(manifest), {"", "index.html", "data/models.json"})
            self.assertEqual(manifest[""], manifest["index.html"])
            self.assertEqual(manifest["data/models.json"], hashlib.sha256(b"{}").hexdigest())

    def test_rejects_incomplete_or_malformed_manifest(self):
        valid = hashlib.sha256(b"homepage").hexdigest()
        for manifest in ({}, {"index.html": valid}, {"": valid, "index.html": valid, "../outside": valid},
                         {"": valid, "index.html": "stale"}):
            with self.subTest(manifest=manifest), self.assertRaises(ValueError):
                check_pages.validate_manifest(manifest)

    def test_remote_response_must_match_status_url_and_body(self):
        expected = hashlib.sha256(b"correct").hexdigest()
        url = check_pages.SITE + "an%20asset.md"
        def response(body, status="200", effective=url):
            output = body + f"\n{status}\t{effective}".encode()
            return subprocess.CompletedProcess([], 0, output, b"")
        with patch.object(check_pages.subprocess, "run") as request:
            request.return_value = response(b"correct")
            self.assertIsNone(check_pages.check_file("an asset.md", expected))
            self.assertEqual(request.call_args.args[0][-1], url)
            self.assertIn("=https", request.call_args.args[0])
            request.return_value = response(b"stale")
            self.assertIn("SHA-256 mismatch", check_pages.check_file("an asset.md", expected))
            request.return_value = response(b"correct", status="503")
            self.assertIn("HTTP 503", check_pages.check_file("an asset.md", expected))
            request.return_value = response(b"correct", effective="https://example.invalid/")
            self.assertIn("effective URL", check_pages.check_file("an asset.md", expected))
            request.return_value = subprocess.CompletedProcess([], 60, b"", b"certificate verification failed")
            self.assertIn("certificate verification failed", check_pages.check_file("an asset.md", expected))
            request.return_value = subprocess.CompletedProcess([], 0, b"invalid", b"")
            self.assertIn("HTTP response metadata", check_pages.check_file("an asset.md", expected))

    def test_retries_only_failed_responses_and_recovers(self):
        digest = hashlib.sha256(b"homepage").hexdigest()
        manifest = {"": digest, "index.html": digest}
        failures = iter(["stale response", None])
        def check(path, expected):
            return next(failures) if path == "" else None
        with patch.object(check_pages, "check_file", side_effect=check) as fetch, \
                patch.object(check_pages.time, "sleep") as sleep, contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(check_pages.readback(manifest))
            self.assertEqual(fetch.call_count, 3)
            sleep.assert_called_once_with(2)

    def test_persistent_mismatch_fails_after_bounded_retries(self):
        digest = hashlib.sha256(b"homepage").hexdigest()
        manifest = {"": digest, "index.html": digest}
        with patch.object(check_pages, "check_file", return_value="stale response") as fetch, \
                patch.object(check_pages.time, "sleep"), contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertFalse(check_pages.readback(manifest))
            self.assertEqual(fetch.call_count, 2 * len(check_pages.RETRY_DELAYS))


if __name__ == "__main__":
    unittest.main()
