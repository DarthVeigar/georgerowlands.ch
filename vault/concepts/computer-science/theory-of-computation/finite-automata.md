---
title: Finite automata
type: concept
created: 2026-07-01
updated: 2026-07-02
tags: [theory]
status: draft
sources: ["src:affa8c9017"]
---

# Finite automata

A finite automaton is the simplest interesting machine: it reads an input string once, left to right, and its entire memory is a single state drawn from a finite set. There is no scratch tape, no counter, nothing but "which of my finitely many states am I in". The [[decision-problems|languages]] such machines can recognize are exactly the **regular languages**, and understanding their limits (what a fixed, finite memory cannot do) is the first real theorem in the theory of computation. See [[pumping-lemma]] for those limits, and [[formal-languages]] for the alphabet and word vocabulary used throughout. Attaching real-valued weights to the transitions turns this machine into the [[finite-state-language-models|finite-state language model]], the probabilistic reading that underlies n-gram models.

## The deterministic model

A **deterministic finite automaton** (DFA) is a 5-tuple $M = (Q, \Sigma, \delta, q_0, F)$:

- $Q$: a finite set of **states**,
- $\Sigma$: the input alphabet,
- $q_0 \in Q$: the **start state**,
- $F \subseteq Q$: the set of **accepting states**,
- $\delta: Q \times \Sigma \to Q$: the **transition function**. $\delta(q, a) = p$ means "in state $q$, on reading letter $a$, move to state $p$".

"Deterministic" means $\delta$ gives *exactly one* next state for each (state, letter) pair, so the machine's whole run is fixed by the input. It is naturally drawn as a graph: nodes are states, and an edge from $q$ to $p$ labeled $a$ means $\delta(q, a) = p$. The start state has an incoming arrow from nowhere; accepting states are drawn as double circles.

:::example An automaton for even length
$L = \{ w \in \{0,1\}^* \mid |w|_0 + |w|_1 \equiv 0 \pmod 2 \}$, the strings of even length, needs just two states: "seen an even number of letters" (accepting) and "seen an odd number". Every letter flips between them (**Lemma 3.1**).

![DFA with two states, $q_0$ (even, accepting) and $q_1$ (odd), each transition on 0 or 1 flipping to the other state](../../../assets/finite-automata/parity-dfa.svg)

The one bit of memory it keeps is the parity of the count. Anything needing to remember *more* than a bounded amount, like matching an unbounded number of `0`s against `1`s, is beyond a DFA.
:::

## How a run is defined precisely

To reason about runs formally, track the machine's state together with the input still unread. A **configuration** is a pair $(q, w) \in Q \times \Sigma^*$. The **start configuration** on input $x$ is $(q_0, x)$, and any configuration $(q, \lambda)$ with no input left is an **end configuration**.

A single **step** consumes the first letter:

$$
(q, w) \vdash_M (p, x) \iff w = ax,\ a \in \Sigma,\ \text{and}\ \delta(q, a) = p.
$$

A **computation** is a chain of steps $C_0 \vdash_M C_1 \vdash_M \cdots \vdash_M C_n$. On input $x$ it starts at $(q_0, x)$ and, because each step removes one letter, ends after exactly $|x|$ steps in some end configuration $(p, \lambda)$. The run **accepts** if $p \in F$ and **rejects** otherwise. The language recognized by $M$ is

$$
L(M) = \{ w \in \Sigma^* \mid \text{the run of } M \text{ on } w \text{ ends in an accepting state} \}.
$$

It is convenient to name the state reached after reading a whole word. The **extended transition function** $\hat{\delta}: Q \times \Sigma^* \to Q$ is defined by

$$
\hat{\delta}(q, \lambda) = q, \qquad \hat{\delta}(q, wa) = \delta(\hat{\delta}(q, w), a),
$$

so $\hat{\delta}(q_0, w)$ is the state $M$ ends in after reading $w$ from the start, and $L(M) = \{ w \mid \hat{\delta}(q_0, w) \in F \}$.

## Regular languages

The class of languages some DFA recognizes is

$$
\mathcal{L}_{EA} = \{ L(M) \mid M \text{ is a DFA} \},
$$

called the **regular languages**. A language is *regular* exactly when a finite amount of memory suffices to decide it. Every regular language is [[decision-problems|recursive]] (the DFA is a total, always-halting decider), but the converse fails, which is what [[pumping-lemma]] proves.

### States as classes of words

A DFA imposes a useful equivalence on inputs. Group the words by the state they drive the machine into: for a state $p$, let

$$
\mathrm{Kl}[p] = \{ w \in \Sigma^* \mid \hat{\delta}(q_0, w) = p \}.
$$

Since $\hat{\delta}(q_0, \cdot)$ sends each word to exactly one state, these classes **partition** $\Sigma^*$ into at most $|Q|$ blocks, one per reachable state. The machine cannot tell two words in the same class apart: once they reach the same $p$, any continuation $z$ leads both to the same final state. That single observation is the engine of every non-regularity proof, because a fixed automaton has only finitely many classes to work with. See [[pumping-lemma]].

