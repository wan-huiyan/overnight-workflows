# Checking a shipped "after event X" claim

A metric that says "3x more likely to pay if they view pricing pages **after** approval" may not
implement it. Read the query. With **no join to each unit's own event date** (it counts activity in a
fixed window before the anchor), the claim is a whole-window figure wrongly described, whether or not
the size reproduces. Rebuild it:

1. **Own-anchor join:** each unit's first "event X" time from history, not a shared calendar date.
2. **Two designs, both reported.** Primary: predictor window from the event to the earlier of outcome
   and event + W (censoring at the outcome biases the lift down, the conservative direction).
   Robustness: a fixed forward gap, predictor in (event, event + g], outcome in (event + g,
   event + W], excluding units that finished inside g.
3. **Specific against generic.** Compute the same lift for **any** return visit, and the specific
   behaviour's lift **given** any return. If the second falls to about 1, the "specific content" story
   is re-engagement in costume.
4. **Never ship the pooled lift.** Groups that both engage more and convert more inflate it. The split
   is the finding. The rebuild can also reverse a shipped warning ("those who browse pay less"), so an
   unsourced number can be wrong in direction, not only in size.
5. **A stratified-by-engagement check does not replace the rebuild.** A pooled lift within
   activity-volume bands can pass, even strengthen, on a lever the own-anchor design kills, because the
   "never did Y" arm may be full of stale records from earlier periods. Volume is not age. Use the band
   check only to rule out "they are just more engaged"; let the own-anchor result decide.
