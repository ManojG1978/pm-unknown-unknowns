# Changelog

## 1.4.2 — 2026-12-22

**A second fix for the Claude directory edition.** The community editions behave as in 1.4.1.

- The directory did not accept 1.4.1 because its guide linked to pages that the live version does not link to. The guide now uses only addresses already in the live version, and a new test keeps it that way.
- Three skills in the text editions now name their references folder instead of linking a file, because a file name ending in `.md` can read as a web address.

## 1.4.1 — 2026-12-22

**A fix for the text editions.** The community editions for both hosts behave exactly as in 1.4.0.

- The text editions of Blind Spot Census, Decision Tripwires and Surprise Review now point to their JSON formats. In 1.4.0 the format files were included but no skill mentioned them.
- Each JSON example in the text editions is now a table of keys and example values. The Claude directory did not accept 1.4.0 because its automated review refuses changed text in a plugin that has code blocks. A new test keeps them out.

## 1.4.0 — 2026-12-22

**Did we look hard enough, will we notice in time, and could we have known?** Three new skills cover the time before, during and after a commitment. This release includes everything listed under 1.3.0, which was not released separately.

- **Blind Spot Census** compares concerns that people listed separately. It shows areas nobody examined and gives a rough count of concerns still unnamed.
- **Decision Tripwires** names the beliefs a plan rests on and gives each an early signal, a level, a reader and an action. Its script rejects a level that moves after the result. When a belief fails, it lists the other active plans you supply that rest on it. [Follow a price cut and three other plans](https://github.com/ManojG1978/pm-unknown-unknowns/blob/v1.4.0/examples/tripwires/README.md).
- **Surprise Review** scores forecasts recorded before a launch and traces each surprise to its earliest signal.
- **Decision server 0.2.0** adds `estimate_unseen` and `score_forecasts`, tested against the same expected answers as the local scripts.
- **Product Decision** holds to a limit agreed before the results, bounds missing outcomes and answers small wording questions briefly. **Product X-Ray** also starts when you ask if a headline number is safe to report.
- **Tested in the open.** On 26 prompts, answers scored 92% with the plugin and 76% without. Ten improved, fifteen tied and one got worse. On nine prompts we had not tuned against, the scores were 92% and 84%. Three more after the last edit showed no gain. [Every score and its limits](https://github.com/ManojG1978/pm-unknown-unknowns/blob/v1.4.0/evals/README.md#recorded-results).

**Upgrading from 1.2.0** — Existing registers and journals work unchanged. All skills work in chat. The optional scripts need `python3` 3.10 or newer.

## 1.3.0 — 2026-12-22

Included in 1.4.0 and not released separately. **Did we look hard enough, and could we have known?** Two new skills close the loop around finding blind spots.

- **Blind Spot Census** compares concerns that people listed separately. It shows areas nobody examined and gives a rough count of concerns still unnamed. All AI passes count as one source. It gives no number when the lists cannot support one.
- **Surprise Review** scores forecasts recorded before a launch and traces each surprise to its earliest signal. Its script rejects forecasts that were edited or backdated between snapshots.
- [Follow a fictional pilot](https://github.com/ManojG1978/pm-unknown-unknowns/blob/v1.4.0/examples/blind-spots/README.md) from eight lists of concerns to four surprises.
- [Check the plugin yourself](https://github.com/ManojG1978/pm-unknown-unknowns/blob/v1.4.0/evals/README.md) with tests, an accuracy simulation and fourteen behavior cases that compare answers with and without the plugin. The first recorded run scored 88% with the plugin and 77% without. Two of the fourteen cases got worse, and one still does after a fix and a re-run. Every case is listed.
- **Product Decision** holds to a limit agreed before the results and bounds missing outcomes. It and **Product X-Ray** describe more clearly when to start.
- Pull requests now run the tests, both hosts' installs and strict marketplace validation.

**Upgrading from 1.2.0** — Existing registers and journals work unchanged. Both new skills work in chat. Their optional scripts need `python3` 3.10 or newer.

## 1.2.0 — 2026-12-18

**Would the same decision survive a second look?** Compare the forecast with later evidence and see which other choices depended on the same belief.

- Choose a script-free four-skill pack, community dashboard, standalone server or connected client. Existing community installs stay self-contained.
- Use six calculators for break-even, pricing, sensitivity, scenario comparisons, cohort overlap and experiments with missing outcomes.
- Run the optional private journal on a personal computer without hosting. A separate HTTP deployment supports scoped sign-in. Review shared assumptions, record outcomes, export or delete records.
- Verify the distribution inventory and checksums. Public builds exclude local connection previews. No hosted service or marketplace approval is included.

## 1.1.0 — 2026-12-18

**Which project gets the only slot, and what evidence would change the call?** Start with `$product-decision` or `/pm-unknown-unknowns:product-decision` and bring the options, deadline and one constraint.

- **Product Decision** compares what each option gains and gives up. It checks experiment results against the original launch criteria.
- **PM Unknown Unknowns** separates decisions that can move independently. A rollout pause can leave a funding choice open.
- **Product X-Ray** checks who disappears from a metric and calculates how much two groups could overlap when individual records cannot be linked.
- **Discovery Workbench** shows new and updated findings since the previous snapshot. A closed decision can still have a safeguard due for review.

Try [six fictional product decisions](https://github.com/ManojG1978/pm-unknown-unknowns/blob/v1.1.0/examples/decisions.md) or replay the rollout case across all four skills.

**Upgrading from 1.0.0** — Existing snapshots work unchanged. Update the renderer before opening a snapshot that uses the new optional `follow_up` field. Review dates use the snapshot day. The dashboard sends no reminders.

## 1.0.0 — 2026-12-16

First release of PM Unknown Unknowns, Product X-Ray and Discovery Workbench for both hosts. Includes an optional offline dashboard, methodology, a three-part fictional contract review case and reproducible host-specific archives.
