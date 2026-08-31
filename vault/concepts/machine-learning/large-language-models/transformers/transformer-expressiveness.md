---
title: Transformer expressiveness
type: concept
created: 2026-07-27
updated: 2026-07-27
tags: [theory, transformer]
status: draft
sources: ["src:35640ba23d", "[[transformer]]"]
---

# Transformer expressiveness

Which distributions over strings can a [[transformer]] represent? The published answers look, at first reading, as though they cannot all be true at once. Transformers reportedly **cannot** recognize a two-state regular language, yet they reportedly **can** count, recognize a non-regular majority language, and are **Turing complete**. Nothing here is a mistake. The results are about different idealizations of the same architecture, and in some cases they are not even answering the same question, because they use different definitions of what it means for two models to agree.

So this page is less a list of theorems than a guide to reading them. The recurring lesson is that for transformers the assumptions are not fine print, they are the result. The parallel treatment of the other architecture is [[rnn-expressiveness]], and the capacity-versus-optimization distinction both rely on is [[representational-capacity]].

## What varies between the results

Four knobs move, and each one moves the answer.

| Knob | Options | Where it bites |
| --- | --- | --- |
| Attention projection | soft, averaging hard, unique hard | whether a head can aggregate over the positions it selects |
| Precision | fixed-point, infinite | whether a coordinate can hold unbounded information |
| Positional encoding | present, absent | whether the model can tell position 1 from position 5 |
| Notion of agreement | model equivalence, homomorphism equivalence | whether the model may write scratch notes into its own output |

