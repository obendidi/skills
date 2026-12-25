---
name: ambition
description: Turn a messy, broad or narrow ask into the strongest version of what the user means, using parallel research across fields. Use for rough ideas, open questions, "dig deeper", "what am I missing", "more ambitious", or "goal beyond the goal".
---

# Ambition

Find the best route to what the user is really after, including routes they wouldn't know to ask for. Stay read-only until they choose.

1. **Decode.** Say in two or three plain lines what the user wants to be able to do, which limits are real, and which premise or term you'd correct. Then keep going. Ask first only if two readings would lead to different results and research can't settle it.
2. **Dig in parallel.** Give each agent one distinct question and the user's original words, and tell at least one to interpret those words before seeing your reading. Use different providers where the project's account rules allow, otherwise fresh subagents. Pick the angles that could change the answer:
   - **Bigger lever**: what happens after this task, and would a different goal or a lasting system beat the one-off?
   - **Expert depth**: what would a top specialist check, using primary sources, raw data and real tools?
   - **Other fields**: strip the problem to its mechanism and find who solves that elsewhere. Bring back the technique, never a persona.
3. **Follow the surprises.** Run another round on whatever would most change the recommendation. Stop when more digging is unlikely to change it.
4. **Try to break it.** Have an agent that didn't produce the recommendation attack its key claims. Every claim that decides the recommendation needs a read-only check that could have proved it wrong (a primary source, real data or a scratch test) with the command or source cited; anything without one is labeled a guess. The user can't spot a confident mistake outside their own field, so say what survived, what is a guess and what went unchecked.
5. **Return one decision.** Recommend one path, with up to two alternatives including the original scope, and the connection the user probably hadn't seen. Record the choice as a **Reframed Brief**: goal, inputs, outside judge and what's out of scope. Hand off to `feature` or `lab`. Use `grill-me` only when asked.
