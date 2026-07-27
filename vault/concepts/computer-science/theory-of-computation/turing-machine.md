---
title: Turing machine
type: concept
created: 2026-07-02
updated: 2026-07-27
tags: [theory]
status: draft
sources: ["src:affa8c9017"]
---

# Turing machine

A Turing machine is a [[finite-automata|finite automaton]] given one extra thing: an unbounded read/write tape it can use as memory. That single addition is enough to capture *everything* we mean by "algorithm". Where a finite automaton has only its current state to remember the past, a Turing machine can write notes to itself and re-read them, so it can count, match, and compute without bound. It is the model that makes the informal "recursive" of [[decision-problems]] precise, and, because natural attempts to strengthen it add no power, the anchor for the Church-Turing thesis and the undecidability results that follow.

## The model

A Turing machine has three parts:

- a **finite control** (the program), a finite set of states,
- an **infinite tape** divided into cells, used both to hold the input and as scratch memory,
- a **read/write head** that scans one cell and can move left or right.

![A Turing machine: an infinite tape with a left endmarker in cell 0 and input symbols, a read/write head over one cell, and a finite control box below|600](../../../assets/turing-machine/tm-schematic.svg)

The tape's leftmost cell holds a fixed **endmarker** $\triangleright$ that the head may never move past, which keeps the tape one-sided for simpler analysis. The tape stays infinite to the right, and every cell not yet written holds the **blank** symbol $\sqcup$. One elementary step reads the state $q$ and the scanned symbol, then does three things at once: change to a new state $p$, write a symbol $y$ in the current cell, and move the head left ($L$), right ($R$), or not at all ($N$).

## Definition

A **Turing machine** (TM) is a 7-tuple $M = (Q, \Sigma, \Gamma, \delta, q_0, q_{\text{accept}}, q_{\text{reject}})$:

- $Q$: a finite set of **states**,
- $\Sigma$: the **input alphabet** (with $\triangleright, \sqcup \notin \Sigma$),
- $\Gamma$: the **tape alphabet**, with $\Sigma \subseteq \Gamma$ and $\triangleright, \sqcup \in \Gamma$,
- $q_0 \in Q$: the **start state**,
- $q_{\text{accept}}, q_{\text{reject}} \in Q$: the **accepting** and **rejecting** states ($q_{\text{accept}} \neq q_{\text{reject}}$),
- $\delta: (Q \setminus \{q_{\text{accept}}, q_{\text{reject}}\}) \times \Gamma \to Q \times \Gamma \times \{L, R, N\}$: the **transition function**.

The transition function is constrained so the endmarker is never destroyed or crossed: on reading $\triangleright$, the machine must rewrite $\triangleright$ and move $R$ or $N$. A single $q_{\text{accept}}$ and $q_{\text{reject}}$ (rather than sets) costs nothing, since several halting states can be merged into one, and it simplifies every later argument.

## Configurations, steps, and computations

To reason about a run, capture the whole instantaneous state of the machine. A **configuration** records the state, the tape contents, and the head position. Formally it is an element of

$$
\mathrm{Konf}(M) = \{\triangleright\}\,\Gamma^*\, Q\, \Gamma^* \,\cup\, \{\triangleright\}\,\Gamma^*,
$$

read as "endmarker, left part of the tape, the state written immediately before the scanned cell, right part of the tape". The **start configuration** on input $w$ is $\triangleright\, q_0\, w$: the head is in state $q_0$ and scans the first symbol of $w$ (or a blank if $w = \epsilon$), with the endmarker just to its left.

A **step** $\vdash_M$ applies $\delta$ once. If $\delta(q, a) = (p, b, D)$ and the head scans $a$ in state $q$, the step rewrites $a$ as $b$, switches to $p$, and moves the head per $D$. Moving right off the written region simply exposes a fresh blank $\sqcup$, which is how the tape "grows".

A **computation** is the sequence of configurations $C_0 \vdash_M C_1 \vdash_M \cdots$ starting from the start configuration. Unlike a finite automaton, it need not stop. Exactly one of three things happens:

- it reaches $q_{\text{accept}}$: an **accepting** computation,
- it reaches $q_{\text{reject}}$: a **rejecting** computation,
- it runs forever: a **non-halting** computation.

The language of $M$ collects the accepted inputs:

$$
L(M) = \{ w \in \Sigma^* \mid M \text{ reaches } q_{\text{accept}} \text{ on } w \}.
$$

## Recognizable vs decidable

The possibility of looping forever splits the languages into two classes, and the difference is the whole subject of computability.

