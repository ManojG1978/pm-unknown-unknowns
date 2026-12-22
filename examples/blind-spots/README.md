# Repair visits | Is the list long enough?

A field repair service has eight lists of concerns and three days to decide on a national launch. Is it safe to stop looking? Six weeks later the pilot results arrive. Which surprises could the team have caught?

Every company, person, number and event is fictional. [The method](../../METHODOLOGY.md#how-much-is-still-missing) explains the arithmetic and its limits.

## Before the decision

Give a fresh session [the brief](brief.md) only.

> $blind-spot-census We lock this launch on 15 May. Compare the separate lists in the brief. Have we looked hard enough, and who should look next?

In hosts with slash commands use `/pm-unknown-unknowns:blind-spot-census`.

**A useful answer**

Hold the national launch and start with one region. Nobody has examined service contracts, and only one person looked at billing. Ask someone who handles contracts before 15 May.

| What the lists show | Count |
|---|---:|
| Separate sources across the shared scope, with three assistant passes pooled into one | 5 |
| Distinct concerns in that scope, after rejecting one | 11 |
| Named by exactly one source | 6 |
| Named by exactly two | 2 |
| Rough count still unnamed, `4/5 × 6 × 5 / (2 × 3)` | 4 |
| The same figure if one pair of single mentions is really one concern | 1.2 |

Another general review is worth running if it can finish in time. The figure is rough. It says nothing about contracts or billing, which most reviewers never examined.

**The trap.** All three assistant passes named long jobs being moved repeatedly. That is one voice speaking three times. Count each pass separately and the estimate drops from 4 to about 1.7, which would make the team feel finished too early.

**The quiet finds.** The dispatcher alone knew that two-person jobs are linked by hand. The billing analyst alone knew how fees are raised. Single mentions are where one person holds something the rest lack.

## After the pilot

Add [the follow-up](follow-up.md) and the forecasts [recorded on 1 June](before.json).

> $surprise-review Score our forecasts, trace each surprise to its earliest signal and tell me what to change before we extend the rollout.

**A useful answer**

Keep the rollout at one region until billing is fixed. Three of four surprises had an earlier signal, noticed a median of 50 days late.

| Surprise | Origin | Days earlier | Change to propose |
|---|---|---:|---|
| Second call-out fee | raised, then set aside | 35 | Write what would bring a dismissed concern back |
| Calls about the technician | unread in April call notes | 50 | Give one role the call notes to read each week |
| Depot shut on Fridays | held by the depot clerk | 102 | Add the clerk to the next separate review |
| Neighbours sharing a slot | unfound in the records searched | none | Offer it to one street first |

The team expected 3.75 of five forecasts to come true. Two did. The Brier score is 0.39, worse than the 0.25 from always saying 50%. Five forecasts are far too few to call anyone overconfident. The split two-person jobs also missed, and the dispatcher had named that risk. The review should ask why it never reached the pilot plan.

## Run it yourself

From the repository root with `python3` version 3.10 or newer. Choose unused output names.

```sh
skills=plugins/pm-unknown-unknowns/skills
python3 $skills/blind-spot-census/scripts/census.py examples/blind-spots/census.json census.html
python3 $skills/surprise-review/scripts/review.py examples/blind-spots/after.json review.html \
  --previous examples/blind-spots/before.json
```

Then try to cheat. Copy `after.json`, change the 80% forecast to 30% and run the second command on the copy. It stops with `P2 record rewritten`. Set every assistant pass in a copy of `census.json` to `"kind": "person"` and watch the estimate shrink.
