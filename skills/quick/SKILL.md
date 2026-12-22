---
name: quick
description: Use for small, localized fixes when asked for quick or tier 1, or when no equivalent default is loaded.
---

# Quick

1. Read the affected code, callers and tests. Respect read-only scope. If the change conflicts with a recorded decision the user hasn't explicitly reversed, ask before editing.
2. Fix the cause with the smallest complete change. Add a focused test for nontrivial logic.
3. Run the tests for what you changed once. At the end, run all cheap local checks once, including the affected flow end to end. Review the diff for dead code and unrelated edits.
4. Report the result and any remaining risk or checks blocked by time, cost or access.

If the change crosses services or alters a contract, propose `feature`. If the cause stays unclear, propose `lab`. Explain why before switching.
