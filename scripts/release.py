"""Prepare, check or explicitly publish a reviewed PM Unknown Unknowns release."""
import argparse
from datetime import date
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import package

ROOT = package.ROOT
PLUGIN = package.PLUGIN.relative_to(ROOT)
MANIFESTS = [PLUGIN / f".{host}-plugin/plugin.json" for host in ("codex", "claude")]
REPO = "ManojG1978/pm-unknown-unknowns"
URL = f"https://github.com/{REPO}"
MARKET = "manojg-pm-skills"
VERSION = r"(?:0|[1-9][0-9]*)"
SECRET = re.compile(
    rb"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|(?:gh[pousr]_|github_pat_|sk-)[\w-]{20,}"
    rb"|AKIA[A-Z0-9]{16}|(?:/(?:Users|home)/|[A-Z]:\\Users\\)[^\s/\\]+[/\\]"
    rb"|https?://[^/\s:@]+:[^/\s@]+@|(?:password|api[_-]?key|secret)\s*[:=]\s*['\"]?[\w+/-]{12,}",
    re.I,
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def output(*cmd):
    return subprocess.check_output(cmd, cwd=ROOT, text=True).strip()


def version(value):
    require(re.fullmatch(r"\.".join([VERSION] * 3), value), "Use X.Y.Z without a v prefix")
    return tuple(map(int, value.split(".")))


def blocklist(path):
    if not path:
        print("No private exclusions supplied. Built-in checks only.")
        return []
    path = path.expanduser().resolve()
    require(not path.is_relative_to(ROOT), "Keep private exclusions outside the repository")
    words = [s.strip().casefold() for s in path.read_text(encoding="utf-8-sig").splitlines()
             if s.strip() and not s.lstrip().startswith("#")]
    require(words, "Empty exclusions file")
    return words


def scan(name, content, words):
    blob = name.encode() + b"\n" + content
    text = blob.decode("utf-8", "replace").casefold()
    for i, word in enumerate(words, 1):
        require(word not in text, f"Private exclusion #{i} found. Inspect the input locally.")
    require(not SECRET.search(blob), f"Possible credential or personal path in {name}")


def prepare(root, target, summary, words):
    require(summary.strip() and "\n" not in summary and "\r" not in summary,
            "Supply a one-line public summary")
    scan("summary", summary.encode(), words)
    files = [root / p for p in MANIFESTS]
    log = root / "CHANGELOG.md"
    for path in files + [log]:
        require(path.resolve() == path, "Unexpected symbolic link")
    docs = [package.read_json(p) for p in files]
    current = docs[0]["version"]
    require(docs[1]["version"] == current, "Resolve current manifest drift first")
    require(version(target) > version(current), "Choose a higher version")
    history = log.read_text(encoding="utf-8")
    prefix = "# Changelog\n\n"
    require(history.startswith(prefix + f"## {current} — "), "Check latest changelog entry")
    entry = f"## {target} — {date.today().isoformat()}\n\n{summary.strip()}\n\n"
    for p, doc in zip(files, docs):
        doc["version"] = target
        p.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    log.write_text(prefix + entry + history[len(prefix):], encoding="utf-8")


def notes(root, target):
    history = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    require(history.startswith(f"# Changelog\n\n## {target} — "), "Changelog version mismatch")
    body = history.split("\n", 3)[3].split("\n## ", 1)[0].strip()
    require(body, "Missing changelog summary")
    return (f"{body}\n\n[Installation]({URL}/tree/v{target}#install) · "
            f"[Case study]({URL}/tree/v{target}/examples/contract-review)\n\n"
            "See editions.json for the archive inventory. Verify downloads with SHA256SUMS.\n")


def snapshot(dest, words, reviewed=None):
    paths = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT)
    names = paths.decode().split("\0")[:-1]
    expected = {}
    if reviewed is not None:
        require(re.fullmatch(r"[a-f0-9]{40}", reviewed), "Supply the full reviewed commit SHA")
    scan("commit messages", subprocess.check_output(
        ["git", "log", "--format=%B", reviewed or "HEAD", "--"], cwd=ROOT), words)
    if reviewed:
        for record in subprocess.check_output(
                ["git", "ls-tree", "-rz", reviewed], cwd=ROOT).decode().split("\0")[:-1]:
            meta, name = record.split("\t", 1)
            mode, kind, oid = meta.split()
            require(kind == "blob" and mode in ("100644", "100755"), "Unexpected tree entry")
            expected[name] = oid
        require(set(names) == set(expected), "Checkout differs from reviewed tree")
    for name in names:
        src = ROOT / name
        require(src.resolve() == src and src.is_file(), f"Invalid source {name}")
        require(Path(name).parts[0] not in ("dist", ".local-check"), "Tracked local outputs")
        data = src.read_bytes()
        if reviewed:
            committed = subprocess.check_output(["git", "cat-file", "blob", expected[name]], cwd=ROOT)
            require(data == committed, f"Unreviewed content in {name}")
        scan(name, data, words)
        out = dest / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)


