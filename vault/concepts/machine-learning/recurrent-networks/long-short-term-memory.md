---
title: Long Short-Term Memory
type: concept
created: 2026-07-08
updated: 2026-07-08
tags: [architecture, training]
status: draft
sources: ["src:8dd387a22b", "src:a9615966ac"]
---

# Long Short-Term Memory

A long short-term memory network (LSTM) is a kind of [[recurrent-neural-networks|recurrent neural network]] built so that remembering information over long spans is its default behavior rather than something it fails to learn. It was introduced by Hochreiter and Schmidhuber (1997) and refined by many others since. Where a vanilla RNN loses distant context because its gradient vanishes across many steps, an LSTM keeps a protected memory that information can travel along almost unchanged, and it learns when to write to, erase from, and read that memory.

Like any RNN, an LSTM is a chain of repeating modules. The difference is inside the module. A vanilla RNN repeats a single $\tanh$ layer, while an LSTM repeats four interacting layers arranged to guard a memory line.

![The LSTM repeating module contains four interacting layers instead of one.|560](../../../assets/long-short-term-memory/lstm-chain.png)

The diagrams below use a fixed notation: each line carries a whole vector, pink circles are pointwise operations (like elementwise addition or multiplication), yellow boxes are learned neural-network layers, merging lines are concatenation, and a forking line copies its vector to two places.

![Notation for the diagrams: vectors on lines, pointwise ops, learned layers, concatenation, and copies.|420](../../../assets/long-short-term-memory/notation.png)

## The cell state

The core of the LSTM is the **cell state**, the horizontal line running along the top of the module. It acts like a conveyor belt: it runs straight down the whole chain with only a couple of minor linear interactions, so information can ride along it unchanged for many steps. This uninterrupted path is what lets an LSTM carry a fact from far back to where it is finally needed.

![The cell state is a conveyor belt running the length of the chain with only minor linear interactions.|540](../../../assets/long-short-term-memory/cell-state.png)

The network changes the cell state only through **gates**, each a sigmoid layer followed by a pointwise multiplication. The sigmoid outputs a number in $[0, 1]$ for every component, saying how much of it to let through: $0$ blocks a component entirely, $1$ passes it untouched. An LSTM uses three gates to protect and control the cell state.

![A gate is a sigmoid layer and a pointwise multiply; its output in $[0,1]$ says how much to let through.|200](../../../assets/long-short-term-memory/gate.png)

