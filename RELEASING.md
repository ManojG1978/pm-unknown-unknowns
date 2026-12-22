# Publishing a plugin update

One source repository serves every edition. The skills have one version and the standalone server has its own version. Keep the repository, plugin ID `pm-unknown-unknowns`, marketplace ID `manojg-pm-skills` and plugin folder stable.

| Command | What changes |
|---|---|
| `python3 scripts/release.py check` | Runs local checks and writes a preview to ignored `dist/vX.Y.Z/`. |
| `python3 scripts/release.py check --public-only` | Rehearses the exact publishable set under `dist/vX.Y.Z/public/` without uploading. |
| `python3 scripts/release.py prepare X.Y.Z --summary "Public change summary"` | Checks the proposed version in a temporary copy. On success writes both manifests, the changelog and preview files locally. |
| `python3 scripts/release.py publish X.Y.Z --reviewed FULL_SHA --exclude-file FILE` | Rebuilds the reviewed commit, creates a tag and release, then downloads and compares the published assets. |

Only `publish` writes to the remote repository. No command commits changes, pushes a branch, authenticates to a vendor portal or accepts publisher terms. A merge to a branch tracked by the repository-based directory can trigger directory review independently of this script.

## What each file contains

The filename pattern is `pm-unknown-unknowns-EDITION-VERSION.zip`. Use `editions.json` to check the exact filename, members, digest and available tag for each edition. Tags identify the source commit. Install the corresponding ZIP when you need a subset of the files.

| Edition | Contents | Intended use |
|---|---|---|
| openai, claude | Seven skills and four local scripts | Existing community installs |
| skills | Plain skill folders, references and license | Manual install without code |
| agensi-free | Seven Markdown skills, guide, references and license | [Free pack listing draft](distributions/agensi-listing.md) |
| directory | Script-free repository plugin, icon and chat guide | Future directory review on a separate ref |
| codex-skills | Script-free plugin with host metadata | Skills-only intake where available |
| server | Independently versioned source, locked dependencies and container recipe | Run your own server |
| mcp-only | Connection, metadata, icon and license | Tools without skills |
| codex-connected | Seven skills plus the same connection | Skills with optional calculations and configured history |

With no reviewed public configuration, the last two editions use a `-preview` suffix and connect only to loopback. They have no release tags. Public builds omit them. The server source remains downloadable for self-hosting. No package configures a secret or creates hosting.

## 1. Set up once

Run commands from the repository root. Use `python3` version 3.10+, `git`, current `codex` and `claude` executables with plugin support, and `gh` with repository write access for publication. Install `uv` and Python 3.13 for the packaged server tests. Dependency installation uses the reviewed lockfile. Run `gh auth status` and confirm the intended publishing account. Use a full clone with the original repository as `origin`.

Keep a private UTF-8 text file **outside the checkout**. Add one literal per line for confidential names, internal product language, sensitive hostnames and disallowed brand names. Blank lines and lines starting with `#` are ignored. Matching is case-insensitive and includes substrings. Never put credentials in the list. Use your own location if needed.

```sh
EXCLUSIONS="$HOME/.config/pm-unknown-unknowns/exclusions.txt"
python3 scripts/release.py check --exclude-file "$EXCLUSIONS"
```

Local checks and preparation automatically use this default path if present. For publishing, pass a nonempty file explicitly. Set the shell variable again in a new terminal. Without it, local checks cover only common credential formats and personal paths. A clean scan cannot establish trademark clearance, permission to publish or absence of all secrets. Read the [content checklist](CONTENT_REVIEW.md) before pushing anything.

## 2. Prepare on a release branch

Start from updated main. Choose a higher numeric version with no leading `v`. Use a patch for fixes, minor for compatible capabilities and major for breaking changes. The examples below assume a minor update from 1.1.0. Substitute the real version, summary and branch.

```sh
git switch main
git pull --ff-only origin main
git switch -c codex/release-1.2.0
```

