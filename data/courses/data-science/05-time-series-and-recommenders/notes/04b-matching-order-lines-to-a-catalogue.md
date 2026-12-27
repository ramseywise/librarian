---
title: Matching order lines to a catalogue
summary: A restaurant texts "5 chop toms" and the supplier sells dozens of chopped tomatoes, so the words alone can't say which product, or five of what.
order: 6
kind: reading
section: Notes
tier: practitioner
origin: synthesis
sources:
- ../references.md
- practice/order_lines.py (generated orders)
- practice/04b_order_lines_lab.py (every measured table)
- https://ref.gs1.org/standards/gtin-management/1.0.0/
- https://learn.microsoft.com/en-us/dynamics365/supply-chain/pim/uom-conversion-per-product-variant
- https://docs.peppol.eu/poacc/billing/3.0/2024-Q2/codelist/UNECERec20
- https://staff.fnwi.uva.nl/m.derijke/wp-content/papercite-data/pdf/ariannezhad-2022-recanet.pdf
- https://arxiv.org/abs/2006.00556
- https://arxiv.org/abs/1908.11322
- https://wizcommerce.com/glossary/touchless-order-processing/
- https://www.corpay.com/resources/blog/touchless-invoice-processing
confidence: high
cleaned: 2026-12-17
depth: core
depth_sections:
  Habits about quantity: deep
  Setting the gate on orders: deep
---

# Matching order lines to a catalogue

At 23:40 a chef texts a wholesaler: `5 chop toms`. The wholesaler sells dozens of chopped tomatoes: several brands, tin sizes and case sizes, with and without basil. Nothing in the message says which, or whether five means tins or cases. The person who has taken this chef's orders for years knows both answers at a glance. This chapter builds the part of an ordering system that has to know them too: it turns a free-text line into one product and one quantity, and decides when to ask instead.

**In plain words.** Matching the words is the easy half. The words usually narrow a line down to a family of products, and what this customer bought before picks the one they mean. Quantities need the same care, since "12" can be one case or twelve. And customers experience whole orders, so a system that is right on 95% of the lines it accepts can still get one in five of its hands-off orders wrong.

[Entity matching and learning to rank](04-entity-matching-and-learning-to-rank.md) is the machinery underneath: cut the candidates, score each pair, pick the best or abstain. Here we add what an order has and a bank line doesn't, which is a customer with habits.

## The orders

Real order messages belong to the businesses that sent them, so we generate ours in [`practice/order_lines.py`](../practice/order_lines.py). No buyer, brand, product or message in it is real. The catalogue has 17 kinds of item, each in several variants, sizes and case sizes. Every buyer has a regular basket, a usual quantity for each product, and a style: some write everything out, some write as little as they can, some have private names for things, such as `the usual` or `pizza stuff`.

```python
import sys
sys.path.insert(0, "../practice")
from collections import Counter, defaultdict

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from order_lines import make_orders, parse, selling_units

catalogue, lines = make_orders(seed=0)
products = list(catalogue.itertuples())
print(f"{len(catalogue)} products, {len(lines):,} lines, {lines.order.nunique():,} orders, {lines.buyer.nunique()} buyers")

few = lines.sample(7, random_state=3).sort_index()
few = few.assign(meant=catalogue.name[few["product"]].values)
print(few[["buyer", "text", "meant", "quantity"]].to_string(index=False))
```

```text
476 products, 22,181 lines, 3,000 orders, 147 buyers
 buyer                      text                                              meant  quantity
    41     2 cs flour strong 5kg                  Morvena flour strong white 5kg x1       2.0
   143  100 butter salted 0.25kg                    Ostrelle butter salted 250g x20       5.0
   119  5 quillan oat drink 0.5l                Quillan oat drink barista 500ml x12       5.0
    29  60 bag flour type 00 1kg                      Quillan flour type 00 1kg x10       6.0
   102 5 x 10 flour type 00 25kg                    Talbrook flour type 00 25kg x10       5.0
    11     7 x 12 same as friday                            Talbrook penne 500g x12       7.0
    80              3 chx breast Talbrook chicken breast skinless 1kg piece, per kg       3.0
```

`quantity` is in the unit the product is sold in: cases for most goods, kilograms for meat, fish and cheese. Read down the list and the difficulty shows. `100 butter salted 0.25kg` is five cases, because that buyer counts single packs. `7 x 12 same as friday` is penne. `3 chx breast` is three pieces, so 3 kg.