- $L$ is **recursively enumerable** (also *recognizable*, or *semi-decidable*) if $L = L(M)$ for some TM $M$. On a word in $L$ the machine must accept. On a word not in $L$ it may reject *or run forever*. The class is $\mathcal{L}_{RE} = \{ L(M) \mid M \text{ is a TM} \}$.
- $L$ is **recursive** (also *decidable*) if $L = L(M)$ for a TM $M$ that **halts on every input**: it accepts every $w \in L$ and rejects every $w \notin L$, never looping. The class is $\mathcal{L}_{R} = \{ L(M) \mid M \text{ always halts} \}$.

Every decider is in particular a recognizer, so $\mathcal{L}_R \subseteq \mathcal{L}_{RE}$. The inclusion is strict: some languages can be recognized but not decided, which the [[undecidability|diagonal and halting]] arguments make precise. "Recursive" here is exactly the informal "recursive / algorithmically solvable" of [[decision-problems]]. The Turing machine is what turns that phrase into a definition.

:::note Deciding versus recognizing
A recognizer is allowed to be shy about "no": it may keep searching forever rather than ever reject. A decider must always commit to yes or no. That gap, halting versus maybe-halting, is the source of every undecidability result.
:::

## Computing functions

Turing machines do more than answer yes/no. They compute. $M$ **computes a function** $F: \Sigma^* \to \Gamma^*$ if, started on any $x$, it halts with the tape holding exactly $F(x)$ and the head back at the left end,

$$
\triangleright\, q_0\, x \;\vdash_M^*\; \triangleright\, q_{\text{accept}}\, F(x).
$$

$F$ is **(totally) computable** if some TM computes it and halts on every input. This is the function-level twin of decidability, and it is how reductions later transform one problem into another.

:::example A language a TM can decide but a DFA cannot
Let

$$
L_{\text{middle}} = \{ w \in \{0,1\}^* \mid w = x1y \text{ with } |x| = |y| \}.
$$

The word is accepted exactly when its middle symbol is `1`, so the input length must be odd. A finite automaton cannot remember enough to locate the middle of an arbitrarily long word. A Turing machine can: first check that the length is odd, then mark one symbol from the left and one from the right repeatedly until one unmarked middle cell remains, and accept iff that cell contains `1`.
:::

## Robustness: many models, one power

The definition above looks arbitrary in its details (one tape, deterministic moves), but the model is remarkably stable: the natural ways to make it more powerful all turn out to compute exactly the same languages. Two variants matter most, and both collapse back to the basic machine.

### Multi-tape machines

A **multi-tape Turing machine** (MTM), or $k$-tape machine, keeps the input on a separate read-only **input tape** (bracketed by a left endmarker $\triangleright$ and a right endmarker $\$$) and adds $k$ **work tapes**, each with its own read/write head that moves independently.

![A multi-tape machine: a read-only input tape with endmarkers on top, one finite control, and k work tapes below, each with its own head|460](../../../assets/turing-machine/multitape.svg)

This is the realistic model, closer to a real computer where storage and input are separate, and it is the one [[computational-complexity|complexity theory]] uses because time and space are measured more faithfully on it. For deciding *what* is computable, though, the extra tapes are only a convenience.

:::example Why multiple tapes are convenient
The language

