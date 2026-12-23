---
name: conditional-funnel-by-segment-within-level
description: |
  Break a multi-stage conversion FUNNEL down by a SEGMENT to find WHERE in the funnel the segment acts (not
  just whether it correlates with the final outcome). Use when: (1) asked to break a funnel —
  signup→activate→subscribe, applied→submitted→accepted→deposited→enrolled, cart→checkout→purchase — down by a
  segment dimension (geography, scholarship/plan tier, acquisition channel/source, campaign-touch, engagement
  band, cohort timing); (2) someone is about to headline a POOLED/MARGINAL "segment X converts more" number;
  (3) the segment is correlated with a dominant axis (account level, product line, plan) so the pooled number
  could be composition; (4) the segmenting attribute might itself be recorded/awarded only AFTER reaching a
  downstream stage. Prevents: (a) reporting a pooled segment→outcome rate that is really level/program
  COMPOSITION (read WITHIN the dominant stratum instead); (b) missing that the segment's whole effect
  concentrates at ONE transition (e.g. deposit|accepted) while submit/accept are flat — you only see that by
  computing CONDITIONAL transition rates, not the cumulative marginal; (c) the artifact where an attribute
  conditioned on a downstream stage (a merit/discount tier awarded at acceptance, a "syndicated-apply source"
  that IS the submission act, an "aid-application-complete" flag) reads ~100% at every UPSTREAM gate BY
  CONSTRUCTION, so its upstream cells are meaningless.
author: Claude Code
version: 1.0.0
date: 2026-06-25
---

# Conditional funnel by segment, within level

**Read this when** someone asks to break a multi-stage funnel down by a segment, or is about to headline "segment X converts more".

## Problem

"Break the funnel down by <segment>" usually gets a single number, `P(final outcome | segment)`.
It hides **where** in the funnel the segment acts, and it is often **composition**: the segment
travels with a dominant axis such as account level or product line. Examples of funnels:
signup, activate, trial, paid; or cart, checkout, payment, repeat purchase.

Watch for three mistakes: a pooled segment rate that is really a level mix; missing that the whole
effect sits at one transition while the others are flat; and an attribute recorded only after a
later stage, which reads about 100% at every earlier gate by construction.

## Rule 1: report conditional transitions

Give each step's rate conditional on the step before (`activate | signup`, `trial | activate`,
`paid | trial`), and keep the overall `paid | signup` as a separately labelled headline. A segment
can leave early steps flat and swing one step hard; segments tied to intent often act at the last
step where money or effort is committed.

## Rule 2: read within the dominant level

Always cut by level (plan, product, tier) **and** segment. The pooled figure mixes groups with very
different base rates and timing. Show the pooled number only to expose the trap; the within-level
cells are the finding. See [event floor and anchor split](../within-stratum-residual-event-floor-anchor-split/SKILL.md)
and [late-funnel milestone lift](../cohort-milestone-lift-is-funnel-position-not-effect/SKILL.md).

## Rule 3: flag attributes set by a later stage

Ask: is this attribute recorded, awarded or derived only after reaching stage S? If so every gate at
or before S is about 100% by construction, not by behaviour.

- A discount tier awarded at approval: all earlier steps read 100% for every tier.
- A sign-up source whose flow **is** the submission: the submit step reads 100%.
- A "documents complete" flag: read only the gates after the flag can first be true.

Read only the cells downstream of the point where the attribute is determined.

**Floors and framing:** the limit is usually the outcome events in the deepest cell, not the number
of records. Require at least 15 events per arm, and suppress and log thin cells. These cuts are
**descriptive and selection-prone, not levers** (you cannot assign someone a region or a tier to
move them). Present them as targeting, and put any causal claim behind a holdout.

## Verification

- If composition was present, within-level cells disagree with the pooled figure. If they agree, say
  composition was not the issue.
- Before calling a segment null, cut it by level: a flat pooled figure can hide a clear gradient
  inside one level.
- Name the one transition that carries most of the effect.
- Re-derive one cell with a standalone GROUP BY, outside your pipeline: it must match exactly.
  Numerator and denominator pairing is easy to get wrong.
- For any 100% earlier cell, confirm it is a construction artefact.

## Notes

- Keep the denominator lens explicit: "ever paid" is not "paid within N days". Do not put them side
  by side as if they were one quantity.
- Keep protected attributes aggregate-only. A low-converting group is a fairness item to report as
  composition, not a cut to act on individually.
- Related: [de-leaked forward-gap test](../funnel-lever-vs-predictor-deleaked-forward-gap/SKILL.md),
  [two-lever synergy](../two-lever-synergy-scale-dependent-and-simpson-ceiling/SKILL.md).