Make the intended changes. For a new skill add its folder under `plugins/pm-unknown-unknowns/skills/`, register it in `SKILLS` in `scripts/package.py` and explicitly list any bundled resources in `common`. Follow the existing double-quoted description and interface format. Include a matching name, a useful trigger, a nonempty body and an invocation in `agents/openai.yaml`. If the skill has a script, add its chat-only replacement to `CHAT_STEPS` in `scripts/editions.py`. Add at least one behavior case under `evals/cases`. Update both READMEs, examples, privacy disclosures and behavior checks as appropriate.

```sh
python3 scripts/release.py prepare 1.2.0 \
  --summary "Add optional decision tools and text editions." \
  --exclude-file "$EXCLUSIONS"
git diff --check
git status --short
git diff
```

The summary becomes the newest entry in [CHANGELOG.md](CHANGELOG.md). Edit that entry for longer public notes. After edits, use `check` again. Running `prepare` twice for the same version is rejected.

## 3. Review before merging

```sh
python3 scripts/release.py check --exclude-file "$EXCLUSIONS"
python3 scripts/release.py check --public-only --exclude-file "$EXCLUSIONS"
cd dist/v1.2.0/public
cat RELEASE.md editions.json
shasum -a 256 -c SHA256SUMS
unzip -l pm-unknown-unknowns-openai-1.2.0.zip
unzip -l pm-unknown-unknowns-claude-1.2.0.zip
cd ../../..
```

Alternatively use `sha256sum -c SHA256SUMS` if needed. Ignore stale files from earlier builds. The publisher uses only the ZIPs in a fresh public build, editions.json and SHA256SUMS. RELEASE.md supplies the release body.

The runner checks commit messages, tracked and nonignored untracked files, manifest alignment, catalogs, skill metadata, the package allowlist and archive contents. It runs all regression tests, strict marketplace and directory validation and isolated installs from a local copy on both hosts. It compares installed skill files against source, checks generated client installs, validates the extracted directory build and exercises the extracted server through a local HTTP client. The host CLIs may use the network. The script discards disposable profiles.

[Pull request checks](.github/workflows/checks.yml) repeat the public rehearsal with pinned host versions. Raise those pins deliberately.

Complete [behavior checks](EVALUATION.md) and [content review](CONTENT_REVIEW.md). Review the diff, commit messages, new files, binary assets and generated notes manually. Record reviewer, version, results and limitations in the PR. Keep private exclusions and test inputs out of the PR. Stage only intended source changes, including both manifests and CHANGELOG.md. Commit, push the release branch, review the PR and merge it into main. Review **before merging** if the directory tracks main.

## 4. Publish the reviewed commit

```sh
git switch main
git pull --ff-only origin main
git log -1 --format='%H %s'
python3 scripts/release.py check --exclude-file "$EXCLUSIONS"
```

Compare the complete commit ID and final diff with the reviewed change. Copy that 40-character ID below. Use the final main commit, which can differ from the PR head.

```sh
python3 scripts/release.py publish 1.2.0 \
  --reviewed FULL_SHA --exclude-file "$EXCLUSIONS"
```

