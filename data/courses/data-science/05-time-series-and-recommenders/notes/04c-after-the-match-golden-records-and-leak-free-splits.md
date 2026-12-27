---
title: 'After the match: golden records and leak-free splits'
summary: "Linking records is half the job: the merged record needs one value per field, and a random split of pairs lets the test side know the answer in advance."
order: 7
kind: reading
section: Notes
tier: practitioner
origin: synthesis
sources:
- ../references.md
- practice/parts_catalogue.py (generated catalogue)
- practice/04_survivorship_lab.py (generated ledger)
- https://arxiv.org/abs/2205.05889
- https://arxiv.org/abs/2301.09521
- https://arxiv.org/abs/2406.15015
- https://pmc.ncbi.nlm.nih.gov/articles/PMC3531800/
- https://github.com/benseverndev-oss/goldenmatch/blob/5d10c1f6ebba1b0cac3b3709373bbc8aa9eff23f/packages/python/goldenmatch/goldenmatch/core/golden.py
confidence: high
cleaned: 2026-12-27
---

# After the match: golden records and leak-free splits

[Entity matching and learning to rank](04-entity-matching-and-learning-to-rank.md) cut the candidates, scored each pair, ranked them per line and decided whether to link. Two jobs remain once the links exist. One is to choose the value the merged record keeps when the linked records disagree. The other is to split pairs for training and testing so that the test side doesn't already know the answer.

## What the merged record keeps

Linking records is half the job. The other half is the merged record, which needs one value per field when the linked records disagree. Choosing it is called **survivorship**, and the chosen record the golden record. On our ledger the clash is easy to see. One supplier appears as the master name on its invoices and as a different bank label on each payment: truncated, upper-cased, missing the legal suffix, sometimes with a typing slip, sometimes with the invoice reference typed after it.

[`04_survivorship_lab.py`](../practice/04_survivorship_lab.py) builds that cluster for every supplier with at least 3 paid single or part-payment lines (273 suppliers on seed 0, 13.6 bank labels each on average) and applies six rules, one of them in both orders. A winner counts as **faithful** if it is the master name or a clean upper-case prefix of it, with no reference, typo or processor code attached.

```text
rule                              faithful   null
most recent                          0.381  0.000
longest                              0.026  0.000
majority                             0.656  0.000
first non-null                       0.319  0.000
unanimous or null                    0.004  0.996
source priority bank>invoice         0.319  0.000
source priority invoice>bank         1.000  0.000
```

| Rule | Keeps | One failure, from this ledger |
|---|---|---|
| Most recent | The value from the newest record | The last payer typed a reference after the name: it keeps `OSTTOR TOOLING INV 984735` for `Osttor Tooling BV`. Recency says nothing about quality. |
| Longest | The value with the most characters | Name plus invoice reference wins: `VELVEN FREIGHT BV RE 162245` beats `VELVEN FREIGHT BV`. Only 2.6% of winners were faithful, because a reference makes a label long. |
| Majority | The value most members share | Labels are mostly different spellings, so ties are common and decide by order: the winner for `Velven Freight BV` was the typo `VELEVN FREIGHT BV`, in a cluster of four labels with no repeats. |
| Source priority | The value from the most trusted source | Only as good as the ranking. Invoice first is faithful every time and bank first is 0.319, the same rule with the order reversed. |
| First non-null | The first value that isn't missing | Keeps whatever arrived first, including a typo: 0.319. Fine for a field nobody mistypes, wrong for a name. |
| Unanimous or null | The value if every member agrees, else nothing | Emits nothing for 99.6% of suppliers here. That's the point for a medical ID, where a wrong value is worse than a blank, and useless for a free-text name. |

No rule wins everywhere. Each one encodes a belief about where errors come from, and the faithful share only measures how well that belief fits this field. A name is a field where the source is the best clue. A phone number would favour recency and a postcode a lookup.

