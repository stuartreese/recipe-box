"""Convert CookBook YAML exports into Recipe Box recipes.json entries.

Usage: python3 -I import_cookbook.py <yaml_dir> <recipes.json>
Merges into recipes.json (skips titles that already exist) and writes it back.
"""
import glob, json, os, re, sys
import yaml

src_dir, out_path = sys.argv[1], sys.argv[2]

CATEGORY = {
    "Apple Cobbler": "Dessert", "Banana Almond Butter Muffins": "Breakfast", "Bang Bang Shrimp": "Dinner",
    "Best Moist Cornbread Muffins": "Side", "Big Mac Salad": "Dinner", "Broccoli Cheese and Potato Soup": "Dinner",
    "Carnitas": "Dinner", "Chicken Fajitas": "Dinner", "Chicken Mozz": "Dinner", "Chicken Pot Pie Casserole": "Dinner",
    "Cinnamon Rolls (1 hour)": "Breakfast", "Cinnamon Rolls": "Breakfast", "Coconut Chicken Curry": "Dinner",
    "Cranberry Turkey Burgers with Green Salad": "Dinner", "Easy Soft Flour Tortillas": "Side",
    "Greek Chicken Meatballs": "Dinner", "Homemade Buttermilk Biscuits": "Side", "Homemade Special Sauce (W30)": "Sauce",
    "Italian Sausage and Vegetable Soup": "Dinner", "Lemonade": "Drink", "Meatloaf": "Dinner",
    "Old-Fashioned Gingerbread": "Dessert", "Panang Curry": "Dinner", "Ranch Dressing": "Sauce",
    "Roasted Chicken with Cabbage": "Dinner", "Roasted Potatoes with Gremolata": "Side", "Roasted Vegetables": "Side",
    "Sausage and Zucchini Skillet": "Dinner", "Skillet Lasagna": "Dinner", "Slow Cooker Beef Barbacoa": "Dinner",
    "Sweet Potato Chili": "Dinner", "Thai Basil Beef": "Dinner", "Thai Chicken Soup": "Dinner",
    "Thanksgiving Salad": "Side", "Thousand Island Dressing (W30)": "Sauce", "Vegetable Soup": "Dinner",
    "White Chicken Chili": "Dinner",
}
TITLE = {"Homemade Special Sauce (W30)": "Homemade Special Sauce", "Thousand Island Dressing (W30)": "Thousand Island Dressing"}
# Whole30 by tag, plus ones whose name or content says so
EXTRA_W30 = {"Homemade Special Sauce (W30)", "Thousand Island Dressing (W30)", "Thai Basil Beef"}
DESC = {
    "Apple Cobbler": "Cinnamon apple filling under a buttery, cake-like topping.",
    "Banana Almond Butter Muffins": "Five-ingredient banana almond butter muffins, gluten free.",
    "Bang Bang Shrimp": "Crispy pan-fried shrimp with a creamy, tangy-spicy Whole30 bang bang sauce.",
    "Best Moist Cornbread Muffins": "Tender, lightly sweet cornbread muffins with optional honey butter.",
    "Big Mac Salad": "Burger-seasoned ground beef over romaine with pickles, tomatoes, and special sauce.",
    "Broccoli Cheese and Potato Soup": "Dairy-free broccoli \"cheese\" and potato soup, made creamy with cashews.",
    "Carnitas": "Slow-cooked citrus and cumin pork shoulder, shredded and crisped under the broiler.",
    "Chicken Fajitas": "Sheet pan chicken fajitas with three bell peppers and red onion.",
    "Chicken Mozz": "Baked chicken breasts under mozzarella with a creamy parmesan topping.",
    "Chicken Pot Pie Casserole": "Chicken pot pie casserole with a coconut-milk gravy and almond flour crust.",
    "Cinnamon Rolls (1 hour)": "No-rise cinnamon rolls ready in under an hour, with cream cheese frosting.",
    "Cinnamon Rolls": "Classic yeasted cinnamon rolls with cream cheese frosting.",
    "Coconut Chicken Curry": "Chicken thighs simmered in a turmeric curry and coconut-tomato sauce.",
    "Cranberry Turkey Burgers with Green Salad": "Herbed turkey burgers with cranberry mayo and a pecan-cranberry side salad.",
    "Easy Soft Flour Tortillas": "Soft, pliable homemade flour tortillas for folding or wrapping.",
    "Greek Chicken Meatballs": "Herby ground chicken meatballs with Greek salad and tzatziki.",
    "Homemade Buttermilk Biscuits": "Flaky, buttery buttermilk biscuits.",
    "Homemade Special Sauce (W30)": "Sugar-free burger sauce with pickles, ketchup, and coconut aminos.",
    "Italian Sausage and Vegetable Soup": "Italian sausage soup with zucchini, carrots, tomatoes, and spinach.",
    "Lemonade": "Fresh-squeezed lemonade, sharp and refreshing.",
    "Meatloaf": "Whole30 meatloaf with a sugar-free ketchup glaze.",
    "Old-Fashioned Gingerbread": "Moist, spiced molasses gingerbread cake with ginger whipped cream.",
    "Panang Curry": "Chicken and peppers in a creamy Panang curry coconut sauce over rice.",
    "Ranch Dressing": "Creamy homemade ranch with dill, chives, and buttermilk.",
    "Roasted Chicken with Cabbage": "Spatchcocked chicken roasted over taco-seasoned cabbage.",
    "Roasted Potatoes with Gremolata": "Crispy roasted potatoes topped with a bright parsley-mint gremolata.",
    "Roasted Vegetables": "Big-batch roasted carrots, cauliflower, and sweet potatoes for meal prep.",
    "Sausage and Zucchini Skillet": "One-pan sausage, zucchini, peppers, and mushrooms in crushed tomatoes.",
    "Skillet Lasagna": "All the flavor of lasagna made in one skillet in about 30 minutes.",
    "Slow Cooker Beef Barbacoa": "Chipotle-lime chuck roast slow cooked until it shreds.",
    "Sweet Potato Chili": "Smoky slow cooker beef chili with sweet potato, no beans.",
    "Thai Basil Beef": "Flank steak stir-fry with peppers and basil over cauliflower rice.",
    "Thai Chicken Soup": "Slow cooker Thai red curry chicken soup with coconut milk and rice noodles.",
    "Thanksgiving Salad": "Greens, apples, pomegranate, blue cheese, and candied pecans with a honey-cider dressing.",
    "Thousand Island Dressing (W30)": "Tangy thousand island dressing with pickles and tomato paste.",
    "Vegetable Soup": "Simple winter vegetable soup with green beans, carrots, potato, and zucchini.",
    "White Chicken Chili": "Bean-free slow cooker white chicken chili with coconut milk, cumin, and lime.",
}

