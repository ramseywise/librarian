---
title: 'LLMs from scratch in plain language: what you are about to build'
summary: A language model is a function with adjustable numbers, a loss that says how wrong it is, and a loop that nudges the numbers downhill, and this map of six ideas shows what the three build chapters assume.
order: 2
kind: reading
section: Notes
tier: foundations
depth: intro
origin: synthesis
sources:
- 01-micrograd.md
- 02-makemore.md
- 03-nanogpt.md
- ../readme.md
- ../../01-llm-fundamentals/notes/01-tokens-and-embeddings.md
- ../../01-llm-fundamentals/notes/02-attention-and-the-transformer-block.md
- ../../01-llm-fundamentals/notes/06-pretraining-data-and-objectives.md
- ../../01-llm-fundamentals/notes/12-build-a-tiny-gpt.md
- ../../../data-science/02-deep-learning/notes/01-neural-networks-fundamentals.md
- https://karpathy.ai/zero-to-hero.html
- https://www.youtube.com/watch?v=VMj-3S1tku0
- https://3blue1brown.com/lessons/neural-networks
- https://3blue1brown.com/lessons/gradient-descent
- https://3blue1brown.com/lessons/backpropagation
- https://jalammar.github.io/illustrated-transformer/
confidence: medium
cleaned: 2026-12-26
---

# LLMs from scratch in plain language: what you are about to build

The next three chapters write a language model by hand, from a gradient engine of about 100 lines to GPT-2, and they move fast because they assume you already know what a loss is and what `loss.backward()` does. This unit is the map you read first. It defines the six ideas the chapters lean on, in a few sentences each, and points to the note that teaches each one properly. Nothing here needs running, and every number comes from a small Python check run for this note.

> **Who this is for:** a foundations reader who writes Python and has read [tokens and embeddings](../../01-llm-fundamentals/notes/01-tokens-and-embeddings.md) and [attention and the transformer block](../../01-llm-fundamentals/notes/02-attention-and-the-transformer-block.md) in LLM fundamentals. You do not need to have trained a network before you read this unit. You do need one before [micrograd](01-micrograd.md), as the next paragraph says.
> **Runs on:** nothing. This unit is reading, with pencil exercises at the end.

---

## What the build chapters assume

Note 01 opens with "Every network you have trained so far ended with `loss.backward()`", and that is a real assumption: it takes for granted that you have written a training loop in PyTorch or a similar library and watched a loss fall. LLM fundamentals 02 says the same of itself. It "assumes how such a network is trained, which data science teaches".

This unit gives you the vocabulary, not the experience. If you have never trained anything, read [Neural network basics](../../../data-science/02-deep-learning/notes/01-neural-networks-fundamentals.md) in data science first. It is optional background, listed as such in this module's README, and it takes you from the forward pass to a working PyTorch loop.

## Basic concepts

### 1. A model is a function with adjustable numbers

