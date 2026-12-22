# Contributing

Open an issue describing a decision the skill mishandles. Use fictional examples. Keep changes small and avoid instructions that assume a particular provider, grant tool access or turn a hypothesis into evidence.

1. Edit the relevant skill under `plugins/pm-unknown-unknowns/skills/`. Keep changes portable. Host-specific metadata belongs in the manifests.
2. From a clean checkout with `python3` version 3.10 or newer, run `python3 scripts/package.py`. It checks catalog paths, version alignment, metadata and release contents. No package install is required.
3. Run `claude plugin validate . --strict` and `claude plugin validate plugins/pm-unknown-unknowns --strict --profile directory` using the slash-command host. For the dollar-prefixed host, add the checkout with `codex plugin marketplace add .` in a disposable profile and use the install command in the README.
4. Run `python3 -B -m unittest discover -s scripts`. If a skill changed, run its [behavior cases](evals/README.md) and add one for the problem you fixed. Try the manual cases in [EVALUATION.md](EVALUATION.md) in fresh sessions. Report which host and version you used, what changed and what remains uncertain. Remove private context before sharing output.
5. Submit a focused PR under the MIT license. Keep the changelog current. Stay constructive, respect other contributors and avoid publishing personal details.

## Release

Use the [release guide](RELEASING.md) to prepare both manifests, run local checks, publish verified release assets and review the selected distribution channels. Run `python3 scripts/release.py check` for a local rehearsal. Complete [content review](CONTENT_REVIEW.md) before merging changes into a branch tracked by a marketplace.

For edition changes, edit the canonical skills and the transformations in `scripts/editions.py`. Keep private inputs out of test fixtures. Run `python3 -B -m unittest discover -s scripts`, then from `server/` run `uv run --locked python -B -m unittest discover -s tests`. The full release check also tests the extracted server. Use `python3 scripts/release.py check --public-only` from the root to verify the public output separately.
