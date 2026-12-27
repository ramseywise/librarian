"""Generated wholesale orders with known answers: a catalogue with sizes and packs, buyers with habits, free-text lines.

Imported by notes/04b and by 04b_order_lines_lab.py. Nothing in it is a real buyer, brand, product or message, and every
rate below is a number we chose. Change them before reading much into a result.
"""
import re

import numpy as np
import pandas as pd

# item: (variants, sizes in base units, pack sizes, word for one piece, base dimension)
ITEMS = {
    "olive oil": (["extra virgin", "pomace"], [500, 1000, 5000], [6, 12], "btl", "ml"),
    "sunflower oil": (["", "high oleic"], [1000, 5000, 10000], [1, 3, 12], "btl", "ml"),
    "butter": (["salted", "unsalted"], [250, 500, 1000], [10, 20], "pat", "g"),
    "chopped tomatoes": (["", "with basil"], [400, 800, 2500], [6, 12, 24], "tin", "g"),
    "flour": (["type 00", "strong white", "wholemeal"], [1000, 5000, 25000], [1, 10], "bag", "g"),
    "cola": (["", "zero"], [250, 330, 1500], [6, 12, 24], "btl", "ml"),
    "sparkling water": (["", "lemon"], [330, 750, 1000], [6, 12], "btl", "ml"),
    "basmati rice": (["", "brown"], [1000, 5000, 10000], [1, 6], "bag", "g"),
    "single cream": (["", "lactose free"], [250, 500, 1000], [6, 12], "ctn", "ml"),
    "oat drink": (["barista", "organic"], [500, 1000], [6, 12], "ctn", "ml"),
    "penne": (["", "gluten free"], [500, 1000, 5000], [1, 12], "bag", "g"),
    "chickpeas": (["", "organic"], [400, 800, 2500], [6, 12], "tin", "g"),
}
BY_WEIGHT = {"mozzarella": ["cow", "buffalo"], "chicken breast": ["skinless", "skin on"], "cheddar": ["mild", "mature"],
             "salmon fillet": ["", "smoked"], "minced beef": ["lean", "standard"]}      # priced per kg, sent in pieces
BRANDS = ["Morvena", "Talbrook", "Quillan", "Ostrelle", "Fennmark"]
SHORT = {"extra virgin": "evoo", "unsalted": "unsltd", "sunflower": "sunfl", "chopped tomatoes": "chop toms", "sparkling": "spark",
         "chicken breast": "chx breast", "strong white": "strong", "gluten free": "gf", "wholemeal": "wholem"}
NICKNAMES = ["the usual", "the good one", "what chef likes", "the big ones", "pizza stuff", "the blue label", "same as friday",
             "the cheap one", "for the bar", "breakfast ones"]


def size_text(value, dim, rng=None):
    """1000 ml is written 1l, 1000ml or 100cl; 2500 g is written 2.5kg or 2500g."""
    big = f"{value / 1000:g}{'l' if dim == 'ml' else 'kg'}"
    forms = [big, f"{value:g}{dim}"] + ([f"{value / 10:g}cl"] if dim == "ml" and value < 2000 else [])
    if rng is None:
        return big if value >= 1000 else f"{value:g}{dim}"
    return forms[rng.choice(len(forms), p=np.array([.7, .15, .15][:len(forms)]) / sum([.7, .15, .15][:len(forms)]))]


def make_catalogue(seed=0):
    rng, rows = np.random.default_rng(seed), []
    for item, (variants, sizes, packs, piece, dim) in ITEMS.items():
        for v in variants:
            for b in BRANDS:
                for s in sizes:
                    for p in packs:
                        if rng.random() < .55:
                            rows.append((item, v, b, s, dim, p, piece, "case"))
    for item, variants in BY_WEIGHT.items():
        for v in variants:
            for b in BRANDS:
                for s in (1000, 2500):
                    if rng.random() < .55:
                        rows.append((item, v, b, s, "g", 1, "pc", "kg"))
    cat = pd.DataFrame(rows, columns=["item", "variant", "brand", "size", "dim", "pack", "piece", "sold_by"])
    cat["name"] = [" ".join(f"{b} {i} {v}".split()) + (f" {size_text(s, d)} x{p}" if w == "case" else f" {size_text(s, d)} piece, per kg")
                   for i, v, b, s, d, p, w in zip(cat["item"], cat.variant, cat.brand, cat["size"], cat.dim, cat["pack"], cat.sold_by)]
    cat["popularity"] = rng.permutation(1 / np.arange(1, len(cat) + 1) ** .8)
    cat["popularity"] /= cat.popularity.sum()
    return cat


def typo(word, rng):
    if len(word) < 5:
        return word
    i = rng.integers(1, len(word) - 1)
    return word[:i] + word[i + 1:] if rng.random() < .5 else word[:i] + word[i + 1] + word[i] + word[i + 2:]


def mention(p, buyer, rng):
    """What the buyer writes for product p. Terse buyers leave out more."""
    if p.Index in buyer["nick"] and rng.random() < .6:
        return buyer["nick"][p.Index], None
    words = [p.item] + ([p.variant] if p.variant and rng.random() > buyer["terse"] else [])
    if rng.random() < .15:
        words.insert(0, p.brand.lower())
    text = " ".join(words)
    if rng.random() < .35:
        for long, short in SHORT.items():
            text = text.replace(long, short)
    if rng.random() < .12:
        parts = text.split()
        k = rng.integers(len(parts))
        parts[k] = typo(parts[k], rng)
        text = " ".join(parts)
    return text, (size_text(p.size, p.dim, rng) if rng.random() > buyer["terse"] else None)


