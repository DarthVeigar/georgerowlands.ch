---
title: Recurrent Neural Networks
type: concept
created: 2026-07-08
updated: 2026-07-25
tags: [architecture, training, theory]
status: mature
sources: ["src:8dd387a22b", "src:a9615966ac", "src:da59f9489c", "src:fb24d5bc9a", "src:6de8c81244", "src:eac7791ce4", "src:4ccd519d20"]
---

# Recurrent Neural Networks

A **recurrent neural network** (RNN) reads a **sequence** one element at a time while carrying information forward. Its defining feature is a recurrent connection: the hidden state produced at one step becomes an input to the next step, and the same computation repeats across the sequence. I  highly suggest reading Andrej Karpathy's [The Unreasonable Effectiveness of Recurrent Neural Networks](https://karpathy.github.io/2015/05/21/rnn-effectiveness/) who nicely shows how RNNs improve step by step at next-character prediction on text as data fed to the model increases.

A standard feed-forward layer has no persistent state from one sequence position to the next. That is a poor fit for words in a sentence or frames in a film, where interpreting the current element can depend on what came before. An RNN adds a **hidden state** $\mathbf{h}_t$, a fixed-size running summary of the prefix through step $t$.

At step $t$, a recurrent cell reads the current input $\mathbf{x}_t$ and the previous state $\mathbf{h}_{t-1}$, then produces the new state $\mathbf{h}_t$. A separate readout can map that state to a task output $\hat{\mathbf{y}}_t$:

$$
(\mathbf{x}_t,\ \mathbf{h}_{t-1}) \ \longmapsto\ \mathbf{h}_t
\ \longmapsto\ \hat{\mathbf{y}}_t.
$$

At the first step there is no previous state, so the model uses an **initial state** $\mathbf{h}_0$. Implementations often use zeros, but the state can instead be learned, supplied by an encoder, or carried from an earlier segment. The loop means only that $\mathbf{h}_t$ becomes the state input one step later.

![A recurrent network reads input $x_t$, produces hidden state $h_t$, and feeds the state back through a loop.|150](../../../../assets/recurrent-neural-networks/rnn-rolled.png)

## Unrolling the loop

The loop is compact but hides the order of operations. **Unrolling** it in time replaces the cycle with one drawn copy of the cell per step, each passing its hidden state to the next.

![Unrolling the loop gives a chain of copies of the same module, one per time step, sharing weights.|540](../../../../assets/recurrent-neural-networks/rnn-unrolled.png)

The copies represent repeated applications of one cell, not different learned layers. They share all parameters. The resulting computation graph is a feed-forward chain whose depth through time equals the sequence length. This view will later make [[backpropagation|backpropagation through time]] ordinary backpropagation on a tied-weight graph.

## The recurrent step

Now zoom into one copy of the cell. A **vanilla RNN cell** combines the previous state and current input through one affine transformation and a $\tanh$ nonlinearity.

![The repeating module of a vanilla RNN is a single $\tanh$ layer over the previous state and current input.|540](../../../../assets/recurrent-neural-networks/simple-rnn-module.png)

With input $\mathbf{x}_t$ and previous hidden state $\mathbf{h}_{t-1}$ at step $t$,

$$
\mathbf{h}_t = \tanh\!\big(\mathbf{W}_h \mathbf{h}_{t-1} + \mathbf{W}_x \mathbf{x}_t + \mathbf{b}\big),
$$

where $\mathbf{W}_h$ is the recurrent weight matrix from state to state, $\mathbf{W}_x$ is the input weight matrix, and $\mathbf{b}$ is a bias. The hidden state $\mathbf{h}_t$ is the cell's recurrent output and the state passed forward. When the task needs an observable prediction, a readout such as $\hat{\mathbf{y}}_t = \mathbf{W}_y\mathbf{h}_t + \mathbf{b}_y$ maps it to output logits, for example over the next token in [[language-modeling]].

