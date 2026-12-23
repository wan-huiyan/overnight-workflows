---
name: funnel-lever-vs-predictor-deleaked-forward-gap
description: |
  Turn "what can we DO to move users from funnel stage A to stage B" into a list of ACTIONABLE LEVERS
  (interventions), not correlates. Use when: (1) a client/PM asks "how do we get more people to advance from
  <stage A> to <stage B>" (stalled→submitted, signup→activate, trial→paid, cart→checkout); (2) you are about to
  rank levers by raw or adjusted lift from an event table; (3) the "strongest" lever is itself part of the
  transition act (uploading a doc to submit, a checklist that IS submission) — the act-in-disguise; (4) a
  behavior's NEGATIVE or null RAW association flips POSITIVE once you control stage/level (Simpson); (5)
  VERIFYING a shipped "N× more likely if they do Y AFTER event X" claim — IF its probe SQL has no join to each
  unit's OWN event-X date, it is a mis-described whole-window read; rebuild on the own-anchor, never the
  pooled lift (composition inflates it), a volume/engagement-stratified ablation PASSING does NOT clear it;
  (6) the anchor is a REWRITABLE milestone/decision date that can POSTDATE the outcome — probe the
  outcome−anchor gap FIRST; if the
  outcome often precedes it the forward-ordered design is INAPPLICABLE and an "engagement ≤ anchor" window LEAKS
  post-outcome activity. Fix: a DE-LEAKED FORWARD-GAP TEST — measure the predictor in an EARLY window, the
  outcome in a LATER gap-separated window, AMONG users still un-transitioned at the gap boundary; survives = a
  genuine forward driver (a lever), evaporates = a predictor/intent-marker (use for targeting, not intervention).
author: Claude Code
version: 1.6.0
date: 2026-07-07
---

# A funnel "lever" must survive a de-leaked forward-gap test, or it is only a predictor

## Problem

You are asked what would move more users from stage A to stage B, and you build a lever table: for
each behaviour, the share who advance is higher when it is present. **The highest-lift behaviours
are often the transition itself in disguise.** Completing the last required step, or clicking the
button next to "submit", correlates with advancing because it is part of advancing, measured in a
window that ends right at the anchor. "Get them to upload the document" then means "get them to do
the thing that shows they already advanced". A raw lift table cannot tell the two apart.

## Step 0: probe the gap between outcome and anchor

Plot `outcome_date - anchor_date` before designing anything. The test assumes the anchor comes
first. If many outcomes are on or before the anchor, or the anchor date can be rewritten, stop and
read [when the anchor can postdate the outcome](references/anchor-outcome-gap.md).

## The de-leaked forward-gap test

1. **Define the gap.** Pick a boundary G after the anchor T (say T+7). Keep only users **still
   un-transitioned at T+G**, which drops those already mid-transition at the anchor.
2. **Predictor strictly before.** Measure each behaviour in an **early window ending at or before T**
   (for example 8 to 30 days before T, not the 0 to 7 days that touch the transition).
3. **Outcome strictly after.** Outcome = transitioned in **(T+G, T+W]**. A positive effect now cannot
   mean "they are doing it right now".
4. **Re-estimate with controls** (odds ratio and average marginal effect). A behaviour that
   **survives** (interval excludes 1, enough power) is a forward driver: a **lever**. One that falls
   to null or negative, especially one with huge raw lift, is the act in disguise: a **predictor**.
5. **Split survivors into interventions and intent markers.** An intervention is something the
   operator can start (bring a user back, invite to an event, surface the next task). An intent
   marker is the user's own activity you can only nudge (uploads, checklist). Lead with
   interventions; use markers for targeting, never as the thing to ask users to do.
6. **Run the Simpson check on any raw-negative lever.** If raw is negative and adjusted positive,
   recompute within each stage or level (and give a matched-grain or Mantel-Haenszel odds ratio).
   Confirm the sign in every stratum and flag thin cells.
7. **Control for record age** (days since creation). A newer account or cart is both more active and
   more likely to still convert, so "recent activity" partly means "newer record". Add it to both the
   adjusted and de-leaked models. Expect effects to shrink but keep sign and rank; lead with the
   controlled numbers. A second agent re-querying the same cohort table checks the arithmetic, not
   the control set: name the confounds yourself.
8. **Compare groups on the additive scale.** An odds ratio is inflated at a low base rate, so a lever
   can look "bigger" for the lower-converting group as an artefact. Before saying "it helps group X
   more", compare the marginal effect in points.

## Verification

- The big "obvious" lever turns null or negative under the forward gap: reclassify it as a predictor.
- Operator-initiated behaviours survive: report the de-leaked odds ratio as the honest size (the
  at-anchor one overstates it).
- Any "did it within the first N days" headline whose window touches the transition is leaky: lead
  with the de-leaked size and label the at-anchor number "partly the act itself".

## Example (made-up numbers)

Stalled users, outcome = converted within 60 days. Raw: page views +10 points, event attendance +15,
document upload -2. De-leaked (predictor 8 to 30 days before, outcome after day 7, among those still
stalled): page views and attendance stay well above 1 and are levers; uploads cannot be told from no
effect and are a marker. The raw -2 for uploads was a mix effect: the group that uploads more also
stalls more.

## Notes

- The gap G matters: too small re-admits the act, too large loses power. Set it from the time-to-event
  distribution of each transition.
- "Still in stage A on a scoring date" selects the stalled slice, so its advance rate sits far below
  the population completion rate. Say which denominator the number uses.
- Before headlining "only X% advance", check how many non-advancers are stale records still in stage A
  today. Stale records deflate the rate. Confirm the outcome source is complete.
- A stage may be **conditional**: some users never need that step and still finish. Count how many who
  reached the end ever had the intermediate stamp; model the branch or restrict the cohort.
- State the data basis of every denominator. A current-status filter undercounts "ever reached the
  stage" (records move on); use history-derived denominators and immutable date stamps, present the
  whole 2x2, and do not quote a row total beside a single cell.
- If a protected attribute shows a large base-rate gap, a lever may still help both groups while
  outreach ranked by predicted propensity does not: do not allocate by propensity alone.
- Sister methods: [late-funnel milestone lift](../cohort-milestone-lift-is-funnel-position-not-effect/SKILL.md)
  (composition), [event floor and anchor split](../within-stratum-residual-event-floor-anchor-split/SKILL.md)
  (one ranked metric). This test differs from a pre/post record-creation split, which asks whether a
  feature is clean; this one asks whether a behaviour is something to act on.

## Going further

- [Several transitions, or several cohorts](references/sweeps-and-cohorts.md): what changes per stage, when a cohort cell inherits a verdict, flags that cannot be tested, proving a null, pre-entry contamination.
- [Checking a shipped "after event X" claim](references/verifying-an-after-event-claim.md).
- [When the anchor can postdate the outcome](references/anchor-outcome-gap.md).
