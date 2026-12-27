---
title: '02 — Deep learning: multiple choice and worked problems'
summary: Interview-style questions on this module, 8 multiple choice and 5 worked problems with a numeric answer.
questions:
- id: q1
  depth: intro
  topic: activation-functions
  prompt: Why does a neural network need non-linear activation functions?
  options:
  - Stacked layers would collapse into one linear map
  - They normalise each layer's outputs so that they sum to 1
  - They stop the network from overfitting small datasets
  - They make the loss surface convex, so training always converges
  answer: Stacked layers would collapse into one linear map
  explanation: A product of matrices is a matrix, so depth adds nothing without a non-linearity between layers.
- id: q2
  depth: core
  topic: weight-initialisation
  prompt: What goes wrong if every weight in a layer starts at zero?
  options:
  - The gradients explode as they pass back through each layer
  - The loss is infinite on the first forward pass and never recovers
  - Every unit computes the same output and gets the same update
  - Nothing goes wrong, because the biases break the symmetry between units
  answer: Every unit computes the same output and gets the same update
  explanation: This is the symmetry problem. Random initialisation breaks it, scaled by He for ReLU or Glorot for
    tanh and sigmoid.
- id: q3
  depth: deep
  topic: vanishing-gradients
  prompt: Why do deep networks with sigmoid activations suffer from vanishing gradients?
  options:
  - Sigmoid outputs are all positive, so every weight update has the same sign
  - Its derivative is at most 0.25, and backpropagation multiplies one per layer
  - The sigmoid needs an exponential, which makes each backward pass too slow to converge
  - Sigmoid units output exactly zero once their input is negative, so they stop learning
  answer: Its derivative is at most 0.25, and backpropagation multiplies one per layer
  explanation: A product of many factors below 0.25 shrinks towards zero, so early layers barely learn. ReLU has
    a derivative of 1 on its active side.
- id: q4
  depth: core
  topic: dropout
  prompt: How does dropout behave at inference time?
  options:
  - It drops units at the same rate as in training
  - It drops units at half the training rate
  - It drops only the units with the smallest weights
  - It is switched off, and all units are used
  answer: It is switched off, and all units are used
  explanation: Dropout is a training-time regulariser. With the usual inverted form, activations are scaled up by
    1/(1 − p) during training so that nothing needs to change at inference.
- id: q5
  depth: intro
  topic: batch-normalisation
  prompt: What does batch normalisation do to a layer's inputs?
  options:
  - Standardises each feature over the mini-batch, then rescales it with learned parameters
  - Clips each value in the mini-batch to between 0 and 1, then centres it on zero
  - Removes the features with the lowest variance across the mini-batch, then standardises the rest
  - Normalises each example to unit length, ignoring all the other examples in the batch
  answer: Standardises each feature over the mini-batch, then rescales it with learned parameters
  explanation: Stable input distributions let you use higher learning rates. At inference it uses running averages
    from training, not the batch's statistics.
- id: q6
  depth: deep
  topic: skip-connections
  prompt: Why do skip connections make very deep networks trainable?
  options:
  - They halve the number of parameters, so the network fits in memory
  - They remove the need for activation functions between blocks
  - The gradient has an identity path back, and each block learns a residual
  - They make every layer the same width, which keeps gradients the same size
  answer: The gradient has an identity path back, and each block learns a residual
  explanation: With y = x + F(x), the gradient flows through the addition unchanged, so it reaches early layers.
    A block that has nothing to add can learn F = 0.
- id: q7
  depth: intro
  topic: adam-optimiser
  prompt: What does the Adam optimiser combine?
  options:
  - Weight decay and dropout, applied together to every weight
  - Momentum plus a per-parameter step size from squared gradients
  - Batch normalisation and gradient clipping, applied to every update
  - A line search over the step size and second derivatives of the loss
  answer: Momentum plus a per-parameter step size from squared gradients
  explanation: Adam keeps a running mean of gradients (momentum) and of squared gradients (as RMSprop does), with
    a bias correction for the first steps.
- id: w22
  depth: core
  topic: gradient-descent
  prompt: You minimise f(w) = w² by gradient descent from w = 3 with a learning rate of 0.1. What is w after one
    step?
  answer: '2.4'
  explanation: The gradient is 2w = 6. The update is w − rate × gradient = 3 − 0.1 × 6 = 2.4.
  lesson: data-science/02-deep-learning/notes/02-optimisation-and-regularisation
- id: w27
  depth: core
  topic: convolution
  prompt: A convolution with a 3 × 3 filter, stride 2 and padding 1 is applied to a 64 × 64 image. What is the width
    of the output?
  answer: '32'
  explanation: Output size = floor((n + 2p − f) / s) + 1 = floor((64 + 2 − 3) / 2) + 1 = 31 + 1 = 32.
  lesson: data-science/02-deep-learning/notes/04-convolutional-networks
- id: w28
  depth: core
  topic: parameter-count
  prompt: A fully connected network has 100 inputs, one hidden layer of 50 units and 10 outputs, with a bias on
    every unit. How many parameters does it have?
  answer: '5560'
  explanation: 'First layer: 100 × 50 weights + 50 biases = 5,050. Second layer: 50 × 10 weights + 10 biases = 510.
    Total 5,560.'
  lesson: data-science/02-deep-learning/notes/01-neural-networks-fundamentals
- id: w29
  depth: core
  topic: softmax
  prompt: A classifier outputs the logits 2, 1 and 0. What probability does softmax give the first class, to 3 decimal
    places?
  answer: '0.665'
  explanation: 'Softmax: e² / (e² + e¹ + e⁰) = 7.389 / (7.389 + 2.718 + 1) = 7.389 / 11.107 = 0.6652.'
  lesson: data-science/02-deep-learning/notes/01-neural-networks-fundamentals
- id: w30
  depth: core
  topic: cross-entropy
  prompt: A model gives the true class a probability of 0.25. What is the cross-entropy loss for that example, using
    the natural log, to 3 decimal places?
  answer: '1.386'
  explanation: The loss is −ln(probability of the true class) = −ln(0.25) = 1.3863. A probability of 1 would give
    a loss of 0.
  lesson: data-science/02-deep-learning/notes/01-neural-networks-fundamentals
- id: x6
  depth: deep
  topic: weight-decay
  prompt: With plain SGD, adding an L2 penalty to the loss and shrinking the weights directly at each step do the same
    thing. Why do they stop being the same inside Adam?
  options:
  - Adam ignores any term that is added to the loss, so the penalty never changes the update at all
  - Adam divides the penalty's gradient by its per-weight scale √s, so the shrink is no longer proportional to the weight
  - Momentum averages the penalty away after the first few steps, so it has no lasting effect on the weights
  - Under Adam an L2 penalty is applied only to the biases and never reaches the weights themselves
  answer: Adam divides the penalty's gradient by its per-weight scale √s, so the shrink is no longer proportional to the weight
  explanation: Adam rescales every gradient component by √s, and a penalty added to the loss is rescaled with it. AdamW
    applies the decay outside the gradient, after the Adam step, so each weight shrinks in proportion to its size
    again. A decay value that suits one does not carry over to the other; retune it when you switch.
  lesson: data-science/02-deep-learning/notes/02-optimisation-and-regularisation
---
