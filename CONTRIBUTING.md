# Contributing

Open an issue describing a decision the skill mishandles. Use fictional examples. Keep changes small and avoid instructions that assume a particular provider, grant tool access or turn a hypothesis into evidence.

1. Edit the relevant skill under `plugins/pm-unknown-unknowns/skills/`. Keep changes portable. Host-specific metadata belongs in the manifests.
2. From a clean checkout with Python 3.10 or newer, run `python3 scripts/package.py`. It checks catalog paths, version alignment, metadata and release contents. No package install is required.
3. Run `claude plugin validate . --strict` and `claude plugin validate plugins/pm-unknown-unknowns --strict --profile directory` on a current Claude Code CLI. For Codex, add the checkout with `codex plugin marketplace add .` in a disposable profile and use the install command in the README.
4. Try the cases in [EVALUATION.md](EVALUATION.md) in fresh sessions. Report which host and version you used, what changed and what remains uncertain. Remove private context before sharing output.
5. Submit a focused PR under the MIT license. Keep the changelog current. Stay constructive, respect other contributors and avoid publishing personal details.

## Release

Complete [content review](CONTENT_REVIEW.md) and run `python3 scripts/test_workbench.py`. Use semantic versions. Update both manifests together, refresh the changelog and run the checks above. Review the Git diff and ZIP contents. Tag the reviewed commit as `vX.Y.Z` and attach both ZIP files and SHA256SUMS from dist to its GitHub release. Keep the plugin name and marketplace name stable.

For [OpenAI submission](https://developers.openai.com/plugins/deploy/submission), select Skills only and upload the OpenAI ZIP. For [Claude submission](https://code.claude.com/docs/en/plugins/publish), use this GitHub repository and folder `plugins/pm-unknown-unknowns`. Verify current portal requirements, publisher identity, policies and release approvals for each version. A GitHub release does not update either official listing.
