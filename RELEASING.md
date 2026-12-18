# Publishing a plugin update

One source repository serves both hosts. One version covers all skills. Keep the repository, plugin ID `pm-unknown-unknowns`, marketplace ID `manojg-pm-skills` and plugin folder stable.

| Command | What changes |
|---|---|
| `python3 scripts/release.py check` | Runs local checks and writes a preview to ignored `dist/vX.Y.Z/`. |
| `python3 scripts/release.py prepare X.Y.Z --summary "Public change summary"` | Checks the proposed version in a temporary copy. On success writes both manifests, the changelog and preview files locally. |
| `python3 scripts/release.py publish X.Y.Z --reviewed FULL_SHA --exclude-file FILE` | Rebuilds the reviewed commit, creates a tag and release, then downloads and compares the published assets. |

Only `publish` writes to the remote repository. No command commits changes, pushes a branch, authenticates to a vendor portal or accepts publisher terms. A merge to a branch tracked by the repository-based directory can trigger directory review independently of this script.

## 1. Set up once

Run commands from the repository root. Use `python3` version 3.10+, `git`, current `codex` and `claude` executables with plugin support, and `gh` with repository write access for publication. The scripts use the standard library. Run `gh auth status` and confirm the intended publishing account. Use a full clone with the original repository as `origin`.

Keep a private UTF-8 text file **outside the checkout**. Add one literal per line for confidential names, internal product language, sensitive hostnames and disallowed brand names. Blank lines and lines starting with `#` are ignored. Matching is case-insensitive and includes substrings. Never put credentials in the list. Use your own location if needed.

```sh
EXCLUSIONS="$HOME/.config/pm-unknown-unknowns/exclusions.txt"
python3 scripts/release.py check --exclude-file "$EXCLUSIONS"
```

Local checks and preparation automatically use this default path if present. For publishing, pass a nonempty file explicitly. Set the shell variable again in a new terminal. Without it, local checks cover only common credential formats and personal paths. A clean scan cannot establish trademark clearance, permission to publish or absence of all secrets. Read the [content checklist](CONTENT_REVIEW.md) before pushing anything.

## 2. Prepare on a release branch

Start from updated main. Choose a higher numeric version with no leading `v`. Use a patch for fixes, minor for compatible capabilities and major for breaking changes. The examples below assume a patch from 1.0.0. Substitute the real version, summary and branch.

```sh
git switch main
git pull --ff-only origin main
git switch -c release/1.0.1
```

Make the intended changes. For a new skill add its folder under `plugins/pm-unknown-unknowns/skills/`, register it in `SKILLS` in `scripts/package.py` and explicitly list any bundled resources in `common`. Follow the existing double-quoted description and interface format. Include a matching name, a useful trigger, a nonempty body and an invocation in `agents/openai.yaml`. Update both READMEs, examples, privacy disclosures and behavior checks as appropriate.

```sh
python3 scripts/release.py prepare 1.0.1 \
  --summary "Clarify how to interpret inconclusive product tests." \
  --exclude-file "$EXCLUSIONS"
git diff --check
git status --short
git diff
```

The summary becomes the newest entry in [CHANGELOG.md](CHANGELOG.md). Edit that entry for longer public notes. After edits, use `check` again. Running `prepare` twice for the same version is rejected.

## 3. Review before merging

```sh
python3 scripts/release.py check --exclude-file "$EXCLUSIONS"
cd dist/v1.0.1
cat RELEASE.md
shasum -a 256 -c SHA256SUMS
unzip -l pm-unknown-unknowns-openai-1.0.1.zip
unzip -l pm-unknown-unknowns-claude-1.0.1.zip
cd ../..
```

Alternatively use `sha256sum -c SHA256SUMS` if needed. Ignore stale files from earlier builds. The publisher uses only the two exact versioned ZIP names and SHA256SUMS from a fresh temporary build. RELEASE.md supplies the release body.

