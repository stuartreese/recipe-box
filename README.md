# Recipe Box

Static recipe site deployed on Vercel.

- `index.html` — the whole app (search, filters, recipe view, cooking mode, timers, kitchen tools)
- `recipes.json` — every recipe lives here
- `CLAUDE.md` — full project notes and a handoff prompt for new Claude sessions

## Adding a recipe

Append an object to `recipes.json`:

```json
{
  "id": "unique-id",
  "mealType": "Dinner",
  "title": "Recipe Name",
  "description": "One-line summary shown on the card.",
  "serves": "Serves 4",
  "ingredients": ["1 lb ...", "2 tbsp ..."],
  "steps": ["Step one, 10 minutes.", "Step two."],
  "notes": "Optional tips.",
  "whole30": false,
  "added": "2026-11-14T03:26:00Z"
}
```

`added` (UTC timestamp) drives the Newest sort. `whole30: true` adds the Whole30 badge and filter. `tags` (e.g. `["Slow Cooker"]`) adds a badge and a filter chip for each tag automatically. Times: `prepMinutes` and `cookMinutes` (total = prep + cook, including required waits like rising, marinating, or slow cooking; optional `timeNote` explains anything non-obvious). Without them the time is estimated from step durations. Optional: `source` (original recipe URL).

Likes, removed recipes, and the sort choice are saved per device in the browser (localStorage); removing a recipe hides it there but leaves it in `recipes.json`.

`mealType` is one of: Breakfast, Dinner, Side, Sauce, Dessert, Snack, Drink. Durations written in steps (e.g. "10 minutes", "6 to 8 hours") get a timer button and count toward the estimated time. Push to `main` and Vercel redeploys automatically.