Publishing requires a clean main branch, the expected origin, matching remote main and a higher version than all remote numeric release tags. The script compares checkout bytes to the reviewed Git objects, scans commit messages, rebuilds and rechecks main immediately before creating the tag. It never force-updates a tag. Verify the [repository release](https://github.com/ManojG1978/pm-unknown-unknowns/releases) and the final verification message. Run `git fetch origin --tags` to bring the newly created tag into your checkout.

To label selected editions, append `--edition-tags skills agensi-free codex-skills server` to the publish command. After verifying the release, the script atomically pushes only the selected edition tags, such as `skills/v1.2.0` and `server/v0.2.0`. Omit unchanged server tags. Existing tags stop publication. To change the server version, update `server/pyproject.toml`, `server/decision_mcp/__init__.py` and regenerate `server/uv.lock` with `uv lock --project server`. Validate the version and package digest against the prior release.

## 5. Choose distribution channels

### Archive-based directory

Check [current eligibility](https://developers.openai.com/plugins/deploy/submission) in the [publisher portal](https://platform.openai.com/plugins). Use `codex-skills` only if skills-only submission is available and the listing will stay that way. Current guidance requires a remote connection in the first upload for a connected listing. A [desktop-only local server](https://developers.openai.com/plugins/deploy/desktop-only) requires separate approval.

For a public remote submission, deploy the [server](server/README.md) first. Verify stable HTTPS and domain ownership. Add a reviewed `distributions/connection.json` with one field named `url` for anonymous calculators. For optional private history, also include `authorizationUrl`, `tokenUrl` and `registrationUrl` for a provider supporting dynamic client registration. Use bare HTTPS endpoints with the server at `/mcp`. No secrets, credentials, custom headers, query strings or placeholder domains. The builder checks syntax. The operator must verify ownership, availability and that the advertised authentication matches the live deployment.

Rebuild with `check --public-only`. Review the connected instructions and `.mcp.json`. Upload the verified `codex-connected` ZIP for skills and tools or `mcp-only` for tools alone. Follow the [review walkthrough](distributions/review.md). Verify the package, domain, tool discovery, access scopes, sign-in, test account, policies and recording before requesting review. Never upload a local preview.

### Repository-based directory

Preserve the current submission on `codex/claude-directory-1.1.0` at `directory/pm-unknown-unknowns`. Do not push to it, change its tracked ref, trigger a rescan or change the listing during an edition build. The community plugin includes a script.

The [directory](https://claude.ai/directory/manage) reads a repository path. For a separately approved future update, extract the verified `directory` ZIP into a new empty `directory/pm-unknown-unknowns` on a new dedicated branch. Compare every file, validate with `claude plugin validate directory/pm-unknown-unknowns --strict --profile directory` and review the diff before selecting that ref in the portal. The source tag alone contains no generated directory folder. The directory review refuses changed text in a plugin that has code blocks. It also refuses a web address that the live version lacks. The builder therefore turns the JSON examples into tables and a test keeps code blocks, shell variables and unlinked format files out of this edition. Another test allows only addresses that are already live. Check [submission guidance](https://claude.com/docs/plugins/submit) and [pre-submission checks](https://claude.com/docs/plugins/pre-submission-checklist) at that time.

### Free skill pack

Use only `agensi-free` and the [listing checklist](distributions/agensi-listing.md). The listing price and review status are separate from this release.

Record the repository release URL, commit, asset digests, portal statuses and live versions separately. A repository release can be live while a directory review is pending. For community installs follow [update instructions](README.md#updating-and-removing) in fresh sessions and replay one prompt per changed skill.

## Recovery

- **Checks fail** — fix the source and rerun `check`. If a private match is reported, inspect the numbered non-comment entry locally. If a real secret escaped, revoke it and follow [security reporting](SECURITY.md). Avoid pasting sensitive logs into public issues.
- **Version or commit mismatch** — inspect `git status`, `git log -1` and `git ls-remote origin`. Review any intervening changes. Never move a published tag.
- **Interrupted publication** — inspect `gh release view v1.2.0` and `git ls-remote origin refs/tags/v1.2.0`. If neither exists, retry publication. If only the script-created tag exists, verify its SHA equals the reviewed commit, rerun checks at that commit, then follow the recovery steps below. If a draft exists, inspect its assets and complete it on the release page after comparing every file. A failed download check can occur after publication. Redownload to an empty directory and compare with your reviewed local files before proceeding.
- **Defect after publication** — pause directory publication if possible. Revert or fix the offending change on a new branch, choose a higher version and repeat the process. Preserve published assets and history.

For recovery **only** when the verified tag exists and no release or draft exists, rebuild the public set at the reviewed commit. Use the release body in `public/RELEASE.md` and attach exactly the files listed in `public/SHA256SUMS` plus the checksum file. Verify every download. If only the edition tag push failed, compare the existing remote refs and push only missing tags from the verified SHA without force.
