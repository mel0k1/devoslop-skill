# Route: frontend

Distilled from impeccable (modes, craft floor, audit) and anti-slop core, ui, human, layoutmobile. The filter stops generic AI output; the craft floor raises the result above "not slop". The brief wins over every aesthetic default here: pinned eras, palettes and fonts are honored even when they collide with a saturated-pattern warning.

## Direction before layout

Check for `DESIGN.md` or `design.md` before building, both spellings, case matters. With direction: follow it and apply the rules below as a filter; use its measured tokens directly for color, type, radius, shadow and spacing instead of re-approximating values by eye. Without direction: ask once whether the user has one. A result built with no direction is a draft, not a shippable deliverable.

## Modes

Pick the mode from the surface, not the product:

- Persuade: the visitor decides and acts (landing, pricing). The opening makes the offer intelligible and desirable and exposes the category's real action in its working form: a route search, open appointment slots, add to cart. A decorative link pointing at it elsewhere does not count.
- Operate: the visitor completes a task (app, dashboard). A working product of its category first: shell, work areas, standard controls the visitor already knows. The visual world lends type, palette, density and one signature move; it never supplies the navigation model or the controls. A grey screen with one accent is the category default, not restraint.
- Read: the visitor understands (docs, article). A document of its kind: the world owns the frame (masthead, rail, ground, title and section openers), the reading column stays calm at a 60-75ch measure, monospace only for code, parameters and small labels.
- Experience: the visitor is inside the work (portfolio, gallery). The artifact leads from the first viewport, chrome recedes.

## Purpose test

Before any visual technique, answer: what does this serve? If the only reason is "it looks AI" or "it looks safe", remove or rework it. If it names a hierarchy, identity or readability goal, keep it and note the reason.

Done means all three: every technique passes the purpose test; the result has its own character (swap the logo and it should still feel unique); it works in every state, theme, breakpoint and keyboard-only path.

## Slop patterns to scan for

- Visual: blue-purple gradient default, glassmorphism on everything, pill radius everywhere, shadow with no offset (a zero-offset colored halo is decoration, not depth), glow on everything, grid or blueprint background, trend stacking, dark mode without a reason (theme follows the use scene, not habit), 5+ colors without a system, one accent on every element, sterile flat default with no identity.
- Layout: template hero sequence, identical copy-paste cards, boxes inside boxes (nested cards always wrong), bento grid by default, fake terminal window, uniform spacing across sections, always-three-steps, trusted-by logo bar, middle pricing tier highlighted by default, 4-column template footer, every section the same rhythm, section numbers 01/02/03 unless the sequence carries information, modals for tasks that need no interruption or protected focus.
- Decor: sparkle, star, magic and robot icons, emoji or unicode glyphs standing in for icons, same thin-stroke icon library everywhere, colored left stripes on cards (use a full border, a tint or a leading icon), arrows on every button, capsule badges, eyebrow badge above the headline, monospace headings without reason, gradient text (use weight or size), hard offset shadows outside a real neobrutalist world, undraw or blob illustrations, sketch-style SVG scenes.
- Copy: em-dash chains, generic CTAs (Get Started, Learn More, Try Now), AI buzzwords (AI-powered, next-generation, seamless, cutting-edge), invented statistics, invented testimonials, fabricated trust claims (SOC 2, ISO 27001 without evidence), controls that do not name their action.
- Behavior: buttons that do nothing, search that does not filter, filters that change nothing, dead navigation links, happy-path-only design with no empty, loading or error states, FAQ with template questions.
- Dashboard: default dashboard shell with scaffold sidebar, stat cards with invented numbers, filler activity feed, charts without a question, generic table columns, filler data in fields, placeholder empty and loading states.
- Motion: endless pulses and loops, identical section fades stacked, template animation stacks.

One pattern is fine when it serves a purpose. A cluster without reasons is slop. A design done only when function, identity and states all hold.

## Craft floor

