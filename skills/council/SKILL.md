---
name: council
description: Independent multi-provider code review or plan/RFC critique using the review rubric, with fast-tier and single-provider fallbacks. Use when the user says "council", "council of 2", "council of 3", "fast council", or "cheap council".
---

# Council

Independent review by strong models from different providers, applying the `review` skill rubric across separate seats with a clean fallback when only one provider is available. Stay read-only by default — edit files and run Round 2 re-reviews only when the user asks to fix/iterate.

## Seats

### Multi-provider (when available)

- **Default (`council` or `council of 2`, 2 seats)**: two top-generation flagships from distinct model families at `high` effort (`medium` on Claude Opus 5.6; levels don't carry over between models, so retest after an upgrade), at least one from a provider that did not author the change (if only one non-author provider is available, pair it with a fresh same-provider subagent). Never duplicate a family across providers or pad with older/smaller tiers. In T3 Code, when `quota_router` MCP is available, call `route_pick` (`task_type="review"`, `distinct_families=true`, `exclude_family=<author family>`) to pick healthy/expiring seats within project account fences; otherwise resolve via `orchestrator_capabilities`, then launch read-only `delegate_task` seats in parallel.
- **`council of 3` or named seats**: 1 flagship per distinct model family (Claude, Codex, Antigravity), or exactly the seats the user names. Only when the user asks.
- **`fast council` / `cheap council`**: mid-tier fast models across 2–3 providers for routine PRs when flagship latency/cost is unnecessary.
- **Unavailable / quota-limited providers**: if the user pinned a provider or model, report it instead of substituting. Otherwise, on quota/`429`, fill with a peer flagship from a healthy provider (or drop cleanly to 2 seats / single-provider fallback, noting the degradation in 1 line).

### Single-provider fallback

When only one provider is available (and the user did not request a specific missing provider):
1. **State the fallback explicitly** before reviewing (same-family models share blind spots, so never present this as true multi-provider independence).
2. Launch **1 fresh, read-only subagent** (no author conversation history) with the full `review` rubric. Add a second only when the diff is too large for one reader's context or touches auth, data or several services; split the work by files or subsystems, not by fixed roles, since each extra reader re-reads the same code.
3. If the harness has no subagent tool, run one cold-read self-review against the exact target diff (`git diff HEAD` + untracked files for WIP, or `git diff <base>...<head>` for branches/PRs) using the `review` skill rubric.

Never edit the checkout while reviewers are reading it.

## Seat Briefs

### Code review brief (uses `review` rubric)

```text
Review only. Do not edit, commit, push, comment on PRs, or start subagents.
Repo: <abs path> Target: <WIP | base..head SHA | PR #> Intent: <intent> Out of scope: <scope> Checks: <results>
See: <git diff HEAD + relevant untracked files for WIP, OR git diff <base>...<head> [-- <paths>] for committed branches/PRs>.
Apply the `review` skill rubric (read callers/tests; check correctness & spec, value & adoption, high-confidence security after tracing untrusted vs server-controlled input, design elegance vs hotfix, scale/tests, and lean/anti-bloat).
Skip style unless it hides a bug. Every finding needs a concrete case or cleaner seam.
Tag each finding observed (logs, tickets, hit in normal use), likely, or rare (needs unusual timing or sequence); rare outside auth, security, or irreversible data loss is a nit.
blocker = intended case wrong, exploitable security, or data loss. should = real bug, missing spec, ugly hotfix with clear better seam, risky untested code, or bloat. nit = rest.
Reply:
VERDICT: APPROVE or CHANGES
SUMMARY: <1 line: clean design vs tactical hotfix + worth it?>
C1 [blocker|should|nit] [observed|likely|rare] <file>:<line> <claim>. Fix: <suggestion>
```

### Plan / RFC / design critique brief (non-code)

```text
Critique only. Do not edit files or start subagents.
Target: <path or inline spec> Goal: <goal> Constraints: <constraints>
Challenge assumptions, problem fit (is it worth building, how is adoption measured?), simpler/more elegant alternatives, failure modes, and hidden complexity.
blocker = flawed premise, unworkable design, or severe risk. should = material gap or simpler architecture. nit = minor polish.
Reply:
VERDICT: APPROVE or REVISE
SUMMARY: <1 line: overall coherence + biggest strength/weakness>
C1 [blocker|should|nit] <section> <claim>. Fix: <suggestion>
```

## Acting on Findings

Seats already checked their findings against the source. Re-check only the findings you will recommend or fix, and re-classify rare cases or minor costs as nits. Report verified findings first with a recommended fix list (`observed` and `likely` only), and flag any fix that adds more code than the bug it prevents. Only edit when asked to fix/iterate:
- **Agree**: make the smallest fix (prefer deleting or simplifying code over adding guards or wrappers).
- **Disagree**: cite `file:line`, test, or output.
- **Out of scope / nit**: decline in one line and list as a follow-up.

## Rounds & Report

- Budget: **1 round**. Run a second only when the user asks to iterate or an `observed` blocker is still open after the fixes, and a third never without asking. Re-reviews use a fresh reviewer/delegate with the ledger of `fixed:`, `disagree:`, and `declined:` items, and check only the ledger and regressions: new findings in code the fixes added are follow-ups unless blocker.
- Stop and propose a simpler cut when most findings target code the last round added, or the diff has grown by half since round 1.
- Findings that would change a decision the user already made (a title, a headline number, wording they rewrote, a scope ruling) go back to the user as a question, never into the fix list.
- Stop early when a round returns only nits. If disputed after 2 replies or budget ends, present both sides in 2–3 lines for the user to decide.
- Report each seat's verdict per round, plus verified findings, disagreements, and follow-ups. Add to a PR description only if asked.
