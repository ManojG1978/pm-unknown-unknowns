"""Check metadata and build host-specific release ZIPs with a fixed file list."""
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
NAME = "pm-unknown-unknowns"
PLUGIN = ROOT / "plugins" / NAME
SKILLS = ("product-decision", NAME, "product-xray", "discovery-workbench")  # Reviewed inventory
OUT = ROOT / "dist"


def check(condition, message):
    if not condition:
        raise SystemExit(message)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    codex = read_json(PLUGIN / ".codex-plugin/plugin.json")
    claude = read_json(PLUGIN / ".claude-plugin/plugin.json")
    version = codex["version"]
    check(re.fullmatch(r"\d+\.\d+\.\d+", version), "Use a numeric release version")
    for field in ("name", "version", "description", "license", "author", "repository"):
        check(codex[field] == claude[field], f"Manifest mismatch in {field}")
    check(codex["name"] == NAME and codex["license"] == "MIT", "Unexpected identity")
    check(codex["skills"] == "./skills/", "Unexpected skills location")
    check((ROOT / "LICENSE").read_bytes() == (PLUGIN / "LICENSE").read_bytes(), "License drift")
    for host, catalog in (("openai", ".agents/plugins"), ("claude", ".claude-plugin")):
        market = read_json(ROOT / catalog / "marketplace.json")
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
              "skills/discovery-workbench/references/register.md"]
    agents = []
    actual = {p.name for p in (PLUGIN / "skills").iterdir() if p.is_dir()}
    check(actual == set(SKILLS) and len(SKILLS) == len(actual), "Review SKILLS inventory")
    for name in SKILLS:
        folder = f"skills/{name}"
        skill = (PLUGIN / folder / "SKILL.md").read_text(encoding="utf-8")
        check(skill.startswith(f"---\nname: {name}\ndescription: ") and
              "\n---\n" in skill[4:], f"Check {folder} front matter")
        header, body = skill[4:].split("\n---\n", 1)
        description = json.loads(header.split("description: ", 1)[1])
        check(isinstance(description, str) and 0 < len(description.strip()) <= 1024
              and body.strip() and len(name) <= 64 and re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name),
              f"Check {folder} name, description and body")
        agent = (PLUGIN / folder / "agents/openai.yaml").read_text(encoding="utf-8")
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
    for file in PLUGIN.rglob("*"):
        check(not file.is_symlink() and (file.is_dir() or
              file.relative_to(PLUGIN).as_posix() in allowed), f"Unexpected file {file}")
    checksums = []
    OUT.mkdir(exist_ok=True)
    for host, paths in builds.items():
        dest = OUT / f"{NAME}-{host}-{version}.zip"
        with ZipFile(dest, "w") as archive:
            for path in sorted(paths):
                source = PLUGIN / path
                check(source.resolve() == source and source.is_file(), f"Invalid file {path}")
                entry = ZipInfo(path)
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, source.read_bytes())
        with ZipFile(dest) as archive:
            check(archive.testzip() is None and sorted(archive.namelist()) == sorted(paths),
                  f"Bad archive {dest}")
        checksums.append(f"{sha256(dest.read_bytes()).hexdigest()}  {dest.name}")
    (OUT / "SHA256SUMS").write_bytes(("\n".join(checksums) + "\n").encode())
    print(*checksums, sep="\n")


if __name__ == "__main__":
    main()