def fix_greek(rec):
    ing, st = rec["ingredients"], rec["steps"]
    rec["ingredients"] = ["For the tzatziki:"] + ing[0:8] + ["For the salad:"] + ing[8:14] + ["For the meatballs:"] + ing[14:]
    rec["steps"] = [
        "For the tzatziki:",
        "Combine the tzatziki ingredients in a small food processor and pulse until smooth.",
        "Taste and adjust seasoning, then refrigerate until serving.",
        "For the salad:",
        "Combine the tomatoes, cucumber, olives, and red onion in a medium bowl. Add the salt and Greek vinaigrette, stir, and set aside.",
        "For the meatballs:",
        st[11], st[15], st[17], st[19], st[21],
        "Plate the salad and meatballs, drizzle the meatballs with tzatziki, and serve immediately.",
    ]
POST = {"Greek Chicken Meatballs": fix_greek}
SERVES = {"1 8-10": "Serves 8–10", "10 tortillas 8-inch": "10 tortillas", "1 loaf": "1 loaf",
          "24 1 tbsp servings recipe makes about 1 ½ cups": "Makes about 1½ cups"}
# Exact-line fixes for export junk
ING_FIX = {
    "1 ground cinnamon for topping": "Ground cinnamon, for topping",
    "1 Optional: I like to add 1/2 tsp. of salt": "Optional: ½ tsp salt",
    "1 tsp baking soda, I updated this from 1/2 tsp. because I found they raise better": "1 tsp baking soda",
    "8 tbsp potato starch, 7-8 tbsp) or tapioca or arrowroot starch": "7–8 tbsp potato, tapioca, or arrowroot starch",
    "0.25 oz clove garlic (grated or crushed, about 1 large clove": "1 large garlic clove, grated",
    "1 tsp hot sauce, 0.5-1 tsp": "½–1 tsp hot sauce",
    "honey and extra butter for serving - optional": "Honey and extra butter, for serving (optional)",
    "1 Honey Butter": "Honey butter:",
    "3 tablespoons homemade thousand island, 2-3 tablespoons) or Homemade Special Sauce!": "2–3 tbsp Thousand Island Dressing or Homemade Special Sauce",
    "1 6-7 pound pork shoulder": "6–7 lb pork shoulder",
    "Alternatively you can use a fajita seasoning and cumin": "Or swap the spices for fajita seasoning plus cumin",
    "1 small flour tortillas, warmed, optional": "Small flour tortillas, warmed (optional)",
    "1 avocado, optional": "1 avocado (optional)",
    "1 cilantro, optional": "Cilantro (optional)",
    "1 salsa or hot sauce, optional": "Salsa or hot sauce (optional)",
    "1 For Casserole": "For the casserole:", "1 For Gravy": "For the gravy:", "1 For Crust": "For the crust:",
    "Dough:": "For the dough:", "Filling:": "For the filling:",
    "Cream cheese frosting (see notes below for non-cre:": "For the cream cheese frosting:",
    "2.25 tsp active dry yeast 0.25 ounce packet": "2¼ tsp active dry yeast (one ¼ oz packet)",
    "2.25 teaspoons quick rise or active yeast, 1/4-ounce package yeast": "2¼ tsp quick-rise or active yeast (one ¼ oz packet)",
    "1 unit Shallot": "1 shallot", "2 jar Mayonnaise": "2 jars mayonnaise", "4 unit Potato Buns": "4 potato buns",
    "1 unit Salt": "Salt", "1 unit Pepper": "Pepper",
    "2 and.5 cups (313 g) all-purpose flour, plus extra for hands and work surface": "2½ cups (313 g) all-purpose flour, plus extra for dusting",
    "2 Tablespoons aluminum free baking powder (yes, Tablespoons": "2 tbsp aluminum-free baking powder (yes, tablespoons)",
    "½ cup (1 stick (115 g) unsalted butter, cubed and very cold, see note": "½ cup (1 stick, 115 g) unsalted butter, cubed and very cold",
    "1 optional honey butter topping: 2 Tablespoons melted butter mixed with 1 Tablespoon honey": "Optional topping: 2 tbsp melted butter mixed with 1 tbsp honey",
    "5 Lemons, Unwaxed": "5 unwaxed lemons", "1 Large Handful Ice Cubes": "1 large handful ice cubes",
    "180 grams Caster Sugar, or brown surgar": "180 g caster sugar or brown sugar",
    "1 Brown Sugar-and-Ginger Whipped Cream": "Brown sugar-and-ginger whipped cream, for serving",
    "1 Hot cooked rice, white, brown or jasmine": "Hot cooked rice, for serving",
    "0.75 – 1 teaspoon dried dill weed": "¾–1 tsp dried dill weed",
    "0.1 teaspoon finely cracked pepper": "Pinch of finely cracked pepper",
    "1 4-5 lb Whole Chicken, spatchcocked": "4–5 lb whole chicken, spatchcocked",
    "3 tbsp taco seasoning rub, 2-3 tbsp": "2–3 tbsp taco seasoning",
    "2.5 lbs fingerling potatoes cut in half (or yukon gold, largely diced": "2½ lb fingerling potatoes, halved (or Yukon Gold, diced large)",
    "1 juice from.5 lemon": "Juice of ½ lemon",
    "1 Kosher salt": "Kosher salt", "4 –6 sweet potatoes, scrubbed": "4–6 sweet potatoes, scrubbed",
    "1 cup water, 0": "1 cup water",
    "2 large sweet potatoes (peeled and cut into.5 inch cubes, 4 cups": "2 large sweet potatoes, peeled and cut into ½-inch cubes (about 4 cups)",
    "1 Finely chopped red onion, optional": "Finely chopped red onion, for topping (optional)",
    "1 Cauliflower Rice": "Cauliflower rice, for serving",
    "8 ounces rice vermicelli, cooked according to package directions (omit for paleo or sub zucchini noodles": "8 oz rice vermicelli, cooked (omit for paleo or sub zucchini noodles)",
    "64 oz vegetabe broth, read ingredients carefully": "64 oz vegetable broth (check the label)",
    "2 cup green beans, but into 1 inch pieces": "2 cups green beans, cut into 1-inch pieces",
    "2 Tablespoons salt, 1-2 Tablespoons": "1–2 tbsp salt",
    "2 cups organic chicken broth, 1.5-2 cups) or homemade bone broth": "1½–2 cups chicken broth or bone broth",
    "1 Juice of.5 lime": "Juice of ½ lime",
    "1 Optional: 1 can white beans (drained and rinsed, omit for Whole30, 14 ounce": "Optional: 1 (14 oz) can white beans, drained and rinsed (omit for Whole30)",
    "1 Tbsp fat or choice, for stovetop and Instant Pot versions only": "1 tbsp fat of choice (stovetop and Instant Pot versions only)",
    "15 cherry tomates, halved": "15 cherry tomatoes, halved",
    "3 Tbsp Whole30 ketchup see recipe above": "3 tbsp Whole30 ketchup",
    "0.33 -0.5 cup avocado oil": "⅓–½ cup avocado oil",
}
DEC = {"0.125": "⅛", "0.25": "¼", "0.33": "⅓", "0.5": "½", "0.66": "⅔", "0.67": "⅔", "0.75": "¾"}

