"""Distribution boundaries, release safety and reproducibility."""

import contextlib
import io
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import editions
import package
import release


REPO = "https://github.com/ManojG1978/pm-unknown-unknowns"
# Addresses in the version now live in the Claude directory. Its review refuses an update that adds one.
# Extend this only after a version with the new address is live.
LIVE_ADDRESSES = {
    "https://github.com/ManojG1978",
    REPO,
    REPO + "/issues",
    REPO + "/blob/v1.1.0/examples/decisions.md",
    REPO + "/blob/v1.1.0/METHODOLOGY.md",
    REPO + "/blob/v1.1.0/PRIVACY.md",
    REPO + "/blob/codex/claude-directory-1.1.0/directory/pm-unknown-unknowns/README.md",
    "https://www.linkedin.com/pulse/your-ai-too-polite-save-you-field-guide-finding-manoj-ganapathi-tqwsc/",
}


class Editions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {key: data for key, _, data in package.inventories()}
        cls.original = cls.files["openai"] | cls.files["claude"]

    def test_free_pack(self):
        pack = self.files["agensi-free"]
        self.assertTrue(all(k.endswith(".md") for k in pack))
        self.assertEqual(
            set(pack),
            {
                "README.md",
                "LICENSE.md",
                "skills/discovery-workbench/references/register.md",
                "skills/blind-spot-census/references/census.md",
                "skills/decision-tripwires/references/plan.md",
                "skills/surprise-review/references/review.md",
                *(f"skills/{skill}/SKILL.md" for skill in package.SKILLS),
            },
        )
        self.assertNotRegex(
            b"\n".join(pack.values()), rb"https?://|\.py\b|python3|dashboard|\.mcp\.json"
        )
        self.assertEqual(pack["LICENSE.md"], self.original["LICENSE"])
        for path, data in self.files["skills"].items():
            if path != "LICENSE":
                self.assertEqual(data, pack[path])
                self.assertEqual(data, self.files["directory"][path])
                self.assertEqual(data, self.files["codex-skills"][path])

    def keys(self, value):
        for item in value if isinstance(value, list) else [value]:
            if isinstance(item, dict):
                for key, child in item.items():
                    yield key
                    yield from self.keys(child)

    def test_directory_addresses(self):
        text = b"\n".join(
            v for k, v in self.files["directory"].items() if k.endswith((".md", ".json"))
        ).decode()
        found = set(re.findall(r"\w+://[^\s)>\"`]+", text))
        self.assertEqual(found - LIVE_ADDRESSES, set())
        self.assertNotRegex(
            re.sub(r"\w+://\S+", "", text), r"\bwww\.|\w\.(?:com|org|net|io|ai|dev)\b"
        )

    def test_directory_text(self):
        """The directory review refuses changed text in a plugin that has code blocks."""
        files = self.files["directory"]
        for path, data in files.items():
            if not path.endswith(".md"):
                continue
            text = data.decode()
            self.assertNotRegex(text, r"```|~~~|\$\w|\$\{|\bnpm\b|&#?\w+;", path)
            for target in re.findall(r"\]\(([^)]*)\)", text):
                self.assertNotRegex(target, r"\s", path)
                if "://" not in target:
                    self.assertIn(str(Path(path).parent / target), files)
        for path in files:
            if "/references/" in path:
                skill = files[path.split("/references/")[0] + "/SKILL.md"].decode()
                self.assertRegex(skill, r"\]\(references/|this skill's references folder")
                original = json.loads(editions.FENCE.search(self.original[path].decode())[1])
                keys = re.findall(r"^\| [^|]+ \| `(\w+)` \|", files[path].decode(), re.MULTILINE)
                expected = list(self.keys(original))
                self.assertEqual(sorted(keys), sorted(expected))

    def test_isolation(self):
        for name, data in self.files.items():
            self.assertEqual(".mcp.json" in data, name.startswith(("codex-connected", "mcp-only")))
            self.assertEqual(
                any(k.startswith("skills/") and k.endswith(".py") for k in data),
                name in ("claude", "openai"),
            )
            self.assertEqual(any(k.endswith("app.py") for k in data), name == "server")
            self.assertEqual(
                sum(k.endswith("SKILL.md") for k in data),
                0 if name == "server" or name.startswith("mcp-only") else len(package.SKILLS),
            )
            self.assertFalse(any(k.startswith("/") or ".." in Path(k).parts for k in data))

    def test_previews(self):
        public = dict(editions.variants(package.ROOT, self.original, preview=False))
        self.assertFalse(any(".mcp.json" in data for data in public.values()))
        preview = dict(editions.variants(package.ROOT, self.original))
        for key in ("codex-connected-preview", "mcp-only-preview"):
            self.assertIn(b"127.0.0.1", preview[key][".mcp.json"])
            self.assertNotIn(b"record_decision", b"".join(preview[key].values()))

    def test_public_config(self):
        url = "https://pm.service.org/mcp"
        for invalid in (
            "http://pm.service.org/mcp",
            "https://127.0.0.1/mcp",
            "https://localhost/mcp",
            "https://example.org/mcp",
            "https://user@pm.service.org/mcp",
            url + "?key=x",
            url + "#secret",
        ):
            with self.assertRaises(ValueError):
                editions.connection({"url": invalid})
        for invalid in ({"url": url, "headers": {}}, {"url": url, "tokenUrl": url}):
            with self.assertRaises(ValueError):
                editions.connection(invalid)
        for private in (False, True):
            config = {"url": url}
            if private:
                for field in ("tokenUrl", "authorizationUrl", "registrationUrl"):
                    config[field] = "https://auth.service.org/" + field
            files = dict(editions.variants(package.ROOT, self.original, config, preview=False))
            both = files["codex-connected"]
            self.assertEqual(both[".mcp.json"], files["mcp-only"][".mcp.json"])
            server = json.loads(both[".mcp.json"])["mcpServers"]["decision_intelligence"]
            self.assertEqual(
                server["extensions"]["com.openai"]["auth"]["type"], "mixed" if private else "none"
            )
            self.assertEqual(b"record_decision" in b"".join(both.values()), private)
            self.assertNotIn("skills", json.loads(files["mcp-only"][".codex-plugin/plugin.json"]))

    def test_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            out = Path(tmp)
            package.build(out)
            first = {f.name: f.read_bytes() for f in out.iterdir()}
            package.build(out)
            self.assertEqual(first, {f.name: f.read_bytes() for f in out.iterdir()})

    def test_edition_tags(self):
        index = {"skills": {"tag": "skills/v1.2.0"}, "preview": {"tag": None}}
        self.assertEqual(
            release.edition_refs("abc", index, ["skills", "skills"]),
            ["abc:refs/tags/skills/v1.2.0"],
        )
        for key in ("preview", "unknown"):
            with self.assertRaises(ValueError):
                release.edition_refs("abc", index, [key])
        with patch.object(release, "guard"), patch.object(release, "github") as remote:
            with self.assertRaises(ValueError):
                release.publish("abc", "1.2.0", [Path("local-preview-1.2.0.zip")], None)
            remote.assert_not_called()

    def test_public_build_has_no_preview(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            out = Path(tmp)
            package.build(out, preview=False)
            index = package.read_json(out / "editions.json")
            self.assertFalse(list(out.glob("*preview*")))
            self.assertTrue(all(info["tag"] for info in index.values()))
            self.assertIn("server", index)
            self.assertIn("agensi-free", index)

    def test_tags_require_verified_download(self):
        sha = "e" * 40
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            out = Path(tmp)
            note = out / "RELEASE.md"
            index = out / "editions.json"
            index.write_text(json.dumps({"skills": {"tag": "skills/v1.2.0"}}))

            def remote(*args):
                if args[:2] == ("release", "download"):
                    (Path(args[-1]) / index.name).write_bytes(index.read_bytes())
                return ""

            with (
                patch.object(release, "guard"),
                patch.object(release, "github", side_effect=remote) as api,
                patch.object(release, "output", return_value="") as git,
            ):
                release.publish(sha, "1.2.0", [index], note, ["skills"])
                git.assert_called_with(
                    "git", "push", "--atomic", "origin", sha + ":refs/tags/skills/v1.2.0"
                )
                api.reset_mock()
                git.return_value = "existing"
                with self.assertRaises(ValueError):
                    release.publish(sha, "1.2.0", [index], note, ["skills"])
                api.assert_not_called()
