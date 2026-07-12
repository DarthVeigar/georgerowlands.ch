---
title: Recurrent Neural Networks
type: concept
created: 2026-07-08
updated: 2026-07-11
tags: [architecture, training]
status: draft
sources: ["src:8dd387a22b", "src:a9615966ac", "src:da59f9489c"]
---

# Recurrent Neural Networks

A recurrent neural network (RNN) is a neural network with a loop, built to process a sequence one element at a time while carrying information forward. A plain feed-forward network maps a single input to a single output and forgets everything between examples. That is a poor fit for data that arrives as an ordered stream, like the words of a sentence or the frames of a movie, where understanding the current element depends on what came before. An RNN adds a **hidden state** that persists across steps, so each step's computation can use a summary of the whole history that preceded it.

![A recurrent network reads input $x_t$, emits output $h_t$, and feeds state back to itself through a loop.|150](../../../assets/recurrent-neural-networks/rnn-rolled.png)

The loop is what makes the diagram look mysterious, but it is just a network that feeds part of its own output back as input at the next step. Reading a chunk of network $A$ that takes input $\mathbf{x}_t$ and produces $\mathbf{h}_t$, the loop passes information from one step to the next.

## Unrolling the loop

The clean way to see an RNN is to **unroll** it in time: make one copy of the module per time step and lay them in a row, each copy passing its hidden state to the next. The recurrent network is then just a very deep feed-forward network whose layers share the same weights.

![Unrolling the loop gives a chain of copies of the same module, one per time step, sharing weights.|540](../../../assets/recurrent-neural-networks/rnn-unrolled.png)

This chain form makes the affinity with sequences explicit: an RNN is the natural architecture for lists and sequences, and it has driven strong results in speech recognition, [[language-modeling]], translation, and image captioning. Because the same weights are reused at every step, the network handles sequences of any length with a fixed set of parameters.

## Recurrent is not recursive

A recurrent network shares one module along a time-ordered chain. A [[recursive-neural-networks|recursive neural network]] shares a composition module over a tree, combining child representations into phrase and sentence representations. A chain is a special tree, so the ideas are related, but the architectural biases differ: recurrence privileges sequence order, while recursion privileges an explicit hierarchy.

The simplest recurrent module combines the previous state and the current input through a single learned layer and a $\tanh$ nonlinearity.

![The repeating module of a vanilla RNN is a single $\tanh$ layer over the previous state and current input.|540](../../../assets/recurrent-neural-networks/simple-rnn-module.png)

Concretely, with input vector $\mathbf{x}_t$ and hidden state $\mathbf{h}_t$ at step $t$,

$$
\mathbf{h}_t = \tanh\!\big(\mathbf{W}_h \mathbf{h}_{t-1} + \mathbf{W}_x \mathbf{x}_t + \mathbf{b}\big),
$$

where $\mathbf{W}_h$ and $\mathbf{W}_x$ are the recurrent and input weight matrices, $\mathbf{b}$ is a bias, and $\mathbf{h}_0$ is a starting state (often zero). The same $\mathbf{h}_t$ serves as both the output at step $t$ and the state handed to step $t+1$. Training reuses one set of weights across all steps, so the gradient is summed over the whole chain, a procedure called **backpropagation through time**.

## Input and output shapes

An RNN does not commit to a single input-to-output shape. The same recurrent machinery covers several **topologies**, named by the input length $T_x$ and output length $T_y$:

- **One-to-one** ($T_x = T_y = 1$) is the degenerate case, an ordinary feed-forward network with no recurrence.

  ![One-to-one.|150](../../../assets/recurrent-neural-networks/type-one-to-one.png)

- **One-to-many** ($T_x = 1,\ T_y > 1$) turns a single input into a sequence of outputs, as in music generation.

  ![One-to-many.|200](../../../assets/recurrent-neural-networks/type-one-to-many.png)

- **Many-to-one** ($T_x > 1,\ T_y = 1$) collapses a sequence to one output, as in sentiment classification.

  ![Many-to-one.|200](../../../assets/recurrent-neural-networks/type-many-to-one.png)