def nice_qty(m):
    whole, frac = m.group(1), m.group(2)
    f = DEC.get("0." + frac) if frac else None
    if f is None:
        return m.group(0)
    return ("" if whole == "0" else whole) + f

def clean_ing(s):
    s = str(s).strip()
    if s in ING_FIX:
        return ING_FIX[s]
    s = re.sub(r",\s*\$\d+(\.\d+)?$", "", s)          # budget prices
    s = re.sub(r"^(\d+)\.(\d+)(?=\s)", nice_qty, s)     # 0.5 cup -> ½ cup
    s = re.sub(r"\btbps\b", "tbsp", s)
    s = re.sub(r"^(\d+) ([½⅓⅔¼¾⅛])", r"\1\2", s)       # 1 ½ -> 1½
    s = re.sub(r"\b(\d+) unit\b", r"\1", s)
    if re.match(r"^(For |Optional toppings?)", s) is None and re.match(r"^[A-Z][^:]{2,40}:$", s):
        s = "For the " + s[:-1].lower() + ":" if not s.lower().startswith("for ") else s
    return s

def mins(iso):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?", iso or "")
    return (int(m.group(1) or 0) * 60 + int(m.group(2) or 0)) if m else 0

def first_sentences(text, limit=150):
    text = re.sub(r"\s+", " ", (text or "").strip())
    if not text or text.startswith("("):
        return ""
    out = ""
    for sent in re.split(r"(?<=[.!?])\s+", text):
        if out and len(out) + len(sent) > limit:
            break
        out = (out + " " + sent).strip()
    return out[:limit].rstrip()

