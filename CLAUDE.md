# Recipe Box: project notes for Claude

Stuart's family recipe site. Read this before changing anything. Keep it up to date when a decision changes.

## What it is

- A single static page, installed as an app on Stuart's iPhone Home Screen. Most use is on the phone, in the kitchen.
- Hosted on **Vercel**, deployed automatically from the `main` branch of `stuartreese/recipe-box`. Pushing to `main` is how changes go live (about a minute). There is no build step.
- No backend, no accounts. Anything a person changes on the site (likes, removals, edits, sort, rice and meat settings) is saved per device in `localStorage`.

## Files

| File | What it holds |
|---|---|
| `index.html` | The whole app: HTML, CSS, and JS in one file. No framework, no libraries. |
| `recipes.json` | Every recipe. The page fetches it on load. |
| `icon.svg`, `apple-touch-icon-v2.png`, `favicon-32.png` | App icon (Nov 2026): the open restaurant menu drawing in forest ink on cream with a thin inner frame, no diamond (Stuart's call). iPhone never refreshes a Home Screen icon, so a new icon needs a new file name (bump `-v2`) and a delete + re-add (use Back up & restore first). |
| `scripts/import_cookbook.py` | One-off converter for CookBook app YAML exports into `recipes.json`. |
| `README.md` | Short human-facing version of the recipe format. |

## Recipe format (`recipes.json`)

```json
{
  "id": "r24",
  "mealType": "Dinner",
  "title": "Recipe Name",
  "description": "One line shown on the card.",
  "serves": "Serves 4",
  "whole30": false,
  "tags": ["Slow Cooker"],
  "ingredients": ["For the sauce:", "1 lb ...", "2 tbsp ..."],
  "steps": ["For the sauce:", "Simmer until thick, about 5 minutes."],
  "notes": "Tips, make-ahead, kid tweaks.",
  "prepMinutes": 10,
  "cookMinutes": 25,
  "totalMinutes": 35,
  "timeNote": "Optional: explain a total that isn't obvious.",
  "added": "2026-11-25T10:30:00Z",
  "source": "https://original-recipe-url (optional)"
}
```

- `mealType`: Breakfast, Dinner, Side, Sauce, Dessert, Snack, Drink.
- `id`: next free `rNN` for hand-added recipes (CookBook imports use `cb-<slug>`, the first Whole30 batch used `w1`–`w7`). Never reuse an id: per-device likes, removals, and edits are keyed by it.
- `added`: current UTC time. Drives the Newest sort.
- `whole30: true` adds the Whole30 badge and filter. Mark it only if the recipe as written is compliant (or with a noted easy swap).
- `swap` (optional) pairs two versions of one dish, shown as one entry with a Classic / Whole30 toggle in the recipe view: `"swap": {"with": "<other id>", "label": "Classic", "primary": true}` on the main one and `{"with": "<main id>", "label": "Whole30"}` on the other. Home and chip counts show one entry (`dedupeSwaps`); with the Whole30 filter on, the Whole30 version shows. First pair: White Chicken Chili (`r25` Classic, `cb-white-chicken-chili` Whole30).
- `tags`: any new tag automatically becomes a badge and a filter chip. Current tags: Slow Cooker, Holiday.
- A line ending in a colon (`"For the sauce:"`) is a section heading in both ingredients and steps.
- Write durations in steps as numbers ("20 minutes", "6 to 8 hours", "10 more minutes"). The page turns them into tap-to-start timers.
- Ingredients should start with the amount ("1½ cups flour") so the serving scaler and unit converter can find it. Use unicode fractions (½ ⅓ ¼ ¾).

### Times

Every recipe has explicit `prepMinutes` + `cookMinutes`, and `totalMinutes` = their sum. Count hands-on prep (chopping, breading), the cooking itself, and **required** waits (rising, marinating, soaking, chilling, slow cooking). Don't count optional waits ("marinate overnight if you have time"). Slow cooker recipes use the middle of the LOW range. Use `timeNote` when the total needs explaining. If a supplied time looks off, recompute it from the steps and tell Stuart what changed.

## Adding a recipe (the most common request)

1. `git pull --rebase origin main` first. Stuart's phone and other sessions may have pushed.
2. Check the title and id aren't already in `recipes.json`.
3. Clean it up to the format above: sections, fractions, durations in steps, mild-for-kids notes where useful.
4. Set prep/cook/total times (audit any that are supplied) and `added`.
5. Validate the JSON, commit, push to `main`. Tell Stuart what you added and anything you changed.

Stuart often sends recipes as a JSON object, a JSON array, a pasted list, a screenshot, or a CookBook export (prefer YAML). Swaps he asks for (e.g. thighs instead of breasts) change times and temps too.

## Features in `index.html` (so you don't rebuild them)

- **Home:** search (title, description, ingredients), active-filter chips under search, card grid. The menu button is a line drawing of an open restaurant menu (`svg.menu-ico`), no circle (Stuart's call), a touch high, top right. Scrolling past the search bar slides in a compact sticky bar (`#miniBar`) with its own search box (kept in sync via `setSearch`) and menu button.
- **Menu (full screen, covers the notch area):** Appearance (Light / Dark / Match phone, saved as `recipeBox.theme`, sets `html[data-theme]`; applied in `<head>` before paint), Sort (A–Z, Newest, Quickest, Liked first), Filter chips in one alphabetical row (tags narrow with AND, categories widen with OR), Kitchen tools. Back up & restore at the bottom: copies (or shares as a .txt) a `RECIPEBOX1:` code holding every `recipeBox.*` localStorage key; pasting it back replaces them and reloads. Built so Stuart can delete and re-add the Home Screen app (for a new icon) without losing likes, removals, edits, or settings. Any new per-device setting must use a `recipeBox.` key so it's included.
- **Kitchen tools:** Rice calculator (8 types, researched ratios and times) and Meat temperatures (32 cuts in one grouped dropdown, not chips, so the temps stay near the top; pull and done temps, USDA minimums, rest times, °F/°C).
- **Recipe view:** tags, prep/cook line, like/remove thumbs (remove asks to confirm, then hides it on that device with Undo and a Removed recipes view), Edit (every field, saved per device, with "Copy changes" so Stuart can paste edits back to Claude), servings stepper that scales ingredient amounts, tap an amount to convert units, step timers.
- **Cooking mode:** "Start cooking" shows one step per screen with an Up next preview and an Ingredients drop-down. No Back/Next buttons (Stuart's call): tap the right two-thirds of the screen or the › edge for the next step, the left third or ‹ for back, or swipe. "Up next" (or the Finish button on the last step) is pinned to the bottom, with the current step centered above it. Double-tap zoom is off app-wide (`touch-action: manipulation`); pinch zoom still works. ✕ is top right to match the recipe view; the title wraps instead of truncating. Resumes where you left off.
- **Timers:** tracked by end time, keep running across steps and after closing (floating dock at the bottom), alarm screen with chime, title flash, vibration where supported, +1 min/Stop.
- **Double-tap the "Recipe Box" title** to force-refresh (Home Screen apps don't reload on their own). The app also quietly re-checks `recipes.json` when it returns to the foreground.
- Screen wake lock while a recipe, cooking mode, a tool, or a running timer is open. iOS drops the lock silently (app hidden, sometimes on its own) and can refuse requests without a tap, so `requestWake` tracks the lock's `release` event, checks `.released`, re-requests on return, and retries on the next tap. Home Screen apps need iOS 18.4+ for wake lock at all (WebKit bug 254545).
- **Sideways cover:** iPhone web apps can't lock orientation (no manifest `orientation` or `screen.orientation.lock` on iOS), so a CSS-only `.rotate-cover` asks to turn the phone upright in landscape on touch phones. The app keeps running underneath. The timer alarm (z-index 90) still shows above it.
- **Cookbook look** (design B, Nov 2026) is the only look. Classic and the View toggle were retired at Stuart's request; don't bring them back unasked. `<html data-view="cookbook">` is set in the markup and the `[data-view="cookbook"]` CSS layers on top of the original base styles, swapping the CSS variables (cream paper, forest ink, Bodoni Moda display, EB Garamond body; light and dark) and adds: home as a contents page grouped by category "chapters" with line illustrations (A–Z sort only; other sorts show one flat list), centered Bodoni caps titles, cooking mode with Roman numerals and a step illustration picked by keyword (`STEP_ART`). Illustrations live in the `ART` object (stroke-only SVG paths, `currentColor`). Category names and art are in `CHAPTERS`.
- **Page turns:** forward page changes snapshot the current screen into a `.turn-sheet` (`pageSheet()`), build the new page underneath, then `turnSheet()` lifts the snapshot and turns it over to the left, like a real book. Same motion as closing a page (`flipOut`), which Stuart liked; two earlier tries that swung the *new* page in felt backwards to him. Back steps in cooking mode lay the page back down from the left (`flipIn(el, true)`). Covers recipe, menu, rice and meat tools, cooking mode, each step, and the Classic/Whole30 swap. Close functions take `animate=false` for instant closes. Respects reduced motion.
- `html { -webkit-text-size-adjust: 100% }` stops iOS from enlarging text after the phone rotates back. Keep it.

## Design and UI rules

- Palette and fonts: base CSS variables at the top of `index.html`, overridden by the `:root[data-view="cookbook"]` block (cream paper #EFE7CF, forest ink #2A3A17, Bodoni Moda display, EB Garamond body; light and dark). Change colors there and match them. New art goes in `ART` in the same fine-line style.
- No emoji anywhere in the UI (Stuart's call, Nov 2026): use thin stroke SVG icons (`currentColor`) or the `ART` drawings.
- Built for iPhone first: inputs must be at least 16px (smaller makes iOS zoom in), respect safe-area insets, no horizontal scroll, tap targets at least about 36px.
- Keep `[hidden] { display: none !important; }` working; several components rely on the `hidden` attribute.
- iPhone limits to remember: pages pause in the background, so timers can't alert while the app is closed (the alert fires on return); Safari has no vibration; the silent switch may mute sound on older iOS.

## Testing before you push

Serve the folder and drive it with Playwright at iPhone size, in light and dark:

```bash
python3 -m http.server 8765 &   # from the repo root
# then a Playwright script with devices["iPhone 13"], colorScheme "dark" for the second pass
```

Check: no page errors, no horizontal overflow, the feature works end to end, and take a screenshot of anything visual. Syntax-check the script block too:

```bash
node -e 'const h=require("fs").readFileSync("index.html","utf8");new Function(h.slice(h.lastIndexOf("<script>")+8,h.lastIndexOf("</script>")))'
```

## Working with Stuart

- Keep replies short and plain. Lead with what changed and whether it's live.
- He cooks for a family of four with young kids: mild heat by default, note kid-friendly tweaks.
- He follows Whole30 at times; keep the Whole30 flag accurate.
- When numbers come from research (temps, ratios, times), cite sources. Don't present remembered numbers as researched.
- Ask before big redesigns. Small fixes he reports from screenshots: just fix them and push.

## Decisions already made

- Recipe times were audited Nov 2026 with the rules above.
- Rice calculator values were researched Nov 2026 (USA Rice, Ben's Original, RiceSelect, Just One Cookbook, test kitchens). Jasmine: 1½ cups water per cup, 18 min simmer, 10 min rest, matching Stuart's own method.
- Banana bread keeps 1½ cups (180 g) flour; King Arthur weighs a cup of flour at 120 g.
- Meat guide: steak pull temps sit about 5°F under done temps, big roasts about 10°F. Levels below the USDA minimum are labeled, not hidden. Ground meat only lists the USDA temperature.
- Edits, likes, and removals stay per device on purpose (no backend). Syncing them across devices would need a small backend (for example Vercel KV); ask before adding one.

## Handoff prompt

Paste this to start a new session (Claude Code or a fresh chat) with the repo attached:

> I'm continuing work on my Recipe Box site (repo `stuartreese/recipe-box`, deployed on Vercel from `main`). Read `CLAUDE.md` first and follow it: it covers how the site is built, the recipe format, the features that already exist, how to test at iPhone size, and decisions we've already made. Pull the latest `main` before changing anything, test before pushing, and push to `main` when a change is ready. Here's what I want to do next: …