A **confidence-weighted vote** weights each member's vote by how sure we are it belongs in the cluster. Three records linked at 0.55 each give 1.65 for `ACME LTD`. Two linked at 0.91 give 1.82 for `ACME LIMITED`, so the minority spelling wins where a plain count of 3 to 2 would not. goldenmatch's `confidence_majority` strategy (MIT; read, not run) is described as doing this, with a docstring example of the same shape. Its code sums the score of each agreeing pair of members, and a group of 3 has 3 pairs where a group of 2 has 1. On the same numbers that is 1.65 against 0.91, and the majority wins, contrary to the docstring. Check which of the two your library does before relying on it, and say so when you document the choice.

Whichever rule you pick, **store the losing candidates so a merge can be undone.** goldenmatch's `FieldProvenance` keeps a `candidates` list for the rejected values. The last block of the script does the same in a few lines: the winner, the rule that chose it and every candidate with its source and day. When a reviewer says the wrong name survived, the stored candidates let you re-run another rule over the same inputs without going back to the sources. In the script the "most recent" winner was `VELVEN FREIGHT BV` and the re-run with invoice priority gave `Velven Freight BV`. A merge that discards its inputs can only be fixed by hand.

## Splitting pairs without leaking the answer

We split the ledger by time because production meets tomorrow's bank lines. From here we switch to a generated parts catalogue, where the thing you hold out is a pair and each record can sit in many pairs. Put the matches A-B and B-C in training and A-C in test, and the answer to A-C is implied before the model reads a word.

The generated catalogue in [`practice/parts_catalogue.py`](../practice/parts_catalogue.py) has this shape. A **record** is one plant's line, a **part** is one maker's product, and a **spec** is what a part must meet. Five seeds give about 1,700 records and 13,000 candidate pairs each, about 8% of them the same part. We train on one catalogue, then score a new one with new codes from the same generator. One model sees similarity features, such as cosine and whether two codes agree, but never which code. The other sees which words each record holds, so it can memorise codes.

```text
--- does the split tell the truth? target: same part
                                      f1_estimate  f1_truth  base_rate
similarity features random pairs            0.793     0.779      0.085
token identity      random pairs            0.489     0.239      0.085
similarity features parts disjoint          0.859     0.728      0.104
token identity      parts disjoint          0.548     0.466      0.104
similarity features specs disjoint          0.783     0.771      0.101
token identity      specs disjoint          0.461     0.456      0.101

--- a matcher that reads nothing: join the training labels into groups, predict same group. No text, no model
              precision  recall     f1  base_rate
random pairs        1.0   0.315  0.478      0.085
```

A random split told the token model it scored 0.489, and on new parts it scored 0.239 (standard deviations 0.050 and 0.102 over seeds). A matcher with no model at all, joining training labels into groups, scored 0.478 on that same test. A score near that line mostly says the labels connect. The similarity model lost only 0.014, so a leak depends on the features as well as the split.

Holding out whole parts narrowed the token model's gap from 0.250 to 0.082, though its test base rate is higher, 0.104 against 0.085, so read that as approximate. It also gave a model and threshold that did better on the same new catalogue, 0.466 against 0.239. Splitting by record alone showed nothing: only 3.1% of its test pairs matched.

But parts disjoint flattered the similarity model, 0.859 against 0.728. Size isn't why: the same model at the same threshold scored 0.725 on a new catalogue cut to the test side's size and base rate. The likely cause is an easier test side. Holding out parts scatters a part's look-alikes (other makers' parts for its spec, and parts differing in one attribute) across the sides, leaving 0.86 look-alike pairs per match against 1.73 in a new catalogue. Holding out whole specs keeps the first kind together, lifts that to 1.38, and closes the gaps to 0.012 and 0.005. Hold out everything a model could confuse, not only what matches.

Published benchmarks show the same pattern on real data:

