---
name: plain-writing
description: Write clear, understated, concrete technical prose for PRs, RFCs, READMEs, changelogs, engineering notes, and story-first blog posts or launch articles without AI filler.
---

# Plain Technical Writing

Turn verbose or AI-sounding technical text into direct, verifiable prose that engineers actually read.

## Core Rules

1. **Conclusion first**: open with the verdict, problem, or user-visible outcome in one sentence. End with the next step or open decision. Never open a PR or doc with a file-by-file inventory.
2. **Concrete over vague**: name the exact module, metric, baseline, and sample size. Replace "significantly faster" with `78 ms -> 35 ms on 120 MOT17-09 frames`.
3. **Separate evidence from opinion**: keep observed facts, proposals, accepted decisions, and verified results distinct. State what went unchecked or is `unknown` instead of smoothing over gaps.
4. **Describe what it does now (no context leakage)**: code comments, READMEs, and reference docs describe current behavior — keep conversation history, prompt constraints, internal brief slogans, stack trivia, and raw internal schema names out of durable docs and reader-facing copy unless directly relevant. Put implementation history in commit/PR messages; exception: RFCs and ADRs *must* preserve decision rationale, tradeoffs, and rejected alternatives.
5. **Match scope to the reader**:
   - **Changelogs**: user-visible outcomes only (no internal refactors unless behavior changed).
   - **READMEs / technical docs**: state real limits, compatibility boundaries, and non-goals plainly.
   - **Drafts in the user's name**: match their cadence and keep only the main points.

## Blog Posts & Launch Articles

For long-form articles, engineering notes, and launch write-ups meant to be read end to end:

- **Story first, reference in the repo**: explain the concrete problem, core idea, and main visual or benchmark in the article; link to the README, scripts, or `<details>` blocks for model matrices, flag tables, schemas, and secondary ablations. Keep code to 1–2 short commands graspable in three seconds.
- **Explain before showing**: frame the problem and explain the metric in plain English before dropping a chart, and state the takeaway directly instead of narrating layout ("the chart below shows...").
- **Rounded prose, exact evidence**: round narrative estimates to 1–2 significant digits (*"nearly 60,000 frames"*, *"about a second"*) unless rounding crosses a decision threshold; keep dates, prices, versions, and reproducible flags exact, and state measurement caveats right beside the chart.
- **Multi-session drafts**: keep a short `DECISIONS.md` beside the draft (title, headline numbers, framing, hand-rewritten wording, date). Read it before every edit and ask before changing a logged decision.

## Cut AI Tells on Sight

Delete or rewrite these patterns before returning any draft:

- **Filler adverbs**: `just`, `really`, `very`, `simply`, `actually`, `basically`, `seamlessly`, `effortlessly`.
- **Marketing adjectives & performative verbs**: `powerful`, `robust`, `blazing-fast`, `easy`, `quick`, `modern`, `cutting-edge`, `game-changing`, `comprehensive`, `production-grade` (prove it with a number or delete it), and `elevate`, `supercharge`, `unleash`, `streamline`, `empower`, `unlock`, `transform`.
- **Vague quantifiers**: `significantly`, `substantially`, `many`, `various`, `numerous`.
- **Recap transitions & throat-clearing**: `In summary,`, `It's worth noting that`, `Let's dive into`, `Here's why that matters:`.
- **Decorative emojis & rhythm tics**: emoji prefixes (`🚀`, `✨`, `💡`) on headings or bullets (keep explicit convention markers such as bot attribution callouts), em-dash piles (`— ... —`), rhetorical "Not just X — it's Y" contrasts, and rule-of-three buzzword triads.

## Quick Self-Check Pass

Before finishing: cut the first paragraph if it adds no signal, verify every claim has a concrete subject or number, verify rounded narrative claims match exact chart/source data, and state caveats or unmeasured pieces plainly.