Every rate behind these lines is one we chose: how terse buyers are, how often they use a nickname, that one line in ten falls outside the regular basket. The results below show how the pieces interact. They don't predict what you'd get on real orders.

## What a line has to become

Orders arrive as chat messages, emails, spreadsheets, phone calls and photos of handwriting. Each channel needs its own reader to get to text, and after that they should all meet in one structure, so that matching is written once. A language model is a natural fit for this step when you give it the schema to fill in, though we don't measure that here.

```json
{
  "raw": "2 x 12 chopped tomatoes",
  "channel": "chat",
  "count": 2, "counts": "case",
  "pack": 12, "size": null,
  "words": "chopped tomatoes",
  "product": null, "quantity": null,
  "status": "unmatched"
}
```

Two choices in it matter:

- **Keep the raw text beside every field.** When a customer disputes a delivery, someone has to see what was written. For a phone call or photo, keep the timestamp or the region of the image too.
- **Record what was stated, and leave the rest null.** The reader may see `2 x 12`. It must not guess that the size is 400 g because tins often are. A guess made here looks like a fact to every later step.

The reader also shouldn't choose the product. It hasn't seen the customer's history, and if it's a language model it can write a product code that doesn't exist. Let it produce the words, and let matching choose from codes that do.

```mermaid
flowchart LR
  A[Chat, email, call, photo] --> B[Read into one schema]
  B --> C[Candidates: text search + this buyer's past products]
  C --> D[Score each: words, size, pack, habits]
  D --> E[Quantity into selling units]
  E --> F{Every line sure enough?}
  F -->|yes| G[Order goes through]
  F -->|no| H[Person checks the doubtful lines]
  G --> I[Confirmed order]
  H --> I
  I -->|history, names, habits| C
```

## Five of what?

Trade sells the same thing at several levels: a tin, a case of 12 tins, a pallet of cases. The global barcode standard gives each level its own number, and a new one whenever the case size changes:

