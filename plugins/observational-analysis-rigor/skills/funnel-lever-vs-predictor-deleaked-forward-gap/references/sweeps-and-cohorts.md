# Running the test across several transitions or cohorts

## Several funnel transitions

Do not reuse the first transition's settings. Three things change per transition:

1. **The leakage-exclusion set flips.** Exclude whatever encodes the **destination** stage; keep the
   **source**-stage encoder as a control. A flag that leaks upstream can be a legitimate cohort
   control downstream, and an event that is the outcome of one step defines the cohort of the next.
   An inherited blanket exclude list both leaks and over-controls.
2. **Re-probe the gap G and window W** from each transition's own time-to-event curve (front-loaded,
   long tail, or deadline-driven).
3. **Re-anchor record age** to entry into the source stage, not to creation.

Later transitions are often driven by **calendar deadlines**, not steadily over time: add anchor
period or days-to-deadline as a control. The active lever can also **shift** down a funnel
(re-engagement at the top, administrative or financial steps at the bottom): report the shift.
Expect real nulls where the mechanism cannot exist (a step decided by someone else, or completed on
an outside site). A "lever" that survives there is reverse causation.

## Splitting a confirmed lever by cohort

1. **Re-run the forward-gap test inside each well-powered cohort.** A lever that survives pooled can
   be a powered null in a high-base-rate cohort, where recent activity marks intent: those users were
   going to advance anyway. So a lever can narrow to one cohort before it disappears.
2. **A cohort too thin for its own test inherits the best-powered verdict, labelled "inherited".** A
   thin cell's high odds ratio is exactly where the act in disguise comes back.
3. **"This cohort gains more" depends on behaviour and scale.** It can hold on the raw gap and fail on
   the adjusted marginal effect. Cite a behaviour where both agree. The cohort with the larger gap may
   be the marker cohort.

## Two evidence tiers

Only **windowed** events (visits 8 to 30 days before) can be forward-tested. A static or
long-look-back flag has no early and late split. Never call a flag "de-leak validated": keep
"validated forward driver" and "suggestive (adjusted only, open to selection)" apart, lead with the
first, and use flags for targeting until an A/B or held-out test. A flag on the causal path (a
financing form before a purchase) is most likely a marker. Check that column headers do not claim the
test for items that never had it.

## Proving a null is powered

For "lever X stops working at stage B", a sceptic will say low power or a different base rate. Lead
with the interval: show that B's upper bound sits below an effect of stage A's size. The de-leaked
model is fitted on the **gap subset** (still un-advanced at T+G), whose rate is not the full cohort's:
if you compare base rates, quote the gap-subset rates.

## Pre-entry contamination

If many users anchor on the day they entered the source stage, the "early window" for them is
**before** entry, and the odds ratio measures earlier intent, not a push on a stalled entrant.
Restrict to users anchored at least one window-length after entry and test survival again. Running
this often strengthens the claim.
