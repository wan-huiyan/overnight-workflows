---
name: blind-rederive-pass-when-orchestrator-already-read-the-answer
description: |
  When you orchestrate verification subagents AFTER reading the claims/numbers yourself, do NOT
  hand the agents the published number to "check" — that anchors them into replicate-and-confirm,
  not independent verification, and their agreement proves nothing because you already knew the
  answer. Instead BLIND the re-derivation pass: give each agent the QUESTION, not the number
  ("what % of X are Y?", never "verify it's 43%"). Put the published number only in front of a
  SECOND, adversary pass whose job is to break it via a DIFFERENT join/source. Use when: (1) you've
  read a finding doc / analysis / PR claim in full and are about to dispatch agents to verify it;
  (2) you're writing a re-derivation/triple-check/fact-check subagent prompt and tempted to include
  the target number "so they know what to confirm"; (3) a handoff asks you to "independently
  re-derive" something whose answer is already written in the doc you were handed; (4) you want
  subagent convergence to mean real agreement, not anchoring on a number you leaked into the prompt.
  Pairs with review-panel-pre-dispatch-claim-recheck and finding-verification-live-bq-triple-probe.
author: Claude Code
version: 1.1.0
date: 2026-06-04
---

# Blind the re-derivation pass when YOU already read the answer

**Read this when** you have already read the published number and are about to ask another agent to check it.

## Problem

A handoff says "independently triple-check these findings." To know *what* to check, you read the
proof docs in full — so now you know every published number (say, 30% and 10,000 rows, made-up numbers). Then you
dispatch verifier subagents. The natural prompt is *"verify the doc's claim that 30% of visitors
show has_lead=1 before their lead was created."*

That prompt has already lost. You handed the agent the answer. A capable agent will write SQL that
reproduces 30% and report "confirmed" — **replicate-and-confirm, not independent verification**.
When it agrees, the agreement is worthless: it agreed with a number you injected. This is the
shared-artifact-consensus trap one level deeper — not "all reviewers read the same doc," but "the
orchestrator leaked the doc's number into every reviewer's prompt." You cannot un-know the answer,
but you *can* keep it out of the verifier's context.

## Context / Trigger conditions

- You (the orchestrator) have read a finding doc / ADR / analysis / PR description that contains
  specific numeric headlines, and you're about to spawn agents to verify them.
- You're writing a subagent prompt for a task labeled "re-derive", "independently verify",
  "triple-check", "fact-check", "stress-test", "is this number right?".
- You catch yourself adding the target figure to the prompt "so the agent knows what it's checking".
- Especially when the verification is the whole point (client-facing finding, retraction, board
  packet) — where a rubber-stamp is worse than no check.

## Solution — two passes, asymmetric knowledge

**Pass A — blinded re-derivation (one agent per question).** Give the agent the *question*, the table
/ source pointers, and the mechanism to read (pipeline code is fine — that's the source of truth, not
a "claim") — but **NOT the published number**. Phrase every headline as an open question:

- ✅ "Of accounts created in-window, what % show has_account=1 on a date strictly before the
  account's creation date? Report count and %."
- ❌ "Verify the doc's claim that this is 30%."

Tell it: report raw numbers, not a verdict; triple-probe each headline via ≥2 independent SQL paths;
if you cannot query, return UNVERIFIED — never infer a number. Convergence now *means something*:
the agent reached the number without being told it.

**Pass B — adversary that knows the number.** A second agent gets the published number AND Pass A's
result, and is told to **break it**: re-derive the decisive figure via a *different* join/source than
both the doc and Pass A; enumerate artifact hypotheses (timezone/truncation, coverage/floor bias,
merge/dedup grain, casing, NULL-safety) and check each; resolve any "meaning" question with the
burden of proof on the *alarming* interpretation. Asymmetric knowledge by design: Pass A can't anchor
(doesn't have the number); Pass B's whole job is to attack the number, so knowing it is correct.

**You synthesize.** Cross-check Pass A vs Pass B for consistency; the orchestrator assigns the
verdict, never a subagent (a subagent that "declares the verdict" skipped the cross-check).

## Verification

The technique worked when:

- Pass A's blinded number lands on (or near, within live-data churn) the published figure **without
  the number appearing anywhere in its prompt or transcript** — grep the dispatched prompt to confirm
  you didn't leak it.
- Pass B reached the decisive number via a genuinely different path (different table, different grain)
  and still agrees — or *disagrees*, in which case the disagreement is the finding.
- If Pass A had been handed the number, you could not distinguish "the finding is real" from "the
  agent reproduced what I told it." Blinding is what buys that distinction.

## Notes

- **You can read the docs — just don't forward the numbers.** Reading the claims is how you know what
  to verify and how you write the adversary's mandate. The discipline is purely about what lands in
  the *verifier's* prompt.
- **Pipeline/source code is fair game for Pass A**; finding docs / ADRs / prior probe files are not.
  A `WHERE` clause in the actual builder is the mechanism (ground truth); a markdown "we found 30%"
  is a claim (to be re-derived blind).
- **Don't over-blind.** Pass A still needs table names, column hints, and the mechanism to read, or it
  flails. Blind the *answer*, not the *orientation*.
- **Live-data churn:** a blinded re-derivation landing a few rows above the doc's count is a *pass*
  (table grew), and the small drift is extra evidence the agent computed it fresh rather than parroting.
- See also: re-deriving the deciding number yourself before dispatch (complementary: do that AND
  blind the agents); [the parent skill](../finding-verification-live-bq-triple-probe/SKILL.md) (the triple-probe and synthesis method this
  slots into); [verifier re-derives from raw](../verifier-rederive-from-raw-not-the-checked-artifact/SKILL.md)
  (the code-checker sibling).
