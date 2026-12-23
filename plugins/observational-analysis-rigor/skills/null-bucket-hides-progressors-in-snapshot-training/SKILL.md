---
name: null-bucket-hides-progressors-in-snapshot-training
description: |
  Fix the "0% conversion in named stage bucket" false-negative when
  evaluating a sub-stratification feature on snapshot-based ML training data.
  Use when: (1) running a multi-query feature-evaluator diagnostic and observing
  0% outcome rate in a transitional-stage bucket (e.g., In-Process, Pending,
  Quote-Sent, Lead-New) with statistically meaningful N, (2) considering
  rejecting a candidate feature that sub-stratifies that bucket, (3) the
  training data is built from a current-state snapshot with a temporal gate
  like `decision_at <= target_date`. The bug: current-snapshot-based SQL
  typically sends pre-decision progressors to a NULL bucket, not the named
  transitional bucket. The named bucket self-selects for non-progressors
  (deterministic 0%). Sub-features within it cannot rescue that. But the
  feature may still have signal in the NULL bucket where progressors hide.
  Always stratify NULL by (was-gate-condition-met-at-T, has-submitted, etc.)
  before concluding a sub-stratification feature is useless.
author: Claude Code
version: 1.0.0
disable-model-invocation: true
---

# A NULL bucket can hide everyone who progressed

**Read this when** a transitional stage shows exactly 0% outcome in snapshot-based training data, and a feature is about to be rejected for it.

## Problem

You want to split a transitional stage (In review, Pending, New lead) by some flag. The first query
filters to `stage_at_target_date = 'In review'` and finds 0% outcome across a large count, so the
obvious conclusion is "no signal here".

That is often wrong when the training table is built from a **current-state snapshot** (rows are
overwritten) with a time gate like this:

```sql
CASE
  WHEN closed_at IS NOT NULL AND closed_at <= target_date THEN current_status   -- closed before T
  WHEN closed_at IS NULL AND current_status IN ('open codes') THEN current_status -- still open
  ELSE NULL                                                                      -- closed AFTER T
END AS stage_at_target_date
```

A record that was in review on date T and progressed later has `closed_at > T`. It falls to `ELSE`
and lands in **NULL**, not in "In review". So the named bucket holds only records that are still
stuck today: its 0% is true by construction. The progressors you want to predict are in the NULL
bucket.

## When this applies

All of: the feature table comes from a current-state source (CRM, ERP, ticketing); it has a
time-gated stage column; a `GROUP BY stage` diagnostic shows a transitional stage at exactly 0% over
a large count; and you are about to reject a feature because of it. Other signs: the NULL bucket has
a non-zero rate, and flags such as "action taken before T" are set for many NULL rows.

## 1. Split the NULL bucket before rejecting anything

```sql
SELECT CASE
         WHEN stage_at_target_date IS NOT NULL THEN stage_at_target_date
         WHEN has_submitted = 1 AND closed_at > target_date THEN 'open_then_progressed'
         WHEN has_submitted = 0 THEN 'nothing_submitted'
         ELSE 'null_other'
       END AS bucket,
       COUNT(*) AS n, SUM(label) AS positives, SUM(label) / COUNT(*) AS rate
FROM training_features
WHERE target_date = DATE '2025-03-01'
GROUP BY bucket ORDER BY rate DESC;
```

Typically: the progressed group carries the signal; "nothing submitted" sits at a small baseline; the
named stuck bucket is exactly 0% (the trap); closed-negative buckets are 0% as expected.

## 2. Re-evaluate the feature against the right bucket

Measure the flag within the **open-then-progressed** bucket, not the named stuck bucket. Pool across
target dates if the count per date is small. A gradient there is real signal, even if smaller than
first hoped. Note the train/serve difference: at serving time the snapshot **is** the current truth,
so the signal at serving may be stronger than training data suggests.

**Caution:** that bucket is defined by something that happened after T. Before quoting a size for the
effect, also measure the flag across **all records open at T** (still open plus closed later). The
second view does not select on the future.

## 3. Write the bucket meanings into the training SQL

```sql
-- stage_at_target_date:
--   'In review' -> never closed: stuck (0% by construction)
--   'Closed'    -> closed before T: safe
--   NULL        -> closed after T: progressors are here
-- Split NULL before concluding anything about pre-decision signals.
```

## Verification

- The progressed sub-bucket has a non-zero rate.
- The stuck bucket stays at 0%, confirming it is the non-progressor slice.
- The feature shows a gradient among records open at T that the counts can support.

## Notes

- Using `closed_at > target_date` to **diagnose** is not leakage; using it as a model input would be.
- Any system that overwrites current state without history behaves this way unless there is a
  history-preserving (type-2) source.
- Not every 0% bucket is this bug. Check whether `count(bucket) x base rate` is far above what you
  would expect: a small bucket with a plausible zero is probably a real zero.
- Numeric sentinel values (999, -1) read as real measurements produce the same "wrong rows in the
  named bucket" shape.