## Closure under set operations: the product construction

Regular languages are closed under union, intersection, and difference (**Lemma 3.2**). The idea is to run two automata $M_1$ and $M_2$ **in parallel** on the same input by making a single state a *pair*: one component remembers where $M_1$ would be, the other where $M_2$ would be. On each letter both components take their own step at once, so one pass tracks both machines.

![A pair state $(q, p)$; on letter $a$ it moves to $(\delta_1(q,a),\ \delta_2(p,a))$, stepping both components at once](../../../assets/finite-automata/product-construction.svg)

Given $M_1 = (Q_1, \Sigma, \delta_1, q_{01}, F_1)$ and $M_2 = (Q_2, \Sigma, \delta_2, q_{02}, F_2)$, build $M = (Q, \Sigma, \delta, q_0, F)$ with

$$
Q = Q_1 \times Q_2, \qquad q_0 = (q_{01}, q_{02}), \qquad \delta((q, p), a) = (\delta_1(q, a),\ \delta_2(p, a)).
$$

The states, start, and transitions are the *same* for all three operations. Only the accepting set $F$ changes, and it just encodes the set operation on "which machine accepts":

- union: $F = (F_1 \times Q_2) \cup (Q_1 \times F_2)$ (either machine accepts),
- intersection: $F = F_1 \times F_2$ (both accept),
- difference: $F = F_1 \times (Q_2 \setminus F_2)$ ($M_1$ accepts, $M_2$ does not).

Complement is the special case $\Sigma^* \setminus L$: just swap accepting and non-accepting states of a DFA for $L$.

:::example Worked example: union and intersection of two DFAs
Take $\Sigma = \{0, 1\}$ and two tiny machines. $M_1$ accepts the strings with an **even number of 0s**: reading a $0$ flips its parity between "even" and "odd", and reading a $1$ leaves it unchanged. $M_2$ is the mirror image for **1s**. Each machine has two states, and its start state is "even" because a count of zero is even.

![$M_1$ with two states even/odd flipping on 0 and looping on 1, and $M_2$ flipping on 1 and looping on 0](../../../assets/finite-automata/product-inputs.svg)

**Step 1: pair the states.** $Q = Q_1 \times Q_2$ has $2 \times 2 = 4$ states, one per combination of the two parities:

$$
(\text{even 0s},\ \text{even 1s}),\quad (\text{even 0s},\ \text{odd 1s}),\quad (\text{odd 0s},\ \text{even 1s}),\quad (\text{odd 0s},\ \text{odd 1s}).
$$

**Step 2: wire the transitions.** Each letter moves both components at once. A $0$ flips $M_1$'s parity and leaves $M_2$'s alone; a $1$ flips $M_2$'s and leaves $M_1$'s. Applying that to every state:

| product state | on $0$ | on $1$ |
| --- | --- | --- |
| (even 0s, even 1s) | (odd 0s, even 1s) | (even 0s, odd 1s) |
| (even 0s, odd 1s) | (odd 0s, odd 1s) | (even 0s, even 1s) |
| (odd 0s, even 1s) | (even 0s, even 1s) | (odd 0s, odd 1s) |
| (odd 0s, odd 1s) | (even 0s, odd 1s) | (odd 0s, even 1s) |

Laid out on a grid this is a clean square: the $0$-edges are vertical (they flip the 0-parity) and the $1$-edges horizontal (they flip the 1-parity), each two-way because flipping a parity twice returns to it. The start state is (even 0s, even 1s).

**Step 3: pick the accepting states.** This is the *only* step that differs between the operations; everything above is shared. The figure shows both accepting sets on the one machine:

![The 4-state product square; 0-edges vertical, 1-edges horizontal; the both-even state double-ringed for intersection, and the three states with at least one even parity shaded for union|500](../../../assets/finite-automata/product-machine.svg)

- **Intersection** $L(M_1) \cap L(M_2)$, even 0s *and* even 1s: accept only where both are even, the single double-ringed state. $F = F_1 \times F_2$.
- **Union** $L(M_1) \cup L(M_2)$, even 0s *or* even 1s: accept where either is even, the three shaded states; only (odd 0s, odd 1s) rejects. $F = (F_1 \times Q_2) \cup (Q_1 \times F_2)$.
- **Difference** $L(M_1) \setminus L(M_2)$, even 0s but *not* even 1s: accept the single state (even 0s, odd 1s). $F = F_1 \times (Q_2 \setminus F_2)$.

**Step 4: trace an input to check.** Run $011$ from the start state, where each letter flips exactly one parity:

$$
(\text{even, even}) \xrightarrow{\,0\,} (\text{odd, even}) \xrightarrow{\,1\,} (\text{odd, odd}) \xrightarrow{\,1\,} (\text{odd 0s, even 1s}).
$$

