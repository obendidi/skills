---
name: ui-workbench
description: Design, build, polish, and audit clean, utilitarian web apps, dashboards, data tools, and interfaces with dual-theme semantic tokens, progressive disclosure, disciplined typography, and crisp copy. Use when creating, polishing, auditing, or reshaping a web UI, React/Tailwind app, workbench, dashboard, or landing page.
---

# UI Workbench

Default to a calm, high-signal **workbench aesthetic** — crisp light surfaces, Monaco-inspired dark surfaces, semantic status tokens, progressive disclosure, and zero decorative clutter. **Motivated move rule:** every flourish, border, gradient, badge, and word must orient the user, communicate state, or guide an action; if a choice only announces the creator knew how to make it, delete it. When building a public brand or marketing page with an explicit visual brief, honor the brief's aesthetic while keeping the same restraint and craft.

## 1. Authority, Mode & Plan

Set the visual authority before changing code:
- **Preserve** (feature or polish in an existing app): inherit its tokens, shared components, and layout. Never smuggle a redesign into a polish or feature task.
- **Expand** (partial system): keep confirmed traits and assets; derive only what is missing.
- **Replace / Create** (approved redesign or greenfield): use the defaults below or the explicit visual brief.

Match the workflow to the ask:
- **New screen or redesign — two-pass plan (6–10 lines before coding):**
  - **Format & primary job**: Workspace/dashboard/tool (open directly into live content) or showcase/landing page (earned hero)? What single decision or action does the user come here to make?
  - **Tokens & surfaces**: Semantic base palette (light + dark), radius, and 1 deliberate accent.
  - **Layout & hierarchy**: Viewport shell, primary surface, and what secondary detail hides behind hover, expand, or click.
  - Critique the plan once before coding: cut any unmotivated flourish or generic template default (arbitrary KPI strip, identical rounded SaaS card grid, decorative badges, or filler copy).