A model is a function that turns an input into an output, and some of the numbers inside it are not fixed. Those are the **parameters**. A line `y = w*x + b` has two. A GPT-2 small has about 124 million (see [LLM fundamentals 02](../../01-llm-fundamentals/notes/02-attention-and-the-transformer-block.md#the-transformer-block-and-the-gpt-stack)). Training means finding parameter values that make the function behave well.

A network is just a long expression built from additions, multiplications and a few simple functions such as `tanh`. Any expression can be drawn as a graph, with a node for each operation. The figure below uses a one-neuron expression with no activation function, so every number can be checked by hand. The forward pass computes values left to right, and the backward pass, explained in concept 3, computes gradients right to left. In the figure, `dL/dz` reads "how much `L` moves per unit nudge of `z`".

```text
 x = 2 ──┐
         ├─► p = x*w ──┐
 w = -3 ─┘    = -6     ├─► z = p + b ──► L = z*z
                       │     = 4          = 16
 b = 10 ───────────────┘

 forward values:   p = -6,  z = 4,  L = 16
 backward grads:   dL/dz = 8,  dL/db = 8,  dL/dp = 8
                   dL/dw = 16,  dL/dx = -24
```

[micrograd](01-micrograd.md) draws the same kind of graph for a `tanh` neuron and builds the machinery to fill it in automatically. [Neural network basics](../../../data-science/02-deep-learning/notes/01-neural-networks-fundamentals.md#the-forward-pass) writes the forward pass for whole layers at once.

### 2. Loss: one number for how wrong the model is

The **loss** boils the model's mistakes down to one number that is zero or small when the model is good. Training tries to push it down. In the figure, `L = z*z` is a squared error against a target of zero, which is the simplest loss there is.

A language model predicts a probability for each possible next token. If it gave the true next token probability `p`, the loss for that position is `-log(p)`: near 0 when `p` is near 1, and growing as `p` shrinks. Average that over all positions and you have the **average negative log-likelihood**, also called cross-entropy ([LLM fundamentals 06](../../01-llm-fundamentals/notes/06-pretraining-data-and-objectives.md#entropy-cross-entropy-kl-and-perplexity) derives it, with entropy, KL and perplexity beside it). The course uses the natural log, and the unit is called a nat, so a loss of 3.30 means 3.30 nats.

This gives you a number to beat before you train anything. A model that knows nothing gives every token the same probability `1/vocab`, so its loss is `-log(1/vocab)`. We computed it in Python:

```python
import math
print(-math.log(1 / 27))      # 26 letters plus a "." token, as in makemore
print(-math.log(1 / 50257))   # the GPT-2 vocabulary
```

```text
3.295836866004329
10.82490511970208
```

So a first loss near 3.30 on a 27-character vocabulary is sane, and one near 27 is not. This is the module's first rule of thumb: check the first loss against `-log(1/vocab)` before you train. [makemore](02-makemore.md#the-framework-a-language-model-is-a-distribution-over-tokens) prints the 3.30 as the baseline every later model must beat.

### 3. Gradient and chain rule

A **derivative** answers a simple question: if I nudge this input a tiny amount, how much does the output move? The **gradient** is that answer for every parameter at once. A gradient of 16 on a weight means that raising the weight by 0.001 raises the loss by about 0.016, so lowering the weight lowers the loss. [micrograd, "Derivatives, numerically"](01-micrograd.md#derivatives-numerically) shows this with a nudge of `1e-6`.

Computing it one nudge at a time costs one extra forward pass per parameter, which is hopeless at 124 million parameters. **Backpropagation** gets every gradient for about the cost of one more pass through the graph, however many parameters there are. [micrograd](01-micrograd.md) times both on its small network: the backward pass took about as long as the forward pass, and nudging every parameter took over a hundred times as long. Each node knows only its own local derivative, such as "`z*z` changes by `2z` per unit of `z`". Walking the graph from the loss backwards, you multiply local derivatives along each path. That multiplication is the **chain rule**. Where a value feeds two places, the gradients from both paths add up.

Here is the figure's backward pass in code, checked against a nudge of `1e-6`:

```python
x, w, b = 2.0, -3.0, 10.0
z = x * w + b                 # forward: z = 4, loss = z*z = 16
dz = 2 * z                    # d(z*z)/dz = 8
print(dz, dz * 1, dz * x, dz * w)   # dL/dz, dL/db, dL/dw, dL/dx
```

```text
8.0 8.0 16.0 -24.0
```

The four numbers are `dL/dz`, `dL/db`, `dL/dw` and `dL/dx`: a gradient of 8 for `b` because `z = p + b` passes it straight through, 16 for `w` because `x = 2` scales it, and -24 for `x` because `w = -3` scales it. Nudging each input by `1e-6` and re-running the forward pass gave 8.000001, 16.000004 and -23.999991, the same values up to the size of the nudge. That agreement is a **gradient check**, and it is the standard way to test a hand-written backward pass ([neural network basics](../../../data-science/02-deep-learning/notes/01-neural-networks-fundamentals.md#checking-hand-written-gradients)).

### 4. The training loop

Training repeats six steps, and every framework hides them in a different place:

1. **Forward:** run the inputs through the model to get predictions.
2. **Loss:** compare the predictions with the targets to get one number.
3. **Zero:** clear the gradients left over from the last step.
4. **Backward:** fill in a gradient for every parameter.
5. **Update:** move each parameter a small step against its gradient, `p -= lr * grad`. The step size `lr` is the **learning rate**.
6. **Repeat** on the next batch, a slice of the training data small enough to process in one step.

On the figure's numbers, one update with `lr = 0.01` moves `w` from -3 to -3.16 and `b` from 10 to 9.92, and the loss falls from 16 to about 12.96. Gradients add up across `backward()` calls, so a loop that forgets step 3 trains on stale gradients. We ran the figure's example both ways for this note, 12 steps at `lr = 0.01`. With the zero step the loss fell steadily: 16, 12.96, 10.5, 8.5 and on down to 1.58. Without it the loss fell faster at first (16, 12.96, 8.07, 3.23, 0.33), then turned and climbed back to 16.16 by the tenth step, because each update used the sum of every gradient so far. micrograd's [training loop](01-micrograd.md#the-training-loop) writes all six steps out and maps them to their PyTorch lines, and [neural network basics](../../../data-science/02-deep-learning/notes/01-neural-networks-fundamentals.md#the-pytorch-training-loop) shows the PyTorch version with the usual bug beside each line.

### 5. A language model is a distribution over tokens

A language model takes the tokens so far and returns a probability for every possible next token. That is all it does. You **train** it by raising the probability it gave to the token that really came next, which is the same as lowering the loss from concept 2. You **generate** by sampling one token from the distribution, appending it, and asking again. [LLM fundamentals 01](../../01-llm-fundamentals/notes/01-tokens-and-embeddings.md#the-one-sentence-model) is the authoritative statement of this loop and explains why hallucination and prompt sensitivity follow from it.

A toy case, with our own arithmetic. Say the vocabulary has three tokens and, after "the cat", the model returns `sat` 0.7, `ran` 0.2 and `the` 0.1. The three numbers sum to 1. If the text really continues with `sat`, the loss at this position is `-log(0.7)`, about 0.36. If it continues with `ran`, the loss is `-log(0.2)`, about 1.61. Training nudges the parameters so the true token's probability rises. To generate, you draw one token at random with those odds, so `sat` comes out about 7 times in 10.

The makemore chapter makes this concrete with 32,033 names and a 27-symbol vocabulary ([makemore, "The framework"](02-makemore.md#the-framework-a-language-model-is-a-distribution-over-tokens)). Everything after the bigram model is a better way to compute that distribution. A transformer is one such way. The training and sampling loop stays the same whichever function sits inside it.

### 6. Attention, residuals and normalisation

A model that looks at a fixed window of earlier tokens cannot decide, for this token in this sentence, which earlier tokens matter. **Attention** lets every token compute, from the data, how much to take from each token before it. The amounts are weights that sum to 1. As a toy case with one number per token: if the two earlier tokens hold 1.0 and 3.0 and the weights come out as 0.9 and 0.1, the token takes in `0.9*1.0 + 0.1*3.0 = 1.2`. Real tokens hold vectors, and the weights are computed afresh for every token and every input. **Residual connections** add a layer's input back to its output, and **normalisation** keeps the numbers at a steady scale. Together they keep a stack of many layers trainable. [LLM fundamentals 02](../../01-llm-fundamentals/notes/02-attention-and-the-transformer-block.md) is the authoritative note and this unit only points at it. [nanoGPT](03-nanogpt.md#self-attention-scores-from-the-data) builds the same pieces one at a time and measures what each one buys.

## Watch and read

Each item below was opened and checked while writing this unit. Lengths are given only where a page we opened states them.

| Resource | What it covers | Length |
|---|---|---|
| Karpathy, [The spelled-out intro to neural networks and backpropagation: building micrograd](https://www.youtube.com/watch?v=VMj-3S1tku0) | The lecture note 01 is written to go with: derivatives, the graph, backpropagation, a small network, in code | 2h25m, per [Karpathy's course page](https://karpathy.ai/zero-to-hero.html) |
| Sanderson (3Blue1Brown), [But what is a Neural Network?](https://3blue1brown.com/lessons/neural-networks), chapter 1 | Neurons, layers, weights and biases, a network as a function, with handwritten digits | Not stated on the lesson page; a text version is on the same page |
| Sanderson (3Blue1Brown), [Gradient descent, how neural networks learn](https://3blue1brown.com/lessons/gradient-descent), chapter 2, and [Backpropagation, intuitively](https://3blue1brown.com/lessons/backpropagation), chapter 4 | The cost function, stepping downhill, and what backpropagation computes, with no code | Not stated on the lesson pages |
| Alammar, [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/) | Pictures of attention, multi-head attention, residual connections and layer normalisation, in the 2017 encoder-decoder form | An article, with no reading time stated |

For concepts 1 to 4, start with the 3Blue1Brown chapters, and go to Karpathy's lecture once you want to write the code. The Illustrated Transformer shows an encoder and a decoder, where [nanoGPT](03-nanogpt.md) builds only the decoder.

## Go deeper here

What each note of this module has you build:

- [01 micrograd](01-micrograd.md): a scalar `Value` class with a `backward()` method, a neuron, layer and small network on top of it, and a training loop checked against PyTorch.
- [02 makemore](02-makemore.md): a character-level language model, from counted bigrams to an MLP and a WaveNet-style tree, with the diagnostics that tell you why a deep one will not train.
- [03 nanoGPT](03-nanogpt.md): self-attention and a transformer block grown from a bigram model, then GPT-2 (124M) in about a hundred lines, checked by loading OpenAI's weights.

The labs are notebooks and scripts under [`practice/nn-zero-to-hero/`](../practice/nn-zero-to-hero/readme.md), and the README lists how to run each chapter's code. The module's [flashcards](../_flashcards.md) cover all three chapters. For the route map, including the Raschka book as a second path, read [LLM fundamentals 12, "The two routes"](../../01-llm-fundamentals/notes/12-build-a-tiny-gpt.md#the-two-routes) rather than a second roadmap here.

## Pitfalls

- **Treating the loss as a score you can compare across setups.** The same loss value on names and on web text means different things, because the vocabularies and the data differ. Compare against `-log(1/vocab)` for the same setup, and against a held-out set.
- **Reading "gradient" as "answer".** A gradient says which way to move each parameter and how steeply, locally. The learning rate chooses how far to go, and too large a step can raise the loss.
- **Skipping the zero step.** A loop without it still runs and raises no error. The symptom, in the toy run under concept 4, is a loss that falls faster than it should for a few steps and then turns and climbs.
- **Starting at the build chapters with no training experience.** The symptom is that the code reads fine but the reasons do not land. Go to the optional data science note first.

## Try it

Pencil only. Use the figure's numbers, `x = 2`, `w = -3`, `b = 10`, with the loss `L = (x*w + b)²`.

1. What is `L`, and which of the parameters `w` and `b` would lower it most per unit nudge if you could change only one?
2. A language model on a 27-symbol vocabulary starts with a loss of about 27. Which number do you compare it against, and what does a first loss that high tell you?
3. After one update with `lr = 0.01` on `w` and `b`, did the loss rise or fall? Do it by hand before looking.
4. Why does the gradient for `b` equal the gradient for `z`?

<details><summary>Answers</summary>

1. `z = 2*(-3) + 10 = 4`, so `L = 16`. The gradients are 16 for `w` and 8 for `b`, so `w` moves the loss most per unit nudge, and the loss falls when `w` goes down.
2. The expected first loss is `-log(1/27)`, about 3.30. A value near 27 says the model starts confidently wrong, before any training. This unit gives the number to expect. [makemore](02-makemore.md) finds the cause in its own run, huge output values from a badly initialised output layer, and fixes it.
3. It fell. `w` becomes -3.16 and `b` becomes 9.92, so `z = 2*(-3.16) + 9.92 = 3.6` and `L = 12.96`, down from 16.
4. In `z = p + b`, a change in `b` of 1 changes `z` by exactly 1, so the local derivative is 1 and the chain rule multiplies the gradient of `z` by 1.

</details>

## Interview checklist

| Question | Answer |
|---|---|
| What is a model's parameter, and what does training change? | A parameter is a number inside the function that is not fixed. Training adjusts the parameters so the loss falls. |
| What loss does a language model use, and what is the number to beat? | The average negative log-likelihood of the true next token. Uniform guessing gives `-log(1/vocab)`, about 3.30 for a 27-symbol vocabulary. |
| What does a gradient tell you? | How much the loss changes per unit nudge of a parameter, so which direction lowers it. |
| What does backpropagation do? | It walks the computation graph from the loss backwards, multiplying local derivatives by the chain rule, to get every gradient for about the cost of one more pass, however many parameters there are. |
| List the steps of a training loop. | Forward, loss, zero the gradients, backward, update, repeat. |
| What does a language model output, and how does it generate text? | A probability distribution over the next token. It samples a token, appends it and predicts again. |

## Next

[01 micrograd](01-micrograd.md) builds the gradient engine behind concepts 1 to 4 in about 100 lines of Python and checks it against PyTorch.
