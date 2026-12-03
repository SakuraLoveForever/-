# Soul Quotes Archive · Motion system

## Intent and scope

2026-12-03: 用户授权直接实现，要求「炫酷一点，保证流畅丝滑，不要影响阅读」。保留蕾姆深蓝单主题、插画、字体、内容、现有桌面与移动布局。增强动效和反馈，不重建站点，不增加业务功能。

## Existing visual system

- Background `#080e17`, surface `#0f1926`, hover `#13202f`; opaque reading cards keep text contrast stable.
- Text `#e2ecf7`, muted `#96adc6`, accent `#7ec8e3`, strong accent `#a8d8ea`.
- Existing system UI / Noto Serif SC typography; quote text 1.02rem / 1.9, no moving or distorting text during reading.
- Preserve current 272px sidebar, 880px drawer breakpoint, 560px compact layout, 1600px artwork layout.
- Existing 14px card, 10px quote-row corners and spacing remain. Extend existing SVG icon vocabulary only if needed.

## Motion direction

「深海微光」：明显、精致、有层次，但动效集中在进入和操作时。

- Entrance: restrained staggered opacity / translateY reveals, 420–600ms, travel at most 18px; only visible / entering cards, not all quote rows. Content remains immediately interactive.
- Ambient light: soft static blue / cyan radial halos; a finite opening light sweep is allowed. No perpetual particle canvas, cursor trails, flashing backgrounds, or continuous movement behind reading text.
- Hover / press: 160–220ms easing, at most 2px lift or subtle scale, edge glow and restrained header spotlight on fine pointers. Do not tilt or transform the whole reading card.
- Accordion: continuous open AND close, 280–360ms, interrupted interactions follow the latest input without stale callbacks; all categories start collapsed on every page load/reload; expansion happens only after user input.
- Navigation: animated current-item indicator or equivalent moving accent; native scrolling remains native (no scroll hijacking). A thin non-interactive reading-progress line may track document position.
- Mobile drawer: 280–360ms slide + scrim fade; focus / Escape / tap scrim / resize handling must agree with its visible state.
- Reduced motion: no entrance displacement, ambient motion, animated folding, spotlight following, or smooth programmatic scroll; all functions remain usable. Runtime preference changes finish/cancel active effects correctly.
- States: loading, empty/malformed content, HTTP failure, hover, active/disabled navigation controls and focus indicators must remain legible and stable.

## Implementation decision and reuse

Keep HTML + CSS + Vanilla JavaScript and the existing local marked.js. Use browser CSS transitions, Web Animations API where interruption needs it, IntersectionObserver for one-time entry, and one event-driven requestAnimationFrame scheduler for scroll/pointer updates. No idle JS animation loop and no extra runtime/CDN dependency.

Primary design reference: [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), particularly motion restraint, reduced motion, visible focus, and a coherent design system. Native platform reference: [Element.animate](https://developer.mozilla.org/en-US/docs/Web/API/Element/animate).

Candidates inspected on 2026-12-03 (GitHub displayed rounded stars; GitHub API returned 403 rate limiting, so latest substantive commit/release and archive status are **unverified**, not assumed):

| Candidate | Stars | License | Reusable capability / adaptation | Cost and decision |
| --- | --- | --- | --- | --- |
| [Motion](https://github.com/motiondivision/motion) | 36.0k | [MIT](https://raw.githubusercontent.com/motiondivision/motion/main/LICENSE.md) | Vanilla animate, stagger, scroll and springs; wire into existing accordion and lifecycle | Low integration, additional shipped dependency; preferred if native APIs prove insufficient, not needed for this scope |
| [Anime.js](https://github.com/juliangarnier/anime) | 75.4k | [MIT](https://raw.githubusercontent.com/juliangarnier/anime/master/LICENSE.md) | Timelines, SVG and interactive animation; custom DOM/state integration still needed | Medium integration relative to a single static page; capabilities beyond current need |
| [GSAP](https://github.com/greensock/GSAP) | 31.7k | Custom license; full terms unverified in this check | Timelines and ScrollTrigger; would require additional distributed library and own accessibility integration | Medium integration and licensing review; unnecessary for this scope, not adopted |

No upstream runtime source copied or installed. Existing native platform capabilities cover this work; no license redistribution or build tooling added.

## Observable acceptance

1. Visible, coherent entrance / ambient accent / hover feedback and animated open-close; text is fully readable at rest.
2. Rapid repeated toggles and expand/collapse-all settle to requested states. Closed contents have no keyboard focus targets. TOC targets and progress remain correct after layout changes.
3. Existing fresh Markdown fetch, all categories default-collapsed, callouts, all category / quote content, external links, navigation, file:// guidance and error handling preserved.
4. Desktop 1440×1000 and 1920×1080; mobile 390×844 and tablet 820×1000: no horizontal overflow, readable layout, working drawer. Keyboard and runtime reduced-motion checks pass.
5. Browser console has no application exceptions. Compare before/after same-browser frame timing and main-thread long tasks over toggling, expand-all and scrolling; disclose measurements, not an unsupported universal FPS guarantee.
6. Run Node loader regression and a repeatable real-browser interaction test. Inspect actual screenshots. Independent reviewer must return PASS for final candidate.

## Non-goals

No framework migration, server/backend changes, content editing, third-party analytics, deployment, commit/push, custom cursor, autoplay media, persistent particles, scroll interception, speculative fallbacks, or unrelated refactor.


## 2026-12-03 · Brand-link icon correction

User requested the original brand logos instead of decorative dots. The top-right Xiaohongshu, GitHub and Bilibili links now use the unmodified SVG paths from [Simple Icons](https://github.com/simple-icons/simple-icons), [CC0-1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md), fetched on 2026-12-03. SVGs are embedded locally; no package or remote runtime asset request is added. Xiaohongshu uses its source brand red `#FF2442` and a viewBox cropped only around the wordmark’s existing blank space for legibility; other logo colors retain the dark-theme treatment. Standard icon size is 18px; the wide Xiaohongshu wordmark is 30px. Visible link labels remain the accessible names; decorative SVGs are aria-hidden. Existing links, hover/press behavior and mobile visibility rules are unchanged.


## 2026-12-03 · Default category state

User requested every category to start collapsed. Remove the automatic first-category expansion from the existing loader, retaining the renderer’s existing collapsed/inert/aria-hidden state. Opening a category, TOC navigation and expand-all stay unchanged. Verify initial load, expansion followed by reload, keyboard activation and navigation. No persistence or new state layer is needed.



### Icon-only refinement

User requested no adjacent platform names. Top-right brand links are now icon-only, with 42×36px centered targets. The existing title tooltip is retained and aria-label supplies each link’s accessible name; SVG shapes and destination URLs are unchanged.
