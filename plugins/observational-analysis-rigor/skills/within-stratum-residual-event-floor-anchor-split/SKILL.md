---
name: within-stratum-residual-event-floor-anchor-split
description: |
  Decide whether a ranked cohort/segment metric that is confounded by a covariate has a REAL,
  actionable within-stratum residual — or just re-expresses the covariate. Use when: (1) you have a
  descriptive ranking of members (programs, majors, lead sources, segments, regions) by an outcome
  RATE (enroll %, convert %, retain %) and are asked to make it "actionable"; (2) the ranking is
  confounded by a known covariate (level, funnel stage, product type, cohort vintage); (3) you are
  about to compute "within-<covariate>" rates to de-confound; (4) the dataset is small so the OUTCOME
  EVENTS (numerator), not the population, are the binding constraint; (5) you have ≥2 time
  snapshots/anchors of the same cohort. Prevents the trap of naming a member "actionable" off a
  pooled, population-floored within-stratum comparison. The make-or-break: floor on outcome events
  (not population), split the time-anchors (don't pool) and test directional stability, and expect
  the matched-grain (second-covariate) leg to fall below the event floor FIRST so it is
  directional-only confirmation.
author: Claude Code
version: 1.0.0
date: 2026-06-23
---

# Within-stratum residual: floor on events, split the anchors

**Read this when** a ranking by rate is confounded by level, stage or tier and someone wants to act on one member of it.

## Problem
You have a descriptive ranking of cohort members by an outcome rate (e.g. "share of each category's
browsers who bought"), and someone wants the ranking turned into an **actionable** insight. But the
ranking is **confounded** by a covariate — the top members are mostly one level / one stage / one
type. The question that decides whether anything ships: *is there a real residual within the same
stratum (does member A still beat member C among same-level peers), or does the spread just collapse
to "the ranking mirrors the covariate"?*

The seductive wrong answer: compute "within-level" rates, pool all your time snapshots, floor on
**population** (≥N members browsed), see A ≈ 2× C, and name A actionable. That comparison can be
entirely noise + composition.

## Context / Trigger conditions
- A ranked, confounded cohort/segment metric asked to be made "actionable" or "a lever."
- A known confounder you can stratify on (account level, funnel stage, product tier, vintage).
- Small data: the **numerator** (outcome events) is tiny even when the population looks fine
  (say 50–250 members but only 5–40 outcome events each; made-up numbers).
- ≥2 time anchors / snapshots of the same cohort available.

## Solution — the three legs, in order
1. **Floor on OUTCOME EVENTS, not population.** A member can have a big denominator (200 browsers)
   but a tiny numerator (10 bought). Apply the confirmation floor (a common choice is **≥15 outcome
   events**) to the *numerator count per member*. Members below it may be **shown for completeness but
   must NOT anchor any claim** — say so explicitly.
2. **SPLIT the time-anchors; do NOT pool.** Re-compute the within-stratum ordering at **each anchor
   separately**. Per-anchor cells are thinner, so the test is **directional ordering** (does A > C hold
   at both anchors?), not per-anchor significance. Rule: *stable-across-anchors = finding; flips with
   overlapping CIs = noise.* Pooling hides the instability that kills false residuals.
3. **Run the matched-grain (second-covariate) leg, but expect it to drop sub-floor FIRST.** Holding a
   second covariate fixed (e.g. funnel stage) splits the already-thin per-member cells **below the
   event floor**. So the within-stratum-AND-within-stage comparison is usually **directional-only**
   confirmation, not a powered claim — and that is the expected outcome, not a failure. The member whose
   lead **survives** this leg directionally is the genuine residual; the member whose lead **collapses**
   to ≈ baseline was largely covariate **composition** (it just had a more-favorable mix).

**Verdict logic.** Name a member actionable only if its residual is (a) above its stratum baseline
pooled, (b) directionally above at **each** anchor, and (c) directionally above even with the second
covariate held fixed (even on a sub-floor cell). Pass (a) but fail (b) → noise. Pass (a),(b) but
collapse on (c) → composition, not a lever. If nothing survives, the honest headline is **"the ranking
mirrors <covariate>"** — and the artifact stays a *descriptive segmentation lens*, never a predictor or
a lever, while cells are thin.

## Verification
- Each named member's numerator ≥ the event floor.
- The within-stratum ordering is printed **per anchor** and holds directionally at every anchor.
- The matched-grain table is shown with its (likely sub-floor) cell counts and the survivor is
  flagged as directional-only.
- Every below-floor member is visibly marked "too few outcome events to judge."

## Example (illustrative)

Segments ranked by browse-to-purchase rate, confounded by a two-value covariate `tier`
(entry or advanced).
- Pooled within one tier, segments **A** and **B** both sit well above segment **C**: it looks
  like two findings.
- Leg 1: A, B and C clear the event floor; D, E and F do not, so they anchor no claim.
- Leg 2: A > C and B > C at **both** snapshots.
- Leg 3, funnel stage held fixed: **A stays ahead** (thin cell); **B falls to about C**, because
  B's members were disproportionately further down the funnel.
- **Verdict:** A is the one actionable segment; B's lead was stage mix. Headline: "the ranking
  mostly mirrors `tier`, with A the real exception."

## Notes
- This is the operational consequence of "confirmation budget = outcome events, not data richness":
  every extra split spends events you don't have, and matched-grain spends the most.
- The cross-stratum power fix (more anchors / a cross-cycle unique-member sample) is a *separate*
  effort — note where power runs out and defer the powered version, don't fake it on thin cells.
- See also: [the parent skill](../cohort-milestone-lift-is-funnel-position-not-effect/SKILL.md) (the confounder is often just funnel position),
  [conditional funnel by segment](../conditional-funnel-by-segment-within-level/SKILL.md) (when the ranked
  metric is a whole funnel).
