---
title: Long Short-Term Memory
type: concept
created: 2026-07-08
updated: 2026-07-19
tags: [architecture, training]
status: mature
sources: ["src:8dd387a22b", "src:a9615966ac", "src:66a0dc190a", "src:c7b6aaf75e"]
---

# Long Short-Term Memory

A **long short-term memory** (LSTM) cell is a gated [[recurrent-neural-networks|recurrent neural network]] cell built to make long-range credit assignment easier. [Hochreiter and Schmidhuber (1997)](https://direct.mit.edu/neco/article/9/8/1735/6109/Long-Short-Term-Memory) introduced the architecture as a response to [[vanishing-gradients|vanishing gradients]]. A vanilla RNN forces a distant signal through a recurrent matrix and nonlinearity at every step. An LSTM adds a more direct memory route and learns when to retain, write, and expose information along it. This route can preserve information and gradients for much longer, although it does not guarantee indefinite memory.

*Reference: [Brenndoerfer, A guide to LSTM architectures](https://mbrenndoerfer.com/writing/lstm-architecture-recurrent-neural-networks-guide) is a complementary, code-first walkthrough.*

:::note Where the name comes from
A vanilla RNN already has two kinds of memory. Its **weights** are a *long-term* memory: they change during training and encode general patterns. Its **activations** are a *short-term* memory: the hidden state changes from one sequence step to the next. The LSTM cell state is still an activation, not a learned weight, but its update is engineered to let selected activation values persist for a long time. That is the "long short-term memory".
:::

Like any RNN, an LSTM is a chain of repeating modules. The whole difference is inside the module. A vanilla RNN's module is a single $\tanh$ layer, and the only line it passes from one step to the next is the hidden state $\mathbf{h}_t$:

![The vanilla RNN repeating module: a single tanh layer, with the hidden state as the only line carried between steps.|560](../../../../assets/long-short-term-memory/vanilla-rnn-chain.png)

An LSTM's module has four interacting layers, and it carries **two** lines between steps instead of one:

![The LSTM repeating module contains four interacting layers instead of one.|560](../../../../assets/long-short-term-memory/lstm-chain.png)

The diagrams use a fixed notation: each line carries a whole vector, pink circles are pointwise operations (like elementwise addition or multiplication), yellow boxes are learned neural-network layers, merging lines are concatenation, and a forking line copies its vector to two places.

![Notation for the diagrams: vectors on lines, pointwise ops, learned layers, concatenation, and copies.|420](../../../../assets/long-short-term-memory/notation.png)

## The cell state and the hidden state

The two horizontal lines are the heart of the design, and they play different roles. The **cell state** $\mathbf{C}_t$ runs along the **top** of the module. The **hidden state** $\mathbf{h}_t$ runs along the **bottom** and is also what the module outputs. Following the canonical LSTM diagrams, the cell state is written with a capital, $\mathbf{C}_t$, but it is a **vector**, the same shape as $\mathbf{h}_t$, not a matrix. Here the capital is conventional LSTM styling rather than a matrix type marker.

Their division of labour is what makes the LSTM work:

- The **cell state is the longer-lived internal memory**, an *information highway*. Its update combines a multiplicative retention term with an additive write term. When the retention gate stays near one and the write gate stays near zero, a component can travel many steps with little change.
- The **hidden state is the short-term readout**. At each step it is a filtered, $\tanh$-squashed view of the cell state (built by the output gate below), and it is both the module's output and the vector the gates read on the next step. Like a vanilla RNN's state, it is rewritten every step.

Keeping storage and readout apart is the distinctive LSTM idea. A vanilla RNN has only one state and transforms that state through a recurrent matrix and nonlinearity at every step. The LSTM can hold a feature in $\mathbf{C}_t$ without exposing the same feature strongly in $\mathbf{h}_t$. A GRU also has a single state, but unlike a vanilla RNN it protects an additive, gated copy path. The [variants section](#variants) makes that comparison explicit.

The mechanism that protects the highway is the direct edge from $\mathbf{C}_{t-1}$ to $\mathbf{C}_t$. The original LSTM used a self-connection with fixed weight one, creating the historical **constant error carousel**. The modern cell shown here includes the [forget gate added by Gers, Schmidhuber, and Cummins](https://doi.org/10.1162/089976600300015015), which replaces that fixed coefficient with a learned componentwise multiplier $\mathbf{f}_t$. A value near one makes the direct update close to an identity map. A value near zero deliberately erases the old state. Unlike the vanilla RNN path that [[recurrent-neural-networks#vanishing-and-exploding-gradients|vanishes or explodes]], this direct route contains neither a dense recurrent matrix nor a $\tanh$ transformation of the stored value.

![The cell state is a conveyor belt running the length of the chain with gated retention and additive writes.|540](../../../../assets/long-short-term-memory/cell-state.png)

The network controls the cell through **gates**, each a sigmoid layer followed by a pointwise multiplication. For a finite input, the sigmoid outputs a number in $(0,1)$ for every component. A value near $0$ nearly blocks a component, while a value near $1$ passes it almost unchanged. The exact endpoints are useful idealizations but require an infinite sigmoid logit. An LSTM uses three gates to protect and control the cell state.

![A gate is a sigmoid layer followed by a pointwise multiply. An output near zero blocks a component and one near one passes it.|200](../../../../assets/long-short-term-memory/gate.png)

Throughout, $\mathbf{x}_t$ is the input at step $t$. Each gate reads the concatenation $[\mathbf{h}_{t-1}; \mathbf{x}_t]$ of the previous output and the current input, and $\odot$ denotes elementwise multiplication.

If the input width is $d$ and the state width is $h$, then $\mathbf{x}_t\in\mathbb{R}^d$, while $\mathbf{h}_t$, $\mathbf{C}_t$, $\tilde{\mathbf{C}}_t$, and all three gate vectors lie in $\mathbb{R}^h$. Each gate or candidate matrix therefore has shape $h\times(h+d)$, and each bias lies in $\mathbb{R}^h$. The recurrence needs an initial pair $(\mathbf{h}_0,\mathbf{C}_0)$. Implementations usually initialize both to zero, although they can be learned or carried from an earlier segment.

:::note One matrix over a concatenation is the separated form
Multiplying a single matrix by the stacked vector is the same computation as separate recurrent and input matrices. Split the columns of $\mathbf{W}_f$ into the block that hits $\mathbf{h}_{t-1}$ and the block that hits $\mathbf{x}_t$, $\mathbf{W}_f = [\,\mathbf{W}_{f,h}\ \ \mathbf{W}_{f,x}\,]$, and the product expands to

$$
\mathbf{W}_f\,[\mathbf{h}_{t-1}; \mathbf{x}_t] = \mathbf{W}_{f,h}\,\mathbf{h}_{t-1} + \mathbf{W}_{f,x}\,\mathbf{x}_t,
$$

which is exactly the vanilla RNN's $\mathbf{W}_h\mathbf{h}_{t-1} + \mathbf{W}_x\mathbf{x}_t$, one such pair per gate. The two pages keep different forms on purpose: the compact concatenation matches how a gate is implemented (one matrix multiplication over $[\mathbf{h}_{t-1}; \mathbf{x}_t]$), while the RNN page keeps the terms separate so its [[recurrent-neural-networks#backpropagation-through-time|BPTT derivation]] can read the state Jacobian $\partial\mathbf{a}_t/\partial\mathbf{h}_{t-1} = \mathbf{W}_h$ and the separate parameter-gradient contributions directly.
:::

## Step by step through the module

**Forget gate: decide what to erase.** A sigmoid layer looks at $[\mathbf{h}_{t-1}; \mathbf{x}_t]$ and emits a value in $(0,1)$ for each component of the cell state. Values near $1$ retain the old component, and values near $0$ erase it:

$$
\mathbf{f}_t = \sigma\!\big(\mathbf{W}_f\,[\mathbf{h}_{t-1}; \mathbf{x}_t] + \mathbf{b}_f\big).
$$

In a language model whose cell state tracks the gender of the current subject so the right pronoun can be used, seeing a new subject is the cue to forget the old subject's gender.

![The forget gate emits a soft keep or erase value in $(0,1)$ for every component of the cell state.|460](../../../../assets/long-short-term-memory/forget-gate.png)

**Input gate: decide what to write.** This has two parts. A sigmoid **input gate** $\mathbf{i}_t$ picks which components to update, and a $\tanh$ layer proposes a vector of candidate values $\tilde{\mathbf{C}}_t$ that could be added to the state:

$$
\mathbf{i}_t = \sigma\!\big(\mathbf{W}_i\,[\mathbf{h}_{t-1}; \mathbf{x}_t] + \mathbf{b}_i\big), \qquad
\tilde{\mathbf{C}}_t = \tanh\!\big(\mathbf{W}_c\,[\mathbf{h}_{t-1}; \mathbf{x}_t] + \mathbf{b}_c\big).
$$

Continuing the example: the candidate $\tilde{\mathbf{C}}_t$ proposes the new subject's gender, and the input gate $\mathbf{i}_t$ opens exactly the cell components that store gender, so the fresh value is written precisely where the old one was cleared.

![The input gate selects components to update while a $\tanh$ layer proposes candidate values.|460](../../../../assets/long-short-term-memory/input-gate.png)

**Update the cell state.** Now apply both decisions. Multiply the old state by the forget gate to erase, then add the gated candidates to write:

$$
\mathbf{C}_t = \mathbf{f}_t \odot \mathbf{C}_{t-1} + \mathbf{i}_t \odot \tilde{\mathbf{C}}_t.
$$

This one line is where the swap actually happens: the forget term suppresses the previous subject's gender, the input term writes the new subject's, and components that need no update pass through nearly unchanged when $\mathbf{f}_t\approx\mathbf{1}$ and $\mathbf{i}_t\approx\mathbf{0}$.

![The new cell state multiplies the old state by the forget gate and adds the gated candidate values.|460](../../../../assets/long-short-term-memory/cell-update.png)

:::note Forgetting is destructive
The cell state is the LSTM's primary protected record of the past. When a forget-gate component approaches $0$, it cuts the direct copy path for whatever that slot held. The model can recover the information only if it was represented redundantly elsewhere or can be reconstructed from $\mathbf{h}_{t-1}$ and $\mathbf{x}_t$ through the input term. In this sense the cell state does for information what a [[residual-connections|residual, or identity, path]] does for gradients: it provides a protected default route that the forget gate can deliberately cut.
:::

**Output gate: decide what to read.** The output is a filtered view of the cell state. A sigmoid **output gate** $\mathbf{o}_t$ picks which parts to expose, and the cell state is squashed through $\tanh$ (into $[-1, 1]$) before being gated:

$$
\mathbf{o}_t = \sigma\!\big(\mathbf{W}_o\,[\mathbf{h}_{t-1}; \mathbf{x}_t] + \mathbf{b}_o\big), \qquad
\mathbf{h}_t = \mathbf{o}_t \odot \tanh(\mathbf{C}_t).
$$

Right after the subject, the model might expose just its *number*, singular or plural, since the very next step needs that to conjugate the coming verb, while the *gender* stays tucked away in the cell state until a pronoun actually calls for it. That selective reveal is the cell-versus-hidden split in action: the cell state retains longer-lived features, while the hidden state exposes the features useful at the current step.

![The output gate exposes a $\tanh$-squashed, filtered view of the cell state as the hidden output.|460](../../../../assets/long-short-term-memory/output-gate.png)

## Why gradients can travel farther

The payoff is in the cell-state update. Its direct derivative shows precisely what changes relative to a vanilla RNN.

Recall the failure mode. Backpropagation through time carries a signal from step $t$ back to step $k$ through a product of per-step Jacobians. For a vanilla RNN each factor is $\operatorname{diag}(\tanh'(\mathbf{a}_s))\mathbf{W}_h$. The state-dependent $\tanh'$ slopes can contract the signal, while the shared matrix can contract some directions and expand others. Special parameter and state configurations can preserve a gradient, but keeping this whole dense product well conditioned across many steps is difficult. The cell offers a simpler route.

At step $t$, the computation receives $\mathbf{C}_{t-1}$ and $\mathbf{h}_{t-1}$ as separate state inputs. Hold $\mathbf{h}_{t-1}$ and the gate values fixed to isolate the explicit edge from $\mathbf{C}_{t-1}$ in

$$
\mathbf{C}_t = \mathbf{f}_t \odot \mathbf{C}_{t-1} + \mathbf{i}_t \odot \tilde{\mathbf{C}}_t.
$$

The Jacobian contribution along that direct edge is exactly

$$
\left.\frac{\partial \mathbf{C}_t}{\partial \mathbf{C}_{t-1}}\right|_{\mathrm{direct}}
= \operatorname{diag}(\mathbf{f}_t).
$$

Chaining only these direct edges over a gap gives

$$
\left.\frac{\partial \mathbf{C}_t}{\partial \mathbf{C}_k}\right|_{\mathrm{direct}}
=
\operatorname{diag}(\mathbf{f}_t)
\operatorname{diag}(\mathbf{f}_{t-1})\cdots
\operatorname{diag}(\mathbf{f}_{k+1}).
$$

There is **no $\mathbf{W}_h$ and no $\tanh'$** anywhere on this route. The full derivative also sums indirect routes through the hidden state and the gate computations, and those terms are not guaranteed to be smaller. The architectural gain is the existence of this simple direct contribution, not the disappearance of every other path.

**This does not make vanishing impossible.** If one component has a constant forget value $f\in(0,1)$, its direct-path retention after $n$ steps is $f^n$, which still tends to zero. An ordinary sigmoid gate cannot equal $1$ at a finite logit, but it can approach $1$ closely enough to create a long memory time scale. The ideal $f=1$ is the limiting identity case. What changes is how the model controls the decay:

- In the vanilla RNN the factor $\operatorname{diag}(\tanh'(\mathbf{a}_s))\mathbf{W}_h$ mixes all state coordinates. The same learned matrix is reused at every step, while the activation slopes change with the trajectory. There is no separate per-component carry control.
- In the LSTM the direct factor is a **gate chosen per component and per step**. The model can keep selected entries of $\mathbf{f}_s$ near one for information that must travel far and drive other entries near zero when their information is obsolete.

:::example A learned memory time scale
Because $f$ enters as a power, a small change near one has a large effect. Over $100$ steps an effective factor of $0.85$ retains only $0.85^{100}\approx8.7\times10^{-8}$. A forget gate at $f=0.99$ retains $0.99^{100}\approx0.366$. Its half-life is about $\log(1/2)/\log(0.99)\approx69$ steps.

![Theoretical direct-path gradient retention over 100 steps. An effective factor of 0.85 collapses below 10⁻⁷. Forget values of 0.90, 0.95, and 0.99 decay progressively more slowly, with 0.99 retaining about 37 percent after 100 steps.|620](../../../../assets/long-short-term-memory/lstm-theoretical-gradient-decay.png)
:::

Keeping a direct factor near one is the same structural idea a residual connection uses across depth. More broadly, healthy gradient flow needs a route close to the identity in the Jacobian product. Strictly, **constant error carousel** names the original LSTM's fixed unit-weight self-connection. The forget-gated cell generalizes it into an adaptive route that can be close to, but for a finite sigmoid logit not exactly equal to, the identity.

:::note State-gradient preservation versus gate learning
For one cell component, two derivatives behave differently when $f$ is near one. The direct state derivative is $\partial C_t/\partial C_{t-1}=f$, so it preserves the stored signal. If $a_f$ is that gate component's preactivation, the sigmoid derivative is $\partial f/\partial a_f=f(1-f)$. Saturation near one therefore weakens learning signals into the forget-gate parameters. A saturated gate can protect an established memory while becoming slow to change.
:::

## Variants

There is no single immutable LSTM cell. Later work added or removed connections and coupled gates, while keeping the same gated additive-memory idea. Large comparisons such as [Greff et al. (2015)](https://arxiv.org/abs/1503.04069) and [Jozefowicz et al. (2015)](https://proceedings.mlr.press/v37/jozefowicz15.html) found several popular variants competitive, without one cell winning across every task.

**Peephole connections** ([Gers and Schmidhuber, 2000](https://people.idsia.ch/~juergen/TimeCount-IJCNN2000.pdf)) let the gate layers also look at the cell state itself, not just $[\mathbf{h}_{t-1}; \mathbf{x}_t]$. A common form feeds $\mathbf{C}_{t-1}$ to the input and forget gates and the updated $\mathbf{C}_t$ to the output gate.

![Peephole connections feed the cell state into the gate layers.|460](../../../../assets/long-short-term-memory/var-peepholes.png)

**Coupled forget and input gates** make the two decisions together instead of separately: forget a component only when something new is written in its place, using $\mathbf{i}_t = \mathbf{1} - \mathbf{f}_t$.

![Coupled gates tie the input gate to the forget gate: write only where you erase.|460](../../../../assets/long-short-term-memory/var-coupled.png)

The **gated recurrent unit** (GRU), introduced by [Cho et al. (2014)](https://arxiv.org/abs/1406.1078), is a larger simplification. It merges the forget and input decisions into one **update gate** $\mathbf{z}_t$, merges the cell state and hidden state into one vector $\mathbf{h}_t$, and drops the output gate. A **reset gate** $\mathbf{r}_t$ controls how much past state feeds the candidate:

$$
\mathbf{z}_t = \sigma\!\big(\mathbf{W}_z[\mathbf{h}_{t-1}; \mathbf{x}_t] + \mathbf{b}_z\big), \qquad
\mathbf{r}_t = \sigma\!\big(\mathbf{W}_r[\mathbf{h}_{t-1}; \mathbf{x}_t] + \mathbf{b}_r\big),
$$

$$
\tilde{\mathbf{h}}_t = \tanh\!\big(\mathbf{W}_h[\mathbf{r}_t \odot \mathbf{h}_{t-1}; \mathbf{x}_t] + \mathbf{b}_h\big), \qquad
\mathbf{h}_t = (\mathbf{1} - \mathbf{z}_t) \odot \mathbf{h}_{t-1} + \mathbf{z}_t \odot \tilde{\mathbf{h}}_t.
$$

This page uses $\mathbf{z}_t$ as the fraction written from the candidate, so $\mathbf{z}_t$ plays the role of $\mathbf{i}_t$ and $\mathbf{1}-\mathbf{z}_t$ plays the role of $\mathbf{f}_t$. Some references reverse that convention and use $\mathbf{z}_t$ as the fraction of old state retained. The equations, rather than the gate name alone, tell which convention is in use.

The update is the coupled-gate form applied to a single state that is both memory and output. At equal input and state widths, a GRU uses three affine transformations (reset, update, and candidate), while a standard LSTM uses four (three gates and a candidate), so the GRU has fewer parameters. Its old-state term is also an additive protected route, which is why merging the two LSTM states does not turn it back into a vanilla RNN. Neither architecture uniformly dominates the other.

![The GRU merges the forget and input gates into one update gate and folds the cell and hidden states together.|460](../../../../assets/long-short-term-memory/gru.png)

An early direct comparison found both gated cells substantially stronger than a vanilla $\tanh$ RNN on its sequence tasks and found the GRU comparable to the LSTM ([Chung et al., 2014](https://arxiv.org/abs/1412.3555)).

## What came next

LSTMs powered most of the strong recurrent-network results, but a common view was that the next step is to let a model, at each step, pick what to look at from a larger collection of information rather than relying on a single summary state. That idea is [[attention]], which the [[transformer]] pushed to its conclusion by dropping recurrence entirely and building sequence models out of attention alone. LSTMs remain a clean illustration of gated memory and are still used where sequences are long and models must stay small.
