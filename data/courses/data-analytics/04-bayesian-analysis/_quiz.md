---
title: '04 — Bayesian Analysis: multiple choice and worked problems'
summary: Interview-style questions on this module, 6 multiple choice and 1 worked problem with a numeric answer.
questions:
- id: o1
  depth: core
  topic: beta-binomial
  prompt: You start with a uniform Beta(1, 1) prior on a success rate and observe 3 successes in 3 trials. What
    is the posterior mean?
  options:
  - '1.0'
  - '0.8'
  - '0.75'
  - '0.6'
  answer: '0.8'
  explanation: The posterior is Beta(1 + 3, 1 + 0) = Beta(4, 1), with mean 4/5 = 0.8. The maximum likelihood estimate
    is 1.0, and the prior pulls it back.
- id: o2
  depth: core
  topic: credible-interval
  prompt: What does a 95% credible interval state?
  options:
  - 95% of intervals built this way over repeated samples would cover the parameter
  - 95% of the observations fall inside it
  - The null hypothesis is rejected at the 5% level
  - Given the data and the prior, the parameter lies in it with probability 0.95
  answer: Given the data and the prior, the parameter lies in it with probability 0.95
  explanation: A credible interval is a probability statement about the parameter. The first option is the confidence
    interval, a statement about the procedure.
- id: o3
  depth: core
  topic: map-estimation
  prompt: With a flat prior, the MAP estimate equals which other estimate?
  options:
  - The maximum likelihood estimate
  - The posterior mean
  - The prior mean
  - The posterior median
  answer: The maximum likelihood estimate
  explanation: MAP maximises likelihood × prior. A flat prior is a constant, so the maximum is where the likelihood
    peaks.
- id: o4
  depth: deep
  topic: prior-influence
  prompt: As the sample grows, what happens to the influence of the prior on the posterior?
  options:
  - It grows, because the prior is counted once per observation
  - It stays the same
  - It shrinks, because the likelihood dominates
  - It depends only on whether the prior is conjugate
  answer: It shrinks, because the likelihood dominates
  explanation: The likelihood multiplies in once per observation and the prior once in total, so with enough data
    two reasonable priors give nearly the same posterior.
- id: w23
  depth: core
  topic: beta-binomial
  prompt: Your prior on a conversion rate is Beta(2, 2). You then see 12 conversions and 8 non-conversions. What
    is the posterior mean, to 3 decimal places?
  answer: '0.583'
  explanation: 'The Beta prior is conjugate to the Binomial: add successes to the first parameter and failures to
    the second, giving Beta(14, 10). Its mean is 14 / 24 = 0.5833. The data alone give 12 / 20 = 0.6, and the prior
    pulls that towards 0.5.'
  lesson: data-analytics/04-bayesian-analysis/notes/01-bayesian-inference
- id: x5
  depth: deep
  topic: partial-pooling
  prompt: 'A multilevel model gives a market with n users the weight τ² / (τ² + σ²/n) on its own mean and the rest
    on the overall mean (τ: spread of true market means; σ: spread of users within a market). The market''s own
    mean is unbiased. Why does the pooled estimate still have lower expected squared error for a small market?'
  options:
  - The overall mean is the true value for every market
  - Shrinking removes the bias that small samples put in a mean
  - It accepts a small bias towards the overall mean in exchange for a larger cut in variance, since σ²/n is large
    next to τ²
  - Small markets have a smaller within-market spread σ
  answer: It accepts a small bias towards the overall mean in exchange for a larger cut in variance, since σ²/n
    is large next to τ²
  explanation: For a small market the noise in its own mean, σ²/n, is large compared with how far markets truly
    differ, τ². Pulling the estimate towards the overall mean biases it a little and removes much of that noise,
    so squared error falls. For a large market σ²/n is small, the weight is close to 1 and the estimate barely moves.
  lesson: data-analytics/04-bayesian-analysis/notes/07-multilevel-models-and-partial-pooling
- id: x10
  depth: deep
  topic: bandit-prior
  prompt: A Thompson-sampling bandit for two checkout variants starts with a Beta prior putting variant B's
    conversion near 1%, though its true rate is 5%. Variant A truly converts at 3% and has plenty of data. After
    a month B has been shown to very few visitors. Why might B never recover, when a bad prior in an ordinary
    Bayesian analysis would wash out?
  options:
  - B rarely wins the posterior draw, so it gets almost no data and the prior is never corrected
  - Thompson sampling never updates an arm's posterior once another arm has more observations
  - A has the narrower posterior, and the rule always plays the arm whose posterior is narrowest
  - A Beta prior is not conjugate to conversion data, so B's posterior update stays biased
  answer: B rarely wins the posterior draw, so it gets almost no data and the prior is never corrected
  explanation: In a bandit the data an arm receives depends on the current belief about it. A prior that
    underestimates B means B's draws seldom beat A's, so few visitors see B and the evidence that would raise
    its posterior never arrives. Ordinary analysis gets its data whatever the prior says. The check is the arm
    counts, not only the posterior means. The Beta is conjugate to Bernoulli data, and every pulled arm is updated.
  lesson: data-analytics/04-bayesian-analysis/notes/03b-bandits-and-thompson-sampling
---
