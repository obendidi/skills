# Skills for coding agents

Pick a workflow by what you still need to learn.

- **I know the fix.** [quick](skills/quick/SKILL.md) checks callers, makes the change and verifies it end to end.
- **We need to agree on the design.** [feature](skills/feature/SKILL.md) finds affected callers and asks for approval on a short plan before editing.
- **We need to find out what works.** [lab](skills/lab/SKILL.md) reproduces the problem and tests competing fixes against the same starting point.

For example, [Trackflow](https://github.com/obendidi/trackflow/pull/117) stretched video frames to fit a square detector input. Preserving the aspect ratio and padding the edges raised YOLO26 Nano’s tracking score on MOT17 validation from 29.9 to 37.4 HOTA. With another detector, RT-DETRv2 R18, the same change gained just 0.1 HOTA and lost 1.2 MOTA. Only the YOLO26 presets changed.

## Install

Use Node.js 22.20 or later and the [skills CLI](https://github.com/vercel-labs/skills). To try one workflow, run this in the project where you need it.

```bash
npx --yes skills@1.10.1 add obendidi/skills --skill quick
```

Choose your agent when prompted. Repeat `--skill` to select more skills. Omit it to browse the collection. Add `-g` to make your selection available across projects. For Antigravity, pass `-a antigravity` explicitly.

Try asking your agent to “use quick to reproduce the rounding bug, fix it and run the ledger tests.” Each skill includes its own instructions. You can also [read them online](https://skills.sh/obendidi/skills).

## Other tasks

| When you need to… | Use |
| --- | --- |
| Turn a rough idea into a researched recommendation | [ambition](skills/ambition/SKILL.md) |
| Check a diff for bugs, missing tests and unnecessary changes | [review](skills/review/SKILL.md) |
| Get independent critiques of a plan or change | [council](skills/council/SKILL.md) |
| Open a pull request or follow checks and reviews | [pr](skills/pr/SKILL.md) |
| Extract text or classify files with a local model | [local-llm](skills/local-llm/SKILL.md) |
| Build or inspect a web interface | [ui-workbench](skills/ui-workbench/SKILL.md) |
| Write a README, proposal or changelog | [plain-writing](skills/plain-writing/SKILL.md) |
| Turn an engineering result into an article | [editorial-writing](skills/editorial-writing/SKILL.md) |

Lab and council can use multiple providers in T3 Code. Their instructions also cover running with one provider.

## License and credits

[MIT](LICENSE). Council adapts [t3dotgg/tstack](https://github.com/t3dotgg/tstack). See its [license](skills/council/LICENSE) and [source](skills/council/SOURCE).