Throughout, $\mathbf{x}_t$ is the input at step $t$, $\mathbf{h}_t$ the hidden state (also the module's output), and $\mathbf{c}_t$ the cell state (written $C_t$ in the diagrams). Each gate reads the concatenation $[\mathbf{h}_{t-1}, \mathbf{x}_t]$ of the previous output and the current input, and $\odot$ denotes elementwise multiplication.

## Step by step through the module

**Forget gate: decide what to erase.** A sigmoid layer looks at $[\mathbf{h}_{t-1}, \mathbf{x}_t]$ and emits a value in $[0, 1]$ for each component of the cell state, $1$ to keep it and $0$ to drop it:

$$
\mathbf{f}_t = \sigma\!\big(\mathbf{W}_f\,[\mathbf{h}_{t-1}, \mathbf{x}_t] + \mathbf{b}_f\big).
$$

In a language model whose cell state tracks the gender of the current subject so the right pronoun can be used, seeing a new subject is the cue to forget the old subject's gender.

![The forget gate emits a keep/drop value in $[0,1]$ for every component of the cell state.|460](../../../assets/long-short-term-memory/forget-gate.png)

**Input gate: decide what to write.** This has two parts. A sigmoid **input gate** $\mathbf{i}_t$ picks which components to update, and a $\tanh$ layer proposes a vector of candidate values $\tilde{\mathbf{c}}_t$ that could be added to the state:

$$
\mathbf{i}_t = \sigma\!\big(\mathbf{W}_i\,[\mathbf{h}_{t-1}, \mathbf{x}_t] + \mathbf{b}_i\big), \qquad
\tilde{\mathbf{c}}_t = \tanh\!\big(\mathbf{W}_c\,[\mathbf{h}_{t-1}, \mathbf{x}_t] + \mathbf{b}_c\big).
$$

Here the model would add the new subject's gender to replace the one it just forgot.

![The input gate selects components to update while a $\tanh$ layer proposes candidate values.|460](../../../assets/long-short-term-memory/input-gate.png)

**Update the cell state.** Now apply both decisions. Multiply the old state by the forget gate to erase, then add the gated candidates to write:

$$
\mathbf{c}_t = \mathbf{f}_t \odot \mathbf{c}_{t-1} + \mathbf{i}_t \odot \tilde{\mathbf{c}}_t.
$$

This single line is where the old subject's gender is actually dropped and the new one added.

![The new cell state multiplies the old state by the forget gate and adds the gated candidate values.|460](../../../assets/long-short-term-memory/cell-update.png)

**Output gate: decide what to read.** The output is a filtered view of the cell state. A sigmoid **output gate** $\mathbf{o}_t$ picks which parts to expose, and the cell state is squashed through $\tanh$ (into $[-1, 1]$) before being gated:

$$
\mathbf{o}_t = \sigma\!\big(\mathbf{W}_o\,[\mathbf{h}_{t-1}, \mathbf{x}_t] + \mathbf{b}_o\big), \qquad
\mathbf{h}_t = \mathbf{o}_t \odot \tanh(\mathbf{c}_t).
$$

Having just seen a subject, the model might output whether it is singular or plural, so the next step knows how to conjugate a following verb.

![The output gate exposes a $\tanh$-squashed, filtered view of the cell state as the hidden output.|460](../../../assets/long-short-term-memory/output-gate.png)

## Why it beats the vanishing gradient

The payoff is in the cell-state update. Because $\mathbf{c}_t = \mathbf{f}_t \odot \mathbf{c}_{t-1} + \mathbf{i}_t \odot \tilde{\mathbf{c}}_t$ is (mostly) additive, the derivative of one step's cell state with respect to the previous one is close to $\mathrm{diag}(\mathbf{f}_t)$, with no repeated multiplication by a recurrent weight matrix and no $\tanh$ derivative squeezing it. When the forget gate stays near $1$, the gradient rides the cell state back through many steps almost undiminished, the property sometimes called a **constant error carousel**. This is the direct antidote to the [[recurrent-neural-networks|vanilla RNN]] failure, where the gradient across a long gap is a product of Jacobians that vanishes exponentially.

## Variants

Almost every paper uses a slightly different LSTM, but the differences are minor and tend to perform about the same.

**Peephole connections** (Gers and Schmidhuber, 2000) let the gate layers also look at the cell state itself, not just $[\mathbf{h}_{t-1}, \mathbf{x}_t]$. Papers add peepholes to some or all gates.

![Peephole connections feed the cell state into the gate layers.|460](../../../assets/long-short-term-memory/var-peepholes.png)

**Coupled forget and input gates** make the two decisions together instead of separately: forget a component only when something new is written in its place, using $\mathbf{i}_t = 1 - \mathbf{f}_t$.

![Coupled gates tie the input gate to the forget gate: write only where you erase.|460](../../../assets/long-short-term-memory/var-coupled.png)

**The gated recurrent unit (GRU)** (Cho et al., 2014) is a bigger simplification. It merges the forget and input gates into a single **update gate** $\mathbf{z}_t$, merges the cell state and hidden state into one vector $\mathbf{h}_t$, and drops the output gate. It also adds a **reset gate** $\mathbf{r}_t$ (called a relevance gate in some treatments) that controls how much past state feeds the candidate:

$$
\mathbf{z}_t = \sigma\!\big(\mathbf{W}_z[\mathbf{h}_{t-1}, \mathbf{x}_t]\big), \qquad
\mathbf{r}_t = \sigma\!\big(\mathbf{W}_r[\mathbf{h}_{t-1}, \mathbf{x}_t]\big),
$$

$$
\tilde{\mathbf{h}}_t = \tanh\!\big(\mathbf{W}_h[\mathbf{r}_t \odot \mathbf{h}_{t-1}, \mathbf{x}_t]\big), \qquad
\mathbf{h}_t = (1 - \mathbf{z}_t) \odot \mathbf{h}_{t-1} + \mathbf{z}_t \odot \tilde{\mathbf{h}}_t.
$$

The update rule is exactly the coupled-gate form above ($\mathbf{z}_t$ plays the role of $\mathbf{i}_t$ and $1 - \mathbf{z}_t$ the role of $\mathbf{f}_t$), applied to a single state that is both memory and output. The result has fewer parameters than a standard LSTM and has become popular. Viewed this way the LSTM is the more general architecture: its separate cell state and three independent gates subsume the GRU's coupled update.

![The GRU merges the forget and input gates into one update gate and folds the cell and hidden states together.|460](../../../assets/long-short-term-memory/gru.png)

Broad comparisons (Greff et al., 2015; Jozefowicz et al., 2015) find the popular variants roughly equivalent, with no single winner across tasks.

## What came next

LSTMs powered most of the strong recurrent-network results, but a common view was that the next step is to let a model, at each step, pick what to look at from a larger collection of information rather than relying on a single summary state. That idea is [[attention]], which the [[transformer]] pushed to its conclusion by dropping recurrence entirely and building sequence models out of attention alone. LSTMs remain a clean illustration of gated memory and are still used where sequences are long and models must stay small.
