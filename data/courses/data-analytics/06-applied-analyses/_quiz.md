---
title: 'Applied analyses: multiple choice and worked problems'
summary: Interview-style questions on this module, 5 multiple choice and 4 worked problems with a numeric answer.
questions:
- id: o5
  depth: intro
  topic: markov-chains
  prompt: What does the Markov property say?
  options:
  - Every state is visited equally often in the long run
  - The chain always returns to its starting state
  - Transition probabilities change at each step
  - The next state depends only on the current state, not on the path to it
  answer: The next state depends only on the current state, not on the path to it
  explanation: Given the present, the future is independent of the past. That is what lets one transition matrix
    describe the whole process.
- id: o6
  depth: intro
  topic: markov-chains
  prompt: In a transition matrix where entry (i, j) is the probability of moving from state i to state j, what must
    hold?
  options:
  - Each column sums to 1
  - Each row sums to 1
  - The diagonal sums to 1
  - The matrix is symmetric
  answer: Each row sums to 1
  explanation: From state i the chain must go somewhere, so row i is a probability distribution. Columns need not
    sum to 1.
- id: o7
  depth: intro
  topic: markov-chains
  prompt: What is an absorbing state?
  options:
  - A state the chain can never reach
  - The state with the highest long-run probability
  - A state that, once entered, is never left
  - A state the chain visits on a fixed cycle
  answer: A state that, once entered, is never left
  explanation: Its row in the transition matrix has a 1 on the diagonal. Churned or converted are typical absorbing
    states.
- id: w24
  depth: core
  topic: markov-chains
  prompt: A user is active or lapsed each month. An active user stays active with probability 0.9, and a lapsed
    user returns with probability 0.5. A user is active now. What is the probability they are active two months
    from now?
  answer: '0.86'
  explanation: 'Sum over the middle month: active then active is 0.9 × 0.9 = 0.81, lapsed then back is 0.1 × 0.5
    = 0.05. Total 0.86, which is the active-to-active entry of the transition matrix squared.'
  lesson: data-analytics/06-applied-analyses/notes/08-states-and-sequences
- id: w25
  depth: core
  topic: random-walk
  prompt: A walker on the points 0 to 6 starts at 3 and moves one step left or right with equal chance. The walk
    stops at 0 or 6. How many steps do you expect?
  answer: '9'
  explanation: Let t(k) be the expected steps from k, with t(0) = t(6) = 0 and t(k) = 1 + ½t(k − 1) + ½t(k + 1).
    The solution is t(k) = k(6 − k), so t(3) = 3 × 3 = 9.
  lesson: data-analytics/06-applied-analyses/notes/08-states-and-sequences
- id: w36
  depth: core
  topic: forecast-metrics
  prompt: A forecast has a mean absolute error of 8 on the test period. The seasonal naive forecast has an in-sample
    mean absolute error of 10. What is the MASE?
  answer: '0.8'
  explanation: MASE = model MAE / naive in-sample MAE = 8 / 10 = 0.8. Below 1 means the model beats the naive forecast.
  lesson: data-analytics/06-applied-analyses/notes/01-forecasting
- id: w38
  depth: core
  topic: metric-decomposition
  prompt: Revenue is users × conversion rate × average order value. Users rise 10%, the conversion rate falls 5%
    and order value is flat. By what percentage does revenue change, to 1 decimal place?
  answer: '4.5'
  explanation: 'Multiply the factors: 1.10 × 0.95 × 1.00 = 1.045, a rise of 4.5%. Adding the percentages would give
    5%, which is close only because the changes are small.'
  lesson: data-analytics/06-applied-analyses/notes/11-metric-trees
- id: x4
  depth: deep
  topic: censoring
  prompt: Kaplan-Meier assumes independent censoring. Suppose the subscribers closest to cancelling are also the
    most likely to drop out of the data before they cancel. What happens to the estimated survival curve?
  options:
  - It overstates survival, and the data alone cannot reveal that
  - It understates survival, because censored subscribers are counted as cancelled
  - It is unaffected, because a censored subscriber leaves the risk set
  - It stays unbiased and only its confidence band widens
  answer: It overstates survival, and the data alone cannot reveal that
  explanation: Kaplan-Meier treats those still at risk as representative of the ones who were censored. If the censored
    were about to leave, the people left in the risk set are healthier than the people removed, each day's hazard
    is too low and the curve sits too high. Nothing in the observed durations distinguishes this from independent
    censoring, so the case is argued from how the data were collected.
  lesson: data-analytics/06-applied-analyses/notes/07-survival-and-event-history
- id: x9
  depth: deep
  topic: cohort-retention
  prompt: Blended monthly retention, the share of last month's active customers still active, falls from 80% to
    72% in the quarter after a campaign triples new sign-ups. Each cohort's retention at each age is unchanged
    from last year. What explains the fall, and what should the report do?
  options:
  - The base now holds more young customers, who churn fastest, so compare cohorts at the same age
  - The new cohorts are lower quality, and the cohort table averages that away, so report the blended rate
  - A calendar shock hit every cohort at once, so regress out age, period and cohort together
  - The older cohorts began churning more, so read down the diagonal to find the month it started
  answer: The base now holds more young customers, who churn fastest, so compare cohorts at the same age
  explanation: A blended rate is a weighted average of the cohorts' rates at their current ages, and the weights
    moved towards young customers whose retention is lowest. No customer behaves differently, so the fall is
    mix, not behaviour. The cohort triangle holds age fixed and shows that. A regression of age, period and cohort
    is not identified, because they are linked by an identity.
  lesson: data-analytics/06-applied-analyses/notes/03-cohort-and-retention
---

Seeded once from `technical-questions/mcq-bank.md` and, for the worked problems (`w1` on), `technical-questions/stats-ml-problems.md`; edit this file directly. Studied at `#/quiz/interviewing/rounds`.
