---
name: graplica-design
description: >-
  Rebuilds a clean-room design system for a Graplica project from
  graplica/recon.md and graplica/screens/: semantic colour roles, type scale,
  spacing, WCAG AA contrast checks, and accessible component specs with
  original assets. Use during a Graplica pipeline (after graplica-architect or
  when graplica/recon.md exists). Do not use for unrelated CSS or UI tweaks.
---

# graplica-design

Reads `graplica/recon.md` and the screenshots in `graplica/screens/`. Writes
`graplica/design/tokens.json` (template in this folder), `tokens.css`, the
Tailwind mapping, and `graplica/design/components.md`.

Run the bundled contrast checker via the plugin CLI (where `<plugin_root>` is
two levels above this `SKILL.md` file):

```bash
python <plugin_root>/scripts/graplica.py contrast graplica/design/tokens.json
```

(Use `python3` on macOS/Linux if `python` is not mapped to Python 3.)

## The rules

What you rebuild is the **system**: the roles, the scale, the patterns, the
way a form or a modal behaves. Those are not ownable, and users expect them.
What you never take:

- **Logos, icons, illustrations, photos, sounds.** Use an open icon set
  (Lucide, Phosphor, Heroicons, Tabler, all MIT or similar) and make or
  commission your own illustrations (you can also use Antigravity's
  `image-generator` subagent for original visuals). Do not trace theirs.
- **Licensed fonts.** If the original uses a paid or proprietary font, pick
  an open one with the same job: Inter, Geist, IBM Plex, Manrope, Source Serif.
- **Their copy.** Every label and empty state gets written fresh.
- **Their brand colour.** Record it as a role (`accent`), use a neutral
  placeholder now, and `graplica-brand` gives you your own. The signature colour
  plus the signature layout is trade dress, and it changes before launch.

## Step 1: measure, do not guess

From the screenshots (zoom in, inspect visually or with a colour picker):

- **Colour roles**, not colours: bg, surface, border, border-input, text,
  text-muted, accent, on-accent, danger, success, warning. Count how many
  greys the app really uses. Usually 5 to 7.
- **Type scale**: sizes, line heights, weights. Snap to a scale (12, 14, 16,
  20, 28, 40 is common). Note the font category, not the font file.
- **Spacing**: measure gaps between elements. It is almost always a 4 or 8
  base. Write the scale.
- **Radius, shadow, motion**: two or three of each.
- **Layout**: max content width, grid, breakpoints, sidebar width, header height.

## Step 2: write the tokens

Fill `graplica/design/tokens.json`. Keep the role names. `graplica-brand` only
changes values. Generate `tokens.css` as custom properties and map them into
Tailwind's theme so components use `bg-surface text-muted`, never raw hex.

Add a `pairs` list for every text and background combination the app uses,
then run the contrast checker via the plugin CLI:

```bash
python <plugin_root>/scripts/graplica.py contrast graplica/design/tokens.json
```

AA is the floor: 4.5:1 for body text, 3:1 for large text and for input
borders and focus rings. It exits 1 on a failure. Fix it in the tokens, not
per component.

## Step 3: component specs

For every component in the recon list, one block in `components.md`:

```text
Button
  variants  primary, secondary, ghost, danger
  sizes     sm 32px, md 40px, lg 48px
  states    default, hover, active, focus-visible (2px ring, accent), disabled, loading
  tokens    bg accent, text on-accent, radius md, font sm/600
  a11y      real <button>, visible focus, loading keeps the label for screen readers
  used on   S02, S07, S09
```

Every state the recon saw, plus the ones it should have: focus, disabled,
loading, error, empty. Keyboard and screen reader behaviour is part of the
spec. For international apps, verify layout resilience under +35% text
expansion (German/Turkish/French labels) and logical CSS properties (`margin-inline`,
`padding-inline`) so `dir="rtl"` works cleanly.

## Step 4: build the primitives

Build the components in code once, in isolation (a `/design` route or
Storybook), before any screen. Use an accessible base if the stack has one
(Radix, shadcn/ui, React Aria). Screenshot the page. That is the design system
check.

## Output

`graplica/design/tokens.json`, `tokens.css`, the Tailwind config,
`graplica/design/components.md`, the primitives built, and a contrast report
with zero AA failures. Next: `graplica-build`.
