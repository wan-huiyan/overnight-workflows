---
name: observational-analysis-rigor
description: |
  The validity gate for any finding from OBSERVATIONAL data (no randomization). Use this
  BEFORE trusting or shipping a data finding, and when reviewing/verifying one. Runs a
  9-step protocol — leak-free point-in-time cohort · probe outcome−anchor before an
  event-anchored design · decompose pooled rates by the structural axis (composition /
  Simpson) · de-confound with a multiple-testing-corrected regression · marker-vs-lever
  discipline · coverage-limited-join unbiasedness · triple-probe headlines · honest
  de-stale ledger · ship the correction to every rendered surface — that catches the
  finding which is genuinely surprising but WRONG
  (a composition artifact, a leak, an anchor-timing inversion, or an intent marker sold
  as a lever). Invoke whenever you analyze funnels, cohorts, lift, conversion rates,
  feature signals, retention, or any "do X → they convert / advance" claim from
  observational data; whenever a gradient or effect "looks too good"; and whenever you
  verify a finding before it reaches a stakeholder. The deep-dive skills in this bundle
  each generalize one step — load the matching one when a step gets hard.
author: wan-huiyan + Claude Code
version: 1.1.0
---

> **Moved.** The `observational-analysis-rigor` plugin now lives in
> [wan-huiyan/observational-analysis-rigor](https://github.com/wan-huiyan/observational-analysis-rigor).
> This copy keeps working but gets no further updates. To switch, run these in Claude Code, one at a time:
>
> ```
> /plugin marketplace add wan-huiyan/observational-analysis-rigor
> /plugin install observational-analysis-rigor@wan-huiyan-observational-analysis-rigor
> /plugin uninstall observational-analysis-rigor@wan-huiyan-overnight-workflows
> ```

# Observational analysis rigor — the validity gate

An observational finding fails in two directions. One is boring ("this 'surprise' is just the
model's top feature restated"). This gate catches the other: **a finding that is genuinely
surprising but wrong** — a pooled rate that is really a mix, a "lift" that is funnel position,
a "do X → they convert" that is reverse-causation. These survive a novelty check (they *look*
new) and a single sleepy read (the number is real; the *interpretation* is the bug), and ship.
Each step below defends against one specific, recurring way that happens.

Run the steps **in order** — a leak invalidates a de-confound; composition invalidates a raw
gradient. Clean the cohort, then decompose, then de-confound, then interpret.

## The protocol

1. **Leak-free cohort from immutable business-event dates — not today's snapshot.** Reconstruct
   each unit's state as of the relevant date from **history/event tables**, not the current
   snapshot; a snapshot value used at a historical anchor is leakage unless the attribute is
   provably static. Read an outcome gate off its real business date with **no snapshot fallback**
   (a COALESCE to a snapshot silently re-introduces the leak).

2. **Before ANY event-anchored design, probe `outcome_date − anchor_date`.** If you will measure
   "activity in a window *after* milestone M → advanced later," first plot the gap distribution.
   **If a large share is ≤ 0, the anchor is structurally wrong** — the outcome largely happens
   *before* the anchor is even stamped, so a forward-ordered design keeps only an unrepresentative
   tail and the lift inverts as an artifact. (A re-writable milestone date also leaks post-outcome
   activity into a "pre-milestone" window — anchor on an immutable-upstream event and verify it
   precedes the outcome.)
   **The same probe sizes any window.** Before choosing 7, 14 or 30 days, read the p50 and p70 of
   the event lag. A window that sees under half the events needs extending, or a caveat beside the
   metric saying what share it captures.

3. **Decompose every pooled rate by the dominant structural axis before believing a gradient.** A
   pooled rate is a weighted mix; a "gradient" across some other variable is often that variable
   silently proxying the mix (Simpson). Break the pooled number down by the dominant axis (level /
   segment / plan / stage) and read *within* it. Report the sub-population **mix** per segment
   so the composition is visible.

4. **De-confound the survivors with a regression — adjusted OR/coef [CI], multiple-testing-corrected.**
   Fit `outcome ~ segment + controls` (at minimum the structural axes from step 3) and report the
   **adjusted effect with its CI**, BH-corrected. A raw gradient that goes to ≈1 net of controls is
   composition; one that survives is a real association (still not necessarily causal — step 5).
   Handle perfect/quasi-separation (drop/collapse tiny cells, note it) and aliased predictors.

5. **Marker vs lever — a surviving association is still a SELECTION MARKER until an A/B says otherwise.**
   Intent is usually a **common cause** of both the behavior and the outcome, so even a robust,
   de-confounded gradient is a targeting/selection marker, not a proven lever — "make them do X →
   they advance" needs a holdout. Say so explicitly. Flag **downstream-conditioned** features
   separately: if the "predictor" *is* the outcome act, its lift is the act in disguise. Disposition
   is three-way: **lever** (survives an A/B) · **marker** (survives controls, associational) ·
   **artifact** (composition/leak — retire it).

6. **Validate any coverage-limited join is UNBIASED before trusting it.** When an outcome/attribute
   is only observable on a subset (identity bridge, side table, partial instrumentation), compare
   the bridged-subset rate to an **independent full-coverage reference**; match ⇒ report with a
   coverage caveat, diverge ⇒ the estimate is biased. Distinguish "value 0 = none" from "value 0 =
   not observed."

7. **Triple-probe every headline via independent constructions.** Reproduce the number **at least a
   second way** (different source table, join path, or grain) — and for the highest-stakes headline,
   a third — and confirm they agree before it ships. Independent constructions landing on the same
   value is the evidence; a single construction is a hypothesis. Report SQL, denominators, coverage,
   and the **as-of date** per headline. Keep the
   published number out of the prompt of whoever re-derives it, and check the label, cohort and
   denominator, not only the digits.

8. **Write the honest ledger — retire / reframe / reproduces.** For each prior figure in
   circulation, state a verdict (retire = artifact/leak; reframe = right direction, wrong
   denominator/anchor, give the corrected value; reproduces = re-derived clean) with the
   replacement. State every rate's as-of date; keep protected attributes aggregate-only.
   **Before quoting one rate or lift as a headline, run it at three or more dates in the cycle.** If it
   moves by more than about 20%, quote the range; if its direction flips, say so.

9. **Ship the correction to every RENDERED surface — the ledger isn't shipped until the surfaces match.**
   Steps 1–8 make the *finding* true; this makes the *shipped surfaces* true. Editing the sentence that
   quotes a figure does **not** touch the other places it is rendered: the **served/baked copy** of the
   doc (re-bake + confirm the deploy actually re-baked, not a cached payload), **embedded chart images**
   (a caption edit does not regenerate the PNG — grep the chart generators for the stale figure AND its
   retired causal title, regenerate, and *view the render*; don't assume "there is no chart pipeline"),
   **twin / mirrored copies** (a partially-swept twin self-contradicts), and **dashboard payloads / cache
   tables** (a separate baker holds the value). Match each corrected value to the TARGET cell's
   **construct** (in-window@Nd vs cumulative vs @90d — same numeral, different metric; don't cross them).
   When step 4/5 retires a "lift" to a null, the CHART must lead with the adjusted estimate + a CI whisker
   on the no-lift line and **subordinate** the raw gap (muted, "raw · self-selected"); kill causal titles.

## When your headline is a NULL, the risk inverts — assert EXTRACTION COMPLETENESS

The nine steps above defend against a finding that is surprising but wrong. A **null**
("X does not predict Y", "the flag does not mark the bad cases") fails the other
way, and steps 1-8 will not catch it: **under-extraction manufactures nulls.** Every row
your parser silently drops out of the exposed group weakens the association you are
testing, so a quiet bug reads as a clean negative — and a clean negative is exactly the
answer that stops further work.

It is not the coverage-limited *join* of step 6 (that is about a subset being
observable). It is your own extraction dropping rows it should have had.

**So before you publish a null, assert your parsed counts against the raw source**, in
code, as a test — not by eye:

    assert n_parsed_exposures == raw.count("<the marker>")   # e.g. 50 == 50
    assert n_parsed_outcomes  == raw.count("<the marker>")   # e.g. 200 == 200

A typical case: a log parser silently skips records whose format omits an optional clause, so
whole blocks go missing. The totals still look plausible, and the thinner exposed group makes a
null look even cleaner.

**A second way to manufacture a null, and it needs no bug at all.** Under-extraction
is one route; a POST-HOC FILTER is the other. When a measurement depends on a nuisance
parameter that is only known to a range, it is tempting to restrict to the units whose
answer is the same across that range — "conservative", "only what survives the
uncertainty". It is not conservative. With a binary verdict, a unit that never fires is
stable BY CONSTRUCTION, so the filter can delete only the units that DO fire, and it
deletes them differentially by arm. It can turn a clear association into "no difference".
See [filtering to stable units](references/stability-across-a-nuisance-sweep-selects-on-the-outcome.md).

**And step 7 earns the most on a null.** Build the second construction with the OPPOSITE
bias — deliberately over-inclusive. If a construction that over-attributes exposure still
lands on the same answer, the null is not an artifact of under-extraction in either, even if
the two disagree about which individual rows were exposed.

## Red flags — a finding about to ship as an artifact

| The brief says… | What it may actually be |
|---|---|
| "Segment X converts N× better" (pooled) | Not decomposed by the structural axis — likely composition (step 3). |
| "Doing X after milestone M predicts advancing" | Did you probe `outcome − anchor`? Advancement may precede M (step 2). |
| "Feature Y is highly predictive of the outcome" | Is Y the outcome act in disguise? Downstream-conditioned (step 5). |
| "The rate is Z%" | As-of when? Cumulative vs mid-cycle snapshot differ (steps 7–8). |
| "N% of the matched rows show…" | Is the unmatched fraction missing-at-random? Validate the bridge (step 6). |
| "We should get them to do X so they advance" | Associational → marker; needs an A/B to be a lever (step 5). |
| "X turned out NOT to predict Y" (a clean null) | Did your extraction drop exposed rows? Assert parsed counts against the raw source, and re-probe with an over-inclusive construction. |
| "Restricted to the units whose answer is stable across the sweep" | Selection on the outcome. If the verdict is binary, one class is stable by construction, so the filter deletes only the other — and unevenly by arm. Report every parameter value unfiltered ([why](references/stability-across-a-nuisance-sweep-selects-on-the-outcome.md)). |
| A raw effect is negative/null but "should" be positive | Simpson — control the axis, it may flip (steps 3–4). |
| "The error/movement is bigger than the object" (a thin margin) | Are both numbers in the same frame? A correction applies to sizes as well as positions; publish the ratio ([why](../finding-verification-live-bq-triple-probe/references/two-quantities-compared-must-share-a-frame.md)). |
| "The tuned model clears the target on the held-out set" | Was the cut chosen after someone saw held-out outcomes? That is a fit, not a measurement: ask for the honestly-chosen value beside it, and for how many looks the held-out set has had ([why](references/held-out-cut-tuned-on-its-own-errors-manufactures-the-lift.md)). |
| A low-score group beats a high-score group on a cumulative rate | Was a cohort filter widened while the event or stage source kept a different period? Check the scope of every step ([why](../cohort-broadening-event-source-scope-leak/SKILL.md)). |
| "I fixed the number" (edited the text) | Did the baked chart / twin doc / cached payload update too? A caption edit doesn't regenerate the chart (step 9). |

## How to apply

- **Doing an analysis:** self-apply steps 1–8 before you write a finding. A signal that cannot clear
  step 2 or collapses under step 3/4 is **not a finding** — log it as a checked-and-retired signal
  (that is itself honest content).
- **Reviewing a finding:** treat a promoted claim that lacks a within-axis decomposition (step 3), an
  adjusted effect (step 4), or a marker/lever label (step 5) as a **blocking** issue — the same
  standing as a wrong CI or an inverted sign.
- **De-staling a number already on a live surface:** correcting the text is half the job — run step 9 to
  propagate to the served/baked copy, embedded charts, twins, and cached payloads. A de-stale PR that
  edited the captions but left a baked chart rendering the retired figure is **incomplete**, not done.

## Where each step goes deeper

Links ending in `SKILL.md` are sister skills; the rest are reference files. Read the one that matches the
step that got hard.

- **Step 1, leak-free point-in-time cohort:**
  - [measure-snapshot-feature-pit-leak-rate-from-history](../snapshot-feature-pit-leak-rate-measure-history-change-after-target/SKILL.md)
  - [pit-history-reconstruction-needs-canonical-code-source-of-truth](../pit-history-reconstruction-needs-canonical-code-source-of-truth/SKILL.md)
  - [null-bucket-hides-progressors-in-snapshot-training](../null-bucket-hides-progressors-in-snapshot-training/SKILL.md)
  - [ml-feature-pit-derive-from-anchor-else-ablation-upper-bound](../ml-feature-pit-derive-from-anchor-else-ablation-upper-bound/SKILL.md)
  - [target-leakage-guard-misses-transforms-of-the-target](../target-leakage-guard-misses-transforms-of-the-target/SKILL.md)
  - [rebuild-transient-state-cohort-from-history](../snapshot-transient-state-cohort-censors-outcome-use-ever-entered-from-history/SKILL.md)
  - [snapshot-churns-out-one-outcome-class-biases-the-rate](../snapshot-churns-out-one-outcome-class-biases-the-rate/SKILL.md)
  - [near-absorbing-state-rate-deflated-by-snapshot-residue](../near-absorbing-state-rate-deflated-by-snapshot-residue/SKILL.md)
  - [pit-panel-first-appearance-left-truncation-incident-anchor](../pit-panel-first-appearance-left-truncation-incident-anchor/SKILL.md)
- **Step 2, anchor and window timing:**
  - [funnel-lever-vs-predictor-deleaked-forward-gap](../funnel-lever-vs-predictor-deleaked-forward-gap/SKILL.md)
  - [metric-window-spec-needs-event-time-distribution-probe](../metric-window-spec-needs-event-time-distribution-probe/SKILL.md)
  - [cohort-milestone-lift-is-funnel-position-not-effect](../cohort-milestone-lift-is-funnel-position-not-effect/SKILL.md)
  - [within-stratum-residual-event-floor-anchor-split](../within-stratum-residual-event-floor-anchor-split/SKILL.md)
- **Step 3, decomposition and Simpson:**
  - [conditional-funnel-by-segment-within-level](../conditional-funnel-by-segment-within-level/SKILL.md)
  - [two-lever-synergy-scale-dependent-and-simpson-ceiling](../two-lever-synergy-scale-dependent-and-simpson-ceiling/SKILL.md)
  - [sister-cohort-high-overlap-inflates-aggregate-sum](../sister-cohort-high-overlap-inflates-aggregate-sum/SKILL.md)
- **Step 4, de-confounding over time and scope:**
  - [observational-version-comparison-confounded-by-time](../observational-version-comparison-confounded-by-time/SKILL.md)
  - [frozen-cohort-rebucket-newer-model-contemporaneity-leak](../frozen-cohort-rebucket-newer-model-contemporaneity-leak/SKILL.md)
  - [cohort-broadening-event-source-scope-leak](../cohort-broadening-event-source-scope-leak/SKILL.md)
- **Step 5, marker or lever:**
  - [differentiator-scoping-by-provenance-not-signal](../differentiator-scoping-by-provenance-not-signal/SKILL.md)
  - [funnel-stage-lift-needs-downstream-capacity-check](../funnel-stage-lift-needs-downstream-capacity-check/SKILL.md)
  - [held-out-cut-tuned-on-its-own-errors-manufactures-the-lift](references/held-out-cut-tuned-on-its-own-errors-manufactures-the-lift.md) (the holdout this step sends you to is itself used up by looking: a cut chosen after seeing held-out outcomes is a fit)
- **Step 6, coverage-limited joins:**
  - [coverage-limited-join-validate-unbiased-before-trusting](../coverage-limited-join-validate-unbiased-before-trusting/SKILL.md)
  - [stability-across-a-nuisance-sweep-selects-on-the-outcome](references/stability-across-a-nuisance-sweep-selects-on-the-outcome.md)
- **Step 7, re-deriving the number:**
  - [finding-verification-live-bq-triple-probe](../finding-verification-live-bq-triple-probe/SKILL.md)
  - [blind-rederive-pass-when-orchestrator-already-read-the-answer](../blind-rederive-pass-when-orchestrator-already-read-the-answer/SKILL.md)
  - [numeric-rederive-confirms-value-not-label-or-cohort](../numeric-rederive-confirms-value-not-label-or-cohort/SKILL.md)
  - [two-quantities-compared-must-share-a-frame](../finding-verification-live-bq-triple-probe/references/two-quantities-compared-must-share-a-frame.md)
  - [verifier-rederive-from-raw-not-the-checked-artifact](../verifier-rederive-from-raw-not-the-checked-artifact/SKILL.md)
  - [amplifying-an-existing-number-is-a-provenance-recheck-trigger](../amplifying-an-existing-number-is-a-provenance-recheck-trigger/SKILL.md)
  - [data-provenance-verifier](../data-provenance-verifier/SKILL.md)
- **Step 8, ledger and framing:**
  - [single-anchor-point-estimate-needs-range-framing](../single-anchor-point-estimate-needs-range-framing/SKILL.md)
- **Step 9, ship the correction:**
  - [ship-the-correction-to-every-rendered-surface](../ship-the-correction-to-every-rendered-surface/SKILL.md)
