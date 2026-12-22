# How to find a question worth asking

Manoj Ganapathi’s [Your AI Is Too Polite to Save You: A Field Guide to Finding Unknown Unknowns](https://www.linkedin.com/pulse/your-ai-too-polite-save-you-field-guide-finding-manoj-ganapathi-tqwsc/) introduced the approach. His *Unknown Unknowns PM Playbook* adapted it for product decisions. The plugin applies that playbook to seven product workflows. The audit, evidence register, census, tripwires, surprise review and synthetic scenarios are applications of the method. No external reading or account is needed to run it.

## Start with the decision someone would make today

A useful review changes the action, clarifies why the current action holds, or prevents a test whose answer cannot matter. Choose the shortest route that does one of those things.

- **A reversible choice** needs a recommendation, one trade-off and a way to notice a mistake. If a button saves a private draft, label it accordingly. Check whether people still expect delivery.
- **An allocation** needs a common outcome, a fixed window and the best use of the same capacity. In the [roadmap example](examples/decisions.md#1-one-slot-and-two-good-projects), even a perfect fix gains at most 55 first orders. A competing project reaching 500 shops needs an 11 percentage point gain to tie that ceiling. The estimate is uncertain. Its break-even point is calculable.
- **A contested belief** needs an observation that distinguishes competing explanations. Use the five steps below when the direct check leaves a consequential question open.
- **A return visit** needs the prediction as written before the result. Compare who actually participated, what changed and which outcomes had time to occur. Preserve what a human chose separately from what happened next.

### Capture the baseline

Write “We believe ___ because ___, so we will ___ unless ___.” Ask for the decision maker's actual view. Without that baseline, a surprising idea may be old news. Separate known issues, extensions and possible blind spots. Once you can name a missing fact, give it a test.

The article pairs two moves. First give the model a reason to disagree with a preferred plan. Then look outside the industry for the same relationships between actions and consequences. Keep the moves separate until you can say what each contributed.

## A worked pass through the five steps

Using the [fictional contract review packet](examples/contract-review/brief.md), a team sees checklists and wants faster summaries.

1. **Gate.** Would the team still spend a quarter on speed if the lists persisted? Weigh reach and reversibility. A cheap, reversible copy change may need only a comprehension check. Here a downstream recipient could rely on a report, which warrants deeper inspection.
2. **Break.** Ask who absorbs the cost of a mistake. A coordinator can retry failed inputs, while a recipient keeps a frozen export. A coordinator might support the plan if the recipient could reconcile every file. This is a simulated objection. Ask for the best evidence for the initial plan too.
3. **Jump.** Strip out product nouns. An upstream filter limits what an inspector sees. A downstream copy outlives corrections. In an imagined touring wardrobe, a dresser checks garments on the rack and a crew unpacks a trunk later. A missing garment bypasses inspection. Retrieving it later cannot change the contents already unpacked. What travels with the trunk that the recipient can check?
4. **Filter.** A digital report can be replaced. Physical custody rules would add needless friction. Keep the question about which copy the recipient uses after recovery. Remove the analogy and see whether that observation disappears. If it adds nothing, discard it. A comparison alone contributes zero evidence about customers.
5. **Convert.** Hold speed constant and vary whether a file fails. Hold failure constant and vary speed. If lists follow failures, prototype reconciliation. If lists follow waiting, test faster processing while protecting completeness. Missing timing leaves the funding decision open.

## How much is still missing?

The five steps find a blind spot. They cannot say whether to keep looking. Three further steps close that loop.

1. **Count** before you commit. Compare what separate reviewers found.
2. **Watch** after you commit. Decide in advance which signal should interrupt the plan.
3. **Learn** once the result is in. Ask how each surprise got past you, and look there first next time.

### Count

Ecologists estimate how many species a survey missed from how many turned up only once or twice. Software teams have applied the same reasoning to [defects that inspections missed](https://pure.ul.ie/en/publications/a-comprehensive-evaluation-of-capture-recapture-models-for-estima/). Blind Spot Census applies it to concerns. With `m` separate reviewers of the same ground, `Q1` concerns named by exactly one and `Q2` named by exactly two, it uses the bias-corrected form of [Chao's lower bound](https://gwern.net/doc/statistics/order/capture/2017-chao.pdf).

`unnamed ≈ ((m − 1) / m) × Q1 × (Q1 − 1) / (2 × (Q2 + 1))`

The defect research warns that small review teams can underestimate badly. [Our simulation](evals/README.md#accuracy-of-the-census-estimate) shows the same and also shows the figure overshooting at times. So the skill needs three separate sources including two people, shows the counts and refuses when reviewers covered different ground.

**Why AI passes count once.** A study of seven language models found [their answers far more alike than people's](https://arxiv.org/html/2501.19361v1), even though each scored about as well as a person on originality. Ten personas agreeing is closer to one opinion than ten. Counting them separately would shrink the estimate exactly when the team is most fooled.

**Where to look.** Draw the areas before reading the lists. Tyson Browning's work on [finding unknown unknowns in projects](https://i2insights.org/2019/11/05/detecting-unknown-unknowns-in-projects/) suggests examining the result, process, organization, tools, goals and context. Look hardest where things are complex, changing or described differently by different people. An area nobody examined matters more than any estimate.

### Watch

Some blind spots stay hidden until the plan is running. RAND's Assumption-Based Planning calls the beliefs a plan rests on most heavily [load-bearing, and defines signposts](https://assets.cambridge.org/97805218/06534/excerpt/9780521806534_excerpt.pdf) as events or thresholds showing that a vulnerable one is broken or dangerously weak. Research on adapting to climate change judges such signals partly by [timeliness and reliability](https://research.tudelft.nl/en/publications/designing-a-monitoring-system-to-detect-signals-to-adapt-to-uncer/). A signal that arrives after the last useful action is a verdict.

Decision Tripwires applies both ideas to product plans. Calculate where the plan stops being worth it, then set a level that trips earlier.

`days of notice = (break point − level) ÷ pace per day`

The notice must be longer than the time needed to act. The pace comes from the last two readings, so treat the days as a guide. Levels are fixed before the result. The script rejects a later snapshot that moves one. A crossed level stays fired until a person records a response.

**Beliefs outlive plans.** Two plans that rest on one belief can fail together. When it fails in one, the skill lists the other active plans that rely on it, including those whose own numbers still look fine. Matching uses the identifiers you give. It cannot recognize the same belief in different words.

### Learn

Many surprises were [knowable but not known](https://sloanreview.mit.edu/article/reducing-unwelcome-surprises-in-project-management). Surprise Review sorts each one by how it got through.

| Origin | What happened | Where to look next time |
|---|---|---|
| Raised | Someone named it and it was set aside | The rule for reopening a dismissed concern |
| Held | Someone knew and nobody asked | The list of people you ask |
| Unread | A signal existed and nobody was watching it | The signal, its level and its reader |
| Unfound | Nothing earlier in the records searched | The size and reversibility of the bet |

Unread and raised echo the failures of recognition and prioritization in Max Bazerman and Michael Watkins's account of [predictable surprises](https://www.library.hbs.edu/working-knowledge/three-steps-for-crisis-prevention). The four origins and their remedies are our adaptation and have not been validated as a scale.

Forecasts give the review something fixed to compare with. Write chances before the result, then average the squared error, known as the Brier score. The script rejects a later snapshot that edits, removes or backdates a forecast. Below 20 settled forecasts it reports the score without judging the forecaster.

Count and learn in [the repair visit case](examples/blind-spots/README.md). Watch in [the cheaper plan case](examples/tripwires/README.md).

## Connect the two moves

The objection identifies **who bears the cost**. The jump identifies **what to observe**. Together they give a precise question. After a successful retry, can the recipient identify the current copy and account for every original input? An audit can trace where the answer becomes unknowable. A register can preserve the prediction until evidence arrives.

For a high-stakes choice, give independent reviewers the same neutral packet without one another's conclusions. Compare their predictions against the simplest direct check. Agreement among model responses provides no independent observation. Keep disagreements visible for the human owner.

## Choose an entry point

| Starting material | Skill | Useful output |
|---|---|---|
| Options competing for time, a rollout threshold or a reversible choice | Product Decision | A recommendation, sacrifice and reason to reconsider |
| One bet or puzzling measurement | PM Unknown Unknowns | A rival explanation and a result that changes the bet |
| Several artifacts or a whole journey | Product X-Ray | A trace from promise to outcome, including omissions, workarounds and recovery |
| Lists from several people | Blind Spot Census | Areas nobody examined, concerns one person holds and a rough count still unnamed |
| A commitment, or a belief that just failed | Decision Tripwires | An early signal, level, reader and action, and other plans to reopen |
| A result, or a bet about to start | Surprise Review | Scored forecasts, the origin of each surprise and one change to the next review |
| Findings or a previous review | Discovery Workbench | A dated register with explicit predictions, evidence and decision history |

Use any one independently. An audit can surface a decision to challenge, and a failed test can reopen the audit. In a register, queue excess work, keep unresolved harm visible and revisit overdue items. Separate a changed human decision from a recommendation. Judge a review by a better choice, a useful observation or a cheaper way to resolve uncertainty. Counting clever ideas rewards speculation.
