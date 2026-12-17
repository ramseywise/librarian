---
title: Rental search code
summary: The given code for the property-search problem, a keyword search over 20 invented rental listings with filters, paging and a cache.
order: 257
kind: reading
section: Coding / Problems / Property search / Src
source: original
---

# Rental search code

The given code for [the property-search problem](../prompts.md). It needs Python 3.11 or later and nothing else.

| File | What it holds |
|---|---|
| `search.py` | `RentalSearch`: a word index, filters, ranking, paging and a result cache |
| `listings.json` | 20 invented listings; rent is quoted per month or per week |

Copy the folder to `programming/drills/coding/scratch/` and work there, so the original stays as it was.

```bash
python search.py balcony
python search.py garden
```