> A change to the number of trade items in a case or a change to the quantity of cases in a pre-defined pallet configuration, requires assignment of a new GTIN.
>
> [GS1 GTIN Management Standard](https://ref.gs1.org/standards/gtin-management/1.0.0/) (2016)

So 12-tin and 24-tin cases of identical tomatoes are different products, and no single "tins per case" holds across a catalogue. Business systems store the conversion per product for this reason. Microsoft's documentation for Dynamics 365 [gives a case](https://learn.microsoft.com/en-us/dynamics365/supply-chain/pim/uom-conversion-per-product-variant) where a box holds 5 pieces in three sizes and 4 in the largest.

That fixes the order of work. Read the count and what it counts first, without converting. Convert only once there's a candidate product, using that product's own pack size. So whatever reads the line, language model or not, records the count and what it counts, and leaves the conversion to the matcher.

```python
for text in ["2 x 12 chopped tomatoes", "18 btl olive oil pomace 0.5l", "7.5kg for the bar", "5 chop toms"]:
    q = parse(text)
    print(f"{text:30} {q['count']:>4g} {str(q['counts']):6} pack={q['pack']} size={q['size']} words={q['words']!r}")

def try_on(text, **want):
    """The parsed line converted for each product with these attributes."""
    q = parse(text)
    for p in products:
        if all(getattr(p, k) == v for k, v in want.items()):
            print(f"  {p.name:34}", selling_units(q, p))

print("\n40 btl cola zero")
try_on("40 btl cola zero", item="cola", variant="zero", brand="Talbrook")
print("24 btl cola zero")
try_on("24 btl cola zero", item="cola", variant="zero", brand="Talbrook")
```

```text
2 x 12 chopped tomatoes           2 case   pack=12 size=None words='chopped tomatoes'
18 btl olive oil pomace 0.5l     18 piece  pack=None size=500.0 words='olive oil pomace'
7.5kg for the bar               7.5 kg     pack=None size=None words='for the bar'
5 chop toms                       5 None   pack=None size=None words='chop toms'

40 btl cola zero
  Talbrook cola zero 250ml x6        (None, 'not a whole case')
  Talbrook cola zero 250ml x24       (None, 'not a whole case')
  Talbrook cola zero 330ml x6        (None, 'not a whole case')
  Talbrook cola zero 330ml x12       (None, 'not a whole case')
  Talbrook cola zero 330ml x24       (None, 'not a whole case')
24 btl cola zero
  Talbrook cola zero 250ml x6        (4.0, 'pieces to cases')
  Talbrook cola zero 250ml x24       (1.0, 'pieces to cases')
  Talbrook cola zero 330ml x6        (4.0, 'pieces to cases')
  Talbrook cola zero 330ml x12       (2.0, 'pieces to cases')
  Talbrook cola zero 330ml x24       (1.0, 'pieces to cases')
```

`selling_units` returns a quantity, or `None` and a reason. The second case is worth a pause. Forty bottles fits no case size this brand has, so every candidate is refused, and the right response is to ask the buyer. Rounding to a case would be an invention. Twenty-four bottles fits them all, which tells us nothing about which product is meant.

A refusal like this is a **hard conflict**: the line states something the product contradicts. It's different from silence. A buyer who leaves out the size has told you nothing, and a buyer who writes `0.5l` has ruled out the one-litre bottle. Keep the two apart in your features, with one column for "agrees", one for "clashes", and zero in both when nothing was said.

For the units themselves, use a published code list instead of inventing one. Electronic invoices in Europe carry [UN/ECE Recommendation 20 codes](https://docs.peppol.eu/poacc/billing/3.0/2024-Q2/codelist/UNECERec20), where `KGM` is a kilogram and `XBX` a box.

### Habits about quantity

That leaves the bare number. `12 cola` is twelve cases from most buyers and one case of twelve from a few. Nothing in the line can settle it, but the buyer's earlier orders can: for each past bare number, check which reading matched what was finally delivered, and take the majority.

The [lab](../practice/04b_order_lines_lab.py) measures this on the last 750 orders, over five generated datasets. It assumes the product is already known, so only the quantity can be wrong:

| How the number is read | All lines | Bare numbers | Pieces stated (`18 btl`) |
|---|---|---|---|
| As written | 0.725 | 0.746 | 0.000 |
| Units and packs converted | 0.899 | 0.788 | 1.000 |
| Plus each buyer's habit | 0.994 | 0.986 | 1.000 |

Conversion fixes every line that states its unit. The last ten points are all bare numbers, and a vote over past orders recovers nearly all of them. It works this well partly because our buyers never change their habit. Two people ordering for the same kitchen would break it, so it's worth tracking the habit by sender where you can.

A second signal costs nothing: compare the quantity with the buyer's usual one for this product. Someone who orders 2 cases every week and now seems to want 24 has probably counted tins.

## Words don't name a product

Before building anything clever, measure how ambiguous the words are. For each line, count the different products that the same words meant elsewhere in the data:

```python
lines["words"] = [parse(t)["words"] for t in lines.text]

def meanings(*by):
    return lines.groupby(list(by))["product"].transform("nunique").mean()

print(f"products per phrase, across all buyers:  {meanings('words'):.1f}")
print(f"products per phrase, within one buyer:   {meanings('buyer', 'words'):.1f}")
print("what 'the usual' meant:", lines.loc[lines.words == "the usual", "product"].nunique(), "products")
```

```text
products per phrase, across all buyers:  19.8
products per phrase, within one buyer:   1.8
what 'the usual' meant: 22 products
```

The average phrase stands for about twenty products across all buyers and about two from any one of them. **The same words mean different things from different people**, so a model that sees only the line has an upper limit on what it can know. A better text encoder doesn't lift it.

## Candidates from two places

As in [blocking](04-entity-matching-and-learning-to-rank.md#blocking-cut-the-candidates-and-accept-what-that-costs), a product that never becomes a candidate can never be chosen. One source is the text: compare the line's words with the product names, using short character sequences so that `tomatos` and `unsltd` still land close. Each text becomes a vector of weighted two- to four-character pieces ([TF-IDF](../../03-nlp/notes/01-text-representation.md)), and the [dot product](../../../generative-ai/01-llm-fundamentals/notes/01-tokens-and-embeddings.md#vectors-dot-products-and-cosine-similarity) of two such vectors is their cosine similarity. The other source is simply everything this buyer has bought before.

```python
vectoriser = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), sublinear_tf=True)
names = vectoriser.fit_transform((catalogue.brand + " " + catalogue["item"] + " " + catalogue.variant).str.lower())
similarity = (vectoriser.transform(lines.words) @ names.T).toarray()
similarity += 1e-6 * np.random.default_rng(0).random(similarity.shape)      # break ties at random, not by row number
ranking = np.argsort(-similarity, axis=1)

bought, in_history = defaultdict(set), np.zeros(len(lines), bool)
for _, order in lines.groupby("order"):
    for r in order.itertuples():
        in_history[r.Index] = r.product in bought[r.buyer]
    for r in order.itertuples():                                            # only now does this order become history
        bought[r.buyer].add(r.product)

late = (lines.order >= 2250).values
for k in (5, 20, 50):
    in_text = (ranking[:, :k] == lines["product"].values[:, None]).any(axis=1)
    print(f"text top {k:2}: {in_text[late].mean():.3f}    with history: {(in_text | in_history)[late].mean():.3f}")
print(f"history alone: {in_history[late].mean():.3f}")
```

```text
text top  5: 0.363    with history: 0.933
text top 20: 0.813    with history: 0.983
text top 50: 0.958    with history: 0.998
history alone: 0.894
```

That is the first dataset, the one this page generates with `seed=0`.

The two inner loops matter. All lines of an order are scored before any of them joins the history, because in production they arrive together. Merge the loops and nothing here changes, since no order repeats a product, but any feature that counts orders would start to see its own answer.

The lab breaks recall down by kind of line, averaged over five datasets, with the text search capped at 20:

| Lines | Text top 20 | History | Both | Candidates per line |
|---|---|---|---|---|
| All | 0.779 | 0.889 | 0.979 | 48 |
| Buyer's first 30 lines | 0.790 | 0.480 | 0.898 | 28 |
| Nicknames | 0.041 | 0.961 | 0.963 | 47 |

Each source covers the other's blind spot. Text finds products a buyer has never ordered, and history finds a nickname such as `what chef likes`, which no text search will. Note that our catalogue is tiny. Raising the text cap to 50 gets 96% on its own here, because 50 is a tenth of everything on sale. With 50,000 products that shortcut is gone.

## Choosing one

Now score each candidate. We use boosted trees on a handful of columns per line and product, and split the 3,000 orders by time. Orders 0 to 599 only build up history, 600 to 1,499 train the trees, 1,500 to 2,249 set the acceptance gate described below, and 2,250 to 2,999 are the test. The test is always in the future. The interesting question is which evidence earns its place, so the lab adds it one layer at a time. This is how often the top pick is the right product, over five datasets (plus or minus one standard deviation between them):

| Evidence | All lines | Buyer's first 30 | Nicknames |
|---|---|---|---|
| Text similarity only | 0.141 ± 0.011 | 0.148 | 0.067 |
| + size, pack and unit agree or clash | 0.264 ± 0.016 | 0.259 | 0.121 |
| + how popular the product is overall | 0.430 ± 0.006 | 0.397 | 0.322 |
| + what this buyer orders, how recently, how much | 0.795 ± 0.008 | 0.592 | 0.444 |
| + what this buyer's words meant before | 0.822 ± 0.008 | 0.606 | 0.932 |

Text alone is right one time in seven. That sounds broken, yet in the first dataset its top pick is the right kind of item on 96% of the test lines. It just can't choose between 45 listings of chopped tomatoes. The largest step by far is buyer history, worth 36 points. If you have a fixed amount of time, spend it on getting clean order history per buyer before you tune an encoder.

The errors that remain say the same. In the first dataset, 962 of 5,641 test lines end up wrong:

| What was wrong | Lines |
|---|---|
| Other variant (with or without basil) | 358 |
| Other size | 216 |
| Other case size | 185 |
| Other brand | 162 |
| Other item altogether | 31 |
| Right product, wrong quantity | 10 |

Only 31 would look silly to the customer. The others are the dangerous kind, since a confirmation that says "chopped tomatoes" reads as correct. So confirm with the full name, size and case: *"5 cases of Talbrook chopped tomatoes with basil, 12 × 400 g"*.

Published work on consumer groceries points the same way about repeat buying. Across six datasets, the authors of [ReCANet](https://staff.fnwi.uva.nl/m.derijke/wp-content/papercite-data/pdf/ariannezhad-2022-recanet.pdf) (SIGIR 2022) found that "over 54% of NBR performance in terms of recall comes from repeat items", where NBR is predicting the next basket, and those items are about 1% of the collection. [Hu et al.](https://arxiv.org/abs/2006.00556) (SIGIR 2020) build a next-basket recommender around how often each person bought each item. Both predict a basket with no message to read, so they support the direction and not our numbers. We found no public benchmark of free-text trade orders with quantities.

### A table of private names

The last row of the evidence table is the simplest component here. It's a table keyed by buyer and phrase, counting which product each phrase turned out to mean. Every confirmed or corrected order adds to it.

```python
def alias_table(need):
    """Use a phrase only if this buyer has used it `need` times and always for one product."""
    table, hits = defaultdict(Counter), {}
    for _, order in lines.groupby("order"):
        for r in order.itertuples():
            seen = table[r.buyer, r.words]
            if len(seen) == 1 and sum(seen.values()) >= need:
                hits[r.Index] = next(iter(seen)) == r.product
        for r in order.itertuples():
            table[r.buyer, r.words][r.product] += 1
    hits = pd.Series(hits)
    return hits[late[hits.index]]

hits = alias_table(need=2)
nick = lines.nickname[hits.index]
print(f"answers {len(hits) / late.sum():.2f} of lines, right on {hits.mean():.3f}")
print(f"of nicknames, answers {nick.sum() / lines.nickname[late].sum():.2f}, right on {hits[nick].mean():.3f}")
```

```text
answers 0.26 of lines, right on 0.908
of nicknames, answers 0.80, right on 1.000
```

On nicknames it's perfect, because our buyers never reuse one. On ordinary words it's wrong one time in ten: a buyer who wrote `cola` twice for the 330 ml case may mean the 1.5 l one next time. So we pass the counts to the model as features and don't let the table answer alone.

Keep the table per buyer. `The usual` meant 22 products across our buyers, so a shared table would teach one customer's habits to another. And give entries a way out, since a kitchen that changes its menu changes what `the good one` means. Learning from corrections has traps of its own, such as a reviewer who waves suggestions through, and [learning from corrections](../../01-classical-ml/notes/14-learning-from-corrections.md) covers those.

### A buyer you've never seen

A new buyer has no history, and accuracy on their first lines drops from 0.83 to 0.61. Overall popularity is the fallback, and it helps. You can do better with what you know about them: what similar kitchens order, or a first order taken by a person, which seeds the history in one go. How far to trust a few lines from one customer against the average of all customers is the partial pooling question in [when customers differ](../../01-classical-ml/notes/13-automate-review-or-reject.md#when-customers-differ).

Personal evidence shouldn't always win, either. A line that states brand, size and case in full is better read literally, even from a regular. Ai et al. (2019) built this into product search with an attention model that can attend to nothing, which ["automatically determines when and how to personalize a user-query pair"](https://arxiv.org/abs/1908.11322). Our trees get a cheaper version of it by seeing the clash columns beside the history ones.

## From lines to orders

An order that goes through with nobody looking is called **touchless**, and the share of such orders is the number a business will ask for. Definitions vary, so write yours down. One software vendor counts orders ["processed without manual intervention"](https://wizcommerce.com/glossary/touchless-order-processing/) (self-reported). A payments company notes that for invoices a stricter version counts only those where ["nobody touched it at any stage"](https://www.corpay.com/resources/blog/touchless-invoice-processing) (self-reported).

Either way it's a property of the whole order, and lines compound. If each line were right with probability $p$, independently, an order of $n$ lines would be entirely right with probability $p^n$:

```python
for p in (0.95, 0.98, 0.99, 0.995):
    print(p, "  ".join(f"{n:2} lines: {p ** n:.2f}" for n in (1, 5, 10, 20)))
```

```text
0.95  1 lines: 0.95   5 lines: 0.77  10 lines: 0.60  20 lines: 0.36
0.98  1 lines: 0.98   5 lines: 0.90  10 lines: 0.82  20 lines: 0.67
0.99  1 lines: 0.99   5 lines: 0.95  10 lines: 0.90  20 lines: 0.82
0.995  1 lines: 0.99   5 lines: 0.98  10 lines: 0.95  20 lines: 0.90
```

At 98% per line, a ten-line order is fully right 82% of the time. Real errors aren't independent, though. They cluster in terse buyers and new ones. In our first dataset a tenth of the buyers hold 26% of the wrong lines. Clustering helps the order rate, because errors share orders instead of spoiling new ones. In all five datasets more orders are fully right (0.28 to 0.32) than independence predicts (0.23 to 0.27). That prediction takes each dataset's own line accuracy, 0.81 to 0.83, and raises it to each order's line count. Use $p^n$ as a quick check and measure the real figure.

### Setting the gate on orders

The gate needs the probability that a line is right in both product and quantity. We fit a logistic regression on orders 1,500 to 2,249, using the trees' score, its margin over the runner-up, whether the number was bare, how much history the buyer has, and whether the quantity could be read at all. Then we pick the threshold that would have kept the error among accepted lines under a limit, and an order is touchless only if every line clears it. On the test orders:

| Line error allowed | Lines accepted | Wrong among accepted | Orders touchless | Touchless orders with an error |
|---|---|---|---|---|
| 5% | 0.643 | 0.048 | 0.095 | **0.221** |
| 2% | 0.446 | 0.021 | 0.025 | 0.124 |
| 1% | 0.257 | 0.008 | 0.005 | 0.133 |

Look at the first row. The line-level gate does what it promised, 4.8% against a 5% limit. Yet **22% of the orders that skipped review contain a mistake**, and only one order in ten got through at all. A dashboard reporting "64% of lines automated, 95% accurate" would be true and would mislead everyone reading it.

The two lower rows rest on very few orders, about 18 and 4 per dataset, so read them as "almost nothing passes" and ignore the exact error. Three habits follow:

1. **Set the limit on orders.** Choose the threshold by the share of touchless orders with an error, measured on validation orders.
2. **Report two numbers together:** the touchless share, and the wrong-line rate from a random audit of the orders nobody checked. The first can be raised by lowering the gate, and only the second shows the cost.
3. **Count saved work in lines too.** In an order that fails the gate at 5%, 2.9 lines fall below the threshold on average, out of about seven. Showing a person three highlighted lines, with the rest filled in, saves most of the typing even when the order isn't touchless.

Where the threshold belongs depends on what a wrong delivery costs against a minute of someone's time. [Price each route](../../01-classical-ml/notes/13-automate-review-or-reject.md#price-each-route-and-the-thresholds-follow) works that out.

Asking the buyer is a third route that bank matching doesn't have. One specific question, such as "400 g or 800 g tins?", usually beats a review queue, as long as it names the two likeliest candidates and you don't send three in one evening.

## Run it on your own data

You need past orders as the customer wrote them, beside what was finally delivered and invoiced. The pairs are often in an inbox and an order system, waiting to be joined.

1. Take one month, and compute products per phrase across buyers and within a buyer, as above. A large gap says history will matter more than text.
2. Check the corrected quantity against the number in the message. Each mismatch is a unit, a pack size or a short delivery, and short deliveries must be taken out, since the buyer did ask for the full amount.
3. Split by date. A random split puts next week's orders into last week's history.
4. Report results for new buyers, nicknames and bare numbers separately before quoting an average.

Our history assumes each order was corrected before the next one arrived. If your corrections land days later, replay them with that delay.

## Pitfalls

| Symptom | Likely cause | What to do |
|---|---|---|
| Someone gets 12 cases instead of 12 bottles | A bare number read the same way for every buyer | Learn the habit per buyer, and flag quantities far from their usual |
| Quantities go wrong on one product overnight | The supplier changed the case size and the conversion wasn't updated | Keep pack size on the product code, and treat a new case size as a new product |
| Great line accuracy, angry customers | Errors compound over the order | Gate and report on whole orders |
| Accuracy fell when the matcher went live | History features had seen the order being scored | Score all of an order's lines before adding any to the history |
| Confirmations get approved and deliveries are still wrong | The confirmation left out variant, size or case | Show the full product name and converted quantity |
| A new customer gets strange products | Nicknames or habits shared across buyers | Key them by buyer, and fall back to popularity |
| A retired product keeps being chosen | History outlives the catalogue | Filter candidates to what's on sale, and suggest a substitute as a question |
| The touchless rate rises and so do credit notes | Someone lowered the gate | Audit a random sample of unchecked orders every week |

## Try it

**1. Convert by hand.** A cola is sold in cases of 24 × 330 ml. What should the system do with `48 btl cola`, `30 btl cola`, `2 x 12 cola` and `2 cola`? Check with `selling_units`.

<details><summary>Answer</summary>

`48 btl` is 2 cases. `30 btl` isn't a whole number of cases, so ask. `2 x 12` states a pack of 12, which contradicts 24, so this product is ruled out, though the 12-pack may be the one meant. `2 cola` is 2 cases unless this buyer counts bottles. If they do, 2 bottles isn't a whole case, and you ask.

</details>

**2. How long to wait before trusting a name.** Run `alias_table` with `need` set to 1, 2, 3 and 5. What do you give up for what you gain?

<details><summary>Answer</summary>

| `need` | Lines answered | Right | Nicknames answered |
|---|---|---|---|
| 1 | 0.39 | 0.855 | 0.94 |
| 2 | 0.26 | 0.908 | 0.80 |
| 3 | 0.19 | 0.929 | 0.67 |
| 5 | 0.11 | 0.943 | 0.45 |

Waiting makes ordinary phrases more reliable and never gets them near certain. For nicknames it only costs you, since one sighting was already enough. That's a reason to give a model the count and let it weigh the phrase, instead of setting one cut-off for both.

</details>

**3. Do you need history as a source?** Raise `k` to 100 and 200 in the candidate code. When would you drop the history lookup?

<details><summary>Answer</summary>

Text recall goes from 0.958 at 50 to 0.961 at 100 and 0.971 at 200, which is nearly half the catalogue. The lines still missing are mostly nicknames, whose words share nothing with the product name. History closes the gap with about 30 extra candidates per line, and you need to look it up anyway for the features. Keep it.

</details>

**4. An honest target.** A buyer says: "We want 80% of orders touchless and fewer than 1 in 100 of those wrong." Orders average ten lines. What does each line need, assuming independence, and what do you say back?

<details><summary>Answer</summary>

For 80% of orders to pass, each line must clear the gate with probability $0.8^{1/10} = 0.978$. For 99% of passing orders to be right, accepted lines must be right with probability $0.99^{1/10} = 0.999$. So you'd accept nearly every line with about one error in a thousand. Our generated data gets nowhere near: 64% of lines at 4.8% error. Real errors cluster, so the true requirement is a little softer. Start with the buyers who order the same products every week, report the two numbers for that group, and widen from there.

</details>

## Interview checklist

| Question | Short answer |
|---|---|
| Why not just embed the line and take the nearest product? | The words name a family. In our generated orders a phrase stood for about 20 products across buyers and 2 within one. Text alone picked the right one 14% of the time, against 82% with buyer history and names. |
| Where do candidates come from? | Text search plus everything this buyer bought before. Recall of 0.78 and 0.89 alone, 0.98 together. History is what finds nicknames. |
| How do you handle units? | Read the count and what it counts, pick a candidate, then convert with that product's own pack size. Stated facts that contradict the product are hard conflicts. |
| A buyer writes "12 cola". Cases or bottles? | Check which reading matched their past deliveries, and compare with their usual quantity. If neither settles it, ask. |
| How do you learn private names? | A table per buyer and phrase, filled from confirmed orders, used as a feature with its count, and never shared between buyers. |
| What about a new customer? | Fall back to popularity, accept fewer lines automatically, and seed the history with a first order taken by a person. |
| Your line accuracy is 98%. What's the order accuracy? | $0.98^{10} = 0.82$ for ten lines if errors are independent. They cluster, so it's usually a bit higher. Measure it. |
| What is a touchless rate, and how is it gamed? | The share of orders nobody handled. Lowering the gate raises it, so report it beside an audited error rate. At 4.8% line error, 22% of our touchless orders had a mistake. |
| What should the language model do here? | Fill the schema from messy input. Let it leave fields null, and don't let it write product codes or convert units. |
| What leaks in this problem? | History that includes the order being scored, and random splits. Replay the orders in time. |

## Next

[After the match](04c-after-the-match-golden-records-and-leak-free-splits.md) merges linked records and splits pairs without leaking the answer. We matched on character overlap here. [Learning a similarity function](05-learning-a-similarity-function.md) shows when a trained encoder is worth the trouble, and what it still can't know.
