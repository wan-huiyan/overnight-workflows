# When the anchor can postdate the outcome

The forward-gap test assumes the anchor comes before the outcome. Probe the distribution of
`outcome_date - anchor_date` first. Two ways the assumption breaks:

1. **The outcome can precede the anchor.** If many units reach the outcome on or before the milestone,
   "activity after the milestone, then advanced" throws them away and computes lift on an
   unrepresentative tail. The design is not biased, it is inapplicable.
2. **The milestone date can be rewritten.** A decision date overwritten by a re-decision, or a status
   date moved after the fact, often lands after the outcome. "Activity up to the anchor" then counts
   activity that happened **after** the outcome, which can manufacture a smooth, convincing gradient.

**Fix:** re-anchor on an immutable earlier event that cannot postdate the outcome (account creation,
first submission), and verify that it does not. The honest reading is then a **selection contrast
before that anchor** (a marker), tied to the cohort and gated on an A/B test, never an after-milestone
lift.

Composition still applies underneath: an attribute whose values are almost perfectly split by the
controlling variable (an acquisition channel that is nearly all one segment) shows a pooled gradient
that is entirely mix. Rebuild the model's own definition of the feature before retiring the claim, so
the retraction is made on the same terms.
