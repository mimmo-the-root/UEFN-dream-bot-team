# Shared motion audit checks (read by motion-audit-plan and motion-review)

## Frequency map tiers
- **Tier 1 — Core loop:** aim, fire, repeated navigation, fast gamepad confirm. Strictest bar.
- **Tier 2 — Occasional panels:** settings, inventory, rare popups. Standard motion.
- **Tier 3 — First-run / reward moments:** tutorials, major unlocks, celebrations. Most freedom.

## Purpose categories (each finding belongs to one primary category)
1. **Purpose and frequency** — does the motion have a job? (feedback, spatial continuity, state change, bridging a cut, teaching, celebration)
2. **Craft and timing** — does it settle too slowly on a repeated action? Are easing curves appropriate?
3. **Origin and continuity** — does a panel grow from the widget/world point that opened it? Does a dismissable surface leave the way it entered?
4. **Interruption** — rapid toggles/selections/drags must retarget from current value, not restart from zero.
5. **Performance** — render transform vs layout rebuilds, full-screen alpha overdraw, scaling with list length.
6. **Accessibility** — reduced-motion path present, gamepad focus visible, touch does not rely on hover, reads at target frame rate.
7. **Cohesion** — consistent duration ranges, easing choices, palette, panel anatomy.
8. **Missed opportunities** — additive improvements, not corrective.

## Verification rule for both skills
- No finding enters the table without an exact location (file path + widget/animation name) and a short evidence note.
- Plans must inline specific numeric values and file paths, never "use the curve from before."
- A fix must name the single pattern to change and list what stays untouched.
- Plans that share a style library: shared-style plan executes first, dependent plans marked as such.
