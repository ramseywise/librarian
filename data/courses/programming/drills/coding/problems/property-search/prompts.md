---
title: property-search — support tickets on a rental search (50 min)
summary: A small rental search runs without errors, yet users are complaining. Reproduce each ticket, find the cause, fix it and say which ticket is not a bug.
order: 256
kind: reading
section: Coding / Problems / Property search
source: original
---

# property-search — support tickets on a rental search (50 min)

You have joined a team that runs a small rental site. The search works and no exception has been logged,
but six tickets came in this week. The code is about 100 lines of standard-library Python:
see [the code folder](src/readme.md).

```bash
cd programming/drills/coding/scratch
cp -r ../problems/property-search/src property-search && cd property-search
python search.py balcony
```

Work in the copy. Read the docstrings first: they are the specification.

---

## Phase 1: read (8 min)

**1a.** Follow `search("balcony", max_rent=1200)` through the code. Name each structure it touches
and say what is in it at that moment.

**1b.** The class keeps three pieces of state. For each one, say which method writes it and what must
stay true between it and the other two.

Write 1b down before you open the tickets. You will need it.

---

## Phase 2: the tickets (25 min)

| Ticket | What the user wrote |
|---|---|
| A | "My limit is 1,200 a month. The first place I opened costs 1,950." |
| B | "I searched for balcony, then ticked *pets allowed*. The list didn't change." |
| C | "I pressed Next on a full page and got an empty one." |
| D | "We took the balcony out of our listing text a week ago. People still find us by searching balcony." |
| E | "I searched *quiet garden*. You have several homes with gardens, and I only got one." |
| F | "My partner and I typed the same search on two laptops and saw the homes in a different order." |

One of these is the search doing what it was specified to do.

For each ticket:

1. Write the shortest call, or pair of calls, that shows the complaint.
2. Say whether it is a bug, and point to the line of the specification you judged it by.
3. If it is a bug, name the cause in one sentence and make the smallest change that removes it.
4. Keep your call from step 1 as a test. It should fail before your change and pass after it.

Ticket D may have more than one cause. Check that your fix works when the same search has already been run.

---

## Phase 3: what comes next (17 min, spoken)

**3a.** For the ticket that is not a bug, what would you tell the user, and what would you tell the
product manager?

**3b.** The catalogue grows from 20 listings to 2 million, and 50 listings change every second. Which of
the three pieces of state breaks first, and what would you replace it with?

**3c.** Product wants a search for "somewhere calm with outdoor space" to find the quiet garden flat.
Describe how you would add that, what you would keep from the current search, and how you would
measure whether results improved.

**3d.** Rent is stored in two units. Where would you convert it, and what would you do about the rows
already stored?
