---
title: 'Example: An Agent That Turns Customer Messages Into Orders'
summary: '"Design an agent that reads orders arriving as emails, chat messages, photos and voicemails, and books them in the supplier''s order system."'
order: 73
kind: reading
section: System design round / Examples
units:
- data-science/01-classical-ml/notes/13-automate-review-or-reject.md
- data-science/01-classical-ml/notes/14-learning-from-corrections.md
- data-science/05-time-series-and-recommenders/notes/04-entity-matching-and-learning-to-rank.md
- data-science/05-time-series-and-recommenders/notes/04b-matching-order-lines-to-a-catalogue.md
- ai-engineering/08-multimodal-engineering/notes/02-document-understanding.md
- ai-engineering/08-multimodal-engineering/notes/04-speech-and-voice-agents.md
- ai-engineering/05-graph-engineering/notes/08-governance-and-production.md
- data-analytics/06-applied-analyses/notes/10-operations-and-supply-chain.md
- generative-ai/08-eval/notes/03-eval-datasets.md
---

# Example: An Agent That Turns Customer Messages Into Orders

## Prompt

"Design an agent that reads orders arriving as emails, chat messages, photos and voicemails, and books them in the supplier's order system. Our customers are wholesalers, and each has its own catalogue and its own buyers."

**What the interviewer is checking**: whether you find the hard part. Reading the message is the visible problem, and a good model does much of it. Deciding which product in this supplier's catalogue "the usual oil, 2 boxes" means, and knowing when you don't know, is where orders go wrong. Listen also for someone who prices a wrong order before picking a threshold, who measures whole orders and not only lines, and who treats the write into the order system as a design problem of its own.

## Step 1: Clarify & scope (3 min)

**Questions I'd ask**:

- What does a wrong line cost, compared with a line a person has to check? Who notices a wrong one, and when?
- Who reviews today, how many orders an hour can they clear, and is there a cut-off time when orders must be in?
- How do messages split across email, chat, photo, PDF and voice, and across languages?
- How large is a catalogue, how often does it change, and do we get order history per buyer?
- May the agent ask the buyer a question, or must it resolve everything from the message?
- Does the order system accept an idempotency key or an external reference? Can an order be changed after booking?
- Does voice mean a recorded voicemail, or a live call?

**Assumptions after clarify**:

- Catalogues of tens of thousands of products per supplier, with order history for most buyers.
- 20,000 orders a day, 10 lines each, most of them bunched into a few hours before the cut-off. These are my assumptions, and I'll size from them below.
- A wrong line costs far more than a check, because it is found at delivery.
- Reviewers work at the supplier and know their buyers. Their edits come back to us.
- Voicemail first. A live call is a second phase that reuses the same core.

## Step 2: Requirements (2 min)

**Functional**: take a message from any channel, extract lines (product text, quantity, unit, delivery date, notes), match each line to the supplier's catalogue, decide per line whether to accept, ask or send to a person, book the order once, confirm to the buyer, and learn from corrections.

**Non-functional**: no order booked twice and none lost. Orders in before the cut-off, even when the queue is long. One supplier's data, thresholds and traffic can't affect another's. Cost per order known and capped. Every booked line traceable to the words or pixels it came from.

**Say out loud**: "The model proposes, and code decides. I'll spend most of my time on matching and on the confidence gate, because a fluent wrong product is the failure nobody sees until the truck arrives."

## Step 3: Design (15 min)

### Pipeline

```text
Message in (email, chat, photo, PDF, voicemail)
  → Store the raw message, keyed by channel message ID (a resend is the same key)
  → To text: plain parse | document route for photos and PDFs | ASR for voicemail
  → Extract lines to a schema, each with its source span
  → Match each line, inside this supplier's catalogue only
       candidates: buyer's history ∪ keyword ∪ embedding search
       rank: learned scorer on history, text and unit features
       no good candidate is a valid answer
  → Checks in code: product active, unit sold, quantity plausible, date deliverable
  → Calibrated probability per line → price the routes
       accept | ask the buyer | send to a person
  → Order draft → one transaction: order row + outbox row
       → relay → order system, with an idempotency key → reconcile
  → Confirmation to the buyer, listing what was booked

Reviewer edits → labels → matcher, thresholds, test cases
```

### Key trade-offs narrated

