# Smooth motion implementation plan

> **For agentic workers:** Use superpowers:executing-plans for the assigned implementation stage. The coordinator uses the independent-dev-review workflow: implementer first, a fresh read-only reviewer second.

**Goal:** Add visually distinctive, smooth interactions without distracting from quote reading.

**Architecture:** Extend the existing single-file static UI. Keep data loading/rendering semantics, native browser scrolling and local marked.js. Use CSS and browser animation/observer APIs, no new runtime library.

**Tech Stack:** HTML, CSS, Vanilla JS; Node regression test; installed Python Playwright with Chrome/Edge.

**Spec:** `design-system/soul-quotes-archive/MASTER.md`

## Global constraints

- Worktree: `E:\dev\my_projects\Vibe Coding\soul_quotes_archive`, baseline HEAD `5ac950a`.
- `心灵鸡汤.md` has pre-existing user changes. Never edit, revert, stage or commit it. Preserve all quote content.
- Preserve existing layout, theme, responsive support, offline local assets and no-build workflow.
- No installation, new dependency, commit, push or deployment. Use current checkout.
- User opted out of further design questions; proceed through implementation and independent review.

## Review focus

- Rapid reverse / all-expand / all-collapse: state and focusability must follow last input.
- Long open categories followed by navigation: target remains aligned after animation settles.
- Mobile drawer opened then viewport widened: no invisible overlay, locked body or stranded focus.
- Reduced motion at load and changed mid-animation: all movement and smooth scrolling stop appropriately.
- Delayed, empty, malformed or failed Markdown: status remains visible; no stuck hidden reveal state.

## Task 1: Coherent motion layer with real-browser regression

**Files:** modify `index.html`, `README.md`, and only necessary existing test adaptation; create `tests/motion_browser_test.py`. Design-system and plan docs are coordinator-owned.

**Interfaces:** preserve existing `toggleCategory(id)`, `jumpToCategory(id)`, `expandAll()`, `collapseAll()`, `toggleSidebar()` and fresh-content load behavior. Internal animation helpers are implementer-owned; keep them small and shared.

- [x] Read relevant source and spec. Read TDD skill before implementation. Capture existing Node test result.
- [x] Add real-browser failing assertions for a non-instant accordion transition (sample intermediate geometry after 80ms), rapid reversal final open/closed states, reduced-motion immediate transitions and no smooth scroll. Run against baseline and retain red evidence outside repository.
- [x] Implement finite light accent / staggered entrance, polished hover and press, continuous folding, TOC accent / progress, and smooth accessible mobile drawer. Avoid continual background animations. Batch reads before writes and avoid per-quote observers/timers.
- [x] Extend browser assertions for content preservation, TOC navigation, expand/collapse-all, drawer keyboard/Escape/scrim/resize, overflow at 390/820/1440/1920 widths, delayed/error/empty loading states, reduced-motion runtime changes, no application page errors. Leave one repeatable test file, not a new framework.
- [x] Run `node tests/load-content.test.cjs` and `python tests/motion_browser_test.py`. Test launches its own temporary loopback server and installed Chrome; no persistent server required.
- [x] Capture screenshots and actual frame/long-task evidence outside repository. Coordinator compares with baseline and inspects screenshots. Do not claim guaranteed FPS.
- [x] Update README with implemented motion and runnable checks; report exact modifications, commands, results and remaining unverified cases. No commit.
- [x] Coordinator dispatches a fresh reviewer on the complete candidate; fix confirmed findings in same implementer and obtain fresh review, at most 3 rounds.


## Final verification

- Final application SHA256: `A65A70C1C1E08C970748B293CEA86C1D1903DC5170AEA8A068E5A905847DEB9E`.
- Independent round 1: FAIL; bottom navigation used intermediate fold geometry. Reworked using the existing shared settled-layout / last-navigation mechanism, with a new failing-then-passing regression test.
- Independent round 2: PASS; Node regression passed, all 8 real-Chrome tests passed twice (45.679s and 39.566s). Independent real-click bottom navigation and content/viewport checks passed.
- Two historical fixed-time geometry assertions failed during overlapping browser runs; their logs remain available. Load-related sampling sensitivity is an inference, not a proven product cause. They were not erased or weakened; final independent serial reruns passed.
- Final-version same-browser measurements: baseline and candidate P95 16.8ms; max frame interval 216.8ms vs 66.7ms; long tasks [250ms,81ms] vs none in that workload. Total task time grew with the new animations (1.01s to 2.23s). These are local measurements, not universal FPS guarantees.
- Actual Markdown: 27 categories, 280 quotes; DOM quote-text hashes match baseline; source Markdown hash unchanged. Four viewport screenshots inspected.
- No dependency installation, commit, push or deployment. Other browser engines, physical touch devices, screen readers and low-end hardware remain unverified.
- Full reports, screenshots and retained failure evidence: `C:\Users\10524\.codex\visualizations\2026\12\03\01a23a83-9f17-7c40-90d6-f1d5d64900f5`.