The string $011$ has one $0$ (odd) and two $1$s (even), so it should be accepted by the union (a 1-count is even) but rejected by the intersection (the 0-count is odd). The end state (odd 0s, even 1s) is shaded but not double-ringed, which says exactly that.
:::

## Nondeterminism

A **nondeterministic finite automaton** (NFA) relaxes the transition function to return a *set* of possible next states:

$$
\delta: Q \times \Sigma \to \mathcal{P}(Q),
$$

where $\mathcal{P}(Q)$ is the power set. At each step the machine may have several moves on the same letter (or none, if $\delta(q, a) = \emptyset$, which kills that branch). An NFA **accepts** $w$ if *at least one* computation on $w$ ends in an accepting state. This is an existential acceptance rule: guess a good sequence of choices and check it. The extended function now tracks the whole set of reachable states,

$$
\hat{\delta}(q, wa) = \bigcup_{r \in \hat{\delta}(q, w)} \delta(r, a).
$$

A run therefore fans out into a **computation tree**: each choice branches, dead ends prune themselves, and the input is accepted if any leaf lands in an accepting state. The picture below runs the NFA "ends in $1$" (state $q_0$ loops on $0$ and $1$, and on a $1$ may also move to the accepting $q_1$) on the input $11$. The key observation, the one determinization is built on, is that *what matters at each level is only the set of states currently reachable*, written on the right:

![Computation tree of the ends-in-1 NFA on input 11: the root branches on each 1 into two configurations, one branch dies where the transition is empty, and a leaf reaches the accepting state; beside each level is the set of active states $\{q_0\}$ then $\{q_0, q_1\}$ then $\{q_0, q_1\}$|720](../../../assets/finite-automata/computation-tree.svg)

## Determinization: NFAs are no more powerful

Nondeterminism adds no new languages (**Satz 3.2**): every NFA has an equivalent DFA, so

$$
\mathcal{L}_{NEA} = \mathcal{L}_{EA}.
$$

The **subset construction** (powerset construction) makes it concrete. Since an NFA is really "in a *set* of states at once", let the DFA's single state *be* that set. A DFA state $\langle P \rangle$ stands for a subset $P \subseteq Q$; reading $a$ advances every member and unions the results:

$$
\delta_A(\langle P \rangle, a) = \Big\langle \textstyle\bigcup_{p \in P} \delta_M(p, a) \Big\rangle.
$$

The start state is $\langle \{q_0\} \rangle$, and a subset accepts if it contains any NFA accepting state ($P \cap F \neq \emptyset$). Sweeping outward from the start subset (a breadth-first exploration of reachable subsets) yields the DFA.

![An NFA for strings ending in 1 with two states, and its subset-construction DFA whose states are the sets of active NFA states|520](../../../assets/finite-automata/subset-construction.svg)

Reading it off the tables makes the mechanical part explicit. The NFA's transition function maps each state and letter to a *set*:

| NFA state | on $0$ | on $1$ |
| --- | --- | --- |
| $q_0$ (start) | $\{q_0\}$ | $\{q_0, q_1\}$ |
| $q_1$ (accept) | $\emptyset$ | $\emptyset$ |

The DFA table starts from $\{q_0\}$ and, for each subset already reached, unions the NFA rows of its members; any new subset it produces is added and processed in turn. Here only two subsets are ever reachable, so the DFA has two states, and the accepting one is the subset containing $q_1$:

| DFA state (subset) | on $0$ | on $1$ |
| --- | --- | --- |
| $\{q_0\}$ (start) | $\{q_0\}$ | $\{q_0, q_1\}$ |
| $\{q_0, q_1\}$ (accept) | $\{q_0\}$ | $\{q_0, q_1\}$ |

:::warning Same power, but a size blow-up
Equivalent does not mean same size. A subset of $Q$ can be any of $2^{|Q|}$ sets, so determinizing may cost exponentially many states. And the blow-up is sometimes unavoidable: for the language $L_k$ of strings whose $k$-th letter from the end is fixed, *every* DFA needs at least $2^k$ states (**Lemma 3.6**), while a small NFA guesses the position. So the same argument style also proves lower bounds on the number of states a DFA must have.
:::

:::proof Why $L_k$ needs $2^k$ DFA states
Let

$$
L_k = \{ w \in \{0,1\}^* \mid \text{the } k\text{-th symbol from the end of } w \text{ is } 1 \}.
$$

A DFA for $L_k$ must distinguish all $2^k$ binary words of length $k$. Take two different length-$k$ words $u$ and $v$, and let position $j$ be one place where they differ. Append $z = 0^{j-1}$. In $uz$ and $vz$, the $k$-th symbol from the end is exactly the $j$-th symbol of the original length-$k$ word, so one of $uz, vz$ is in $L_k$ and the other is not. Therefore $u$ and $v$ cannot lead to the same DFA state. Since there are $2^k$ choices for $u$, at least $2^k$ states are necessary.
:::