def serves(raw):
    raw = str(raw or "").strip()
    if raw in SERVES:
        return SERVES[raw]
    m = re.match(r"^(\d+)\s+(servings?|serves|people)$", raw)
    if m:
        return "" if m.group(1) == "1" else f"Serves {m.group(1)}"
    return raw

existing = json.load(open(out_path))
have = {r["title"].lower() for r in existing}
added, skipped = [], []
for f in sorted(glob.glob(os.path.join(src_dir, "*.yml"))):
    d = yaml.safe_load(open(f))
    name = d["name"].strip()
    title = TITLE.get(name, name)
    if title.lower() in have:
        skipped.append(title)
        continue
    tags = d.get("tags") or []
    total = mins(d.get("prep_time")) + mins(d.get("cook_time"))
    if total > 24 * 60:      # bad export data (e.g. 2100 min stir-fry)
        total = 0
    src = (d.get("source") or "").strip()
    notes = re.sub(r"\n{3,}", "\n\n", str(d.get("notes") or "").strip())
    rec = {
        "id": "cb-" + re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-"),
        "mealType": CATEGORY[name],
        "title": title,
        "description": DESC.get(name) or first_sentences(d.get("description")),
        "serves": serves(d.get("servings")),
        "whole30": "Whole30" in tags or name in EXTRA_W30,
        "ingredients": [clean_ing(i) for i in (d.get("ingredients") or []) if str(i).strip()],
        "steps": [re.sub(r"\s+", " ", str(s)).strip() for s in (d.get("directions") or []) if str(s).strip()],
        "notes": notes,
    }
    if total:
        rec["totalMinutes"] = total
    if src.startswith("http"):
        rec["source"] = re.sub(r"[?#].*$", "", src)
    elif src and src != "The CookBook App":
        rec["sourceName"] = src
    if name in POST:
        POST[name](rec)
    existing.append(rec)
    added.append(title)

json.dump(existing, open(out_path, "w"), indent=2, ensure_ascii=False)
open(out_path, "a").write("\n")
print("added", len(added), "| skipped duplicates:", skipped)