def installs(root, target):
    identifier = f"{package.NAME}@{MARKET}"
    for cli, env_key, action in (("codex", "CODEX_HOME", "add"),
                                 ("claude", "CLAUDE_CONFIG_DIR", "install")):
        home = root.parent / cli
        home.mkdir()
        env = dict(os.environ, **{env_key: str(home)})
        for args in (["marketplace", "add", str(root)], [action, identifier]):
            subprocess.run([cli, "plugin", *args], cwd=root, env=env, check=True)
        cache = home / "plugins/cache" / MARKET / package.NAME / target
        for src in (root / PLUGIN / "skills").rglob("*"):
            if src.is_file():
                require((cache / src.relative_to(root / PLUGIN)).read_bytes() == src.read_bytes(),
                        f"{cli} installed different content for {src.name}")


def install_edition(root, edition, files, version):
    """Install exactly the generated package in a disposable local catalog."""
    folder = root.parent / edition
    source = folder / "plugins" / "preview"
    name = json.loads(files[".codex-plugin/plugin.json"])["name"]
    catalog = package.read_json(root / ".agents/plugins/marketplace.json")
    entry, = catalog["plugins"]
    entry["name"] = name
    entry["source"]["path"] = "./plugins/preview"
    config = folder / ".agents/plugins/marketplace.json"
    config.parent.mkdir(parents=True)
    config.write_text(json.dumps(catalog), encoding="utf-8")
    for path, data in files.items():
        (source / path).parent.mkdir(parents=True, exist_ok=True)
        (source / path).write_bytes(data)
    home = root.parent / (edition + "-home")
    home.mkdir()
    env = dict(os.environ, CODEX_HOME=str(home))
    for args in (["marketplace", "add", str(folder)], ["add", f"{name}@{MARKET}"]):
        subprocess.run(["codex", "plugin", *args], cwd=folder, env=env, check=True)
    cache = home / "plugins/cache" / MARKET / name / version
    for path, data in files.items():
        require((cache / path).read_bytes() == data, f"Installed {edition} differs at {path}")


def build(root, target, words, public=False):
    for path in MANIFESTS:
        require(package.read_json(root / path)["version"] == target, "Unexpected version")
    release_notes = notes(root, target)
    scan("RELEASE.md", release_notes.encode(), words)
    for cmd in ([sys.executable, "-B", "-m", "unittest", "discover", "-s", "scripts"],
                [sys.executable, "-B", "scripts/package.py", *(["--public-only"] if public else [])],
                ["claude", "plugin", "validate", ".", "--strict"],
                ["claude", "plugin", "validate", str(PLUGIN), "--strict", "--profile", "directory"]):
        subprocess.run(cmd, cwd=root, check=True)
    installs(root, target)
    dist = root / "dist"
    if public:
        dist /= "public"
    index = dist / "editions.json"
    scan(index.name, index.read_bytes(), words)
    manifest = package.read_json(index)
    expected = {edition: (number, files) for edition, number, files in package.inventories(not public, root)}
    require(set(manifest) == set(expected), "Wrong edition inventory")
    assets = []
    sums = ""
    for edition, (number, files) in expected.items():
        path = dist / f"{package.NAME}-{edition}-{number}.zip"
        entry = manifest[edition]
        digest = sha256(path.read_bytes()).hexdigest()
        require(entry["file"] == path.name and entry["sha256"] == digest, "Edition digest drift")
        require(not public or "preview" not in edition, "Local preview in public build")
        with ZipFile(path) as archive:
            require(archive.namelist() == sorted(files) == entry["members"], "Member drift")
            for name, original in files.items():
                data = archive.read(name)
                scan(name, data, words)
                require(data == original, "Package content drift")
            if edition in ("directory", "server"):
                extracted = root.parent / ("extracted-" + edition)
                archive.extractall(extracted)
        if edition.startswith(("codex-", "mcp-only")):
            install_edition(root, edition, files, number)
        sums += f"{digest}  {path.name}\n"
        assets.append(path)
    subprocess.run(["claude", "plugin", "validate", str(root.parent / "extracted-directory"),
                    "--strict", "--profile", "directory"], cwd=root, check=True)
    server = root.parent / "extracted-server"
    env = dict(os.environ, UV_CACHE_DIR=str(ROOT / ".local-check/uv-cache"))
    for command in (["ruff", "check", "decision_mcp", str(root / "server/tests")],
                    ["python", "-B", "-m", "unittest", "discover", "-s", str(root / "server/tests")]):
        subprocess.run(["uv", "run", "--locked", "--python", "3.13", *command],
                       cwd=server, env=env, check=True)
    assets.append(index)
    sums += f"{sha256(index.read_bytes()).hexdigest()}  {index.name}\n"
    checksum = dist / "SHA256SUMS"
    require(checksum.read_bytes() == sums.encode(), "Checksum mismatch")
    note = dist / "RELEASE.md"
    note.write_bytes(release_notes.encode())
    return assets + [checksum], note


def github(*args):
    return output("gh", *args)


