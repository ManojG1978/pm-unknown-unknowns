# PM Unknown Unknowns

**Which option should we pick, what will we give up, and what would change our minds?**

Bring one decision to your assistant. Get a recommendation you can challenge, the evidence behind it and a reason to revisit it. Use a few sentences for a reversible choice. Keep a dated record when the consequences outlast the meeting.

[Install](#install) · [Try six fictional decisions](examples/decisions.md) · [Count what a review missed](examples/blind-spots/README.md) · [Notice in time](examples/tripwires/README.md) · [Replay a rollout review](examples/contract-review/README.md) · [Check that it works](evals/README.md) · [How the method works](METHODOLOGY.md)

## Try a launch decision

Copy this fictional prompt. The numbers are deliberately tricky.

> $product-decision Should we launch the new setup flow? We assigned 1,000 teams to each version. We agreed to ship only if week-one repeat use rose by at least 3 percentage points per assigned team and support requests per assigned team did not rise. On day ten we see 220 repeats among 800 teams shown the new flow, versus 200 among all 1,000 controls. The report drops 200 assigned teams without a display event. Support logged 21 requests in treatment and 18 in control across all assigned teams over the same week.

**A useful answer**

Hold the launch. Keep the existing flow for new teams. Support crossed the agreed limit by three requests per thousand teams. Even a strong result on repeat use cannot clear both conditions.

The apparent lift of 7.5 percentage points compares different populations. Among all assigned teams, treatment repeat use could be anywhere from 22% to 42%. Just ten repeats among the missing teams would put it at the 23% target. Recover those outcomes to learn whether the flow helped. Investigate support demand before asking for a new launch review.

[See what happens when the missing rows arrive](examples/decisions.md#2-the-launch-that-won-on-the-wrong-denominator).

## Choose the question you need answered

| In the meeting | Start with | What to take away |
|---|---|---|
| We have one slot. Which project gets it? | `$product-decision` | A choice, the alternative displaced and where the ranking flips |
| Everyone agrees on the plan. What are we missing? | `$pm-unknown-unknowns` | A competing explanation and an observation that would distinguish it |
| Our dashboard says success. Why do users still need a workaround? | `$product-xray` | A trace across the spec, metrics and research showing where the promise breaks |
| We all listed the risks. Did we look hard enough? | `$blind-spot-census` | Areas nobody examined and a rough count of concerns still unnamed |
| We are committed. How will we know early that it is going wrong? | `$decision-tripwires` | A signal, level, reader and action, and other plans that share the belief |
| The launch surprised us. Could we have known? | `$surprise-review` | Each surprise traced to its earliest signal and one change to how you look |
| What did we learn since the last review? | `$discovery-workbench` | A dated comparison of predictions, observations, human decisions and outstanding checks |

Use one skill at a time or pass the answer into another. No dashboard or file access is needed to make a decision. In hosts with slash commands, replace `$product-decision` with `/pm-unknown-unknowns:product-decision` and use the same prefix for the other skills. You can also ask for the skill by name.

## How many risks has nobody named?

Ask an assistant for blind spots and it returns a list. Ask again and it returns a longer one. Neither tells you when to stop. The overlap between lists written separately does.

> $blind-spot-census Four of us listed launch risks before comparing notes. We all covered setup, billing and support. We named 11 in total. Six came from one person only and two from exactly two people. We also asked an AI model to play five personas, and they all raised the same three. We lock the plan on Friday. Have we looked hard enough?

**A useful answer**

Look once more before Friday. So many single mentions suggest roughly four risks these reviewers could still name. The five personas count as one source at most, because one model agreeing with itself confirms nothing. Start with the six risks that one person holds, and ask which areas nobody covered.

The figure is rough and usually low. [A simulation you can rerun](evals/README.md#accuracy-of-the-census-estimate) shows how far off it gets. With fewer than three separate sources the skill gives no number.

After the launch, `$surprise-review` compares what happened with forecasts recorded beforehand. It asks whether someone raised the problem, someone knew and was never asked, a signal went unread, or nothing earlier could be found. Each answer changes where the next review looks. [Follow one team through both steps](examples/blind-spots/README.md).

## Will you notice in time?

A price cut stops paying once 60 existing customers switch to the cheaper plan. Monthly revenue would show the loss after it happened.

> $decision-tripwires We are cutting our plan from 50 to 40. We sell 100 a month and expect 140. Billing reports plan changes every Monday, and pausing the offer takes five days. How will we know early enough that this is going wrong?

**A useful answer**

Watch switches in the Monday report. Fire at 30, well before the gain disappears at 60. Name who reads the report and who can pause the offer. If the count climbs by two a day, 30 leaves about 15 days to do a five-day job. Agree on the level now, since a team looking at a bad number will want to move it.

When a belief fails, ask which other plans rest on it. The skill compares the plans you name and lists the ones to reopen, including those whose own numbers still look fine. [Follow one belief through three plans](examples/tripwires/README.md).

## Check that it works

You can rerun every check in [evals](evals/README.md). It holds unit tests that try to cheat the scripts, the accuracy simulation, and twenty-nine behavior cases that compare answers with and without the plugin. In the latest full run, on 26 of them, answers scored 92% with the plugin and 76% without. Ten cases improved, fifteen tied and one got worse. On nine prompts we had not tuned against, the scores were 92% and 84%. Three more after the last edit showed no gain. The page lists every score, including where the plugin adds nothing. [Pull request checks](.github/workflows/checks.yml) repeat the tests, both hosts' installs and strict marketplace validation.

## Bring your own decision

Start with what you have. Leave gaps visible. For a small change, “Should this button say Save or Send? It saves a private draft” is enough.

```text
$product-decision By [date], we need to choose between [options].
Today we would [current plan] because [belief].
We want [outcome] for [people] over [window].
We can spend [capacity]. We cannot compromise [guardrail].
Here is what we observed [source, counts, who is missing].
Recommend one move. Which alternative loses, and what would change your call?
```

Before committing a quarter, ask “Would any plausible result change our plan in time?” Drop a test if every answer leads to the same action. After committing, keep the original prediction and bring back the result, even if the team stayed the course.

### Bring a previous decision into the room

If you have a register, supply the relevant snapshot or paste a redacted excerpt. Try this before treating a past decision as a precedent.

> $product-decision Compare this choice with the most relevant earlier finding. What did we predict, what actually happened and which difference makes that lesson unsafe to reuse? Cite the finding ID. If the record contains only a decision, say what outcome is still missing.

For example, a previous team may have paused rollout because mock recipients missed files. That tells you what to verify in a new workflow. It cannot tell you whether the fix worked. The plugin has no background access to your history.

## From a meeting to a follow-up

In the [fictional contract review case](examples/contract-review/README.md), all 380 drafts have approval. The team submitted 400 files. The distinction matters because a recipient can rely on a report that silently omits inputs. A mock exercise leads the product lead to pause expansion. It leaves a separate funding decision open.

[Run the local dashboard](examples/contract-review/README.md#open-the-interactive-example) and filter by **follow-up**. The rollout decision is closed. The team still owes a check that every file can be accounted for. With a previous snapshot, **updated** shows new history and **changed** identifies human decisions that departed from the original plan.

<a id="install-from-github"></a>

## Choose an edition

The seven skills work without a server. Start with a brief in chat. Add the calculator connection when comparing numbers often, or a local dashboard when you need a review file.

| Goal | Choose | What leaves the conversation |
|---|---|---|
| Challenge a bet or run a review in chat | Text-only skills, free pack or script-free directory edition | No added tools. Save a snapshot yourself. |
| Keep an offline dashboard | Community install below | Named local JSON and HTML files when requested |
| Check the arithmetic repeatedly | MCP-only connection or connected skills | Tool arguments go to the configured server. Local previews use loopback. |
| Revisit earlier decisions across sessions | Local process with a private journal, or hosted sign-in | Approved records go to local storage or the configured account. |

The [release guide](RELEASING.md) maps ZIPs to their contents. Preview packages are for local testing. There is no public server bundled with the plugin.

### When more buyers mean less revenue

> We sell 100 plans a month at 50. At 40 we forecast 140 sales. Eighty current buyers might move to the new price. Should we launch?

**Hold the broad rollout.** New sales rise from 5,000 to 5,600. Eighty switches cost 800, leaving a loss of 200 before costs. At 60 switches the entire gain disappears. Instead of asking prospective buyers alone, test how often existing buyers switch. Track refunds and support costs over the same window.

> We also approved extra onboarding capacity because we expected those 140 sales. What should we reopen?

Check which choices share the sales forecast. A pricing reversal puts the capacity decision back on the agenda. Only a documented staffing decision closes it. Keep its review date visible. With the optional journal, link the belief to both decisions, attach the contradictory evidence and ask for affected decisions. In chat, bring back the previous snapshot.

### Try the calculators on your computer

From a checkout with `uv` installed, start the [server](server/README.md) in one terminal.

```sh
cd server
uv run --locked --no-dev python -m decision_mcp
```

In another terminal, register the local endpoint with a compatible client. For example, run `codex mcp add pm-decisions --url http://127.0.0.1:8000/mcp`. Start a fresh session and request `calculate_cannibalization` for the example above. Remove the connection with `codex mcp remove pm-decisions` and stop the server with Ctrl+C. Skip manual registration if using a connected package. Local defaults expose eight calculators and save no records.

### Keep a journal without hosting

On a personal machine with POSIX permissions, let the client start a private process. From the repository root, choose this instead of the HTTP setup above.

```sh
uv sync --directory server --locked --no-dev
codex mcp add pm-decisions -- uv run --directory "$PWD/server" --locked --no-dev python -m decision_mcp --stdio --local-journal
```

Start a fresh session. Try “Draft a decision record for the pricing pilot. Show me exactly what you would store before saving.” After approving, restart and ask “Find my pricing pilot and tell me which observation would reverse it.” Register only with a trusted client. The journal belongs to the operating system account and persists after removing the connection. See [storage and deletion](server/README.md#private-process-without-hosting).

## Install

Use a host with plugin support and permission to add a community marketplace. Choose the command block for the executable you use. Restart the session afterwards and try the launch prompt above.

**For dollar-prefixed skills**

```sh
codex plugin marketplace add ManojG1978/pm-unknown-unknowns
codex plugin add pm-unknown-unknowns@manojg-pm-skills
```

**For namespaced slash commands**

```sh
claude plugin marketplace add ManojG1978/pm-unknown-unknowns
claude plugin install pm-unknown-unknowns@manojg-pm-skills
```

**For a standalone skill** copy its entire [skill folder](plugins/pm-unknown-unknowns/skills) to the host's skills directory. Keep its references and scripts together. Choose one installation method per host to avoid duplicates.

## Updating and removing

Use the row matching your installation. Restart the session afterwards. For a manual installation, replace or remove only the folder you copied. Keep your private snapshots separately.

| Command style | Update in order | Remove |
|---|---|---|
| Dollar prefix | `codex plugin marketplace upgrade manojg-pm-skills` then repeat the plugin add command | `codex plugin remove pm-unknown-unknowns@manojg-pm-skills` |
| Slash prefix | `claude plugin marketplace update manojg-pm-skills` then `claude plugin update pm-unknown-unknowns@manojg-pm-skills` | `claude plugin uninstall pm-unknown-unknowns@manojg-pm-skills` |

## Evidence and privacy

Use fictional or redacted material. An imagined objection or analogy can suggest a test. It supplies no customer evidence. Check the arithmetic, the source and the people excluded from the analysis. A human owns the decision.

Four optional scripts need `python3` version 3.10+ and its standard library. Each reads the JSON files you name and can create a new offline HTML file. Both contain the history in plain text. The scripts send nothing. The community install adds no hooks, remote services or telemetry. For connected editions, inspect the endpoint and [privacy terms](PRIVACY.md) before sending data. Your assistant and any connected tools have their own permissions and data policies.

The method builds on Manoj Ganapathi’s [original field guide](https://www.linkedin.com/pulse/your-ai-too-polite-save-you-field-guide-finding-manoj-ganapathi-tqwsc/) and *Unknown Unknowns PM Playbook*.

[Privacy](PRIVACY.md) · [Security](SECURITY.md) · [Tests and evidence](evals/README.md) · [Behavior checks](EVALUATION.md) · [Contributing](CONTRIBUTING.md) · [Content review](CONTENT_REVIEW.md) · [Releases](https://github.com/ManojG1978/pm-unknown-unknowns/releases) · [Release guide](RELEASING.md) · [Change log](CHANGELOG.md) · [License](LICENSE)