The runner checks commit messages, tracked and nonignored untracked files, manifest alignment, catalogs, skill metadata, the package allowlist and archive contents. It runs all regression tests, strict marketplace and directory validation and isolated installs from a local copy on both hosts. It compares installed skill files against source. The host CLIs may use the network. The script discards disposable profiles.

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
python3 scripts/release.py publish 1.0.1 \
  --reviewed FULL_SHA --exclude-file "$EXCLUSIONS"
```

Publishing requires a clean main branch, the expected origin, matching remote main and a higher version than all remote numeric release tags. The script compares checkout bytes to the reviewed Git objects, scans commit messages, rebuilds and rechecks main immediately before creating the tag. It never force-updates a tag. Verify the [repository release](https://github.com/ManojG1978/pm-unknown-unknowns/releases) and the final verification message. Run `git fetch origin --tags` to bring the newly created tag into your checkout.

## 5. Update both directories

### Archive-based directory

1. Sign in to the [plugin portal](https://platform.openai.com/plugins) under the publisher organization. For a first submission create a plugin and choose **Skills only**. For updates open the existing plugin and upload a new package version there.
2. Use the verified `pm-unknown-unknowns-openai-X.Y.Z.zip`. Check its digest against SHA256SUMS. The source archive and the other host’s ZIP have different layouts.
3. Review imported metadata, skills, icons, support, license and privacy links. Resolve automated findings, complete the required declarations and submit for review.
4. When approved, publish the package version and verify the live listing. [Package submission instructions](https://developers.openai.com/plugins/deploy/submission) require a new ZIP for bundled skill changes.

### Repository-based directory

1. In the [developer portal](https://claude.ai/directory/manage), submit the repository `ManojG1978/pm-unknown-unknowns` and folder `plugins/pm-unknown-unknowns`. Choose the tracked reference deliberately. Tracking main allows future merges to trigger checks. A tracked release tag requires changing the tracked reference for each new version.
2. For an existing listing, check the tracked reference and version. Use **Check for new commits** if needed. The optional push webhook can speed up detection. The corresponding ZIP is a downloadable build for verification. The directory reads the repository.
3. Check validation, security scan and review results. Use **Publish** or **Publish update** when required. Confirm the portal’s actual auto-publish setting. A reviewer may be required on every version.
4. Verify the live version and directory install. See [submission and updates](https://claude.com/docs/plugins/submit) and [pre-submission checks](https://claude.com/docs/plugins/pre-submission-checklist).

Record the repository release URL, commit, asset digests, portal statuses and live versions separately. A repository release can be live while a directory review is pending. For community installs follow [update instructions](README.md#updating-and-removing) in fresh sessions and replay one prompt per changed skill.

## Recovery

- **Checks fail** — fix the source and rerun `check`. If a private match is reported, inspect the numbered non-comment entry locally. If a real secret escaped, revoke it and follow [security reporting](SECURITY.md). Avoid pasting sensitive logs into public issues.
- **Version or commit mismatch** — inspect `git status`, `git log -1` and `git ls-remote origin`. Review any intervening changes. Never move a published tag.
- **Interrupted publication** — inspect `gh release view v1.0.1` and `git ls-remote origin refs/tags/v1.0.1`. If neither exists, retry publication. If only the script-created tag exists, verify its SHA equals the reviewed commit, rerun checks at that commit, then use the command below. If a draft exists, inspect its assets and complete it on the release page after comparing every file. A failed download check can occur after publication. Redownload to an empty directory and compare with your reviewed local files before proceeding.
- **Defect after publication** — pause directory publication if possible. Revert or fix the offending change on a new branch, choose a higher version and repeat the process. Preserve published assets and history.

For recovery **only** when the verified tag exists and no release or draft exists, run from the repository root with the actual version.

```sh
gh release create v1.0.1 --verify-tag --title "PM Unknown Unknowns 1.0.1" \
  --notes-file dist/v1.0.1/RELEASE.md \
  dist/v1.0.1/pm-unknown-unknowns-openai-1.0.1.zip \
  dist/v1.0.1/pm-unknown-unknowns-claude-1.0.1.zip dist/v1.0.1/SHA256SUMS
```