The first is defined in [[attention#choosing-how-scores-become-weights|the attention page]] and does the most damage to intuition. The last is the subtlest, and it is the one most easily missed when comparing headline claims, so it gets its own section below.

Without positional encodings the model is strictly weaker, and the reason is almost too simple: attention is a sum over positions, and a sum does not care about order. Such a model cannot recognize even $L = \{ab^n \mid n \in \mathbb{N}\}$, because on seeing that an $a$ occurs it has no way to ask **where** it occurred.

## The negative results, and why averaging causes them

Three languages that look trivial are the standard counterexamples:

$$
\begin{aligned}
\mathrm{First} &= \{\mathbf{y} \in \Sigma^* \mid \Sigma = \{0,1\},\ y_1 = 1\} \\
\mathrm{Parity} &= \{\mathbf{y} \in \Sigma^* \mid \mathbf{y} \text{ has an odd number of } 1\text{s}\} \\
\mathrm{Dyck} &= \{\mathbf{y} \in \Sigma^* \mid \Sigma = \{(,)\},\ \mathbf{y} \text{ is correctly parenthesized}\}
\end{aligned}
$$

The first is [[finite-automata|regular]] and needs two states. The second is regular. The third is [[context-free-languages|context-free]]. A [[recurrent-neural-networks|recurrent network]] handles all three without difficulty.

Under **unique hard attention** they cannot be recognized at all: doing so would require the parameter count to grow with the input length, which is not a fixed architecture. Under **soft attention** the verdict is subtler and, in a way, worse. A transformer *can* recognize them, but its confidence decays with length, and the cross-entropy of the membership decision approaches one bit per symbol, the value a coin flip achieves. The construction exists and becomes useless.

:::note One symbol against $n$ positions
The mechanism behind all three failures is the same, and it is the flip side of the property that makes tightness free. Membership in each language turns on **one** symbol: flip a single bit and $\mathrm{Parity}$ changes, and only $y_1$ decides $\mathrm{First}$.

But an attention head reports a **weighted average over every visible position**. To let one position dominate, its weight must stay bounded away from zero as the sequence grows, and the weights must sum to one across $n$ positions. Tracing the information flow shows the decisive symbol's share shrinking roughly like $1/n$. The signal is never lost, it is diluted, and past some length it sits below the resolution the readout can act on.

With bounded inputs and fixed depth, the same averaging that keeps a transformer's hidden states inside a compact set, and so makes it [[transformer#tightness-comes-for-free|tight]], is what dilutes a single decisive symbol. One geometric fact, two consequences, one welcome and one not.
:::

Learnability is worse still than capacity here. Empirically, transformers struggle to learn any task that requires **counting occurrences**, which is exactly what $\mathrm{Parity}$ and $\mathrm{Dyck}$ demand, so this is a case where capacity and optimization fail together rather than one masking the other.

## Why transformers resist comparison to automata

Every classical machine in the [[context-free-languages|hierarchy]] works by carrying a configuration forward: a state, or a state plus a stack, updated once per symbol. The analysis in [[rnn-expressiveness]] leans on this completely. It matches the recurrent hidden state $\mathbf{h}_t$ against the automaton's state $q_t$ at each step and shows the two stay in step, because an RNN also carries a configuration forward.

A transformer has no such object. It recomputes every position's representation from the raw input, in parallel, from scratch. There is nothing that gets passed from step $t$ to step $t+1$ to be matched against anything. The very design decision that buys parallelism removes the handle the RNN proofs used, and it appears to be one source of the genuinely lower expressivity found under some formalisms.

Two workarounds exist, and they are unequal in what they cost.

1. **Need no state.** [[n-gram-models|n-gram models]] are subregular, in fact strictly local: membership depends only on which fixed-width blocks occur, never on accumulated history. A transformer that can see a wide enough window needs no state to match one. This costs nothing, and it yields the one clean result below.
2. **Put the state in the alphabet.** Let the model emit its machine state alongside each symbol, then read that state back off its own output on the next step. Since generation is inherently sequential anyway, the generated string becomes a sequential memory the parallel architecture may consult. This buys the strong results, including Turing completeness, and it costs something real.

## Model equivalence versus homomorphism equivalence

What the second workaround costs is the meaning of "equivalent", and this is the distinction to hold onto when comparing claims.

**Model equivalence** is the honest version. Two models are equivalent when they define the same language outright:

$$
L(\mathcal{C}_1) = L(\mathcal{C}_2).
$$

**Homomorphism equivalence** is weaker. It only asks that some homomorphism $h$ relate them:

$$
h\big(L(\mathcal{C}_1)\big) = L(\mathcal{C}_2).
$$

Alphabet augmentation lands in the second category. What gets proved is not "for every Turing machine there is a transformer recognizing the same language". It is "for every Turing machine there is a transformer recognizing that language **with each symbol paired with the machine's state**", and a projection $h$ strips the states off afterwards. In formal language theory these are different decision problems, not a technicality of presentation.

:::warning What the augmentation is really doing
It is worth naming plainly: the model is permitted to write its own scratch notes into its output and read them back. The result is real and the construction is not a trick in the sense of being wrong, but the resource it consumes is **output bandwidth**, which grows with the size of the simulated machine's state set.

So a Turing completeness claim for transformers is not the same kind of statement as one for [[rnn-expressiveness|recurrent networks]], where the language is matched directly. A recurrent network keeps its state internally; a transformer of this construction keeps it on the page. When comparing the two headlines, check which notion of equivalence each one uses.
:::

## The one clean result: simulating an n-gram model

Exactly one lower bound on transformer expressiveness holds in the strong sense of **model equivalence**, with no augmented alphabet: for every [[n-gram-models|n-gram language model]] there is a transformer defining the same distribution over strings. Equivalently, transformers recognize the strictly local languages.

The construction is worth following in full, because it is short and because every piece of it is a technique that recurs. It needs **one layer** and $n-1$ [[multi-head-attention|heads]], with head $h$ responsible for finding the symbol $h$ places back.

### One head finds one position

Give each symbol the representation

$$
\mathbf{r}(y_t) = \begin{pmatrix} \llbracket y_t \rrbracket \\ t \\ 1 \end{pmatrix} \in \mathbb{R}^{\lvert\overline{\Sigma}\rvert + 2},
$$

a one-hot encoding of the symbol, its [[positional-encoding|position]], and a constant $1$. Take the deliberately unusual scoring function $f(\mathbf{q}, \mathbf{k}) = -\lvert \langle \mathbf{q}, \mathbf{k}\rangle \rvert$, and define head $h$'s three projections as

$$
Q_h: \mathbf{r}(y_t) \mapsto \begin{pmatrix} t - h \\ 1 \end{pmatrix},
\qquad
K: \mathbf{r}(y_j) \mapsto \begin{pmatrix} -1 \\ j \end{pmatrix},
\qquad
V: \mathbf{r}(y_j) \mapsto \llbracket y_j \rrbracket .
$$

All three are linear, so they are legal projections. Now compute the score:

$$
f(\mathbf{q}_t, \mathbf{k}_j)
= -\left\lvert \left\langle \begin{pmatrix} t-h \\ 1\end{pmatrix}, \begin{pmatrix} -1 \\ j \end{pmatrix}\right\rangle \right\rvert
= -\big\lvert\, j - (t-h) \,\big\rvert .
$$

The score is minus the **distance from $j$ to the target position**, so it is maximal, and equal to $0$, exactly when $j = t-h$. Hard attention therefore puts all its weight on that one position and the head returns $\llbracket y_{t-h}\rrbracket$.

![At step 12 with head 3, the query is (9, 1) and each position j exposes the key (minus 1, j). The scores form a V shape rising from minus 8 to 0 at position 9 and falling to minus 2 at position 11, so hard attention puts weight one on position 9 and zero everywhere else. Heads 1 to n minus 1 run this in parallel with different offsets, between them naming the whole n-gram.|700](../../../../assets/transformer-expressiveness/ngram-head-lookup.svg)

Two mechanisms here are worth keeping.

The **constant $1$** in the representation is what makes an inner product compute a *difference of positions*. Pairing a constant in one vector against an index in the other, in opposite slots, turns a bilinear form into subtraction. This is the standard way to make attention address relative position, and it shows up again in the hand-built heads on [[induction-heads]].

More importantly, **the key carries only the position and the value carries only the symbol**. The head is a lookup with the address and the payload in separate channels: the score decides *which slot*, the value decides *what comes back*. That separation is the reusable idea, and it is exactly what the two-layer circuit in [[induction-heads]] composes to get indirection.

### The heads together name the n-gram

Run $n-1$ heads in parallel with $h = 1, \dots, n-1$. Only the query differs between them, since only the query knows which offset it is hunting for. Note that the keys and values are shared, so a single set of projections serves every head.

Concatenating their outputs gives a vector of length $\lvert\overline{\Sigma}\rvert (n-1)$,

$$
\mathbf{v} = \begin{pmatrix} \llbracket y_{t-1} \rrbracket \\ \vdots \\ \llbracket y_{t-n+1} \rrbracket \end{pmatrix},
$$

which is **multi-hot**: it names each of the $n-1$ context symbols separately, but it is not yet a name for the n-gram as a single object. Converting it into the one-hot encoding of the whole n-gram is a conjunction, "position $1$ holds this symbol **and** position $2$ holds that one **and** ...", which one linear map followed by a threshold performs. It is the same trick a neuron uses to compute an AND, and the same one the Minsky construction on [[rnn-expressiveness]] leans on.

### The last step is a lookup table

Once the context is a one-hot vector, the model can index a table. Set the unembedding $\mathbf{W}_u$ so that the column belonging to each n-gram holds the log-probabilities that the n-gram model assigns to the next symbol given that context. Then

$$
\mathrm{softmax}\big(\mathbf{W}_u \, \mathrm{enc}_{\mathcal{T}}(\mathbf{y}_{<t})\big)_{y_t} = p_{\mathrm{SM}}\big(y_t \mid y_{t-n+1}, \dots, y_{t-1}\big),
$$

which is the n-gram model's conditional exactly, not approximately. The two models define the same distribution over $\Sigma^*$, with no augmented alphabet anywhere.

:::note What the construction actually demonstrates
Simulating an n-gram model is a modest achievement in absolute terms. n-gram models sit at the very bottom of the hierarchy, below the regular languages, and the construction uses a fixed window and no state.

Its interest is that it is the **only** transformer result available at full model equivalence. Everything stronger, including Turing completeness, is bought with an augmented alphabet and therefore only homomorphism equivalence. That is the honest summary of where the theory stands, and it is a much weaker position than the recurrent case, where the finite-state and Turing-complete results both match languages directly.
:::

## What is settled and what is not

Read together, the results say less than their headlines suggest.

| Claim | Attention | Equivalence | Status |
| --- | --- | --- | --- |
| Simulates any n-gram model | hard | model | proved, direct |
| Cannot recognize $\mathrm{First}$, $\mathrm{Parity}$, $\mathrm{Dyck}$ | unique hard | model | proved |
| Recognizes them, uselessly | soft | model | possible, confidence decays to $1$ bit per symbol |
| Turing complete | hard, infinite precision | homomorphism | proved, with the state written into the output |

The gap in the middle is the interesting part. Between "the bottom of the subregular hierarchy, cleanly" and "everything computable, if you may keep notes in the margin", the theory is thin. This is also where the practical questions live, since real models use soft attention at finite precision, a combination the strong results do not cover.

:::warning The published section stops early
The compiled 2024 notes end §5.4 immediately after the n-gram construction, and the text that follows promises subsections it never delivers, saying the ascent through finite-state, context-free, and computable languages continues "in the next subsections". Those subsections exist in the LaTeX source but are switched off in the published build, so the promised climb is absent from the document.

The suppressed material carries two results worth knowing about. The finite-state construction is **stronger than its recurrent counterpart**: a transformer can simulate *any* probabilistic finite-state automaton, including non-deterministic ones, whereas the Minsky construction on [[rnn-expressiveness]] reaches only the deterministic ones. And the pushdown and Turing constructions extend the same augmented-alphabet technique upward. Both are unpublished drafts rather than settled exposition, so they are recorded here as pointers, not as established results.
:::