- Every interactive element works, or it does not exist.
- Every section exists because the content needs it, not because every AI landing page has one.
- Real copy, real numbers, real imagery - or nothing. Empty is better than deceptive.
- Refinement preserves the incumbent identity and behavior; redesign replaces the look, never the product truth. Never split the difference into polish on a discarded look.
- Empty, loading, error and success states are designed, not just the happy path.
- Spacing rhythm: tight groups, generous separation, more space above a heading than below it, a documented spacing scale (4-unit base covers the useful middle steps) instead of one-off values.
- Type: body measure 65-75ch, display max 6rem, tracking floor -0.04em, clear scale and weight steps, balanced headings, no text overflow at any width.
- Depth declared once: border or shadow, not both on the same box. Card radii 12-16px, pills for small controls.
- Browser surfaces themed, not defaulted: text selection, caret, scrollbars, focus rings, tabular numerals.
- Errors name the problem and the recovery, not just a red border.
- Secondary text on a colored surface is tinted from that hue, never grayed.

## Accessibility floor

- Compute contrast, never eyeball it: ratio = (L1+0.05)/(L2+0.05) on linearized channel values; 4.5:1 normal text, 3:1 large text (18px+) and non-text (borders, icons, focus indicators, chart segments). Near-threshold trap: 4.4983 rounds to 4.50 for display and still fails 4.5:1. Common pairs: #777777 on white 4.48 fails, white on #666666 5.74 passes, #555555 on black 2.82 fails.
- Text over a photo or gradient: scrim or solid block behind it, verified at the worst spot the text crosses, not the best.
- Never `outline: none` without a visible replacement. Focus indicator at 3:1 against its neighbors, checked in dark and light.
- No color-only feedback: every status pairs with text, an icon or a pattern. Error text first.
- Keyboard: every control reachable and operable with Tab, Enter, Space; dialogs close with Escape; tab order matches visual order; no mouse-only menus, no drag without a keyboard or tap fallback.
- Affordances: `cursor: pointer` on every enabled control, set once in the base layer, `not-allowed` on disabled; native elements over div-onClick, a custom control gets a role and state attributes; icon-only controls carry an accessible name; every field has a real `<label for>`; distinct hover, active and disabled states.
- Whole documents only: `lang` on `<html>`, one `<main>`, one `<h1>`, no skipped heading levels, unique `<title>`.
- Text survives 200% zoom without clipping; a focused input never hides behind the mobile keyboard.
- Motion runs on transform and opacity, 150-250ms, one authored moment per surface, exponential ease-out. Non-essential motion is wrapped in `prefers-reduced-motion: no-preference`; anything moving for 5+ seconds gets a visible pause control.

## Mobile is a different layout

Mobile is not the desktop layout at a smaller size. It reflows: re-stacks, rescales, reorders with intent.

- Breakpoints sit where the content breaks, not where devices do. Define states across the whole width range; the 600-1024px band (tablets, small laptops) must not be a stretched stack or a crammed grid.
- No trailing-override mobile styles bolted on at the end of a desktop stylesheet.
- Mobile register: smaller type step, tighter padding and gaps (roughly half desktop), fluid type with `clamp()` or a breakpoint step instead of fixed px, sections size to content (`auto`, or `dvh` where a real full-height section is intended, never `100vh`).
- Grids collapse: columns stack at the breakpoint, tracks sized with `minmax()` or `auto-fit`, no forced 12-column on phone content, `min-width: 0` on flex and grid children so they can shrink.
- Zero horizontal scroll, nothing clipped: contain or reflow wide tables and code blocks, `max-width: 100%` on images, `overflow: hidden` never hides content that failed to fit.
- Tap targets 44x44px with a clear gap between neighbors; hover-only interactions get a tap equivalent with visible `:active` feedback.
- Nav reflows: a bottom nav for primary destinations or a labeled menu; no bare hamburger carrying the only way around; fixed bars reserve their height with scroll padding and safe-area insets; sticky headers stay compact and shrink on scroll where appropriate.

## Verify

Look at the rendered page at shipped sizes, not just the code. Batch fixes, re-verify after. Audit lens, score each 0-4: accessibility, performance, theming (tokens, dark mode), responsive (targets, overflow, gestures under touch), implementation integrity (a coherent product-specific system, not a template interchangeable with any product). Verify by dragging through the whole width range, minimum 360px and 1440px. Delivery gate: purpose test passed, own character present, every state works, mobile reflows across the range, keyboard path holds, nothing fabricated.
