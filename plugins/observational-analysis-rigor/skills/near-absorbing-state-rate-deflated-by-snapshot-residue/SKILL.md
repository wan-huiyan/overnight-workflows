---
name: near-absorbing-state-rate-deflated-by-snapshot-residue
description: |
  A "conversion / never-convert / progression" rate for a near-absorbing funnel state
  (created-not-submitted, abandoned-cart, stalled-ticket, dormant-lead, draft-not-finished)
  swings by orders of
  magnitude depending on WHEN you observe the pool, NOT on a data error. Observe each record at
  CREATION-time → high conversion (fast movers included). Observe the pool as it sits at a LATE
  SNAPSHOT date → near-zero conversion / ~99% "never move" — because the fast movers already drained
  out, leaving the dead-draft RESIDUE. Use when: (1) reconciling two or more "X% never convert"
  numbers that disagree wildly (e.g. under 1% vs ~65% vs ~90%), (2) a "99% never move / near-absorbing
  state" stat is quoted as the conversion baseline for an actionable cohort, (3) a denominator is
  "everyone currently in status S" read at one date. Fix: before calling the numbers contradictory,
  align them on ONE outcome and re-derive that outcome observed AT record-creation (the unconditional
  rate) vs at the late snapshot (the residue rate) on the SAME population — the gap IS the artifact.
author: Claude Code
version: 1.0.0
date: 2026-06-25
disable-model-invocation: true
---

# A near-absorbing state's "never-convert" rate is a snapshot-residue (observation-time) artifact

**Read this when** two 'X% never convert' figures for the same state disagree wildly, or a '95% never move' figure is used as a baseline.

## Problem
You are handed several "X% never convert" numbers for the same funnel state and they disagree by
a large factor (e.g. *"95% of started-not-finished records never move"* vs *"60% never
finish"*, made-up numbers). The instinct is "one of these is wrong" or "they contradict."
Usually **none is wrong** — they measure the rate after observing the pool **at different times**,
and a near-absorbing state's residue rate is dominated by *observation time*, not by the intervention.

The mechanism: in a state where most records move **fast** (e.g. a median time-to-next-step of zero days), the composition of "everyone currently in status S"
shifts violently with the observation date:
- **Observe at creation** (every record, the moment it enters S) → most convert → high rate.
- **Observe the pool sitting in S at a late snapshot date** → the fast movers already left; what
  remains is the **dead-draft residue** (the slow/abandoned) → near-zero conversion / about 95% "stuck."

So "95% never move" is **not the actionable stall rate** — it is the near-absorbing residue measured
at a late date. Quoting it as the conversion baseline for a cohort you intend to act on overstates the
loss and understates the reachable opportunity.

## Trigger conditions
- Two+ "never convert / never progress / never submit" numbers for the **same** state disagree by a
  large factor, and someone wants you to "pick the right one" / "reconcile before shipping copy."
- A **"near-absorbing state" / "95% never move"** statistic is being used as a card's conversion
  denominator.
- The state's time-to-next-step distribution is **heavily front-loaded** (median ≈ 0, big same-day
  spike) — the precondition that makes observation time dominate.
- A denominator is phrased "everyone **currently** in status S" (a late snapshot) rather than
  "everyone who **entered** S."

## Solution
1. **Decompose the disagreement on three axes before calling it a contradiction:** different
   **outcome** (paid vs finished vs any forward move — a deeper outcome is always smaller), different
   **population** (whole-population vs reachable/web-linked vs re-observed subsample), and different
   **observation time** (at-creation vs late-snapshot). Two "contradictory" numbers usually differ on
   ≥2 axes and are simply different quantities.
2. **Prove the observation-time axis on ONE outcome, ONE population.** Re-derive the *same* outcome
   (e.g. ever-finished, from an immutable `finished_at` stamp) two ways on the *same* population:
   - **at creation:** of all records ever created, what % ever convert (the unconditional rate).
   - **late-snapshot residue:** of records still in S at a late date D (`created ≤ D AND (converted IS
     NULL OR converted > D)`), what % ever subsequently convert.
   A large gap **is** the artifact — same population, opposite numbers, pure
   observation time. Check it is robust across several D values (not a cherry-picked date).
3. **Recommend the actionable grain, not the residue.** For an *intervention* card, headline the
   **reachable** cohort's rate at a **fixed window** (e.g. advance-within-60-days), and
   relegate the "95% never move" population number to **context**, explicitly labeled a snapshot-
   residue artifact — never the headline conversion baseline.

## Verification
- The at-creation vs late-residue rates differ by a large factor on the *same* population (smoking gun)
  and the gap holds across multiple snapshot dates.
- Each disagreeing source number, once you state its (outcome × population × observation-time) tuple,
  reproduces — so they were three quantities, not three estimates of one.
- An independent re-derivation on the immutable event stamp reproduces both ends of the contrast.

## Notes
- **See also** [one outcome class churns out](../snapshot-churns-out-one-outcome-class-biases-the-rate/SKILL.md):
  an *adjacent* snapshot trap with a **different mechanism**. That one is cross-outcome retention bias;
  this one is observation-time selection within a *single* outcome.
- The same trap hits: abandoned-cart "X% never buy" (observe at add-to-cart vs at a stale-cart sweep),
  support "X% never resolved" (observe at open vs at a backlog snapshot), lead "X% never engage."
  Whenever most records move fast and you read the rate off the residual pool, you measure the residue,
  not the funnel.