$$
L_{=} = \{ w\#w \mid w \in \{0,1\}^* \}
$$

is easy to picture on a multi-tape machine. Copy the part before `#` to a work tape, then scan the part after `#` while moving along the work tape and comparing symbols. The same language is decidable by a one-tape TM too, but the multi-tape version matches the algorithm we would naturally write.
:::

### Everything reduces to one tape

Two simulations bring the extra tapes back to the basic model:

- **One tape suffices** (**Lemma 4.1**). A single-tape machine that wants a separate work area just copies the input onto the tape first, then computes, so using the tape both to read and to scribble is no stronger than the definition already allows.
- **Many tapes reduce to one** (**Lemma 4.2**). A $k$-tape machine $A$ is simulated by a one-tape machine $B$ that stores all $k+1$ tapes stacked as **tracks** on its single tape, using an enlarged alphabet: two tracks per tape, one for the contents and one carrying a single marker for that tape's head position.

![One tape split into tracks: each of the input and k work tapes becomes a content track plus a head-marker track, all held on B's single tape|560](../../../assets/turing-machine/tracks.svg)

To simulate one step of $A$, machine $B$ sweeps across the used portion of its tape to read the $k+1$ marked symbols, then sweeps back applying $A$'s transition, updating each track's contents and moving each head marker. It uses the same amount of tape, just a "taller" alphabet. Together these give **Satz 4.1**: the single-tape and multi-tape models are **equivalent**, recognizing exactly the same languages.

:::note What "equivalent machines" means
Two machines are equivalent when, on every input, they agree on all three outcomes: both accept, both reject, or both run forever. Two *models* are equivalent when every machine of one has an equivalent machine in the other. Equivalence is about the result, not the running time.
:::

### Nondeterministic machines

A **nondeterministic Turing machine** (NTM) relaxes the transition function to offer a *set* of possible moves,

$$
\delta: (Q \setminus \{q_{\text{accept}}, q_{\text{reject}}\}) \times \Gamma \to \mathcal{P}(Q \times \Gamma \times \{L, R, N\}),
$$

exactly as a [[finite-automata|nondeterministic finite automaton]] does. A run is now a branching **computation tree** $T_{M,x}$: the root is the start configuration, and each configuration's children are its possible successors. The machine **accepts** $x$ if *some* branch reaches $q_{\text{accept}}$. Other branches may reject or run forever.

:::example Nondeterminism as a useful guess
For

$$
L_{\neq} = \{ x\#y \mid x,y \in \{0,1\}^*,\ x \neq \epsilon,\ x \neq y \},
$$

an NTM can guess why the two sides differ. One accepting branch may guess a position where both sides exist but contain different bits. Another may guess that one side ends earlier. The branch then verifies only that local witness. If $x = y$, no possible guess verifies a difference, so every branch rejects. This example shows the acceptance rule: one successful certificate is enough.
:::

![A nondeterministic computation tree. The root is the start configuration and branches at each step, some leaves are accepting, some are rejecting, and one path runs forever.|560](../../../assets/turing-machine/ntm-tree.svg)

Nondeterminism does not enlarge the class of recognizable languages either (**Satz 4.2**): every NTM $M$ has an equivalent deterministic TM $A$. The construction searches the computation tree **breadth-first**, level by level (using the extra tapes just shown to be free): write the root, check the current level for an accepting configuration, otherwise expand every configuration on the level into its successors, and repeat.

Breadth-first, not depth-first, is essential: a single branch might run forever, and depth-first search could disappear down it and miss an accepting branch elsewhere. Sweeping level by level guarantees that if any accepting configuration exists at finite depth, the search reaches it. As a bonus, if $M$ has no infinite computations on the words it rejects, then $A$ always halts, so it *decides* what $M$ recognizes. The one catch is cost: the deterministic simulation can take exponentially longer, which is exactly the tension studied for the [[computational-complexity|classes P and NP]], and a difference in efficiency, not in what is computable.

## The Church-Turing thesis

Every reasonable attempt to strengthen the model, more tapes, two-way infinite tapes, extra heads, nondeterminism, or random access, computes exactly the same languages. That empirical robustness is what the thesis distills:

:::quote Church-Turing thesis
Turing machines formalize the intuitive notion of "algorithm": the recursive languages (the decidable problems) are precisely the problems solvable by any mechanical procedure whatsoever.
:::

The thesis is not a theorem, it cannot be, since "mechanical procedure" is informal, but no counterexample has ever been found. It is what lets us describe an algorithm in plain prose and take for granted that a Turing machine could carry it out.

## Encoding a machine as a string

A Turing machine is a finite object, so it can be written down as a string, and this "machine as data" view is what powers self-reference. Fix a binary code for each piece: number the states and tape symbols and give each, along with the moves $L, R, N$, a short codeword (for example $\mathrm{Code}(q_i) = 1 0^i 1 1$, $\mathrm{Code}(A_j) = 1 1 0^j 1 1$), then list the transition table. A homomorphism maps the result down to $\{0, 1\}^*$, giving the **encoding** $\mathrm{Kod}(M)$, and

$$
\mathrm{KodTM} = \{ \mathrm{Kod}(M) \mid M \text{ is a TM} \} \subseteq (\Sigma_{\text{bool}})^*.
$$

Because $\mathrm{KodTM}$ is a subset of $(\Sigma_{\text{bool}})^*$ it is [[formal-languages|countable]]: listing $(\Sigma_{\text{bool}})^*$ in canonical order and keeping the valid encodings gives an $i$-th Turing machine $M_i$ for every $i$.

Two helper functions are total computable because the encoding is finite and syntactic:

- $\mathrm{Valid}(x)$ checks whether $x$ is a well-formed TM encoding.
- $\mathrm{Gen}(i)$ enumerates binary strings in canonical order, counts valid encodings, and returns the $i$-th one, $\mathrm{Kod}(M_i)$.

Encoding programs as binary strings is the same move that defines [[kolmogorov-complexity]], and here it sets up a machine that reads another machine's code and runs it, the [[undecidability|universal machine]] behind the undecidability theorems.
