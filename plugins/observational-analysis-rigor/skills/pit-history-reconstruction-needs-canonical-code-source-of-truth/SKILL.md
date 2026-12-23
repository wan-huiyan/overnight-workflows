---
name: pit-history-reconstruction-needs-canonical-code-source-of-truth
description: Use whenever a subagent is asked to do a point-in-time (PIT) or historical-reconstruction join that involves bucketing entities by status codes, stage labels, or category mappings — and the project has a canonical source-of-truth for those code lists (e.g., `stage_codes.py`, `cohort_definitions.py`, a shared constants module). Triggers on "PIT probe", "historical reconstruction", "rewind to date X", "as-of-the-anchor reconstruction", "snapshot vs PIT", "stage-conditioned cut at historical date", or any subagent-dispatched data-pipeline work where status-code-to-bucket mapping is in scope. The orchestrator MUST either (a) bake the canonical code constants into the subagent's prompt verbatim, OR (b) independently re-derive the subagent's headline cells using the canonical constants before promoting any result into a doc, follow-on PR, or downstream decision. Subagents under time pressure use plausible-looking but non-canonical code lists, and PIT joins are sign-flip prone when the code list is wrong. Skipping this discipline can promote a sign-flipped finding into a stakeholder-facing or production-facing artefact. Especially critical for data-eng / ML / dashboard projects where canonical constants live in code and ADRs document the bucketing logic.
---

# Point-in-time reconstruction needs the project's own status codes

**Read this when** a status or stage is rebuilt from history and grouped with a CASE statement, especially by a subagent.

## Problem

A point-in-time reconstruction answers "what would this have looked like on date X?":

```sql
WITH hist AS (
  SELECT entity_id, new_value AS status_at,
         ROW_NUMBER() OVER (PARTITION BY entity_id ORDER BY change_ts DESC) AS rn
  FROM status_history
  WHERE change_ts <= @anchor
)
SELECT status_at, COUNT(*) FROM hist WHERE rn = 1 GROUP BY status_at;
```

The finding then depends on a CASE that maps codes to names ("Approved", "In progress"). **That CASE
is where the bug lives.** Someone who infers meaning from a sample of rows or from code prefixes
misses the less obvious codes. Bucket sizes move by large factors and a headline can flip sign, while
the output still looks consistent, because the join worked and only the bucket contents are wrong.

## When to apply it

Before dispatching a subagent to do a history join with grouping; when a result is about to go into a
document; when it disagrees with earlier work or shows 0% or 100%; whenever the project has `_CODES`,
`_STATUSES`, `_STAGES` or `_BUCKETS` constants. Do not skip it because the subagent sounded confident
(its confidence is measured against its own SQL) or because the number looks plausible.

## Path A, preferred: put the canonical constants in the prompt

```bash
grep -rnE "_CODES|_STATUSES|_STAGES|_BUCKETS|frozenset" --include="*.py" --include="*.sql" --include="*.sqlx" .
```

Paste what you find into the prompt, word for word, with: "Use these exactly. Do not infer from code
prefixes." They usually live in a shared constants module such as:

```python
LEAD_STAGES = {
    "qualified": ["marketing_qualified", "engaged"],
    "accepted": ["sales_qualified", "sales_accepted"],
    "open": ["opportunity_open", "opportunity_negotiating"],
}
```

## Path B, mandatory if A was skipped: re-derive every headline cell yourself

1. Find the constants (same search).
2. Re-run the query with the canonical CASE.
3. Compare cell by cell. Match: safe to use. No match: stop, mark the result
   **methodology dispute, unresolved**, defend only what the other checks support, and rewrite the
   text that depended on it.

## Then check grain

Production usually picks **one primary record per parent** (one primary account per customer). A
reconstruction often aggregates over **all** of them. After the codes are fixed, a remaining
disagreement usually comes from this. Copy the production selection rule on both sides, or mark the
comparison unresolved.

## When not to apply it

Row counts with no status grouping; snapshot-only queries (same risk, lower stakes); grouping done by a published view you select from; projects with
no canonical constants (then verify the headline by independent re-derivation instead).
