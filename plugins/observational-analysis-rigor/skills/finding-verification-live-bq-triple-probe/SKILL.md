---
name: finding-verification-live-bq-triple-probe
description: >-
  Independently verify a published data finding, dashboard action card, or a
  PRIOR retraction/downgrade of one — by re-deriving every headline number
  from the live database with parallel triple-probing subagents, zero trust in
  finding docs / ADRs / prior probe files. Use this whenever the user says
  "verify the rest of the cards", "re-check finding X", "was that retraction
  correct?", "did we actually verify these cohorts?", "the revalidation
  deferred half the findings", "sweep the action page", or hands you a
  verification handoff prompt. Also trigger when a revalidation effort recorded
  deferred/can't-probe cohorts as "no retract" (false-confidence smell), when a
  finding sits on a snapshot-vs-history temporal-gate data layer, or when a
  retraction's stated *rationale* needs an independent check (the number may be
  real but direction-reversed). Sister to
  `published-claim-not-in-any-source-finding-retraction` (that EXECUTES a
  retraction; this DECIDES whether one is warranted) and
  `whole-dashboard-factcheck-via-parallel-cluster-agents` (that audits a whole
  product for copy+numbers; this deep-verifies individual findings).
version: 1.0.0
author: Claude Code
date: 2026-05-14
---

# Finding verification: re-derive it three ways

## Problem

A dashboard shows a finding ("group X converts at 4x its peers"). Someone needs to know whether it
is true: before a client sees it, before a retraction ships, or after a re-check that "passed"
without probing half the groups. Finding docs, decision records and earlier probe files are not
ground truth: they may rest on an older data layer, the probe may have been a stub, or a group was
deferred and the deferral recorded as a pass.

Two failures this exists to catch:

1. **Deferred is not verified.** Ten groups listed, five queried, five "could not probe", and a
   tally of "0 to retract": technically true, materially false. The reason for deferring is often
   the same root cause as the eventual bug.
2. **The retraction's reason is wrong.** "The number traces to nothing", when it is real but
   **reversed** on the card, or the group is degenerate for another reason.

Not for carrying out a retraction already decided, or a whole-product copy audit.

## The snapshot caveat (hold it throughout)

Many pipelines read status from a **daily snapshot**: today's state, not its history. A probe that
looks back to an earlier date cannot prove what a record's status was then, and a time gate may
return NULL for records decided after that date. So `status IS NULL` can mean "present, but not
provable yet", and a group defined on it is contaminated. The way out is a history table with
effective dates. **Every subagent prompt must carry this caveat in full**: they have no other way to
know it.

## Method

1. **Split the finding into separate questions** (usually two to four): does the effect exist at the
   claimed size and direction; can the cohort be built with verified members; where did the headline
   number come from, and can it be salvaged?
2. **One subagent per question, in parallel, with self-contained prompts.** Include the snapshot
   caveat in full; the instruction "do not trust any finding doc or prior probe file, re-derive every
   number from the live database"; an order to report raw numbers (rate, N, interval), not
   conclusions; and pointers to tables and query code, including how to recover removed query code with
   `git show <commit>^:<path>` (they must confirm every name). Do **not** put
   the published number in the prompt:
   [blinded re-derivation](../blind-rederive-pass-when-orchestrator-already-read-the-answer/SKILL.md).
3. **Probe each headline three ways:** the serving or feature table; a point-in-time rebuild from
   history; a join straight to the source system, bypassing the derived layer. Agreement is evidence.
   **Disagreement is the finding**: report it, do not average it. Do the same for membership (a bridge
   table and an independent flag).
4. **Replicate at two or more dates,** the published one among them, including a genuine earlier cycle if history allows. A result
   that holds on one date only is not verified.
5. **You synthesise; a subagent never gives the verdict.** Check that the raw numbers reconcile (the
   constructible cohort must fit inside the cohort measured in question 1). Get a second opinion
   before committing when a result complicates a clean story.
6. **Assign a verdict:**

| Verdict | Meaning |
|---|---|
| **reproduces** | holds at the claimed size and direction across dates and probes |
| **reframe-needed** | a real effect, but the framing, direction or metric is wrong |
| **retraction-premature** | the earlier retraction was wrong; restore the finding |
| **retraction-correct** | the retraction was warranted; lock it with an evidence file |
| **rationale-wrong** | the outcome is right but the stated reason is false; correct the reason |
| **unverified** | could not be probed. **Terminal, and not "no retract"**: it blocks the finding from being used until probed |

If an earlier re-check folded "could not probe" into "nothing to retract", file that as a process
gap, separately from any data bug.

## Deliverable

One analysis document with: each subagent's raw tables and SQL; the reconciliation check; a verdict
with the numbers that decide it; a follow-up plan for reframe, premature or wrong-rationale cases;
for a correct retraction, what evidence would have caught it earlier; and the process-gap issue.
Then ship fixes through the project's normal review and deploy flow. When the fix corrects a reason,
search the whole codebase for the old reason: it hides in comments and docstrings.

## Example (made up)

Asked whether retracting "segment S converts 3x better" was right: three subagents, one per
question. The effect reproduced nowhere; the real one was several-fold **lower**. The cohort could
not be built from verified members at the latest date. And "3x" did exist in an older run, as
"3x **lower**": the card had reversed it. Verdict: retraction-correct on the action,
rationale-wrong on the stated reason, so a small correction, not a restore.

## Notes

- A stub probe ("no live probe runs here") means **unverified**, never passed.
- Chase the reason for a deferral. "The field lives in a layer we did not query" is often exactly why
  the cohort is degenerate.
- A real number can still make a wrong card: a reversed direction or an invented rate display
  disqualifies it even when the figure reproduces.

## Going further

- [Blind the re-derivation](../blind-rederive-pass-when-orchestrator-already-read-the-answer/SKILL.md) when you already know the answer.
- [Value is not meaning](../numeric-rederive-confirms-value-not-label-or-cohort/SKILL.md): a matching digit does not check the label or cohort.
- [Two quantities must share a frame](references/two-quantities-compared-must-share-a-frame.md).
- [Verifiers re-derive from raw](../verifier-rederive-from-raw-not-the-checked-artifact/SKILL.md): the same rule for checkers written in code.
- [Before making a number louder](../amplifying-an-existing-number-is-a-provenance-recheck-trigger/SKILL.md).