def guard(sha, target):
    require(output("git", "branch", "--show-current") == "main", "Publish from main")
    require(output("git", "rev-parse", "HEAD") == sha, "Reviewed commit differs from HEAD")
    require(not output("git", "status", "--porcelain"), "Publish requires a clean checkout")
    require(output("git", "remote", "get-url", "origin") in
            (URL, URL + ".git", f"git@github.com:{REPO}.git"), "Unexpected origin")
    ref = github("api", "--hostname", "github.com", f"repos/{REPO}/git/ref/heads/main",
                 "--jq", ".object.sha")
    require(ref == sha, "GitHub main differs from reviewed commit")
    tags = output("git", "ls-remote", "--tags", "--refs", URL + ".git")
    for line in tags.splitlines():
        name = line.split("refs/tags/")[-1]
        if re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", name):
            require(version(name[1:]) < version(target), f"Release must be newer than {name}")


def edition_refs(sha, index, selected):
    refs = []
    for edition in sorted(set(selected)):
        tag = index.get(edition, {}).get("tag")
        require(tag and re.fullmatch(r"[a-z-]+/v[0-9]+\.[0-9]+\.[0-9]+", tag)
                and tag.startswith(edition + "/") and "preview" not in edition,
                "Unknown or preview edition")
        refs.append(f"{sha}:refs/tags/{tag}")
    return refs


def publish(sha, target, assets, note, selected=()):
    guard(sha, target)
    require(all("preview" not in p.name for p in assets), "Refusing local preview")
    refs = edition_refs(sha, package.read_json(note.parent / "editions.json"), selected) if selected else []
    if refs:
        existing = output("git", "ls-remote", "--tags", "origin", *[r.split(":")[1] for r in refs])
        require(not existing, "An edition tag already exists")
    tag = "v" + target
    # Creating the exact ref fails if another publisher has already taken it.
    github("api", "--hostname", "github.com", "-X", "POST", f"repos/{REPO}/git/refs",
           "-f", f"ref=refs/tags/{tag}", "-f", f"sha={sha}", "--silent")
    repo = "github.com/" + REPO
    print(github("release", "create", tag, "--repo", repo, "--verify-tag",
                 "--title", "PM Unknown Unknowns " + target, "--notes-file", str(note),
                 *map(str, assets)))
    with TemporaryDirectory() as verify:
        github("release", "download", tag, "--repo", repo, "--dir", verify)
        require(sorted(p.name for p in Path(verify).iterdir()) == sorted(p.name for p in assets),
                "Unexpected remote release files")
        for path in assets:
            require((Path(verify) / path.name).read_bytes() == path.read_bytes(),
                    f"Remote asset differs from {path.name}")
    print(f"Verified {tag} at {sha}")
    if refs:
        output("git", "push", "--atomic", "origin", *refs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    for mode in ("prepare", "check", "publish"):
        cmd = commands.add_parser(mode)
        cmd.add_argument("--exclude-file", type=Path, required=mode == "publish")
        if mode == "check":
            cmd.add_argument("--public-only", action="store_true")
        if mode != "check":
            cmd.add_argument("version")
        if mode == "prepare":
            cmd.add_argument("--summary", required=True)
        if mode == "publish":
            cmd.add_argument("--edition-tags", nargs="+", default=[])
            cmd.add_argument("--reviewed", required=True, metavar="FULL_COMMIT_SHA")
    args = parser.parse_args()
    exclusions = args.exclude_file
    default_file = Path.home() / ".config" / package.NAME / "exclusions.txt"
    if exclusions is None and default_file.is_file():
        exclusions = default_file
    words = blocklist(exclusions)
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve() / "source"
        snapshot(root, words, getattr(args, "reviewed", None))
        changes = MANIFESTS + [Path("CHANGELOG.md")]
        baseline = {path: (root / path).read_bytes() for path in changes}
        if args.mode == "prepare":
            prepare(root, args.version, args.summary, words)
        target = package.read_json(root / MANIFESTS[0])["version"]
        version(target)
        if args.mode == "publish":
            require(target == args.version, "Requested version differs from manifests")
            guard(args.reviewed, target)
        public = args.mode == "publish" or getattr(args, "public_only", False)
        assets, note = build(root, target, words, public)
        dest = ROOT / "dist" / ("v" + target)
        if public:
            dest /= "public"
        require(dest.resolve() == dest, "Invalid output path")
        dest.mkdir(parents=True, exist_ok=True)
        for path in assets + [note]:
            require(not (dest / path.name).is_symlink(), "Invalid output link")
            shutil.copyfile(path, dest / path.name)
        print(f"Checked {target}. Review files in {dest}")
        if args.mode == "prepare":
            for path in changes:
                require((ROOT / path).resolve() == ROOT / path and
                        (ROOT / path).read_bytes() == baseline[path],
                        f"{path} changed during preparation. Retry after review.")
            for path in changes:
                shutil.copyfile(root / path, ROOT / path)
            print("Review the manifest and changelog changes before committing.")
        elif args.mode == "publish":
            publish(args.reviewed, target, assets, note, args.edition_tags)
        else:
            print("Local checks only. Nothing published.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Release stopped. {exc}")
