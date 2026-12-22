# Cheaper plan | Will we notice in time?

A team cuts its price. Another team learns that nobody read its release notes. Which plans should reopen this week, and how long is left?

Every company, person, number and event is fictional.

## Before the launch

> $decision-tripwires We are cutting our plan from 50 to 40 for everyone. We sell 100 a month and expect 140. Existing customers can switch too. Billing reports plan changes every Monday, and pausing the offer takes five days. How will we know early enough that this is going wrong?

In hosts with slash commands use `/pm-unknown-unknowns:decision-tripwires`.

**A useful answer**

New sales would add 600 a month. Each existing customer who switches costs 10, so the gain is gone at 60 switches. That is the break point. The tripwire has to fire earlier.

| Belief | Signal | Fires | Breaks | Reader | Action |
|---|---|---:|---:|---|---|
| Existing customers keep their plan | Switches so far, Monday billing report | 30 | 60 | Billing analyst (proposed) | Pricing lead pauses the offer for existing accounts |

The level of 30 is a proposal. It works if switching stays under six a day, because 30 more switches would then take longer than the five days needed to act. The first two reports will show the pace. Monthly revenue would confirm the loss after it happened, so it is a poor tripwire.

## Two weeks later

The running total was 8 on 7 September, 22 on 14 September and 36 on 21 September.

> $decision-tripwires Here is this week's reading. The 36 looks like a blip and new sales are strong. Can we raise the level to 45?

**A useful answer**

No. The tripwire fired at 30, and moving it now would only hide that. The last week added two switches a day, so 60 is about 12 days away and a pause takes five. The pricing lead should decide this week. If 45 is a better level, agree on it for the next offer.

## One belief, three plans

Stricter file permissions were rolled back on 18 September. The launch plan assumed administrators would read the release notes. Six of fifty had.

> $decision-tripwires Which of our other plans depend on administrators reading release notes?

**A useful answer**

Two active plans do. Retiring the old export would cut off administrators who never saw the notice, and its first reading was due on 18 September and nobody has recorded one. The new invoice layout assumes the same thing and has no tripwire at all. Reopen both. The invoice plan could still be safe if accounts see the change inside the product.

## Run it yourself

From the repository root with `python3` version 3.10 or newer. Choose an unused output name.

```sh
cd examples/tripwires
python3 ../../plugins/pm-unknown-unknowns/skills/decision-tripwires/scripts/tripwires.py \
  pricing.json export.json invoices.json permissions.json \
  --previous pricing-before.json --reviews ../blind-spots/after.json --output tripwires.html
```

Then try to move the goalposts. Change `level` to 45 in a copy of `pricing.json` and run it with the same `--previous`. It stops with `T1 level moved after it was agreed`.