**A pipeline with a model in it, not a free agent**: the steps are known in advance, so code holds the order and the LLM works inside two of them: reading the message and phrasing a question to the buyer. A loop that picks its own tools adds cost and failure modes here and gives little back. I'd revisit that for conversations, where the buyer changes their mind halfway.

**Three kinds of input, one schema**: typed text goes straight to extraction. For a photo or PDF, [choose between the routes through a document](../../../../ai-engineering/08-multimodal-engineering/notes/02-document-understanding.md#three-routes-through-a-document) by [what the pages look like](../../../../ai-engineering/08-multimodal-engineering/notes/02-document-understanding.md#choosing-a-route). A handwritten list is a different case from a clean order form. A voicemail goes through batch speech recognition, and nothing is waiting, so a slower and better model is fine. After that, every channel produces the same lines, and everything downstream is built and tested once.

**Check the extraction with facts, not with the model's own confidence**: an invoice has totals to [reconcile](../../../../ai-engineering/08-multimodal-engineering/notes/02-document-understanding.md#check-the-result-without-trusting-the-model), and an order message usually doesn't. So I'd use the facts an order does have: the source span exists in the message, the number of lines matches what's on the page, the unit is one this product is sold in, and the quantity sits in the range this buyer normally orders.

**Matching starts with candidates**: [blocking](../../../../data-science/05-time-series-and-recommenders/notes/04-entity-matching-and-learning-to-rank.md#blocking-cut-the-candidates-and-accept-what-that-costs) cuts the catalogue to a short list, and a product missing from that list can't be recovered later. So I measure candidate recall on its own. A buyer's own history is a strong source for "the usual", and keyword and embedding search cover what they haven't bought before.

**Similar is not the same product**: the 1-litre and the 5-litre bottle have nearly the same text, and so do the salted and unsalted butter. [Text similarity rewards both](../../../../data-science/05-time-series-and-recommenders/notes/04-entity-matching-and-learning-to-rank.md#similar-is-not-interchangeable). I'd compare size, pack and variant as separate features, and treat a conflict on one of them as a reason not to accept, however high the score.

**A learned scorer first, and the LLM where it earns its place**: history, recency, unit and text features suit a ranker that is cheap per line and gives a score I can calibrate. [A language model reading both records](../../../../data-science/05-time-series-and-recommenders/notes/04-entity-matching-and-learning-to-rank.md#where-a-language-model-fits) helps most on dirty text. So I'd test it on the lines the scorer is unsure of, and keep it only if it wins there for its price. The same goes for tuning an embedding model: [compare it with the plain baseline](../../../../data-science/05-time-series-and-recommenders/notes/05-learning-a-similarity-function.md#what-tuning-doesnt-replace) on products it hasn't seen.

**The gate comes from prices**: there are [three decisions, not two](../../../../data-science/05-time-series-and-recommenders/notes/04-entity-matching-and-learning-to-rank.md#three-decisions-not-two). I [price each route](../../../../data-science/01-classical-ml/notes/13-automate-review-or-reject.md#price-each-route-and-the-thresholds-follow) and the thresholds follow, as long as the [scores are calibrated](../../../../data-science/01-classical-ml/notes/13-automate-review-or-reject.md#calibration-is-the-precondition). Asking the buyer is a route with its own price: it's slow, it may get no answer before the cut-off, and it annoys people if used often. An expensive line should need more certainty than a cheap one, and pricing per line does that without a special rule.

**Lines multiply**: the headline number is how many orders go through with nobody touching them, the **touchless rate**, and it has to be read beside the error rate in those orders. If each line were right 98% of the time and errors were independent, a 10-line order would be fully right about 82% of the time (0.98¹⁰ ≈ 0.817). Real errors cluster by buyer and by message, so the true figure differs, and I'd measure it. A gate set on lines can also [promise more than it delivers on orders](../../../../data-science/05-time-series-and-recommenders/notes/04b-matching-order-lines-to-a-catalogue.md#from-lines-to-orders). The point for the design is that a person should see only the doubtful lines, with the rest already filled in.

**When the review queue fills before the cut-off**: the peak is predictable, so plan for it. When reviewers can't clear everything, [spend the slots where a check saves most](../../../../data-science/01-classical-ml/notes/13-automate-review-or-reject.md#when-the-queue-is-full), and that isn't the same as the lowest-confidence lines. Earlier delivery dates go first. A line that nobody reached in time follows a fallback agreed with the supplier, and is never accepted silently.

**Suppliers differ**: use [one core and many tenants](../../../../ai-engineering/05-graph-engineering/notes/08-governance-and-production.md#one-agent-core-many-tenants), with catalogue, prices, thresholds and limits as versioned configuration. A new supplier has few labels, so its calibration [borrows from the others](../../../../data-science/01-classical-ml/notes/13-automate-review-or-reject.md#when-customers-differ) and moves away only as its own data justifies. Until then, more of its lines go to a person, and I'd tell the supplier so. The catalogue filter is applied in the query by code, never requested in a prompt.

**Book once**: a timeout from the order system doesn't say whether the order was booked. I'd write the order and its message [in one transaction](../../../../programming/backend-and-system-design/notes/03-caching-and-queues.md#the-outbox-a-write-and-a-message-together), let a relay deliver it, and send an [idempotency key](../../../../ai-engineering/03-harness-engineering/notes/03b-mcp-write-safety-and-async-tools.md#write-operation-safety) built from our order ID and its revision. If the order system ignores keys, the relay looks the order up by our reference before it retries. The same buyer sending the same list twice with two message IDs is another problem, and no key catches it. That one goes to the buyer as a question.

**The message is untrusted**: anyone can write to an order inbox, and a PDF can carry instructions. [Assume the model will be fooled](../../../../ai-engineering/09-safety-and-security/notes/02-prompt-injection-and-jailbreaks.md#design-as-if-the-model-will-be-fooled), and limit what that can do: the extraction step has no tools, its output must fit the schema, the buyer comes from the verified sender and not from the text, and prices come from the order system.

**Adding the live call later**: the order core stays, and a [voice loop](../../../../ai-engineering/08-multimodal-engineering/notes/04-speech-and-voice-agents.md#two-architectures) goes in front of it. Two things change. Ambiguity gets cheap to resolve, because the buyer is on the line, so the ask route widens. And matching gets a deadline, so it must run within a turn. The agent [reads back values](../../../../ai-engineering/08-multimodal-engineering/notes/04-speech-and-voice-agents.md#pitfalls) before booking, since "fifteen" and "fifty" sound alike, and an [interruption](../../../../ai-engineering/08-multimodal-engineering/notes/04-speech-and-voice-agents.md#interruption-is-a-state-machine) must not cancel a booking halfway. The [voice agent example](voice-agent.md) covers that loop.

**Size and cost**: 20,000 orders × 10 lines is 200,000 lines a day. One extraction call per message is 20,000 calls. An LLM call for every line would be ten times as many, which is another reason to send it only the doubtful ones. If 60% of orders arrive in three hours, that's 12,000 orders in 10,800 seconds, a little over one a second on average, so a queue and a few workers cover it. The model provider's rate limits and the reviewers are the tighter limits. A [budget per supplier](../../../../ai-engineering/05-graph-engineering/notes/08-governance-and-production.md#cost-control) stops one loop or one campaign from spending everyone's money.

### Sidecars

- **Eval set**: real messages with the order that was finally delivered, [at production frequencies for the headline, with rare costly cases in their own slices](../../../../generative-ai/08-eval/notes/03-eval-datasets.md#coverage-and-balance): handwriting, voicemail, new buyers, new products, corrections to an earlier order. Split by buyer and by time, so [no pair leaks its answer](../../../../data-science/05-time-series-and-recommenders/notes/04c-after-the-match-golden-records-and-leak-free-splits.md#splitting-pairs-without-leaking-the-answer).
- **Grading**: [by state, not by words](../../../../generative-ai/08-eval/notes/06-evaluating-agents.md#grade-the-outcome-by-state-not-by-words). Compare the booked order with the right one, line by line. Score [extraction](../../../../ai-engineering/08-multimodal-engineering/notes/02-document-understanding.md#scoring-extraction), candidate recall, ranking and the gate separately too, or a bad order won't tell you which step to fix.
- **Rollout**: [shadow first, then canary](../../../../data-engineering/06-ml-platform/notes/06-ml-system-framing-to-monitoring.md#shadow-and-canary), per supplier. In shadow mode the agent drafts and people book as before, which also produces the first labels.

## Step 4: Shortcomings (3 min)

- **Accepted lines go unchecked.** Reviewers see only what the gate sends them. [Audit a random sample](../../../../data-science/01-classical-ml/notes/14-learning-from-corrections.md#audit-a-random-sample) of accepted lines, because a buyer who receives the wrong item doesn't always report it.
- **Corrections are a noisy label.** A low [correction rate can mean a good model or a tired reviewer](../../../../data-science/01-classical-ml/notes/14-learning-from-corrections.md#a-correction-rate-reads-two-things-at-once). Some edits also record a substitution because stock ran out, and training on those teaches a wrong match. Record a reason with each edit.
- **History can lock in a mistake.** A wrong match that was accepted becomes "the usual". Weight confirmed orders above ones nobody looked at.
- **Catalogues change.** New products have no history, and renumbered ones break it. The confidence should drop for both, and I'd check that it does.
- **Units and packs.** "2 boxes" of something sold by the kilo has no safe conversion, so I'd [convert with the product's own pack size, and ask when it doesn't fit](../../../../data-science/05-time-series-and-recommenders/notes/04b-matching-order-lines-to-a-catalogue.md#five-of-what).
- **If orders come by phone.** The line [carries less sound than a headset](../../../../ai-engineering/08-multimodal-engineering/notes/04b-phone-lines-and-product-vocabulary.md#what-a-phone-line-does-to-sound), so I'd [bias the recogniser](../../../../ai-engineering/08-multimodal-engineering/notes/04b-phone-lines-and-product-vocabulary.md#teaching-the-recogniser-your-products) with a short product list for that buyer and [read back](../../../../ai-engineering/08-multimodal-engineering/notes/04b-phone-lines-and-product-vocabulary.md#reading-back) anything doubtful.
- **If the agent also quotes prices.** The model would never supply a price or approve a discount. [Code decides both](../../../../ai-engineering/03-harness-engineering/notes/03b-mcp-write-safety-and-async-tools.md#a-write-that-moves-money-what-the-model-may-decide), and a person approves large orders.
- **"Did you forget the milk?"** An assistant that flags a missing or unusual item needs the rate at which this buyer orders it, and most buyer-and-product pairs are zero in most weeks. I'd forecast a rate that updates on the zeros too, and score it on squared error: [slow movers](../../../../data-analytics/06-applied-analyses/notes/10-operations-and-supply-chain.md#slow-movers-when-most-weeks-are-zero).

## Step 5: Close with measurement (2 min)

**Metrics**:

- Headline: touchless rate, always beside the rate of wrong lines in touchless orders, taken from the random audit.
- Steps: line extraction precision and recall per channel, candidate recall, top-1 match, and calibration per supplier.
- Voice: [recall on product names and quantities](../../../../ai-engineering/08-multimodal-engineering/notes/04-speech-and-voice-agents.md#measuring-recognition-honestly), not only word error rate.
- Review: queue age at the cut-off, seconds per line, and how often a person overturns the suggestion.
- Writes: duplicate orders and lost orders, which should both be zero, found by a daily reconciliation.
- Money: cost per order, including the reviewer's time and the wrong lines at the agreed price.
- [Drift](../../../../generative-ai/08-eval/notes/11-production-and-the-maturity-ladder.md#drift): the share of lines with no good candidate, per supplier. It should move early when a catalogue changes.

**Future improvements**:

- The live call, on the same core.
- A nudge when a regular item is missing from an order, sent only once it has been shown to help.
- [Turn each confirmed failure into a test case](../../../../data-science/01-classical-ml/notes/14-learning-from-corrections.md#turning-failures-into-test-cases), so the same order can't go wrong twice unnoticed.

---

**Study refs**: [Automate, review or reject](../../../../data-science/01-classical-ml/notes/13-automate-review-or-reject.md); [Learning from corrections](../../../../data-science/01-classical-ml/notes/14-learning-from-corrections.md); [Entity matching and learning to rank](../../../../data-science/05-time-series-and-recommenders/notes/04-entity-matching-and-learning-to-rank.md); [Document understanding](../../../../ai-engineering/08-multimodal-engineering/notes/02-document-understanding.md); [Speech and voice agents](../../../../ai-engineering/08-multimodal-engineering/notes/04-speech-and-voice-agents.md); [Governance and production](../../../../ai-engineering/05-graph-engineering/notes/08-governance-and-production.md). Compare with [part matching](part-matching.md), which has the same matching core without the buyer.
