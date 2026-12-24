---
name: funnel-stage-lift-needs-downstream-capacity-check
description: |
  Guard the step where a VALID early-funnel lift becomes a recommendation. A segment genuinely
  starts/converts more at stage N — and the write-up is about to say "prioritize this segment"
  as if that buys the END outcome (enrollment, purchase, activation). Use when: (1) a finding,
  headline, card, or play recommends tilting effort toward a segment based on a stage-N rate
  (lead→start, start→submit, signup→trial); (2) the favored segment funnels into a
  capacity-capped or selective downstream stage (limited seats/inventory/approval slots, an
  admissions committee, a review queue); (3) you are REWORDING or promoting an existing
  funnel-stage finding — the reword inherits the original's stage scope, so re-check it;
  (4) a stakeholder asks "but doesn't that program/product only take a few?". The lift can be
  real AND the recommendation still over-promise: extra stage-N entrants feed a bottleneck,
  not the end outcome. Distinct from cohort-milestone-lift-is-funnel-position-not-effect
  (which attacks the lift's VALIDITY); here the lift is valid — the question is what decision
  it licenses. Fix = check downstream capacity + segment-specific downstream yield, then state
  the claim's stage ON the artifact face, not in a collapsed footnote.
author: Claude Code
version: 1.0.0
date: 2026-07-10
disable-model-invocation: true
---

# A real early-stage lift is not an end-outcome claim

**Read this when** a lift at an early funnel stage is about to become "prioritise this segment".

## Problem

A segment really does start more (say trial starts at 1.5x the base rate, a made-up figure), and
the write-up says "prioritise them". The reader hears "this buys more of the **end** outcome". If
the segment feeds a **constrained** later stage (limited seats or stock, a selective approval step,
an onboarding team with fixed slots), the extra volume hits a wall the claim never mentioned. The
finding is true; the implied promise is not. This differs from
[composition and funnel position](../cohort-milestone-lift-is-funnel-position-not-effect/SKILL.md), which attacks whether the lift is valid at all.

## When to run it

- Any "tilt / lean / prioritise toward segment X" grounded in an early-stage rate.
- The favoured segment concentrates in capacity-capped or selective units.
- You are rewording or promoting an existing funnel finding: the reword inherits its stage scope.
- A reader asks "but does that product only take a few?" If one reviewer asks, the audience will.

## Two questions before the framing ships

1. **Is the destination constrained?** Pull the later approval or allocation rate for the favoured
   segment's units against the open ones. If the favoured ones sit far below, the early lift buys
   starts, not outcomes.
2. **Does the segment's later conversion differ from baseline?** Compute it per unit. The bottleneck
   may move: one unit loses people after approval, another is selective at approval itself.
   "Selective means lower later yield" is an assumption; check it.

## Then

3. **State the claim's stage on the face of the page.** A caveat in a collapsed appendix is read as
   an end-outcome claim. One line beside the recommendation fixes it: "this grows trial starts, not
   seats; the favoured courses are full". Link the later analysis rather than copying its numbers.
4. **Keep the lift and the promise separate.** The defensible action is scoped to the stage ("use
   the signal to decide whom to help finish"), not to the outcome ("this segment will drive sales").

## Verification

- The page names the stage next to the recommendation.
- The capacity and yield figures come from a committed, re-runnable derivation, not memory.
- A cold reader can answer "does this buy end outcomes?" without opening anything.
- The added caveat reaches every place the recommendation is rendered
  ([ship the correction](../ship-the-correction-to-every-rendered-surface/SKILL.md)).