- **Polish / refinement — triage in order** (fix the cause at the narrowest level; don't perfect one corner while the main flow is broken):
  1. Broken or blocked tasks, data loss, misleading state, and inaccessible paths.
  2. Missing loading, empty, error, disabled, and recovery feedback.
  3. Flow, hierarchy, responsive breakage, and design-system drift (missing token vs. bypassed shared component vs. local bug).
  4. Visual, copy, and motion consistency.
- **UI audit (read-only unless fixes were requested):** walk the live task and report findings by severity (**P0** blocks task/risks data loss, **P1** major usability or a11y failure, **P2** friction with workaround, **P3** minor polish) without turning taste into defects. Separate confirmed runtime defects from source-level risks.

## 2. Layout & Opening Screen

- **Workspaces, dashboards, tools, docs, and data apps**: Never put a marketing hero banner above the workspace. Open directly into the live tool, table, map, or canvas.
  - Default app shell: full-viewport (`h-dvh min-w-0 flex-col`), collapsible icon-rail sidebar (`defaultOpen={false}` with tooltips when collapsed; footer holds theme toggle, user, and collapse trigger), compact single-line header with left/right action slots, scrollable `<main>`.
  - Make rows clickable for navigation/detail; put secondary actions behind hover, tooltips, or expandable panels instead of repeating buttons on every row.
  - Group sections with whitespace, `1px` hairline borders, or subtle surface tint — avoid nested card-in-card boxes, decorative colored top-edge tabs ("fingernails"), and heavy drop shadows. Establish asymmetric priority: make the primary workspace large and secondary details compact instead of uniform `auto-fit` card grids.
- **Public / hero-led pages (only when the brief calls for one)**: Skip the cliché 50/50 split (`H1 + paragraph + button + 3 stat columns` beside a media box). Let the headline or live visual command the viewport with ≤25 words of supporting copy and one primary action.

## 3. Dual-Theme Semantic Tokens

Define tokens once in CSS variables (`:root` + `.dark`) and map them via Tailwind `@theme inline` — never scatter raw palette classes (`bg-red-100`, `text-green-700`) across components. Set the `.dark` class in a tiny inline `<head>` script before first paint to prevent light/dark flash.

**Default neutral + workbench palette** *(override when a codebase or brief defines its own)*:
- **Light (`:root`)**: white canvas (`oklch(1 0 0)`), cool-slate ink (`oklch(0.129 0.042 264.695)`), soft muted surfaces (`oklch(0.968 0.007 247.896)`), hairline borders (`oklch(0.929 0.013 255.508)`), muted ink (`oklch(0.554 0.046 257.417)`), radius `0.625rem`.
- **Dark (`.dark`)**: editor-grade neutral dark — `#1E1E1E` canvas, `#252526` cards/sidebar/popovers, `#2A2D2E` hover/muted, `#454545` borders, `#3C3C3C` inputs, `#CCCCCC` foreground, `#CCCCCCB3` muted text, `#0E639C` primary action, `#007FD4` focus ring.
- **Semantic status contracts**: Each status (`success`, `warning`, `info`, `destructive`) ships solid (`--x` + `--x-foreground`) and subtle pill (`--x-subtle` + `--x-subtle-foreground` + `--x-border`) tokens.
  - In dark mode, derive subtle surfaces with `color-mix(in srgb, <accent> 14%, var(--background))` and hover tints with `color-mix(in srgb, var(--foreground) 3%, transparent)`.
- **No AI aesthetic reflexes**: Avoid both Wave 1 (unprovoked `#6366f1`/`#8b5cf6` purple, diagonal gradients, blurry aurora blobs, near-black + neon glow) and Wave 2 ("tasteful AI" warm cream `#F4F1EA`/`#FBF9F5` + editorial serif/mono `Fraunces`/`Playfair`/`JetBrains Mono` + terracotta/clay/sage + `//` headings). Prefer flat solid colors unless a gradient communicates depth or state, and match the visual language to the domain.

## 4. Typography, Controls & Motion

- **Typography**: Use 1 versatile sans family (max 2 distinct); use `tabular-nums` on the body font for numbers (monospace only for code, IDs, or logs). Lock ≤3 body sizes below the page title (`4` in dense tables), keep prose `<= 65–80ch`, avoid `< 13px` primary copy, and use **sentence case** (no `ALL CAPS` or `//` tactical eyebrows).
- **Controls, icons & telemetry**: Prefer accessible primitives (Radix/shadcn) and one single-weight icon set (e.g. Lucide `size-4`) used only where it adds clarity — ban emojis (`🚀`, `✨`, `💡`) in UI controls, nav, and headings. Use tabs, switches, segmented controls, or comboboxes instead of button walls. Reserve pills (`rounded-full px-2 py-0.5 text-xs font-medium`) for **exceptional or changing states** (`ERROR`, `DISCONNECTED`, `SYNCING`) — never badge normal/perpetual states (`ACTIVE`, `VERIFIED`, `READY`), never add `01/02` prefixes, and never pulse or animate a badge unless an in-flight process is running.
- **Motion**: Answer user action (open, expand, confirm), never idle decoration. Keep transitions brisk (`140ms–240ms`, ease-out), name explicit CSS properties (never `transition: all`), and honor `prefers-reduced-motion: reduce`.

## 5. UI Copy

- Every word in the UI must earn its place. Cut helper paragraphs, caveats, login/welcome slogan walls, and hype verbs (`elevate`, `supercharge`, `unleash`, `streamline`, `empower`, `unlock`, `transform`).
- **Zero context leakage**: audit every string through the user's eyes — never leak build tools, prompt constraints (`"100% client-side WASM"` on an internal tool), internal briefs, backend queue mechanics (`"in the queue"`), or raw DB field/enum names (`relation: known` → `"known people"`) into UI copy.
- Write from the user's perspective in active voice: `"Save changes"`, not `"Submit"`. Keep verbs consistent across the flow (`"Publish"` button → `"Published"` toast). If a button needs an adjacent sentence to explain it, fix the button label and delete the hint; never label a disabled button with an instruction (`[Select items to import]`).
- Treat empty and error states as direction, not mood: state plainly what happened and the next action to fix it. No apologies, no vague errors, no `→` tacked onto buttons, and no em-dash clutter.
- Keep one language per surface.

## 6. Visual Verification & Audits

Before finishing, inspect the rendered UI in a browser when tools are available:
- Check both **light and dark themes** and **desktop + narrow/mobile (`390×844`)** viewports.
- **Visibility & reachability**: open real menus, popovers, dialogs, and scroll regions; confirm controls are not clipped, occluded by sticky bars/overlays, or unreachable by keyboard/scroll (DOM presence does not prove visibility).
- **Effective contrast**: verify body text (`>= 4.5:1`), large text (`>= 3:1`), controls, and focus rings against their actual rendered background (translucent layers, hover tints, gradients, images) rather than inferring from token names.
- **Layout & numbers**: confirm single-line headers, aligned numeric columns (`tabular-nums`), visible keyboard focus, zero horizontal overflow, and zero clipped text.
- **State & form recovery**: exercise reachable loading, empty, error, and form recovery paths (invalid input → fix → blur/submit → leave and revisit) so stale error markers do not linger.
- **Outside critique (new screens and redesigns)**: once it works, have a fresh subagent that didn't build it critique the rendered screens, then fix the worst problems. Two rounds at most; skip it for small polish.
- **Honest coverage**: separate code checks from rendered inspection, and state any unchecked themes, viewports, or states explicitly.