The repeated use of $\mathbf{W}_h$ is what links the sequence steps. It also governs how the network trains ([backpropagation through time](#backpropagation-through-time)) and why gradients can vanish or explode ([vanishing and exploding gradients](#vanishing-and-exploding-gradients)).

## Why carry a state

Reusing one cell gives an RNN two useful scaling properties.

- **Parameter count is independent of sequence length.** A sentence of 5 words and a document of 5,000 use the same $\mathbf{W}_h$, $\mathbf{W}_x$, and $\mathbf{b}$. By contrast, a naive fully connected model over a fixed window needs a wider input and more weights to see more positions. For vocabulary $\Sigma$, an [[n-gram-models|$n$-gram model]] also needs on the order of $\lvert\Sigma\rvert^{\,n}$ entries to condition on the previous $n-1$ tokens. An RNN retains a fixed-size hidden state instead of an explicit table of histories, giving the latent-state approximation $p(y_t \mid \mathbf{y}_{<t}) \approx p(y_t \mid \mathbf{h}_{t-1})$.
- **Streaming inference uses constant working memory.** Beyond its fixed weights, a causal, unidirectional RNN needs to keep only $\mathbf{h}_t$ while processing the next element, provided earlier outputs need not be stored. Its working memory and per-step work are therefore constant with respect to the processed prefix length.

These scaling benefits apply at inference. Training does not get them for free. Full backpropagation must retain intermediate activations across the unrolled chain, and the dependence of $\mathbf{h}_t$ on $\mathbf{h}_{t-1}$ prevents parallel evaluation across time. Compared with a [[transformer]], an RNN trades highly parallel sequence processing for a constant-size recurrent state. A Transformer readout over a growing causal context has per-step cost that grows with context length, in both compute and [[kv-cache|memory]], while an RNN compresses the past into one vector of fixed dimension. That compression creates an information bottleneck.

## Topologies

An RNN does not commit to a single input-to-output shape. The same recurrent machinery covers several **topologies**, named by the input length $T_x$ and output length $T_y$.

![The five RNN topologies as unrolled schematics: input vectors in red, hidden state in green, output vectors in blue. From left to right: one-to-one, one-to-many, many-to-one, and the two many-to-many shapes (unaligned sequence-to-sequence, and aligned one-output-per-step).|720](../../../../assets/recurrent-neural-networks/rnn-topologies-karpathy.jpeg)

- **One-to-one** ($T_x = T_y = 1$) is a reference case rather than a recurrent sequence model: one input produces one output.
- **One-to-many** ($T_x = 1,\ T_y > 1$) conditions a generated sequence on one input, as in image captioning or conditional music generation. Later steps may consume the previous output as well as the hidden state.
- **Many-to-one** ($T_x > 1,\ T_y = 1$) collapses a sequence to one output, as in sentiment classification.
- **Many-to-many, aligned** ($T_x = T_y$) emits one output per input step, as in named-entity recognition.
- **Many-to-many, unaligned** ($T_x \neq T_y$) maps an input sequence to an output sequence of a different, *unfixed* length. The classic machine-translation design uses an encoder RNN to read the input and a decoder RNN as a conditional language model. The output length is not fixed in advance, nor padded to match the input: the decoder generates one token at a time and stops when it emits the end-of-sequence symbol $\mathrm{EOS}$, so $T_y$ is simply however many tokens it produced before that. The Transformer later adopted the same encoder-decoder topology without recurrent cells.

## Sequential processing without obvious sequences

Sequences as inputs or outputs might sound like a niche requirement, but the recurrent formalism is useful even when the input and output are **fixed-size** vectors. The trick is to process a fixed object over several steps: let the network take a sequence of glimpses or actions, carrying state between them, so the recurrence adds an internal time axis the data itself does not have.

Two examples from DeepMind make the point. A recurrent attention policy can learn to steer a small glimpse window around a static image, reading house numbers left to right one digit at a time ([Ba et al.](https://arxiv.org/abs/1412.7755)). And a recurrent network can generate an image by sequentially adding to a canvas, refining it over many steps rather than emitting all pixels at once ([Gregor et al.](https://arxiv.org/abs/1502.04623), the DRAW model).

![The DRAW model generating house-number images: a recurrent network paints a blank canvas over many steps, sequentially refining fixed-size outputs it was never given as a sequence.|240](../../../../assets/recurrent-neural-networks/draw-house-numbers.gif)

## Bidirectional and deep RNNs

Two common variants change either the direction of context or the depth of the recurrent computation.

### Bidirectional

A plain RNN reads left to right, so $\mathbf{h}_t$ knows the past but not the future. A **bidirectional RNN** runs two independent recurrences with their own weights, one forward and one backward, and joins them at each position. With activation function $\phi$,

$$
\begin{aligned}
\overrightarrow{\mathbf{h}}_t &= \phi\big(\mathbf{W}_x^{(f)}\mathbf{x}_t + \mathbf{W}_h^{(f)}\overrightarrow{\mathbf{h}}_{t-1} + \mathbf{b}^{(f)}\big), \\
\overleftarrow{\mathbf{h}}_t &= \phi\big(\mathbf{W}_x^{(b)}\mathbf{x}_t + \mathbf{W}_h^{(b)}\overleftarrow{\mathbf{h}}_{t+1} + \mathbf{b}^{(b)}\big).
\end{aligned}
$$

Note the backward recurrence reads $\overleftarrow{\mathbf{h}}_{t+1}$, its own next-step state. If each direction has width $h$, the two are **concatenated** into $\mathbf{h}_t = [\overrightarrow{\mathbf{h}}_t;\ \overleftarrow{\mathbf{h}}_t] \in \mathbb{R}^{2h}$. For output width $q$, the readout is $\hat{\mathbf{y}}_t = \mathbf{W}_y\mathbf{h}_t + \mathbf{b}_y$ with $\mathbf{W}_y \in \mathbb{R}^{q\times 2h}$. The two directions can differ in width, although implementations usually make them equal.

![A bidirectional RNN runs forward and backward hidden-state chains, concatenating the two states into one representation at each position.|640](../../../../assets/recurrent-neural-networks/bidirectional-rnn.svg)

Concatenation is the standard join, and it is why the output dimension doubles. It is not the only option: summing, averaging, or elementwise-multiplying the two states also combines them and keeps the width at $h$ instead of $2h$, but concatenation is the common default because it discards nothing. The catch is that $\overleftarrow{\mathbf{h}}_t$ needs the end of the sequence. A bidirectional RNN therefore cannot produce full-context representations in a one-pass stream. It is well suited to encoding a complete sequence for tagging or classification, including the kind of bidirectional context later used by [[bert|BERT]]. It is not a valid autoregressive decoder because a next-token prediction may not depend on future tokens.

### Deep (stacked)

A **deep RNN** stacks several recurrent layers, feeding the hidden sequence of one layer in as the input sequence of the next. "Deep RNN" and "stacked RNN" are the same thing. For an $L$-layer model, write $\mathbf{h}_t^{(l)}$ for the state of layer $l$ and set $\mathbf{h}_t^{(0)} = \mathbf{x}_t$:

$$
\mathbf{h}_t^{(l)} = \phi\big(\mathbf{W}_x^{(l)}\mathbf{h}_t^{(l-1)} + \mathbf{W}_h^{(l)}\mathbf{h}_{t-1}^{(l)} + \mathbf{b}^{(l)}\big),
\qquad l = 1, \ldots, L,
$$

with the readout taken from the top layer only, $\hat{\mathbf{y}}_t = \mathbf{W}_y\mathbf{h}_t^{(L)} + \mathbf{b}_y$. Each layer has its own recurrent and input weights. Two indices are now in play and it helps to keep them apart: $t$ runs *along the sequence* (the recurrence, $\mathbf{h}_{t-1}^{(l)}$), and $l$ runs *up the stack* (the depth, $\mathbf{h}_t^{(l-1)}$).

Even a single-layer RNN is already deep through time: an input at step $1$ passes through $T$ applications of the recurrent cell before it can affect the output at step $T$. A stacked RNN adds depth in a second direction, up the stack at each step. This can build richer same-step representations, but it also lengthens optimization paths and increases computation.

![A three-layer stacked RNN unrolled through four time steps, with recurrence across time and representations flowing up the layers.|640](../../../../assets/recurrent-neural-networks/stacked-rnn.svg)

## Backpropagation through time

Training uses the unrolled graph shown earlier. Applying backpropagation to that graph is called **backpropagation through time** (BPTT) ([Werbos 1990](https://ieeexplore.ieee.org/document/58337)). It is ordinary backpropagation, with one twist: because the same weights $\mathbf{W}_h$, $\mathbf{W}_x$, $\mathbf{b}$ are reused at every step, the gradient with respect to each is the **sum** of the contributions from all of its uses.

Take the vanilla cell and name the **preactivation** $\mathbf{a}_t$, the value just before the nonlinearity, so that every derivative below can be read straight off:

$$
\mathbf{a}_t = \mathbf{W}_h\mathbf{h}_{t-1} + \mathbf{W}_x\mathbf{x}_t + \mathbf{b},
\qquad
\mathbf{h}_t = \tanh(\mathbf{a}_t),
\qquad
\hat{\mathbf{y}}_t = \mathbf{W}_y\mathbf{h}_t + \mathbf{b}_y,
$$

with total loss $L = \sum_{t=1}^{T} L_t(\hat{\mathbf{y}}_t, y_t)$. We want $\partial L/\partial \mathbf{W}_h$. The route: build the two Jacobians the chain rule needs, use them to get the gradient at each hidden state, unroll that back through time, then turn it into the weight gradient.

**The two Jacobians.** Each is just the derivative of an affine map or of an elementwise function, written out once so the compact forms later are unambiguous.

The **readout** $\hat{\mathbf{y}}_t = \mathbf{W}_y\mathbf{h}_t + \mathbf{b}_y$ in components is $\hat{y}_{t,i} = \sum_j (W_y)_{ij}\,h_{t,j} + b_{y,i}$. Differentiating one output entry by one hidden entry leaves a single surviving term, and stacking the results over $i,j$ is just the matrix back again:

$$
\frac{\partial \hat{y}_{t,i}}{\partial h_{t,j}} = (W_y)_{ij}
\qquad\Longrightarrow\qquad
\frac{\partial \hat{\mathbf{y}}_t}{\partial \mathbf{h}_t} = \mathbf{W}_y .
$$

The Jacobian of an affine map $\mathbf{h}\mapsto\mathbf{W}\mathbf{h}+\mathbf{b}$ is simply its matrix $\mathbf{W}$. The identical fact gives $\partial \mathbf{a}_t/\partial \mathbf{h}_{t-1} = \mathbf{W}_h$.

The **one recurrent step** $\partial \mathbf{h}_t/\partial \mathbf{h}_{t-1}$ is a composition, because $\mathbf{h}_{t-1}$ reaches $\mathbf{h}_t$ only through $\mathbf{a}_t$. The chain rule multiplies the two Jacobians in that path:

$$
\mathbf{J}_t \;\coloneqq\; \frac{\partial \mathbf{h}_t}{\partial \mathbf{h}_{t-1}}
= \frac{\partial \mathbf{h}_t}{\partial \mathbf{a}_t}\,\frac{\partial \mathbf{a}_t}{\partial \mathbf{h}_{t-1}}
= \operatorname{diag}\!\big(\tanh'(\mathbf{a}_t)\big)\,\mathbf{W}_h .
$$

The first factor is diagonal because $\tanh$ acts **entrywise**: $h_{t,i}=\tanh(a_{t,i})$ depends only on $a_{t,i}$, so $\partial h_{t,i}/\partial a_{t,j}$ vanishes unless $i=j$, leaving the slopes $\tanh'(a_{t,i})$ on the diagonal. The second factor is $\mathbf{W}_h$, the affine Jacobian from just above. Read right to left, $\mathbf{J}_t$ says: perturb $\mathbf{h}_{t-1}$, let $\mathbf{W}_h$ carry the perturbation into preactivation space, then scale each coordinate by its own $\tanh$ slope. This single-step matrix is the object whose repeated product decides everything.

**Gradient at a hidden state.** Write $\boldsymbol{\delta}_t \coloneqq \partial L/\partial \mathbf{h}_t$. State $\mathbf{h}_t$ feeds exactly two things: its own readout $\hat{\mathbf{y}}_t$, and the next state $\mathbf{h}_{t+1}$ (through $\mathbf{a}_{t+1}$). The multivariable chain rule adds those two paths, each downstream gradient pulled back by the transpose of the Jacobian along it:

$$
\begin{aligned}
\boldsymbol{\delta}_t
&= \Big(\frac{\partial \hat{\mathbf{y}}_t}{\partial \mathbf{h}_t}\Big)^{\!\top}\frac{\partial L}{\partial \hat{\mathbf{y}}_t}
 \;+\; \Big(\frac{\partial \mathbf{h}_{t+1}}{\partial \mathbf{h}_t}\Big)^{\!\top}\frac{\partial L}{\partial \mathbf{h}_{t+1}} \\
&= \underbrace{\mathbf{W}_y^\top\,\mathbf{g}_t}_{\text{local error at } t}
 \;+\; \underbrace{\mathbf{J}_{t+1}^\top\,\boldsymbol{\delta}_{t+1}}_{\text{pulled back from } t+1} ,
\end{aligned}
$$

substituting the two Jacobians just derived and writing $\mathbf{g}_t \coloneqq \partial L/\partial \hat{\mathbf{y}}_t = \partial L_t/\partial \hat{\mathbf{y}}_t$ for the local output error (only the step-$t$ loss sees $\hat{\mathbf{y}}_t$). The transposes are what turn a *forward* Jacobian, which maps input perturbations to output perturbations, into the *backward* map that a gradient needs.

**Unrolling.** The recurrence is seeded at the end with $\boldsymbol{\delta}_{T+1}=\mathbf{0}$ and run backward. Substituting it into itself, step by step, makes the Jacobian product appear:

$$
\begin{aligned}
\boldsymbol{\delta}_t
&= \mathbf{W}_y^\top\mathbf{g}_t + \mathbf{J}_{t+1}^\top\,\boldsymbol{\delta}_{t+1} \\
&= \mathbf{W}_y^\top\mathbf{g}_t + \mathbf{J}_{t+1}^\top\big(\mathbf{W}_y^\top\mathbf{g}_{t+1} + \mathbf{J}_{t+2}^\top\,\boldsymbol{\delta}_{t+2}\big) \\
&= \mathbf{W}_y^\top\mathbf{g}_t + \mathbf{J}_{t+1}^\top\mathbf{W}_y^\top\mathbf{g}_{t+1} + \mathbf{J}_{t+1}^\top\mathbf{J}_{t+2}^\top\big(\mathbf{W}_y^\top\mathbf{g}_{t+2} + \cdots\big) \\
&= \sum_{i=t}^{T}
\underbrace{\big(\mathbf{J}_{t+1}^\top\mathbf{J}_{t+2}^\top\cdots\mathbf{J}_i^\top\big)}_{i-t \text{ Jacobians}}\,
\mathbf{W}_y^\top\mathbf{g}_i .
\end{aligned}
$$

Every later output error $\mathbf{g}_i$ is dragged back to step $t$ through the $i-t$ one-step Jacobians between them (the $i=t$ term has an empty product, the identity). That product $\mathbf{J}_{t+1}^\top\cdots\mathbf{J}_i^\top$ is the crux: its size is what decides whether a distant error still registers at $\mathbf{h}_t$.

**From states to the weights.** One layer remains. Since $\mathbf{h}_t = \tanh(\mathbf{a}_t)$ entrywise, the gradient at the preactivation is the $\tanh$ slope times $\boldsymbol{\delta}_t$:

$$
\boldsymbol{\gamma}_t \;\coloneqq\; \frac{\partial L}{\partial \mathbf{a}_t}
= \tanh'(\mathbf{a}_t)\odot\boldsymbol{\delta}_t .
$$

And $\mathbf{a}_t = \mathbf{W}_h\mathbf{h}_{t-1} + \cdots$ is affine in $\mathbf{W}_h$, so the contribution of step $t$ to the weight gradient is the outer product $\boldsymbol{\gamma}_t\mathbf{h}_{t-1}^\top$. Summing the shared weight's contribution over every step:

$$
\frac{\partial L}{\partial \mathbf{W}_h} = \sum_{t=1}^{T}\boldsymbol{\gamma}_t\,\mathbf{h}_{t-1}^\top,
\qquad
\frac{\partial L}{\partial \mathbf{W}_x} = \sum_{t=1}^{T}\boldsymbol{\gamma}_t\,\mathbf{x}_t^\top,
\qquad
\frac{\partial L}{\partial \mathbf{b}} = \sum_{t=1}^{T}\boldsymbol{\gamma}_t .
$$

That sum over $t$ is the tied-weights rule made concrete: one matrix, used $T$ times, collects one outer-product contribution from each use.

:::note The linear case makes the Jacobian product a matrix power
Drop the nonlinearity and biases, so $\mathbf{h}_t = \mathbf{W}_h\mathbf{h}_{t-1} + \mathbf{W}_x\mathbf{x}_t$ and $\tanh' = 1$. Every diagonal factor becomes the identity, so each one-step Jacobian is the *same* matrix, $\mathbf{J}_t = \mathbf{W}_h$, and $\boldsymbol{\gamma}_t = \boldsymbol{\delta}_t$. The product of $i-t$ Jacobians collapses to a power:

$$
\boldsymbol{\delta}_t
= \sum_{i=t}^{T}\big(\mathbf{W}_h^\top\big)^{i-t}\mathbf{W}_y^\top\mathbf{g}_i,
\qquad
\frac{\partial L}{\partial \mathbf{W}_h} = \sum_{t=1}^{T}\boldsymbol{\delta}_t\,\mathbf{h}_{t-1}^\top .
$$

The exponent $i-t$ is exactly the number of recurrent steps between the loss at $i$ and the state at $t$. Whether $\big(\mathbf{W}_h^\top\big)^{i-t}$ shrinks or grows with that distance is the vanishing/exploding gradient problem in its purest form. The nonlinear case only swaps the fixed matrix for a product of state-dependent ones.
:::

## Vanishing and exploding gradients

The appeal of an RNN is that the hidden state could in principle carry information across arbitrary gaps. Whether it does depends on the distance.

When the gap is short, RNNs cope. To finish *"the clouds are in the ___,"* the word *sky* is pinned down by *clouds* only three words back, and the state carries it that short distance.

![A short gap between context and prediction: nearby state suffices.|460](../../../../assets/recurrent-neural-networks/rnn-short-term.png)

When the gap is long, vanilla RNNs often struggle. To fill *"I grew up in France, and although I have lived abroad for most of my life since, I still speak fluent ___,"* the clue *France* sits dozens of words before the target *French*, so training must assign credit across a long recurrent path.

![A long gap: the clue that determines the prediction sits many steps earlier, making credit assignment difficult for a plain RNN.|540](../../../../assets/recurrent-neural-networks/rnn-long-term.png)

A fixed-size state can itself be a representational bottleneck. But even when an RNN *can* represent a particular **long-term dependency**, learning it by gradient descent presents a second obstacle, identified by [Hochreiter (1991)](https://people.idsia.ch/~juergen/SeppHochreiter1991ThesisAdvisorSchmidhuber.pdf) and [Bengio et al. (1994)](https://www.iro.umontreal.ca/~lisa/pointeurs/ieeetrnn94.pdf), and it comes straight from the Jacobian product that BPTT exposed.

That same Jacobian product, read in the forward direction, is the sensitivity of a later state to an earlier one: one factor $\mathbf{J}_s = \operatorname{diag}(\tanh'(\mathbf{a}_s))\,\mathbf{W}_h$ per step crossed,

$$
\frac{\partial \mathbf{h}_t}{\partial \mathbf{h}_k}
= \mathbf{J}_t\mathbf{J}_{t-1}\cdots\mathbf{J}_{k+1}.
$$

How large can a product of matrices be? The spectral norm is **submultiplicative**, $\lVert\mathbf{A}\mathbf{B}\rVert_2\le\lVert\mathbf{A}\rVert_2\lVert\mathbf{B}\rVert_2$, and applying that across the chain turns the matrix product into a product of scalars:

$$
\left\lVert
\frac{\partial \mathbf{h}_t}{\partial \mathbf{h}_k}
\right\rVert_2
\leq
\prod_{s=k+1}^{t}\lVert\mathbf{J}_s\rVert_2 .
$$

A product of $t-k$ scalars either collapses or blows up with the distance $t-k$. If every step contracts, $\lVert\mathbf{J}_s\rVert_2 \le \rho < 1$, the bound is at most $\rho^{\,t-k}$ and the gradient **vanishes**. If instead the propagated direction is repeatedly stretched, the product can **explode**. The diagonal $\tanh'$ factor changes from step to step, so a nonlinear RNN does not literally raise one fixed matrix to a power, but the bound already shows the exponential dependence on distance. In the linear case $\mathbf{J}_s = \mathbf{W}_h$ at every step, so the bound is exactly a power of $\lVert\mathbf{W}_h\rVert_2$. The clearest scalar version drops the input and nonlinearity, $h_t = w\,h_{t-1}$, giving $\partial h_t/\partial h_k = w^{\,t-k}$:

:::example A factor per step, over 50 steps
$$
\begin{array}{lll}
w = 0.5: & 0.5^{50} \approx 9\times 10^{-16} & \text{(vanished)} \\
w = 0.9: & 0.9^{50} \approx 5\times 10^{-3} & \text{(fading)} \\
w = 1.1: & 1.1^{50} \approx 1.2\times 10^{2} & \text{(growing)} \\
w = 1.5: & 1.5^{50} \approx 6\times 10^{8} & \text{(exploded)}
\end{array}
$$

A multiplier only a little off $1$ has an exponential effect over distance. For a matrix Jacobian, the largest singular value gives the maximum one-step amplification, while the alignment of expanding and contracting directions across steps determines the accumulated product.
:::

The figure below follows the gradient across 60 backward steps for tanh and sigmoid RNNs at two recurrent scales. All four curves decay, but sigmoid collapses much faster because its derivative is at most 0.25, while the tanh derivative can reach 1 near zero.

![Gradient norm as BPTT moves 60 steps away from the final time step. Here ρ is the spectral radius of the recurrent weight matrix, the largest absolute eigenvalue. It summarizes how strongly the recurrent transformation tends to expand or contract signals: smaller ρ produces faster decay, while sigmoid adds stronger derivative damping than tanh.|720](../../../../assets/recurrent-neural-networks/gradient-through-time.png)

The plot labels its controlled recurrent scale by the **spectral radius** $\rho$, the largest absolute eigenvalue of $\mathbf{W}_h$. This is not generally the spectral norm used in the bound above. The spectral norm is the largest singular value, and it can exceed $\rho$ for a non-normal matrix, allowing transient amplification even when every eigenvalue lies inside the unit circle. The synthetic plot isolates how recurrent scale and activation derivatives compound. It does not claim that $\rho$ alone predicts the gradient of an arbitrary trained RNN.

An RNN reuses $\mathbf{W}_h$ at every step even though the activation derivative changes with the state. Repeating this shared factor can reinforce consistent contraction or expansion across a long path. This is the time-axis instance of the broader [[vanishing-gradients]] problem across deep computation graphs.

No single technique solves both pathologies at once. The three standard responses each target a different failure: clipping tames explosion, gated cells mitigate vanishing by adding a protected route, and truncation bounds how many Jacobians a backward path can accumulate.

**Control explosions with gradient clipping.** Global-norm **gradient clipping** rescales the full parameter-gradient vector $\mathbf{v}$ whenever its norm exceeds a threshold $\theta > 0$:

$$
\mathbf{v}
\leftarrow
\mathbf{v}\min\!\left(1,\frac{\theta}{\lVert\mathbf{v}\rVert_2}\right).
$$

This preserves the gradient direction and is inactive below the threshold. Clipping addresses **only** explosion: it caps a gradient that has grown too large, but a *vanished* gradient is already near zero, and rescaling a near-zero vector recovers nothing. It also does not remove the recurrent dynamics that produced the large gradient in the first place, and the threshold remains a hyperparameter.

The synthetic two-parameter example below isolates that effect from any particular neural architecture. Both runs start at the same point, use the same learning rate, and continue for 30 updates. The unclipped run repeatedly overshoots the minimum with growing oscillations and diverges. Clipping bounds the large outer updates, allowing the trajectory to reach the flatter region near the minimum and converge. It would not rescue a learning rate that was unstable even in that local region.

![Global-norm gradient clipping on a synthetic two-parameter loss over 30 updates. The unclipped path oscillates outward while the clipped path converges. On the logarithmic lower axis, the unclipped norm grows in orange, while the clipped run's raw norm is blue and its applied norm is green. When the raw norm exceeds the threshold θ = 4, the applied norm is capped at θ. Below θ, the blue and green curves overlap because clipping is inactive.|720](../../../../assets/recurrent-neural-networks/gradient-clipping.png)

**Protect useful paths with gated cells.** This one attacks **vanishing**, which clipping cannot touch, at its source: the shrinking factor in the Jacobian product. [[long-short-term-memory|Long short-term memory]] (LSTM) adds an additive cell-state path and gates that learn when to retain, write, or expose information. Where a vanilla cell multiplies by $\operatorname{diag}(\tanh'(\mathbf{a}_s))\mathbf{W}_h$ each step, a forget gate near $1$ keeps the direct cell-state factor near $1$, so that route decays much more slowly and a signal can survive many steps. This improves long-range learning, though it does not guarantee indefinite memory. [[attention|Attention]] takes a different route, connecting positions directly instead of forcing every interaction through the recurrent chain, so no long recurrent product is formed between the connected positions.

**Limit the gradient horizon with truncated BPTT.** **Truncated backpropagation through time** (TBPTT) processes a long stream in chunks and detaches the computation graph at chunk boundaries. The numerical hidden state still passes into the next chunk, but gradients travel back at most $\tau$ steps. Capping the number of Jacobians in any backward path at $\tau$ bounds the product's length, which limits explosion and cuts computation and activation memory.

It is a stabilizer, not a cure. Within the $\tau$-step window a signal can still vanish, and beyond the boundary the gradient is not merely small but set to zero, so the loss cannot assign credit across a detached boundary at all. The result is biased toward short dependencies, even though the forward state can still carry older information.

## Recurrent language models

Everything above treats the RNN as a generic sequence encoder. Its original and still-defining use is as a **language model**, where the hidden state is the context encoding in the [[language-modeling|representation-based]] framework and a softmax readout turns each state into a next-symbol distribution. This is also why the architecture matters formally: an RNN conditions on unbounded history, so it reaches past the fixed context of an [[n-gram-models|$n$-gram]] and the finite memory of a [[finite-automata|finite-state]] machine. How far past turns out to depend entirely on the arithmetic it runs in, which is the subject of [[rnn-expressiveness]].

### From symbols to a context vector

Feeding a string into an RNN starts by turning each symbol into a vector. The two standard choices are the one-hot encoding (a sparse $|\Sigma|$-vector with a single $1$ at the symbol's index) and a **learned embedding**, where a symbol $y$ maps to the column $\mathbf{e}(y) = \mathbf{V}_{:,y}$ of an embedding matrix $\mathbf{V} \in \mathbb{R}^{D \times |\Sigma|}$. The embedding is a lookup, and its columns are trained end to end or initialised from [[word2vec]] or [[glove|GloVe]] (see [[representation-learning]]).

Turning the *whole prefix* $\mathbf{y}_{<t}$ into one context vector is the real question, and the naive options fail instructively.

- **Aggregate the symbol vectors.** Summing or averaging the embeddings gives a fixed-size vector but is order-blind: "dog bites man" and "man bites dog" collapse to the same bag, discarding the word order that carries the meaning.
- **Concatenate a fixed window.** Concatenating the last $n-1$ embeddings keeps order but fixes the context length in advance. That is exactly the [[n-gram-models|$n$-gram]] assumption, giving the **neural $n$-gram** of Bengio et al., a fixed-context feed-forward model (cf. [[classical-language-models|its finite-state reading]]).
- **Fold the prefix recursively.** The RNN keeps neither a bag nor a window. Its dynamics map builds $\mathbf{h}_t = f(\mathbf{h}_{t-1}, y_t)$, so $\mathbf{h}_{t-1}$ is a fixed-size summary of the *entire* prefix, $\mathbf{h}_{t-1} = \mathrm{enc}(\mathbf{y}_{<t})$, with no bound on how far back it may look.

### The sequence-model readout

Dropping that context encoding into the [[language-modeling|represent-compare-project]] recipe gives the RNN **sequence model**: score each vocabulary symbol by its compatibility with the state, then project onto the simplex with a softmax,

$$
p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t}) = \mathrm{softmax}\!\big(\mathbf{W}_u\,\mathbf{h}_{t-1}\big)_{y_t},
$$

with $\mathbf{W}_u \in \mathbb{R}^{\lvert\overline{\Sigma}\rvert \times D}$ the **unembedding** matrix, one row per symbol of $\Sigma \cup \{\mathrm{EOS}\}$. (Sources for this material write $\mathbf{E}$ here and call it the output symbol representation matrix. That letter is the *input* embedding throughout this vault, and the two coincide only under weight tying, so it is translated on import. See [[style-guide]].) This is a [[language-modeling|locally normalized]] model: a whole string's probability is the product of these conditionals together with the $p_{\mathrm{SM}}(\mathrm{EOS} \mid \mathbf{y})$ stopping factor.

Two classic parameterisations of the dynamics map differ only in what is fed back. The **Elman** network is the vanilla cell [above](#the-recurrent-step), $\mathbf{h}_t = \phi(\mathbf{W}_h\mathbf{h}_{t-1} + \mathbf{W}_x\mathbf{e}(y_t) + \mathbf{b})$, recurring on the hidden state (its recurrence and input matrices $\mathbf{W}_h, \mathbf{W}_x$ are also written $\mathbf{U}, \mathbf{V}$). The **Jordan** network feeds back the previous *output* (the readout) instead of the hidden state. For language modelling the two behave almost identically, and "vanilla RNN" normally means the Elman form.

:::example Counting an Elman RNN language model's parameters
Take a hidden width $D$, a symbol representation function $\mathbf{e}': \Sigma \to \mathbb{R}^{R}$, and the alphabet $\overline{\Sigma} = \Sigma \cup \{\mathrm{EOS}\}$. Every learnable matrix in the model:

| Parameter | Shape | Count |
| --- | --- | --- |
| $\mathbf{U}$, recurrence | $D \times D$ | $D^2$ |
| $\mathbf{V}$, input projection | $D \times R$ | $DR$ |
| $\mathbf{b}$, bias | $D$ | $D$ |
| $\mathbf{W}_u$, unembedding | $\lvert\overline{\Sigma}\rvert \times D$ | $\lvert\overline{\Sigma}\rvert D$ |

giving $D^2 + DR + D + \lvert\overline{\Sigma}\rvert D$ in total. With **one-hot** symbol representations, $R = \lvert\overline{\Sigma}\rvert$ and the input projection $\mathbf{V}$ becomes a lookup table of the same shape as $\mathbf{W}_u$, so the count collapses to

$$
D^2 + 2\lvert\overline{\Sigma}\rvert D + D .
$$

Two judgement calls hide in that table. The unembedding $\mathbf{W}_u$ **is** part of the language model and must be counted, since without it the network produces a state and no distribution; it is a separate matrix from $\mathbf{V}$ unless the two are deliberately [[word-embeddings|tied]]. And $\mathbf{h}_0$ is conventionally left out as an initialization rather than a parameter, though nothing stops it being learned, in which case add $D$.

The shape of the answer is the useful part. Only $D^2$ is quadratic in the width, while **both** $\lvert\overline{\Sigma}\rvert D$ terms are linear in a vocabulary of tens of thousands. For realistic sizes the embedding and unembedding tables, not the recurrence, hold most of the parameters, which is why weight tying and factorized softmaxes were early targets for shrinking these models.
:::

### Tightness of a recurrent language model

Because the readout is a softmax, an RNN language model is locally normalized, so it inherits the [[language-modeling#tightness|tightness]] question: does generation halt with probability one, or does mass leak to infinite sequences? The general representation-based condition, a divergent $\sum_t p_{\mathrm{SM}}(\mathrm{EOS} \mid \mathbf{y}_{<t})$, specialises cleanly to the norm of the hidden state.

:::note When a recurrent language model is tight
An RNN language model is tight if

$$
s\,\lVert\mathbf{h}_t\rVert_2 \le \log t \quad \text{for all } t, \qquad s \coloneqq \max_{y}\lVert \mathbf{e}(y) - \mathbf{e}(\mathrm{EOS})\rVert_2,
$$

where $s$ is the largest distance from any symbol embedding to the $\mathrm{EOS}$ embedding. The intuition: the stop probability is bounded below, $p(\mathrm{EOS} \mid \mathbf{y}_{<t}) \ge \tfrac{1}{1 + |\Sigma|\exp(s\lVert\mathbf{h}_t\rVert_2)}$, so a state norm that grows no faster than $\log t$ keeps these bounds large enough to sum to $\infty$, and the divergent-series condition then forces termination.

A **bounded** dynamics map is the easy sufficient case. If $\lVert\mathbf{h}_t\rVert_2$ is capped, the left side is constant and the condition holds for free, so every RNN with a **bounded activation** ($\sigma$ or $\tanh$) is tight. This is sufficient but not necessary, and strictly stronger than the $\log t$ bound needs, which is why an unbounded activation does not automatically break tightness.
:::

An unbounded activation *can* leak. Over the one-symbol alphabet $\Sigma = \{a\}$, the ReLU cell $\mathbf{h}_t = \mathbf{h}_{t-1} + 1$ has state norm $\lVert\mathbf{h}_t\rVert = t$, growing linearly and far past $\log t$. With the output matrix set so the $\mathrm{EOS}$ logit *falls* with $t$, the stop probability $p(\mathrm{EOS} \mid \mathbf{y}_{<t}) = \tfrac{1}{1 + \exp(2(t-1))}$ decays geometrically, and the finite strings hold less than $0.15$ of the mass, $\sum_n p_{\mathrm{LN}}(a^n) < 0.15$, with the rest leaking to the single infinite string $aaa\cdots$. Flipping the two output rows makes $\mathrm{EOS}$ *not* decay and the same unbounded RNN becomes tight, so non-tightness is a property of the parameters, not of ReLU itself.

### Parallelisation: the Achilles' heel

The recurrence that buys unbounded context is also the architecture's Achilles' heel. Computing $\mathbf{h}_t$ needs $\mathbf{h}_{t-1}$, so encoding a length-$T$ string is an inherently sequential $O(T)$ chain.

The cost is worth stating precisely, because the headline number is not the problem.

:::note What a conditional and a string actually cost
Write $k$ for the cost of one application of the recurrence. Computing a single conditional $p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t})$ means building every hidden state up to $\mathbf{h}_{t-1}$, which is $t-1 = O(t)$ applications, and then one **unembedding and softmax**, which is $O(\lvert\overline{\Sigma}\rvert D)$ for the matrix-vector product $\mathbf{W}_u\mathbf{h}_{t-1}$ over the alphabet plus $\mathrm{EOS}$. So

$$
p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t}): \quad O\big(k\,t + \lvert\overline{\Sigma}\rvert D\big).
$$

The two terms are **added, not merged**: the recurrence runs $t$ times, the readout once. For the Elman cell with one-hot inputs, $k = D^2 + \lvert\overline{\Sigma}\rvert D$, since $\mathbf{U}\mathbf{h}_{t-1}$ is $D^2$ and $\mathbf{V}\llbracket y_t\rrbracket$ selects a column of a $D \times \lvert\overline{\Sigma}\rvert$ matrix.

A whole string is *not* the sum of that over $t$, because the hidden states are computed once and reused. Scoring $\mathbf{y}$ builds $\mathbf{h}_t$ and reads off $p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t})$ in the same sweep, so

$$
p_{\mathrm{LM}}(\mathbf{y}): \quad O\big(\lvert\mathbf{y}\rvert\,(k + \lvert\overline{\Sigma}\rvert D)\big) = O\big(\lvert\mathbf{y}\rvert\,\lvert\overline{\Sigma}\rvert D\big) \ \text{ when } \lvert\overline{\Sigma}\rvert \ge D .
$$

Which term dominates is a fact about the vocabulary, not the architecture. At the usual $\lvert\overline{\Sigma}\rvert$ of tens of thousands against a $D$ of hundreds, the **readout dominates the recurrence**, and the $D^2$ everyone quotes is the smaller half.
:::

The important point survives all of that: every version is **linear** in the sequence length, and cheaper than the $\Theta(T^2 D)$ a [[transformer]] spends on the same string. What an RNN cannot do is spend it all at once. Its $O(T)$ is *sequential depth*, a chain of steps each of which needs the one before, whereas the transformer's larger bill is $O(1)$ deep and settles in parallel. Total work is not the currency modern hardware charges in.

It helps to separate two moments. **Generation** is sequential for *any* locally normalized model, since each symbol must be sampled before the next context exists, so on that front an RNN gives up nothing. The loss is at **training** time: even with the whole string already in hand, the hidden states must still be built one after another, so an RNN cannot spread the encoding of a string across parallel hardware the way a [[transformer]] can ([above](#why-carry-a-state)). Together with the [[vanishing-gradients|vanishing-gradient]] difficulty that [[long-short-term-memory|LSTMs and GRUs]] soften but do not remove, this training-time bottleneck is what the transformer set out to escape by replacing recurrence with [[attention]]. A parallel modern answer keeps a recurrence but makes it *linear*, $\mathbf{h}_t = \mathbf{A}\mathbf{h}_{t-1} + \mathbf{B}\mathbf{e}(y_t)$, so the whole sequence resolves in one parallel scan while still carrying a fixed-size state. These linear state-space models are the current trend toward RNN-like models that train like transformers.
