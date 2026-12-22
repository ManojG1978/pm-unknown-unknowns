"""Check metadata and build host-specific release ZIPs with a fixed file list."""
import argparse
from hashlib import sha256

import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo

import editions

ROOT = Path(__file__).resolve().parents[1]
NAME = "pm-unknown-unknowns"
PLUGIN = ROOT / "plugins" / NAME
SKILLS = ("product-decision", NAME, "product-xray", "blind-spot-census", "decision-tripwires",
          "discovery-workbench", "surprise-review")  # Reviewed inventory
OUT = ROOT / "dist"


def check(condition, message):
    if not condition:
        raise SystemExit(message)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def inventories(preview=True, root=ROOT):
    plugin = root / "plugins" / NAME
    codex = read_json(plugin / ".codex-plugin/plugin.json")
    claude = read_json(plugin / ".claude-plugin/plugin.json")
    version = codex["version"]
    check(re.fullmatch(r"\d+\.\d+\.\d+", version), "Use a numeric release version")
    for field in ("name", "version", "description", "license", "author", "repository"):
        check(codex[field] == claude[field], f"Manifest mismatch in {field}")
    check(codex["name"] == NAME and codex["license"] == "MIT", "Unexpected identity")
    check(codex["skills"] == "./skills/", "Unexpected skills location")
    check((root / "LICENSE").read_bytes() == (plugin / "LICENSE").read_bytes(), "License drift")
    for host, catalog in (("openai", ".agents/plugins"), ("claude", ".claude-plugin")):
        market = read_json(root / catalog / "marketplace.json")
        check(market["name"] == "manojg-pm-skills", "Marketplace name mismatch")
        entry, = market["plugins"]
        path = entry["source"] if host == "claude" else entry["source"]["path"]
        check(entry["name"] == NAME and path == f"./plugins/{NAME}", "Invalid catalog entry")
    ui = codex["interface"]
    for key in ("displayName", "shortDescription"):
        check(0 < len(ui[key]) <= 30, f"Check {key}")
    check(1 <= len(ui["defaultPrompt"]) <= 3 and
          all(0 < len(p) <= 128 for p in ui["defaultPrompt"]), "Check starter prompts")
    for key in ("logo", "composerIcon"):
        check(ui[key] == "./assets/icon.png", "Unexpected icon path")
    common = ["assets/icon.png", "LICENSE", "skills/discovery-workbench/scripts/render.py",
              "skills/discovery-workbench/references/register.md",
              "skills/blind-spot-census/scripts/census.py",
              "skills/blind-spot-census/references/census.md",
              "skills/decision-tripwires/scripts/tripwires.py",
              "skills/decision-tripwires/references/plan.md",
              "skills/surprise-review/scripts/review.py",
              "skills/surprise-review/references/review.md"]
    agents = []
    actual = {p.name for p in (plugin / "skills").iterdir() if p.is_dir()}
    check(actual == set(SKILLS) and len(SKILLS) == len(actual), "Review SKILLS inventory")
    for name in SKILLS:
        folder = f"skills/{name}"
        skill = (plugin / folder / "SKILL.md").read_text(encoding="utf-8")
        check(skill.startswith(f"---\nname: {name}\ndescription: ") and
              "\n---\n" in skill[4:], f"Check {folder} front matter")
        header, body = skill[4:].split("\n---\n", 1)
        description = json.loads(header.split("description: ", 1)[1])
        check(isinstance(description, str) and 0 < len(description.strip()) <= 1024
              and body.strip() and len(name) <= 64 and re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name),
              f"Check {folder} name, description and body")
        agent = (plugin / folder / "agents/openai.yaml").read_text(encoding="utf-8")
        for field in ("display_name", "short_description", "default_prompt"):
            match = re.search(rf'^  {field}: (.+)$', agent, re.MULTILINE)
            check(match and isinstance(value := json.loads(match[1]), str) and value.strip(),
                  f"Invalid {name} interface field {field}")
        check(f"${name}" in value, f"Missing skill invocation for {name}")
        common.append(f"{folder}/SKILL.md")
        agents.append(f"{folder}/agents/openai.yaml")
    builds = {
        "openai": common + [".codex-plugin/plugin.json"] + agents,
        "claude": common + [".claude-plugin/plugin.json", "README.md"],
    }
    allowed = set(builds["openai"] + builds["claude"])
    for file in plugin.rglob("*"):
        check(not file.is_symlink() and (file.is_dir() or
              file.relative_to(plugin).as_posix() in allowed), f"Unexpected file {file}")
    files = {path: (plugin / path).read_bytes() for path in allowed}
    config_path = root / "distributions/connection.json"
    config = read_json(config_path) if config_path.exists() else None
    for host, paths in builds.items():
        yield host, version, {path: files[path] for path in paths}
    for edition, data in editions.variants(root, files, config, preview):
        number = version
        if edition == "server":
            number = re.search(rb'^version = "([0-9.]+)"', data["pyproject.toml"], re.M)[1].decode()
            check(re.fullmatch(r"\d+\.\d+\.\d+", number) and
                  f'__version__ = "{number}"'.encode() in data["decision_mcp/__init__.py"],
                  "Server versions differ")
        yield edition, number, data


def build(out, preview=True):
    checksums = []
    manifest = {}
    out.mkdir(exist_ok=True, parents=True)
    for host, number, files in inventories(preview):
        dest = out / f"{NAME}-{host}-{number}.zip"
        with ZipFile(dest, "w") as archive:
            for path, data in sorted(files.items()):
                entry = ZipInfo(path)
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, data)
        with ZipFile(dest) as archive:
            check(archive.testzip() is None and archive.namelist() == sorted(files) and
                  all(archive.read(path)==data for path,data in files.items()), f"Bad archive {dest}")
        digest = sha256(dest.read_bytes()).hexdigest()
        checksums.append(f"{digest}  {dest.name}")
        manifest[host] = {"file":dest.name,"sha256":digest,"members":sorted(files),
                          "tag":None if host.endswith("-preview") else f"{host}/v{number}"}
    index = out / "editions.json"
    index.write_bytes(editions.encoded(manifest))
    checksums.append(f"{sha256(index.read_bytes()).hexdigest()}  {index.name}")
    (out / "SHA256SUMS").write_bytes(("\n".join(checksums) + "\n").encode())
    print(*checksums, sep="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public-only",action="store_true")
    public = parser.parse_args().public_only
    build(OUT / "public" if public else OUT, not public)
