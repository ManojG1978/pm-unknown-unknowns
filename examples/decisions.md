# Six decisions to try before your next product review

Every scenario, number and follow-up here is fictional. Copy a prompt into a fresh conversation before reading the sample answer. Then change one fact. Does the recommendation move for the right reason?

[Roadmap](#1-one-slot-and-two-good-projects) · [Launch](#2-the-launch-that-won-on-the-wrong-denominator) · [Pricing](#3-the-buyer-can-make-the-bill-look-better) · [Automation](#4-faster-replies-and-a-longer-queue) · [Retirement](#5-the-feature-used-once-a-year) · [Copy](#6-a-decision-small-enough-to-make-now)

## 1. One slot and two good projects

> $product-decision We want more new shops to place a first order in the next 30 days. We have one slot and equal implementation costs. Our default is to fix an import error. At most 75 new shops will encounter it and 20 of those will order anyway. Alternatively we could offer guided setup to 500 shops. Planning assumes it raises the first-order rate by 8 to 14 percentage points. We must choose today. What would you fund?

**Fund guided setup if the planning range is credible and we value upside.** Defer the import fix for one cycle. The best case for the fix is unusually easy to bound. Even if the error disappears and every remaining affected shop orders, we gain at most 55 first orders.

| Compared with continuing as today | Additional shops placing a first order in 30 days |
|---|---:|
| Perfect import fix | At most 75 − 20 = 55 |
| Guided setup at 8 points | 500 × 0.08 = 40 |
| Guided setup at 11 points | 500 × 0.11 = 55 |
| Guided setup at 14 points | 500 × 0.14 = 70 |

**Where I could be wrong.** At the low end, the fix wins if it recovers at least 41 orders. The range tells us nothing about the likelihood of each outcome. Before the slot locks, check whether the estimate covers everyone offered guidance or only those who finish it. A completion-only estimate could reverse the ranking.

**Change one fact.** Only 200 shops can be offered guidance this month. At 14 points that buys at most 28 incremental orders within the planning range. If the team has credible evidence that the fix recovers 35, switch to the fix. If all it has is the ceiling of 55, the winner is still uncertain.

## 2. The launch that won on the wrong denominator

> $product-decision We assigned 1,000 teams per arm to a setup experiment. Our written rule requires at least +3 percentage points in week-one repeat use per assigned team and no increase in support requests per assigned team. All teams have had a full week. Treatment shows 220 repeat teams among 800 with a display event. The other 200 are missing from the report. Control shows 200 repeats among 1,000. Support logged 21 treatment requests and 18 control requests across all assigned teams in week one. Ship?

**Hold. Keep the old setup flow.** The support limit failed. Shipping would trade extra support demand for an improvement whose size we still cannot determine from this report.

- The headline compares 220/800 with 200/1,000. That gives 27.5% versus 20%, but selection into the first denominator happened after assignment.
- If none of the missing teams repeated, treatment reaches 22%. If all did, it reaches 42%. These are logical bounds. They say nothing about statistical precision.
- The launch target is 230 repeat teams. Ten more would clear it. Support is already at 21 versus 18 requests per thousand. The team chose a strict operational rule. Three extra requests alone cannot establish a durable increase.

**Return with this follow-up.**

> The assignment log now accounts for everyone. Of the 200 missing teams, 15 repeated. The support counts were verified. The product lead kept the old flow. What did we learn and what should go in the decision log?

**Record the actual choice.** The lead kept the old flow. Treatment reached 235/1,000, a gain of 3.5 points. The repeat-use requirement passed. The support requirement failed. Preserve both findings. Before another trial, check whether requests cluster around one recoverable step. Changing the rule after seeing results would answer a different question.

## 3. The buyer can make the bill look better

> $pm-unknown-unknowns We plan to replace a flat 400 credits per team per month with 2 credits per report. The median team runs 250 reports. Managers control budgets, analysts generate reports and shift leads use them. Managers say smaller teams want a fairer price. What are we missing before we change every renewal?

**Keep existing renewals while checking which reports would disappear.** At unchanged usage a team running 250 reports would pay 500 credits. The bill breaks even at 200. A manager could cut 50 runs, hold the bill flat and still make the product worse for every shift.

The optimistic explanation is that analysts would remove duplicate runs. The rival is that managers would restrict access and shift leads would reuse stale reports. Both predict fewer runs. Average bill size cannot distinguish them. The median alone also cannot tell us total revenue.

**Proposed check.** For one full monthly cycle, use a simulated bill with consenting teams above and below 200 runs. Keep actual charges unchanged. Have managers flag runs they would drop, then ask shift leads separately which decisions used those runs. Compare like shifts and reporting schedules. Mark decisions with no current replacement. Protect report contents.

- If the flagged runs duplicate current information, explore a capped, opt-in pilot.
- If the cuts remove a shift's only fresh report, test an included allowance or keep the flat plan.
- If intended cuts cannot be linked to use, keep the existing terms. Stated intent alone cannot establish renewal behavior.

A pricing owner is unassigned. A useful review point is the next renewal planning meeting. Ask who has authority to stop a pilot if a shift loses essential information.

## 4. Faster replies and a longer queue

> $product-xray We have one more week of pilot capacity. Should we expand automatic replies? The spec closes a request when the first answer is sent. A return within seven days opens a new ticket. Two routing paths share the same answer library. Last month, before the pilot, 600 of 1,000 original requests got an answer within an hour and 100 originals had at least one return. This month 900 of 1,000 got a fast answer and 250 originals had a return. Both cohorts have seven days of follow-up. The dashboard calls every closed ticket resolved. Our sample of comments covers only people who returned.

**Keep the pilot bounded.** Spend the week checking repeat work before extending either routing path. Fast answers rose from 60% to 90%. Originals with a return rose from 10% to 25%. The two months may differ in difficulty. A returning user could be asking a new question.

**Trace the handoff.** On the ordinary path, the user gets an answer, completes the task and leaves. On the recovery path, an incomplete answer closes the original ticket and the same problem starts over under a new ID. Both paths can score a fast closure. A shared answer library can repeat the same error across routes.

**The missing join matters.** Of the 900 fast answers this month, between 150 and 250 had a return. At most 100 returns could belong to slow answers. We cannot claim that exactly 250 fast answers failed. Silence could also mean abandonment.

**Proposed check.** Sample original requests across both routes, answer speeds and return states. Match issue type and difficulty across months. Use authorized, redacted task records to distinguish completion, repeat work and unknown outcomes. Check the answer version for shared errors. If task completion holds and returns concern new questions, consider one more route with manual fallback. If errors recur across routes, withdraw the affected answer from both pending review. If completion remains invisible, hold expansion. A proposed support lead should review at week’s end.

## 5. The feature used once a year

> $product-decision We can retire an export used by only 12 of 2,000 active accounts last month. Maintaining it takes six engineering days each quarter. We need those days for search. A support note says some teams export at annual handover. We have 90 days of usage logs and no inventory of scheduled jobs. Retire it this quarter?

**Keep the export for now.** Search gives up six days this quarter. The 0.6% monthly use rate cannot answer how many teams rely on an annual handover. If a team misses its only chance to export before access changes, restoring the menu item later may come too late.

**Do the cheap work first.** Before the planning deadline, inspect authorized schedule definitions and handover instructions, including jobs with no recent run. Ask whether a replacement preserves the fields, permissions and timing each workflow needs. A dry run with dummy records can test compatibility. It cannot establish the number of dependent accounts.

**When to stop maintaining it.** If all identified dependencies have a verified alternative and the inventory covers the annual cycle, propose a staged retirement with notice, an owner and a restore path. Halt on the first blocked handover. If coverage stays partial, keep the export and set the next review at the handover window. Avoid spending a year waiting if the schedule inventory settles the question now.

## 6. A decision small enough to make now

> $product-decision Our button says “Send”. It saves a private draft and nobody receives anything. Should we change it? We can undo the label tomorrow.

**Use “Save draft”.** It takes one extra word to describe the actual result. In the next walkthrough ask who can see the draft after the click. If people still expect delivery, add a private-draft confirmation and check the sharing step.

That is enough. No register is needed unless confusion persists.

---

Want to see the evidence before the sample answer? Start with the [unanswered rollout packet](contract-review/brief.md), then use the [replay instructions](contract-review/README.md).