- **Many-to-many, aligned** ($T_x = T_y$) emits one output per input step, as in named-entity recognition.

  ![Many-to-many, aligned.|230](../../../assets/recurrent-neural-networks/type-many-to-many-same.png)

- **Many-to-many, unaligned** ($T_x \neq T_y$) reads the whole input, then produces a differently-sized output. This is the encoder-decoder shape of machine translation, where the model becomes a [[language-modeling|conditional language model]] and, later, the [[transformer]].

  ![Many-to-many, unaligned.|260](../../../assets/recurrent-neural-networks/type-many-to-many-different.png)

## Bidirectional and deep RNNs

Two structural variants recur often. A **bidirectional RNN (BRNN)** runs two recurrences over the sequence, one left-to-right and one right-to-left, and joins their states at each position, so an output depends on both past and future context. This suits tasks where the whole sequence is available at once, like tagging or classification, but rules out streaming, since the backward pass needs the end of the sequence.

![A bidirectional RNN combines a forward and a backward pass at each position.|420](../../../assets/recurrent-neural-networks/bidirectional-rnn.png)

A **deep RNN (DRNN)** stacks several recurrent layers, feeding the hidden sequence of one layer in as the input sequence of the next. Depth lets the network build more abstract temporal features, at the usual cost of harder training.

![A deep RNN stacks recurrent layers, each feeding the next.|340](../../../assets/recurrent-neural-networks/deep-rnn.png)

## The problem of long-term dependencies

The appeal of an RNN is that the hidden state could, in principle, carry information across arbitrarily long gaps. Whether it does in practice depends on how far apart the relevant pieces sit.

When the gap is short, RNNs cope well. To predict the last word of "the clouds are in the *sky*," only nearby context is needed, and the state can carry it the short distance required.

![A short gap between context and prediction: nearby state suffices.|460](../../../assets/recurrent-neural-networks/rnn-short-term.png)

When the gap is long, they struggle. To predict "French" in "I grew up in France... I speak fluent *French*," the deciding clue ("France") may sit many steps back. As that distance grows, a vanilla RNN becomes unable to learn the connection.

![A long gap: the clue that determines the prediction sits many steps earlier, and the plain RNN cannot bridge it.|540](../../../assets/recurrent-neural-networks/rnn-long-term.png)

The obstruction is not representational. In theory an RNN can hold such a **long-term dependency**, and one could hand-pick weights that solve a toy version. The trouble is learning them by gradient descent, a difficulty studied by Hochreiter (1991) and Bengio et al. (1994).

:::info Why the gradient vanishes (or explodes)
Backpropagation through time sends the error at step $t$ back to an earlier step $k$ through a product of Jacobians, one factor per step crossed:

$$
\frac{\partial \mathbf{h}_t}{\partial \mathbf{h}_k} = \prod_{s=k+1}^{t} \frac{\partial \mathbf{h}_s}{\partial \mathbf{h}_{s-1}}.
$$

Each factor is roughly the recurrent matrix $\mathbf{W}_h$ times the derivative of $\tanh$. Multiplying a matrix by itself $t-k$ times drives it toward zero when its largest singular value is below $1$, and toward infinity when it is above $1$. So the signal reaching a distant step either **vanishes**, and the network cannot learn the far-back dependency, or **explodes**, and training destabilizes. Exploding gradients can be blunted by clipping, but vanishing gradients are the deeper problem, and they are what motivate a different recurrent module.
:::

The two halves of the problem call for different fixes. Exploding gradients have a cheap one, **gradient clipping**: whenever the gradient's norm exceeds a threshold, rescale it back down, so a single outsized update cannot destabilize training.

![Gradient clipping caps the update so it cannot overshoot the loss surface.|420](../../../assets/recurrent-neural-networks/gradient-clipping.png)

Clipping does nothing for vanishing gradients, though, which is the harder half and the one that motivates a redesigned recurrent module. The fix that made recurrent networks practical is [[long-short-term-memory]], which routes information along a lightly-modified memory path so gradients can flow across many steps without vanishing. A later and more radical answer removed recurrence altogether in favor of [[attention]], the mechanism at the heart of the [[transformer]].
