"""Offline release tests. No GitHub writes or host installs."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import release as r


class Release(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        for name in r.MANIFESTS:
            path = self.root / name
            path.parent.mkdir(parents=True)
            path.write_text('{"version": "1.0.0", "keep": true}')
        (self.root / "CHANGELOG.md").write_text(
            "# Changelog\n\n## 1.0.0 — 2026-01-01\n\nEarlier.\n", encoding="utf-8")

    def test_prepare_and_notes(self):
        r.prepare(self.root, "1.2.0", "A new capability.", [])
        for path in r.MANIFESTS:
            self.assertEqual(json.loads((self.root / path).read_text()),
                             {"version": "1.2.0", "keep": True})
        notes = r.notes(self.root, "1.2.0")
        self.assertIn("A new capability.", notes)
        self.assertNotIn("Earlier.", notes)
        self.assertIn("Earlier.", (self.root / "CHANGELOG.md").read_text(encoding="utf-8"))

    def test_bad_versions_and_summary(self):
        for version in ("v2.0.0", "01.0.1", "1.0.0", "0.9.9", "2.0", "1.0.1-dev", "../1"):
            with self.assertRaises(ValueError):
                r.prepare(self.root, version, "Summary", [])
        for summary in ("", " \n", "line\n## another", "EXCLUDED"):
            with self.assertRaises(ValueError):
                r.prepare(self.root, "1.0.1", summary, ["excluded"])

    def test_drift(self):
        (self.root / r.MANIFESTS[1]).write_text('{"version":"1.0.1"}')
        with self.assertRaisesRegex(ValueError, "drift"):
            r.prepare(self.root, "1.2.0", "Summary", [])

    def test_scan(self):
        for data in (b"ghp_" + b"x" * 30, b"sk-" + b"z" * 28,
                     b"/" + b"Users" + b"/somebody/report", b"private PHRASE"):
            with self.assertRaises(ValueError):
                r.scan("example", data, ["private phrase"])
        with self.assertRaises(ValueError):
            r.scan("Private Phrase.md", b"", ["private phrase"])
        with self.assertRaises(ValueError):
            r.blocklist(r.ROOT / "README.md")

    def test_guard(self):
        sha = "a" * 40
        valid = ["main", sha, "", r.URL + ".git", sha, "hash\trefs/tags/v1.0.0"]
        with patch.object(r, "output", side_effect=valid):
            r.guard(sha, "1.0.1")
        for index, bad in enumerate(["topic", "wrong", "dirty", "other", "moved",
                                     "hash\trefs/tags/v1.0.1"]):
            responses = valid.copy()
            responses[index] = bad
            with patch.object(r, "output", side_effect=responses), self.assertRaises(ValueError):
                r.guard(sha, "1.0.1")

    def test_publish_and_download(self):
        sha = "b" * 40
        files = [self.root / name for name in ("a.zip", "b.zip", "SHA256SUMS")]
        for file in files:
            file.write_bytes(file.name.encode())
        note = self.root / "RELEASE.md"
        note.write_text("Release")
        calls = []

        def fake(*args):
            calls.append(args)
            if args[:2] == ("release", "download"):
                for file in files:
                    (Path(args[-1]) / file.name).write_bytes(
                        b"wrong" if corrupt else file.read_bytes())
            return "simulated"

        with patch.object(r, "guard"), patch.object(r, "github", side_effect=fake), \
                contextlib.redirect_stdout(io.StringIO()):
            corrupt = False
            r.publish(sha, "2.0.0", files, note)
            self.assertIn("sha=" + sha, calls[0])
            self.assertIn("ref=refs/tags/v2.0.0", calls[0])
            self.assertIn("--verify-tag", calls[1])
            self.assertEqual(calls[1][-3:], tuple(map(str, files)))
            corrupt = True
            with self.assertRaisesRegex(ValueError, "Remote asset"):
                r.publish(sha, "2.0.0", files, note)

    def test_failed_guard_prevents_writes(self):
        with patch.object(r, "guard", side_effect=ValueError), patch.object(r, "github") as remote:
            with self.assertRaises(ValueError):
                r.publish("bad", "1.0.1", [], None)
            remote.assert_not_called()


if __name__ == "__main__":
    unittest.main()
