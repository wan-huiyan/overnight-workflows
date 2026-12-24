---
name: cohort-milestone-lift-is-funnel-position-not-effect
description: |
  Diagnose the trap where a cohort defined by a LATE-funnel milestone (aid application filed,
  application submitted, deposit paid, event attended, document received) shows a strong raw
  outcome "lift" — and you're about to frame a client/dashboard action ("these convert
  higher, target/nudge them"). Use when: (1) a cohort's raw conversion/deposit/enrollment
  rate is much higher than a comparison group (+5–25pp) and the cohort membership is itself
  reached only AFTER getting partway down the funnel; (2) the comparison ("non-X") group is
  contaminated by a population that structurally CAN'T have the milestone (e.g. non-domestic
  applicants can't file a domestic aid form); (3) someone proposes a new feature or a "high-yield"
  nudge card off that gap. The raw gap is composition + funnel position, not a causal effect of
  the milestone. Decisive test = matched-grain stratification holding the confounders fixed in
  BOTH arms; sign-instability across strata is the fingerprint of residual composition; beware
  the seductive positive cut that conditions ONE arm on a near-outcome proxy. Product fix: frame
  as process-eligibility ("ready for X"), not yield. See also:
  predicted-score-cohort-comparison-flips-on-realized-backtest,
  marginal-lift-collapses-on-pre-event-temporal-restriction, ml-bug-blast-radius-natural-baseline-conflation.
author: Claude Code
version: 1.0.0
date: 2026-06-01
disable-model-invocation: true
---

# A late-funnel milestone cohort's raw "lift" is funnel position and composition, not effect

## Problem

A cohort is defined by a milestone members reach only after progressing down a funnel ("completed
the financing form", "submitted", "made a first payment", "attended the event"). Its raw outcome rate
dwarfs the comparison group, and the tempting action is "these convert higher, prioritise them".
That is almost always wrong: membership is **downstream of** the outcome being credited to it.

## Triggers

- The defining event happens late in the funnel.
- A raw gap that "looks great" and someone wants to ship, feature or nudge on it.
- The comparison group silently includes people who **cannot** have the milestone (a region where
  the form does not exist; records that never reached the step that precedes it).

## The matched-grain test, before any action is framed

1. **Name both confounds.** Composition: does the comparison group contain a group that
   structurally cannot have the milestone? Funnel position: is the milestone reached only after a
   step the cohort therefore over-represents?
2. **Hold them fixed in BOTH arms and recompute.** Restrict cohort and comparison to the same
   composition slice and the same funnel stage. If the gap collapses or flips, it was composition
   or position.
3. **Check the sign across strata.** Compute the within-stage gap at several stages. A sign that
   swings (say -3, -8, +5 points) is the fingerprint of leftover composition, not an effect in any
   direction.
4. **Distrust the flattering cut.** If the only cut that stays positive conditions on a variable
   that exists for the cohort arm alone and nearly stands in for the outcome (a "record is live
   this period" flag), reject it: that is conditioning one arm on the outcome.
5. **Use realised labels, not predicted scores,** and check whether the model already prices the
   milestone. If the matched-grain score gap vanishes or reverses, no new feature is warranted.
6. **Reframe the action.** With no defensible lift, present the cohort as a **process-eligibility
   fact** ("approved, form on file: ready for the next step"), true by construction, needing no
   conversion claim. Copy must not imply "prioritise because they convert". Tighten the cohort to
   the live work queue (current period, not already decided).

## Verification

- Raw gap large, matched-grain gap near zero or unstable in sign: composition confirmed.
- A positive that survives only under one-sided or outcome-adjacent conditioning: reject.
- Realised backtest and predicted-score orderings disagree: cite neither as an effect.

## Example (made-up numbers)

Raw: customers with the financing form completed convert at 20% against 12% without. Hold
eligibility fixed in both arms and the gap is about zero; within a fixed stage its sign flips from
stratum to stratum. Part of the raw gap came from the completed arm being implicitly restricted to
live records, a filter the other arm never received. Verdict: no defensible lift. Say "form on file,
ready for the next step", for open records in the current period.

## Notes

- The two confounds compound: strip composition first, then funnel position.
- "Made a first payment, so 90% complete" is the purest case: the milestone is almost the outcome.
- The opposite trap, where a cohort **definition hides** signal, is
  [a NULL bucket hiding progressors](../null-bucket-hides-progressors-in-snapshot-training/SKILL.md).

## Going further

- [Conditional funnel by segment](../conditional-funnel-by-segment-within-level/SKILL.md): find where in the funnel a segment acts.
- [Event floor and anchor split](../within-stratum-residual-event-floor-anchor-split/SKILL.md): is there a real residual inside one level?
- [Downstream capacity check](../funnel-stage-lift-needs-downstream-capacity-check/SKILL.md): the lift is valid; does it license the decision?