def write_line(p, qty, buyer, rng):
    """One free-text line for qty selling units of p (cases, or kg for goods sold by weight)."""
    text, size = mention(p, buyer, rng)
    tail = f" {size}" if size else ""
    if p.sold_by == "kg":
        pieces = qty / (p.size / 1000)
        return (f"{qty:g}kg {text}", "weight") if rng.random() < .6 else (f"{pieces:g} {text}{tail}", "bare")
    r = rng.random()
    if buyer["counts_pieces"] and p.pack > 1:                       # this buyer's bare number means bottles, not cases
        return (f"{qty * p.pack:g} {p.piece} {text}{tail}", "pieces") if r < .4 else (f"{qty * p.pack:g} {text}{tail}", "bare")
    if r < .30:
        return f"{qty:g} {rng.choice(['case', 'cs', 'box'])} {text}{tail}", "case"
    if r < .45 and p.pack > 1:
        return f"{qty:g} x {p.pack} {text}{tail}", "multiplied"
    if r < .60 and p.pack > 1:
        return f"{qty * p.pack:g} {p.piece} {text}{tail}", "pieces"
    return f"{qty:g} {text}{tail}", "bare"


def make_orders(seed=0, n_buyers=150, n_orders=3000):
    """Catalogue, and one row per order line in time order with the true product and true quantity in selling units."""
    cat, rng = make_catalogue(seed), np.random.default_rng(1000 + seed)
    products, pop, buyers = list(cat.itertuples()), cat.popularity.values, []
    for b in range(n_buyers):
        basket = rng.choice(len(cat), size=rng.integers(12, 35), replace=False, p=pop)
        nick = dict(zip(basket[rng.permutation(len(basket))[:rng.integers(0, 5)]], rng.permutation(NICKNAMES)))
        buyers.append(dict(basket=basket, weight=rng.dirichlet(np.ones(len(basket)) * .8), terse=rng.beta(1.6, 2.4), nick=nick,
                           counts_pieces=rng.random() < .2, usual={k: int(rng.integers(1, 7)) for k in basket},
                           joins=0 if rng.random() < .8 else rng.integers(0, n_orders)))     # one buyer in five joins midway
    rows = []
    for o in range(n_orders):
        active = [i for i, b in enumerate(buyers) if b["joins"] <= o]
        i = active[rng.integers(len(active))]
        b, lines = buyers[i], 1 + rng.poisson(7)
        usual = rng.choice(b["basket"], size=min(lines, len(b["basket"]) // 2), replace=False, p=(b["weight"] + 1e-4) / (b["weight"] + 1e-4).sum())
        picks = [k if rng.random() > .1 else rng.choice(len(cat), p=pop) for k in usual]     # one line in ten is off the list
        for k in dict.fromkeys(picks):
            p, q = products[k], max(1, b["usual"].get(k, int(rng.integers(1, 5))) + rng.integers(-1, 2))
            q = q * p.size / 1000 if p.sold_by == "kg" else q
            text, form = write_line(p, q, b, rng)
            rows.append((o, i, text, form, k, float(q), k in b["nick"] and b["nick"][k] in text))
    return cat, pd.DataFrame(rows, columns=["order", "buyer", "text", "form", "product", "quantity", "nickname"])


# ---- reading a line -------------------------------------------------------------------------------------------------
TO_BASE = {"ml": ("ml", 1), "cl": ("ml", 10), "l": ("ml", 1000), "g": ("g", 1), "kg": ("g", 1000)}
CASE_WORDS, PIECE_WORDS = {"case", "cs", "box"}, {"btl", "tin", "bag", "ctn", "pat", "pc"}


def parse(text):
    """Quantity, what it counts, any pack and size stated, and the words left over. Says nothing about which product."""
    out, rest = dict(count=None, counts=None, pack=None, size=None, dim=None), text.lower()
    if m := re.match(r"([\d.]+) x (\d+) ", rest):
        out.update(count=float(m[1]), counts="case", pack=int(m[2]))
    elif m := re.match(r"([\d.]+)(kg) ", rest):
        out.update(count=float(m[1]), counts="kg")
    elif m := re.match(r"([\d.]+) (\w+)(?: |$)", rest):
        word = "case" if m[2] in CASE_WORDS else "piece" if m[2] in PIECE_WORDS else None
        out.update(count=float(m[1]), counts=word)
        if word is None:                                            # a bare number: keep the next word, it belongs to the product
            m = re.match(r"([\d.]+) ", rest)
    rest = rest[m.end():] if m else rest
    if m := re.search(r" ([\d.]+)(ml|cl|l|kg|g)$", rest):
        dim, factor = TO_BASE[m[2]]
        out.update(size=float(m[1]) * factor, dim=dim)
        rest = rest[:m.start()]
    return out | {"words": rest.strip()}


def selling_units(q, product, bare="case"):
    """Turn a parsed quantity into this product's selling unit. Returns (quantity, reason), and quantity None means stop."""
    counts = q["counts"] or bare
    if q["pack"] and q["pack"] != product.pack:
        return None, "pack differs"
    if q["size"] and (q["dim"], q["size"]) != (product.dim, product.size):
        return None, "size differs"
    if product.sold_by == "kg":
        if counts == "case" and q["counts"]:
            return None, "no case for goods sold by weight"
        return (q["count"], "weight") if counts == "kg" else (q["count"] * product.size / 1000, "pieces to kg")
    if counts == "kg":
        return None, "not sold by weight"
    if counts == "piece":
        cases = q["count"] / product.pack
        return (cases, "pieces to cases") if cases == int(cases) else (None, "not a whole case")
    return q["count"], "cases"