- [Wang et al.](https://arxiv.org/abs/2205.05889) built a product corpus and sampled 250 training clusters and 100 held out. At three mismatches per match, text only, Ditto's F1 fell from 93.06 when all test records were seen in training to 67.82 when they came from unseen entities. In three common benchmarks, abt-buy, amazon-google and dblp-acm, 96% to 100% of test records already appeared in training.
- [WDC Products](https://arxiv.org/abs/2301.09521) compared seen and unseen products with half the test made of corner cases, its hard look-alikes, and the medium training set, 500 products per split. F1, on a 0 to 100 scale: Ditto fell from 79.16 to 70.24, word co-occurrence from 58.07 to 29.70, and Magellan, built on similarity features, stayed level at 35.83 and 36.61. Its seen split shares products but no listings, so we'd expect less leakage than a random pair split.

The fix, in order:

1. **Close the labels first.** Link records by every match and equivalence label you have, on all the data. Each connected component, a set of records joined by any chain of labels, is one group. This is `GroupKFold` from [Classical ML](../../01-classical-ml/notes/09-training-and-tuning.md#when-to-change-the-folds), and the group is found, not given.
2. **Assign groups to sides, then block inside each side.** Block first and you discard every candidate pair that crosses the sides, changing the base rate. Blocking inside a side gives the candidates production would see.
3. **Check for near-duplicates across the sides**, as in [failure modes](../../../generative-ai/08-eval/notes/12-failure-modes.md). This step is borrowed reasoning: we found no entity-matching study that measures it, and none comparing time splits with entity-disjoint splits.

Which split is honest depends on what production will meet. If a matcher only sees known parts, a seen-entity score may be right, as [Park and Marcotte](https://pmc.ncbi.nlm.nih.gov/articles/PMC3531800/) say of protein pairs, provided you state the limit. Report both when new entities will come.

**Closing predictions is a different test from scoring pairs.** Merging in production takes the closure of the model's decisions: if A matches B and B matches C, all three become one group, errors included. Group scores count every pair a merged group implies:

```text
--- closing the predictions, similarity model, specs-disjoint validation, new catalogue
                                  threshold  pair_f1  group_f1  largest_group  true_largest
validation, pair F1                   0.206    0.754     0.332           69.0           7.2
validation, group F1                  0.592    0.785     0.620           15.0           7.2
new catalogue, pair F1 (peeking)      0.500    0.795     0.599           15.2           7.2
new catalogue, group F1 (peeking)     0.738    0.774     0.671            9.0           7.2
```

Tuning on validation pair F1 gives a group F1 of 0.332 (sd 0.211) and a group of about 69 records, when the largest true group has about 7. Two faults stack. The threshold drifts, since a small validation side doesn't pin it down (0.206 against 0.500 when peeking). And even the peeking pair threshold gets 0.599 where the group one gets 0.671. Tuning on group F1, with no peeking, gives 0.620. [GraLMatch](https://arxiv.org/abs/2406.15015) reports a similar fall on real company records with DistilBERT: pairwise F1 96.53, group F1 56.92 (reported ±38.6) before its graph cleanup and 91.64 after. Its securities dataset shows no such fall.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| A matcher scores well, then drops on a new catalogue | Random pair splits let test pairs connect to training labels | Close the labels, split whole groups, then block inside each side. Check against a matcher that only joins training labels |
| Merged groups balloon to a hundred records | The threshold was tuned on pair F1, and closure chains the errors | Tune on group scores if you merge. Ours went from 0.332 group F1 to 0.620 |

## Try it

1. **Which rule keeps the faithful name?** Guess first which of the survivorship rules keeps the master name most often, then run `uv run 04_survivorship_lab.py` from `practice/` and compare with the table above.

<details><summary>Answer</summary>

Source priority with the invoice first, faithful 1.000. The same rule with the bank first is 0.319, and no rule wins everywhere.

</details>

## Interview checklist

| Question | Short answer |
|---|---|
| How do you split pairs for a matcher? | Close the labels into groups, assign whole groups to sides, then block inside each side. Keep look-alikes together: holding out parts overstated our similarity model by 0.131, specs by 0.012. |
| Why not tune on pair F1 before merging? | Closure chains the errors. Tuned on pair F1 we got a group F1 of 0.332 and a group of about 69 records. Tuned on group F1, 0.620. |
| How do you pick the merged record's value when linked records disagree? | A survivorship rule per field: most recent, longest, majority, source priority, first non-null or unanimous-or-null. None wins everywhere (on supplier names the faithful share ran from 0.03 to 1.00), so choose by where the field's errors come from, and store the losing candidates so a merge can be undone. |

## Next

[Learning a similarity function](05-learning-a-similarity-function.md) tunes an encoder on these parts.
