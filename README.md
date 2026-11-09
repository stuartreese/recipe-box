# Recipe Box

Static recipe site deployed on Vercel.

- `index.html` — the page (cards, search, category filters, step timers, screen wake lock)
- `recipes.json` — every recipe lives here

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
  "notes": "Optional tips."
}
```

`mealType` is one of: Breakfast, Dinner, Side, Dessert, Snack. Durations written in steps (e.g. "10 minutes", "6 to 8 hours") get a timer button and count toward the estimated time. Push to `main` and Vercel redeploys automatically.
