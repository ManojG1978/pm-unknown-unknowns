# PM Unknown Unknowns

**What question would change your next product decision?**

A product discovery plugin for Codex and Claude Code. Start with one decision, inspect an entire journey or revisit a previous prediction.

| Skill | Try it |
|---|---|
| PM Unknown Unknowns | `$pm-unknown-unknowns What would change this pricing decision?` |
| Product X-Ray | `$product-xray Trace gaps across this spec, funnel and support summary.` |
| Discovery Workbench | `$discovery-workbench Turn these findings into a dated register and local dashboard.` |

[Walk through the fictional contract review case](examples/contract-review/README.md) · [Read the methodology](METHODOLOGY.md)

## Origin

Manoj Ganapathi’s [Your AI Is Too Polite to Save You: A Field Guide to Finding Unknown Unknowns](https://www.linkedin.com/pulse/your-ai-too-polite-save-you-field-guide-finding-manoj-ganapathi-tqwsc/) introduced the approach. His *Unknown Unknowns PM Playbook* adapted it for product decisions. This plugin turns that playbook into three workflows.

## A decision in practice

> Dashboard visits fell 30% in eight weeks. Scheduled exports doubled. Three admins say their teams love the reports. We want to add reminders across the product line. What are we missing?

In this fictional example, the ordinary explanation is that people forget to check the dashboard. A rival explanation is that a single scheduled export now serves an entire team. **Who used a report in the next weekly meeting, even if they never visited the dashboard?**

Compare teams before and after they enabled exports with similar teams that did not. Verify the event definitions first. If report use is invisible, ask recipients about their last meeting.

| What you find | Decision |
|---|---|
| Teams still use reports while visits fall | Skip reminders and protect the handoff to recipients. |
| Use falls and recipients describe forgetting | Try a targeted reminder and stop if it adds noise without improving use. |
| Delivery is known but use is unclear | Check two reporting cycles before committing engineering time. |

## Install from GitHub

Use a current CLI with plugin support. These commands register this community marketplace and install one plugin. Restart your session after installing. Your organization may restrict third-party plugins.

### Codex

```sh
codex plugin marketplace add ManojG1978/pm-unknown-unknowns
codex plugin add pm-unknown-unknowns@manojg-pm-skills
```

In a new conversation, try `$pm-unknown-unknowns What might we be missing in this launch plan?` and supply a redacted brief.

### Claude Code

```sh
claude plugin marketplace add ManojG1978/pm-unknown-unknowns
claude plugin install pm-unknown-unknowns@manojg-pm-skills
```

In a new session, run `/pm-unknown-unknowns:pm-unknown-unknowns` with a brief or ask “Use PM Unknown Unknowns to challenge this pricing proposal.” Include the decision, constraints and available evidence.

### Standalone skill

For a host supporting the Agent Skills format, copy the desired folder from [skills](plugins/pm-unknown-unknowns/skills) into its skills directory. For Codex use `~/.agents/skills/`. For Claude Code use `~/.claude/skills/`. Choose one installation method per host to avoid duplicates.

## How the review works

| Move | What it contributes |
|---|---|
| Gate | Match effort to the cost of reversing the decision and who it affects. |
| Break | Ask who bears a consequence the team might overlook. |
| Jump | Find a distant field with the same causal relationships. Look for a role or signal missing from the brief. |
| Filter | Identify where the analogy fails. Drop it if it changes no measurement or action. |
| Convert | Choose a small test, an alternative explanation, a review point and a reason to reverse course. |

A role-played objection is a hypothesis. An analogy earns a test. Only product evidence can justify committing resources. If a direct check answers the question, use it.

## Updating and removing

For Codex, run `codex plugin marketplace upgrade manojg-pm-skills` and re-add the plugin to install the current version. For Claude Code, run `claude plugin marketplace update manojg-pm-skills` followed by `claude plugin update pm-unknown-unknowns@manojg-pm-skills`. Restart your session.

To remove the plugin, run `codex plugin remove pm-unknown-unknowns@manojg-pm-skills` or `claude plugin uninstall pm-unknown-unknowns@manojg-pm-skills`. For a manual installation, remove only the copied skill folder.

## Trust and project files

Both hosts use the same three skills. The optional Workbench renderer uses Python 3.10+ with the standard library. It reads named JSON snapshots and writes a new offline HTML file with local search and filters. Without file access, request JSON and Markdown in chat. Keep exports private. There are no MCP servers, hooks, network calls by the renderer or publisher telemetry. See [content review](CONTENT_REVIEW.md). Use fictional or redacted information. Your host may have access to connected tools. Model answers vary and can be wrong.

[Releases](https://github.com/ManojG1978/pm-unknown-unknowns/releases) · [Release guide](RELEASING.md) · [Change log](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Privacy](PRIVACY.md) · [MIT license](LICENSE)
