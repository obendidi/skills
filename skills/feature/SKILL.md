---
name: feature
description: Use for involved features, multi-file refactors, schema or API changes, plan mode, or explicit tier 2 requests.
---

# Feature

Stay read-only through planning. Agree on the behavior that must survive the change.

## Understand the change

Read the affected code, callers, tests and repository conventions. For shared contracts, find all consumers and caches, including those relying on wire formats, tokenizers or vocabularies. Check logs, usage or tickets for evidence of the problem. Flag missing evidence or a broken existing pattern.

Carry forward confirmed decisions, including an agreed brief from `ambition` or `grill-me`. If the request would silently reverse one, ask which to keep before editing. Honor explicit overrides. Settle technical choices yourself and note them in the plan. Batch the ones that change what the user gets or risks, with a recommended default for each. Skip questions answered by the code or user.

## Agree on a plan

In chat, use at most 40 lines to cover the following.

- Goal, evidence, scope limits and behavior to preserve.
- Affected files, contracts, migrations and owners. Explain tradeoffs only where there's a choice. Prefer reuse and one default path.
- Ordered steps with a concrete verification command for each.
- Failure modes, data loss, compatibility across mixed versions, errors that could go unnoticed and how to roll back.

Get explicit plan approval before editing, scaffolding or installing dependencies. Accept native plan approval. If the user already approved this scope or explicitly requested a direct build outside plan mode, state assumptions and proceed within that authority. Silence is never approval.

## Build and verify

1. Verify each step once, with the tests that cover it, before starting the next. Run the full suite once at the end. For risky steps such as migrations, check as much as needed. When replacing code, move callers and retire the old path together when safe. Otherwise state what still needs to migrate. Use existing checks to enforce boundaries.
2. Stop and revise the plan if you discover a new contract change, migration or wider impact. Seek approval for the new scope.
3. Run one read-only `review` on the final diff, not on intermediate steps. Check correctness, security, unnecessary complexity and missing tests. `pr` reuses this review. For auth, data, contracts or multiple services, offer an independent `council` critique at planning and review.
4. Use `pr` to ship only when asked.
