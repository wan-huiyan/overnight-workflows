# Overnight Workflows

> **Moved and archived on 26 December 2026.** The overnight skill now lives in
> [agent-traffic-control](https://github.com/wan-huiyan/agent-traffic-control), and gets its updates there:
>
> ```bash
> /plugin marketplace add wan-huiyan/agent-traffic-control
> /plugin install agent-traffic-control@wan-huiyan-agent-traffic-control
> /plugin uninstall overnight-multi-issue-implementation@wan-huiyan-overnight-workflows
> ```
>
> The other link below, observational-analysis-rigor, has [its own repository](https://github.com/wan-huiyan/observational-analysis-rigor).

**This repository is one [Claude Code](https://claude.com/claude-code) skill and one link.**

- [`overnight-multi-issue-implementation`](plugins/overnight-multi-issue-implementation/SKILL.md) takes a cluster of
  related GitHub issues and has reviewed pull requests waiting by morning. It merges only what you said it may
  merge at the start.
- [`observational-analysis-rigor`](https://github.com/wan-huiyan/observational-analysis-rigor), checks for findings
  from data nobody randomised, lives in its own repository. This marketplace installs it from there.

[![license](https://img.shields.io/github/license/wan-huiyan/overnight-workflows)](LICENSE) [![last commit](https://img.shields.io/github/last-commit/wan-huiyan/overnight-workflows)](https://github.com/wan-huiyan/overnight-workflows/commits)

## What the overnight skill holds you to

- **One merge rule.** The run ends with pull requests ready to merge. No answer at the start means no merging.
- **A reviewer that could not read the code has not passed it.** Read-only reviewer agents often have no `Bash`
  and come back BLOCKED. The run hands them a worktree and a diff file, and counts BLOCKED as not reviewed.
  [Commands](plugins/overnight-multi-issue-implementation/references/reviewer-inputs.md).
- **Review effort per pull request.** Three levels, with a table of which change gets which.
  [The rest of the rules](plugins/overnight-multi-issue-implementation/references/review-tiers.md).
- **Check what your own branch deletes** before merging it, and check after someone else merges that your change
  is still there.

The checks in `tests/` run the skill's diff commands on a scratch repository (`python3 -m unittest discover -s tests`).
They do not show that a night run with the skill ends better than one without it: that has not been measured.

## Install

In Claude Code, as separate commands:

```
/plugin marketplace add wan-huiyan/overnight-workflows
/plugin install overnight-multi-issue-implementation@wan-huiyan-overnight-workflows
```

The analysis checks, if you want them too:

```
/plugin install observational-analysis-rigor@wan-huiyan-overnight-workflows
```

Without plugins:

```bash
git clone --depth 1 https://github.com/wan-huiyan/overnight-workflows.git /tmp/overnight-workflows
mkdir -p ~/.claude/skills && cp -R /tmp/overnight-workflows/plugins/overnight-multi-issue-implementation ~/.claude/skills/overnight-multi-issue-implementation
```

It builds on `superpowers:subagent-driven-development`. For the larger pull requests it asks for
[agent-review-panel](https://github.com/wan-huiyan/agent-review-panel).

Then ask, for example:

> "Implement issues #437 to #442 overnight as two stacked PRs. You may merge both once their review is clean."

## Where the old skills went

| Old name | Now |
|---|---|
| `overnight-review-panel-blocked-reviewer-reads-as-clean` | inside `overnight-multi-issue-implementation`: [reviewer-inputs.md](plugins/overnight-multi-issue-implementation/references/reviewer-inputs.md) |
| `subagent-review-tier-calibration-for-overnight-pr-chains` | inside `overnight-multi-issue-implementation`: "Decision rubric", and [review-tiers.md](plugins/overnight-multi-issue-implementation/references/review-tiers.md) |
| `large-redesign-parallel-branch-collision-audit` | [agent-traffic-control](https://github.com/wan-huiyan/agent-traffic-control), under that name or inside `check-a-stale-branch-is-not-undoing-newer-main-work`. [Old copy](archive/large-redesign-parallel-branch-collision-audit/SKILL.md) |
| `overnight-insight-discovery` | retired: [archive](archive/overnight-insight-discovery/SKILL.md) |
| `overnight-review-client-delivery` | retired: [archive](archive/overnight-review-client-delivery/SKILL.md) |
| `schedule-poll-orchestrator-pattern` | retired: [archive](archive/schedule-poll-orchestrator-pattern/SKILL.md) |
| `observational-analysis-rigor` 1.4.0 (31 skills) | [its own repository](https://github.com/wan-huiyan/observational-analysis-rigor), 10 skills: [where each went](https://github.com/wan-huiyan/observational-analysis-rigor/blob/main/docs/moves.md). [Old copy](archive/observational-analysis-rigor/README.md) |

**If you installed an old name:** run these in a terminal, then start a new session.

```bash
claude plugin marketplace update wan-huiyan-overnight-workflows
# only for the ones you already had; a new session alone leaves them at the old version
claude plugin update overnight-multi-issue-implementation@wan-huiyan-overnight-workflows
claude plugin update observational-analysis-rigor@wan-huiyan-overnight-workflows
```

If you had only one of the two merged skills, the new session installs `overnight-multi-issue-implementation` in its
place. A retired one stays listed as disabled; remove it with
`claude plugin uninstall <name>@wan-huiyan-overnight-workflows`. Checked with Claude Code 2.1.339 on installs of the
previous release.

## Version history

- **2026-12-24** — bundle and `overnight-multi-issue-implementation` → **v1.7.0**. The blocked-reviewer and review-tier skills are merged into it. `overnight-insight-discovery`, `overnight-review-client-delivery`, `schedule-poll-orchestrator-pattern` and the redesign collision audit left the marketplace for `archive/`. `observational-analysis-rigor` now installs from its own repository (2.0.0 or later). New in the skill: ask what each step does when it refuses, and tell every agent that finding nothing is a complete result. Fixed on the way: the reviewer-diff commands exit non-zero on an empty diff, and the script-only review tier compares with three dots.
- **2026-12-24** — `overnight-multi-issue-implementation` → **v1.6.0** and `schedule-poll-orchestrator-pattern` → **v1.0.2** (bundle `VERSION` → 1.6.0). One merge rule: the run ends with reviewed pull requests, ready to merge, and merges only what the user said it may merge at the start. The old text both allowed auto-merge and required asking again. The poll snippet no longer crashes on `write_text(mode="a")`, or at the hard ceiling when a track never wrote its status.
- **2026-12-23** — `overnight-insight-discovery` → **v1.9.1** and `subagent-review-tier-calibration-for-overnight-pr-chains` → **v1.0.1** (bundle `VERSION` → 1.5.1): the manifests had fallen behind each `SKILL.md`, so existing installs were not offered the newer text. They match again.
- **2026-12-23** — `observational-analysis-rigor` → **v1.4.0** (both manifests + bundle `VERSION` → 1.5.0): last update of this copy. The plugin moved to [its own repo](https://github.com/wan-huiyan/observational-analysis-rigor). The 31 skills keep their names here and get that repo's corrected text. `data-provenance-verifier` keeps certificate checks on and never replaces or overwrites a data file.
- **2026-08-10** — `overnight-review-panel-blocked-reviewer-reads-as-clean` → **v1.1.0** (SKILL + both manifests; the SKILL frontmatter had been left at 1.0.0 when the manifests went to 1.0.1 in the 2026-06 bump-the-three-unshipped-plugins fix, so this also closes that drift; bundle `VERSION` stays 1.4.0 — it is the bundle's own counter, not a mirror of this plugin's version): **the pre-generated review diff was cut with the wrong range operator.** Step 2 of the Solution told the orchestrator to run `git diff <base>..<pr-branch>` with **two dots**, which compares tip to tip — so everything the base branch gained after the PR branched renders as a **deletion the PR appears to be making**. A reviewer handed that file reports phantom findings against code the PR never touched, and in an unattended run those findings are what the morning summary is built from. GitHub's own "Files changed" tab computes the **merge-base (three-dot)** diff, and a pre-generated diff has to match what the PR actually proposes. Verified against GitHub on a real PR: GitHub reported **5 files / 219 insertions / 16 deletions**, `git diff --stat <base>...<head>` reproduced it exactly, and the two-dot form returned a different file set with deletions that do not exist. **The fix ships two guards, not just the extra dot** — because three dots need a fork point, and across **unrelated histories** `git diff A...B` exits **128 with empty output**. That hands the reviewer a zero-byte file it reads as "nothing to review": a blocked reviewer reporting clean, which is the precise bug this plugin is named for. So the recipe now gates on `git merge-base` before the diff and `test -s` after it, and the Verification section requires every diff file to be non-empty and to match the PR's Files-changed counts before dispatch. A new note keeps this from reading as a contradiction of its sibling: `overnight-multi-issue-implementation`'s stale-base audit deliberately uses **two** dots, because it asks what your branch destroys relative to `main` *as it stands now* — a different question, where the merge base would hide exactly the files `main` gained after you branched. Pick the form from the question, not from habit.
- **2026-08-07** — `overnight-multi-issue-implementation` → **v1.4.0** (SKILL + both manifests; bundle `VERSION` already reads 1.4.0 from the 2026-08-06 release below and is unchanged — it is the bundle's own counter, not a mirror of this plugin's): adds **"Pre-flight: stale-base audit — what your OWN branch deletes"**, the inward mirror of the parallel-branch collision audit it now sits beside. That audit looks outward at branches that might conflict with you; this one looks at the branch you are about to merge. **The evidence is one incident.** A pull request merged from a branch created before several other pull requests landed and never rebased; its conflict resolution took its own side across the whole tree — **59 files, 1,891 insertions, 5,081 deletions** — reverting **11 files and 15 tracker entries belonging to three other sessions**, plus a function two surviving files still imported. Nothing failed: no conflict, green PR, schema validator passed, site still rendered. All three sessions had finished a wrap-up that morning and their work *was* on `main`, for between 6 and 90 minutes; the fastest discovery took 16 minutes 36 seconds and was an accident. The merged content was legitimate and had to stand, so `git revert` was the wrong tool — it would have destroyed everything merged after it. **What the section adds beyond "rebase before merge":** a pre-merge recipe that reads the DELETIONS, plus a total-deletions threshold set low enough to force a read — and it uses **`git diff origin/main..HEAD` with two dots, not three**, which is a correction the drafting turned up rather than a restatement. The three-dot form everyone reaches for diffs from the *merge base*, so on a branch that never took `main`'s newer commits a file added to `main` after the branch point is absent from both sides and reports as **no change at all**; verified on a two-commit synthetic repo where three-dot prints nothing and two-dot prints the file. Rebase first — the order is load-bearing — and note that a *plain* merge of a stale branch is harmless (git keeps what only `main` has); the damage needs the branch's tree to win wholesale, via a merge of `main` into the branch resolved to its own side, `-X ours`, or a squash of the branch tree. Also an audit-after recipe built on the finding most checklists miss — **`git cat-file -e` is the weak check**, because a file can be present with its contents rolled back and no existence check, id check or validator will say a word. Audit instead for a marker your change ADDED. The worked example is measured rather than argued: a page of seven interactive widgets whose option lists are single-quoted HTML attributes, three of them holding an apostrophe behind a one-character `&#39;`. Roll that escape back on the fourth widget and the file exists, the HTML is valid, all seven widgets are in the markup, every committed check passes — and four of the seven are silently dead, because the truncated attribute throws inside the one `forEach` that builds them all. Loading the real page with each escape rolled back in turn gives three working, or **none** if the first widget is the one broken. Recovery is a splice-forward (`git show <sha>:<path>`), never a revert, with the three things that bite during one: restore what the restored file imports, re-check state before each restore because parallel sessions are repairing at the same time, and re-measure any figure a restored file carries rather than reconciling two versions by eye.
- **2026-08-06** — `overnight-insight-discovery` → **v1.2.0** and `schedule-poll-orchestrator-pattern` → **v1.0.1** (both manifests each + bundle `VERSION` → 1.4.0): fixes the single-root skill-path bug in two places. A skill installed as a **plugin** lives at `~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/`, not at `~/.claude/skills/<name>/`, so anything that reaches a skill through the `~/.claude/skills/` root alone misses on a plugin install. **The one with teeth**: `overnight-insight-discovery`'s Phase 0.Y toolchain pre-flight decided whether the skill was installed with a single `test -f ~/.claude/skills/overnight-insight-discovery/SKILL.md`. On a plugin install that test fails, and the failure path is a tap-out with `[ENV_BLOCKER]` reporting no skill tree — a failed lookup reported as an install-state finding. It now probes all three roots (`$CLAUDE_PLUGIN_ROOT`, `~/.claude/skills/`, then the plugin cache), ranks cache hits on the **version** segment alone rather than whole-path `sort -V` (the marketplace segment sorts first, so `aaa-mkt/2.5.0` would otherwise lose to `zzz-mkt/1.0.0`), uses `find` instead of a glob (zsh's `nomatch` fails a non-matching glob before `2>/dev/null` applies), and prints "not found — tried <the three paths>" rather than anything that reads as "not installed". **The cosmetic ones**: three dead see-also links in `schedule-poll-orchestrator-pattern` pointed at `~/.claude/skills/<name>/SKILL.md` files a reader on a plugin install cannot open — now plain skill names with a GitHub URL where the source repo is known — and one `~/.claude/skills/`-rooted self-reference in `overnight-insight-discovery`'s v1.3.2 changelog entry. **Deliberately unchanged**: every `~/.claude/skills/**` mention in § "Autonomous-safe skill edits" and its Phase G summary. Those are the path patterns that fire a sensitive-file permission prompt in Claude Code, which is a fact about the prompt system and not about where this skill is installed; broadening them would break the contract they encode. `CLAUDE_PLUGIN_ROOT` alone is not the fix — it is frequently unset in the shell a step actually runs in, and it points at the running plugin's own root, so it can never reach a sibling plugin.
- **2026-08-06** — `overnight-multi-issue-implementation` → **v1.3.1** (SKILL + both manifests + bundle `VERSION`): drops an unsourceable figure from the entry below. The "never truncate a findings payload" lesson described the lost finding as sitting in a "553-line pre-registration". That was true of the document the reviewer read; five blocking findings were then fixed on the branch before it merged, roughly doubling it, and it now stands at about 1,100 lines — a figure with no vintage attached, in a document the skill's own readers cannot re-derive it from. The length was decoration; "a pre-registration that had no power statement anywhere" carries the whole point, so the count is gone rather than dated. The same audit **retracted a rate**: "about one in four" is no longer claimed, because the host repo reopened its own count (a sixth instance surfaced, and two of the five were documents written from scratch). It now reads "common enough to budget a round for, not a measured rate". Everything else checked out against the source — the six-findings/five-arrived split, the ±0.03-versus-0.17 margin behind "about five times finer", and the 269 → 314 test counts are all recorded in the run's own handoffs. This is the skill's own "a fix ships a fresh instance of the defect it repairs" rule firing on the release that introduced it.
- **2026-08-06** — `overnight-multi-issue-implementation` → **v1.3.0** (SKILL + both manifests + bundle `VERSION`, which had drifted a patch behind): seven lessons from a single overnight run of 17 items — 20 merged PRs, 4 orchestrated workflows, 91 subagents, ~11 hours. **Never `.slice()` a findings payload** (three reviewers returned six critical findings; the merging agent received five, and every visible signal still said the gate had worked — make the actor count what it received against what it answered, and keep the run journal as the recovery path). **Coordinating with sessions you do not control**: claim your intent and your file list on a shared in-repo board before you start, append rather than replace, and don't take the claim down while your PRs are open. **Amend a running orchestration through a file on disk, not the script** — editing the script changes every agent prompt and a resume then re-runs completed work instead of replaying it from cache. A **third kind of collision** neither pre-flight audit can see (the same piece of work under two names, in a live session's uncommitted tree). **Baseline numbers in your own brief go stale mid-run** — measure, never quote. **What an autonomous run may and may not decide** (an assumption is a default, not a ruling; for pre-registered questions disclose rather than compute; an un-run unit is "no result", not "inconclusive"; production changes only in the reverting direction and only on unanimous authorisation from the run's own reviewers, with anything that is not a revert still waiting for a person; merging is a separate grant from changing production). And a **verbatim line for every reviewer prompt** — "Check whether this change ships a fresh instance of the defect it repairs." — which caught five of the twenty merged PRs, every one by re-deriving a number rather than by reading the diff.
- **2026-07-17** — `overnight-multi-issue-implementation` → **v1.2.0** (SKILL + manifests, fixing a manifest-version drift): adds **Phase 0 — backlog triage + owner-ruling application** for unvalidated issue clusters (triage biased against dismissal with adversarial verification of dismissals only; owner cut-line ratification via an interactive review page; rulings baked as greppable issue comments before any build; decision-session / build-session split with a wave-ordered kickoff prompt; follow-up ruling rounds handled additively; successor-before-close sequencing). Also documents that the close-keyword issue trap fires from **docs-only planning PR bodies** ("then close #N" in a kickoff-prompt addendum closes the live tracker on merge). Extracted from a real large-backlog triage-and-rulings run. Cross-links the new [`interactive-feedback-report`](https://github.com/wan-huiyan/interactive-feedback-report) skill.
- **2026-06-02** — Standing convention added: review every **non-trivial PR** with the `roundtable:agent-review-panel` skill (all agents `model: opus`) before squash-merge; trivial/docs-only PRs may skip the full panel. Reconciled with the per-PR tier rubric (the panel is the heavyweight tier; single-reviewer tiers remain for low-risk PRs). `overnight-multi-issue-implementation` SKILL → v1.1.1, `subagent-review-tier-calibration-for-overnight-pr-chains` SKILL → v1.0.1.
- **v1.1.0** (2026-05-08) — Adds `overnight-multi-issue-implementation` for the engineering-side overnight pattern (issues → stacked PRs). README updated to reflect three plugins; install + compose sections expanded.
- **v1.0.0** (2026-04-17) — Initial release bundling two plugins. `overnight-review-client-delivery` was previously a standalone skill; this bundle adds the insight-discovery sibling and unifies the shared patterns (locked-file escape hatch, branch hygiene, file-first successor handoff, archive-and-regenerate).

## License

MIT — see [LICENSE](LICENSE). Contributing: see [CONTRIBUTING.md](CONTRIBUTING.md).
