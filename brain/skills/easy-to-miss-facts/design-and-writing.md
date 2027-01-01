# Design and writing: facts that are easy to miss
*Part of [easy-to-miss facts](SKILL.md).*

Saved on 27 Dec 2026 from general skills AnIdeaLab had copied from other makers, just before it deleted them as things an agent already knows. **Each fact is as the skill had it, not checked**, so look at the source before anything rests on it: apps, limits and dates change. The skill it came from is in brackets.

## Web animation performance
- Motion (Framer Motion) 14.2+ hardware-accelerates the `x`, `y`, `scale`, `rotate` shorthands on HTML elements; older versions run them on the main thread, where only the full `transform` string is accelerated. (emilkowalski-animation-performance)
- In every Motion version, `layout`/`layoutId`, `onUpdate`, `transformTemplate`, inertia and motion-value-driven values (drag, `useTransform`) stay on the main thread. (emilkowalski-animation-performance)
- A drag written to a CSS variable on a parent restyles every child each frame; Vaul's drawer lagged past about 20 items until it set `transform` on the element itself. (emilkowalski-animation-performance)

## Gestures and springs
- Apple's flick projection (WWDC 2018 *Designing Fluid Interfaces* sample) is `position + (v/1000)*d/(1-d)`, v in px/s, d about 0.998 (0.99 snappier), not `v²/(2·decel)`; then snap to the point nearest the result. (emilkowalski-apple-design)
- Rubber-band resistance: `(over*dim*0.55)/(dim + 0.55*abs(over))`. (emilkowalski-apple-design)
- Apple spring values as damping ratio / response: move 1.0 / 0.4, rotation 0.8 / 0.4, drawer 0.8 / 0.3. Motion's `damping` is a physics coefficient, not this ratio; its `bounce` + `duration` form maps more closely. (emilkowalski-apple-design)
- Swipe-to-dismiss that works on a flick: dismiss when distance/time passes about 0.11 px/ms, even short of the distance threshold. (emilkowalski-emil-design-eng)
- Apple's motion guidance also avoids slow looping oscillation near 0.2 Hz (one cycle per 5 s) for motion sensitivity. (emilkowalski-apple-design)

## CSS and mobile web
- An iOS-like drawer curve (from Ionic): `cubic-bezier(0.32, 0.72, 0, 1)`. (emilkowalski-emil-design-eng)
- Tab colours that change in perfect sync: lay an active-styled copy of the tab list over the original and animate `clip-path: inset()` to the current tab. (emilkowalski-animate)
- Tailwind v4's `hover:` already sits behind `@media (hover: hover)`; v3 needs `future.hoverOnlyWhenSupported`. (emilkowalski-mobile-native)
- `interactive-widget=resizes-content` in the viewport meta makes Android Chrome's keyboard shrink the layout viewport, so `100dvh` and bottom-pinned inputs react. (emilkowalski-mobile-native)

## Libraries and tools
- Less-known picks from Emil Kowalski's list: Liveline (live-scrolling charts), NumberFlow (animated numbers), torph (animated text), input-otp (code inputs), Cobe (3D globe). (emilkowalski-pick-ui-library)
- Google Stitch generates static screens, so motion written into its `DESIGN.md` only guides the coding agent that builds them. (taste-stitch-skill)
