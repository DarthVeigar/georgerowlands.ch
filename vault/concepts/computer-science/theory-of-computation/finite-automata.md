---
title: Finite automata
type: concept
created: 2026-07-01
updated: 2026-07-27
tags: [theory, probability]
status: draft
sources: ["src:affa8c9017", "src:10a7cebef7"]
---

# Finite automata

A finite automaton is the simplest interesting machine: it reads an input string once, left to right, and its entire memory is a single state drawn from a finite set. There is no scratch tape, no counter, nothing but "which of my finitely many states am I in". The [[decision-problems|languages]] such machines can recognize are exactly the **regular languages**, and understanding their limits (what a fixed, finite memory cannot do) is the first real theorem in the theory of computation. See [[pumping-lemma]] for those limits, and [[formal-languages]] for the alphabet and word vocabulary used throughout. Attaching a real-valued weight to each transition, the subject of the second half of this page, turns the yes/no answer into a number. Giving the machine an unbounded stack instead turns it into a pushdown automaton, which recognizes the [[context-free-languages|context-free languages]] one level up.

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

To reason about runs formally, track the machine's state together with the input still unread. A **configuration** is a pair $(q, w) \in Q \times \Sigma^*$. The **start configuration** on input $x$ is $(q_0, x)$, and any configuration $(q, \epsilon)$ with no input left is an **end configuration**.

A single **step** consumes the first letter:

$$
(q, w) \vdash_M (p, x) \iff w = ax,\ a \in \Sigma,\ \text{and}\ \delta(q, a) = p.
$$

A **computation** is a chain of steps $C_0 \vdash_M C_1 \vdash_M \cdots \vdash_M C_n$. On input $x$ it starts at $(q_0, x)$ and, because each step removes one letter, ends after exactly $|x|$ steps in some end configuration $(p, \epsilon)$. The run **accepts** if $p \in F$ and **rejects** otherwise. The language recognized by $M$ is

$$
L(M) = \{ w \in \Sigma^* \mid \text{the run of } M \text{ on } w \text{ ends in an accepting state} \}.
$$

It is convenient to name the state reached after reading a whole word. The **extended transition function** $\hat{\delta}: Q \times \Sigma^* \to Q$ is defined by

$$
\hat{\delta}(q, \epsilon) = q, \qquad \hat{\delta}(q, wa) = \delta(\hat{\delta}(q, w), a),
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

## Weighted automata

Everything above answers one yes/no question per string: is there an accepting run? A **weighted finite-state automaton** (WFSA) attaches a real number to every transition and asks a quantitative question instead, *with what total weight* does the machine accept a string. Membership becomes a number, and the plain machine reappears as the special case where every weight is $0$ or $1$.

That single change is unreasonably productive. Constrain the weights so each state's outgoing choices form a probability distribution and the machine becomes a generator of random strings rather than a recognizer of fixed ones, which is what [[classical-language-models|finite-state language models]] are built on. Everything it computes stays exact, so quantities that are hopeless for a neural model (the expected length of a generated string, the entropy of the machine, the divergence between two of them) come out in closed form. And the same weighted machinery carries over almost unchanged to [[context-free-languages#weighted-grammars|grammars]] one level up, with derivation trees in place of paths.

### From unweighted to weighted

A weighted automaton keeps $\Sigma$ and $Q$ but changes two things:

- every transition carries a **real weight**, becoming a quadruple $q \xrightarrow{a/w} q'$ in $Q \times (\Sigma \cup \{\epsilon\}) \times \mathbb{R} \times Q$, where an $\epsilon$-transition moves between states without consuming a symbol,
- the initial and final *sets* $q_0, F$ give way to two **weight functions** $\lambda, \rho$.

The part worth slowing down on is the second change.

:::note Why $\lambda$ and $\rho$ are functions, not state sets
A WFSA is a tuple $(\Sigma, Q, \delta, \lambda, \rho)$ with **no** start state and **no** accepting set. In their place sit two weighting functions

$$
\lambda : Q \to \mathbb{R}, \qquad \rho : Q \to \mathbb{R}.
$$

The state sets are not gone, they are *recovered*: a state is initial exactly when it carries non-zero initial weight, and final exactly when it carries non-zero final weight,

$$
I = \{q \in Q \mid \lambda(q) \neq 0\}, \qquad F = \{q \in Q \mid \rho(q) \neq 0\}.
$$

Why replace a set by a function? Because the unweighted machine only had to answer *whether* a state starts or ends a run, a one-bit fact a set can store. The weighted machine has to answer *with how much weight* a run starting or ending there counts, and that is a number per state, which is what a function stores. Membership in $I$ is just the special case $\lambda(q) = 1$, and the two-valued world of the unweighted automaton is the special case where every weight is $0$ or $1$.

The names carry the mnemonic. In the weight of a path below, $\lambda$ multiplies on the **l**eft, at the origin, and $\rho$ multiplies on the **r**ight, at the destination.
:::

Graphically the conventions follow the two functions. A transition weight is written after its symbol, `a / w`, on the edge. The **initial weight** $\lambda(q)$ rides on the incoming start arrow, and the **final weight** $\rho(q)$ is written inside the node after a slash. In the automaton below, state $1$ is the only initial state (its start arrow carries $\lambda = 1$) and states $2$ and $3$ are final (drawn as double circles, carrying $\rho = 0.3$ and $\rho = 0.6$).

![A three-state PFSA. State 1 is initial with an incoming arrow labelled lambda equals 1. States 2 and 3 are double-circled final states carrying final weights rho equal to 0.3 and 0.6. Transitions carry symbol-and-weight labels, and at each state the outgoing weights plus the final weight sum to one.|560](../../../assets/finite-automata/pfsa-lambda-rho.svg)

The graph view also invites a matrix view. For each symbol $a$, the **symbol-specific transition matrix** $\mathbf{T}^{(a)}$ has the total weight of $a$-labelled transitions from state $i$ to state $j$ in entry $(i,j)$, and the full **transition matrix** is $\mathbf{T} = \sum_{a \in \Sigma} \mathbf{T}^{(a)}$. This is the object that turns the infinite sum defining the normalizer into a single matrix inverse (see [[vector-spaces]] for the linear-algebra background).

### Paths, stringsum, and allsum

A **path** $\boldsymbol{\pi}$ is a sequence of consecutive transitions. Its **yield** is the concatenation of the symbols along it, and $p(\boldsymbol{\pi})$, $n(\boldsymbol{\pi})$ denote its origin and destination. Weighting a path is a two-step story that the notation makes easy to conflate, so it is worth separating. The **inner weight** multiplies the transition weights,

$$
w_{\mathrm{I}}(\boldsymbol{\pi}) = \prod_{i=1}^{|\boldsymbol{\pi}|} w_i ,
$$

and the **full path weight** wraps it in the endpoint weights,

$$
w(\boldsymbol{\pi}) = \lambda\big(p(\boldsymbol{\pi})\big)\, w_{\mathrm{I}}(\boldsymbol{\pi})\, \rho\big(n(\boldsymbol{\pi})\big).
$$

This is where $\lambda$ on the left and $\rho$ on the right earn their names, and where the "product over transitions" lives.

A string, by contrast, is scored by a **sum**, and keeping the two operations straight is the whole game. A single string can be the yield of several paths whenever the machine is non-deterministic, so the weight it receives, its **stringsum**, adds up the weights of *all* paths that yield it,

$$
\mathcal{A}(\mathbf{y}) = \sum_{\boldsymbol{\pi} \in \Pi(\mathcal{A}, \mathbf{y})} w(\boldsymbol{\pi}) ,
$$

where $\Pi(\mathcal{A}, \mathbf{y})$ is the set of paths with yield $\mathbf{y}$. The product runs *inside* one path over its transitions, and the sum runs *across* the paths. When the automaton is deterministic there is at most one such path, so the sum collapses to a single term, which is why determinism makes these quantities cheap. The $(\mathbf{y}, \mathcal{A}(\mathbf{y}))$ pairs form the **weighted language** of $\mathcal{A}$, and a weighted language is **weighted regular** when some WFSA realizes it.

Summing over all strings at once gives the **allsum**, the total weight the machine puts on everything,

$$
Z(\mathcal{A}) = \sum_{\mathbf{y} \in \Sigma^*} \mathcal{A}(\mathbf{y}) = \sum_{\boldsymbol{\pi} \in \Pi(\mathcal{A})} w(\boldsymbol{\pi}) .
$$

The second equality is the key observation: ranging over all strings and then over the paths that yield each one enumerates every path in the machine exactly once. A cyclic automaton has infinitely many paths, so this is an infinite sum and **need not be finite**. When it is finite the automaton is **normalizable**, $Z(\mathcal{A}) < \infty$, and normalizability is precisely the condition that lets the machine be turned into a distribution.

### Computing the allsum

The allsum looks intractable, an infinite sum over paths. The way in is to stop asking about the machine as a whole and ask about one state. The **allsum at a state** $q$ is the total weight of everything the machine can still do from there,

$$
Z(\mathcal{A}, q) = \sum_{\boldsymbol{\pi} \,\text{ from }\, q} w_{\mathrm{I}}(\boldsymbol{\pi})\,\rho\big(n(\boldsymbol{\pi})\big) ,
$$

with no $\lambda$ factor, since the run is already under way. Standing in $q$ the machine has exactly two kinds of future: stop here, worth $\rho(q)$, or take one outgoing transition and face the same question from its destination. That is a recursion.

:::note The allsum decomposes over states
$$
Z(\mathcal{A}, q) = \rho(q) + \sum_{q \xrightarrow{a/w} q'} w\, Z(\mathcal{A}, q') .
$$

Each path out of $q$ starts with exactly one transition, so grouping the paths by that first transition partitions them, and the empty path contributes $\rho(q)$ on its own. The machine's allsum is then whatever the initial weights make of these, $Z(\mathcal{A}) = \sum_q \lambda(q) Z(\mathcal{A}, q)$.
:::

The shape of that equation is worth a second look, because it is the whole difference between this level of the hierarchy and the next. Each term contains **one** $Z$, because a path has one continuation, so the system is linear and solvable in closed form. The [[context-free-languages#the-allsum-of-a-grammar|grammar recursion]] has a *product* of $Z$s in each term, because a derivation tree has several children at once, and a system of polynomial equations has no such solution in general. Branching is what costs the closed form.

Linear means matrices. Collect the per-state allsums into a vector $\mathbf{z}$, the initial and final weights into vectors $\boldsymbol{\lambda}, \boldsymbol{\rho}$, and recall the transition matrix $\mathbf{T}$. The recursion is then $\mathbf{z} = \mathbf{T}\mathbf{z} + \boldsymbol{\rho}$, one row per state, so

$$
\mathbf{z} = (\mathbf{I} - \mathbf{T})^{-1}\boldsymbol{\rho}, \qquad Z(\mathcal{A}) = \boldsymbol{\lambda}^{\top}\mathbf{z} .
$$

The same answer arrives from the path side, which is worth seeing because it explains where the inverse comes from. Summing over paths by length, the total factors as

$$
Z(\mathcal{A}) = \boldsymbol{\lambda}^{\top} \mathbf{T}^{*} \boldsymbol{\rho}, \qquad
\mathbf{T}^{*} = \sum_{d=0}^{\infty} \mathbf{T}^{d},
$$

because $\mathbf{T}^d$ collects the inner weights of all length-$d$ paths. That series is the matrix version of a geometric series, and the same manipulation as in the scalar case gives, whenever the inverse exists,

$$
\mathbf{T}^{*} = (\mathbf{I} - \mathbf{T})^{-1}.
$$

So the normalizer of a finite-state machine is one matrix inversion, cubic in the number of states, $O(|Q|^3)$. This closed form is exactly what the [[context-free-languages#the-allsum-of-a-grammar|grammar case]] loses: a derivation tree can branch, which makes the corresponding equation nonlinear.

:::note When the allsum is finite (the key statement)
The geometric series converges exactly when the **spectral radius** of $\mathbf{T}$, the largest absolute value among its eigenvalues, is below $1$. (The spectral-norm condition $\lVert \mathbf{T} \rVert_2 < 1$ is sufficient but not necessary, since for a non-normal matrix the norm can exceed the radius.) Below that threshold no eigenvalue of $\mathbf{T}$ equals $1$, so $\mathbf{I} - \mathbf{T}$ is invertible, the allsum is finite, and the automaton is normalizable. This single spectral condition is what decides whether a cyclic weighted automaton defines a distribution at all.
:::

Faster algorithms exist for structured machines: linear time for acyclic automata, and a decomposition into strongly connected components for the rest. All of them are **differentiable** in the transition weights, so a WFSA whose weights are produced by a parametrized scorer can be trained end to end by [[gradient-descent|gradient-based learning]], the normalizer and its gradient computed together.

### Probabilistic automata

Not every WFSA defines a distribution. Arbitrary real weights can be negative, so the first restriction is that all weights be **non-negative**. The sharper special case is the **probabilistic** finite-state automaton (PFSA), whose weights are already normalized locally:

$$
\sum_{q \in Q} \lambda(q) = 1, \qquad
\text{and for every } q:\quad \rho(q) + \sum_{q \xrightarrow{a/w} q'} w = 1 .
$$

The first equation makes the initial weights a distribution over where to start. The second makes each state's own choices a distribution: standing in $q$, the machine either follows one of its outgoing transitions or stops, and those options, the outgoing weights **together with** the final weight $\rho(q)$, sum to one. So $\rho(q)$ is the probability of *ending* a run in state $q$, which is why a PFSA needs no special stopping symbol in its alphabet. The machinery for stopping is already there, in $\rho$.

Two structural notions round out the definition and matter for termination below. A state is **accessible** if some non-zero-weighted path reaches it from an initial state, and **co-accessible** if some non-zero-weighted path leaves it for a final state, and a **useful** state is both. **Trimming** deletes the useless states, which changes no string's weight but can drop the per-state sums below one, giving a **substochastic** automaton (the inequality $\rho(q) + \sum w \le 1$ in place of equality).

### Two roads to a distribution, and why they meet

There are two ways to read string weights as probabilities.

In a **PFSA** the stringsum is already a probability, $p_{\mathcal{A}}(\mathbf{y}) = \mathcal{A}(\mathbf{y})$, with no division. Nothing has to be summed over $\Sigma^*$, because every choice along the way was normalized as it was made. The catch is that the resulting probabilities need not sum to one over $\Sigma^*$, which is the termination question below.

In a **general normalizable WFSA** the stringsum is turned into a probability by dividing out the allsum,

$$
p_{\mathcal{A}}(\mathbf{y}) = \frac{\mathcal{A}(\mathbf{y})}{Z(\mathcal{A})} ,
$$

which is a genuine distribution by construction, since the denominator is by definition what the numerator sums to.

These two roads meet. Any normalizable non-negative WFSA can be reweighted into a PFSA defining the same distribution, by an operation called **weight pushing**, and the per-state allsum is exactly what it pushes. Keep every transition and divide each one by the allsum of the state it leaves, having first multiplied in the allsum of the state it enters,

$$
w_L\big(q \xrightarrow{a/w} q'\big) = \frac{w\, Z(\mathcal{A}, q')}{Z(\mathcal{A}, q)},
\qquad
\rho_L(q) = \frac{\rho(q)}{Z(\mathcal{A}, q)},
\qquad
\lambda_L(q) = \frac{\lambda(q) Z(\mathcal{A}, q)}{Z(\mathcal{A})} .
$$

Trimming first is what guarantees the denominators are non-zero. That these weights are locally normalized is the allsum recursion read in reverse, divided through by $Z(\mathcal{A}, q)$,

$$
\rho_L(q) + \sum_{q \xrightarrow{a/w} q'} w_L = \frac{1}{Z(\mathcal{A}, q)}\left[\rho(q) + \sum_{q \xrightarrow{a/w} q'} w\, Z(\mathcal{A}, q')\right] = \frac{Z(\mathcal{A}, q)}{Z(\mathcal{A}, q)} = 1 ,
$$

with $\sum_q \lambda_L(q) = 1$ for the same reason, by the identity $Z(\mathcal{A}) = \sum_q \lambda(q) Z(\mathcal{A}, q)$ above.

That they define the same distribution is a telescoping product along the path. Every **intermediate** state appears twice, once in a numerator as the destination of one transition and once in a denominator as the origin of the next, so for a path running $q_0$ to $q_k$ the whole product collapses to $Z(\mathcal{A}, q_k)/Z(\mathcal{A}, q_0)$. Those two survivors are precisely what the endpoint weights cancel, $Z(\mathcal{A}, q_0)$ against the factor $\lambda_L$ introduced and $Z(\mathcal{A}, q_k)$ against the one in $\rho_L$, leaving a single $Z(\mathcal{A})$ in the denominator:

$$
\lambda_L\big(p(\boldsymbol{\pi})\big) \left[\prod_i w_{L,i}\right] \rho_L\big(n(\boldsymbol{\pi})\big) = \frac{w(\boldsymbol{\pi})}{Z(\mathcal{A})} .
$$

Path weights agree, so stringsums agree, and normalizable WFSAs with non-negative weights and terminating PFSAs are **equally expressive**. The [[context-free-languages#local-and-global-weights-agree|grammar version]] is the same argument with a tree in place of a path, cancelling at internal nodes rather than intermediate states.

### Termination

A globally normalized WFSA puts all its mass on finite strings for free, since dividing by the allsum leaves nothing over. The interesting question is when a locally normalized machine does, and here the answer is clean and structural.

:::note Termination condition
A PFSA halts with probability one, so that its string probabilities sum to $1$ over $\Sigma^*$, if and only if **every accessible state is co-accessible**.
:::

The intuition is a [[markov-chains|Markov chain]] argument. Restrict attention to the accessible states, since the rest carry no probability. Stopping is an absorbing state that every co-accessible state can reach. If every accessible state is also co-accessible, then stopping is the *unique* absorbing state reachable from everywhere, and a standard result on absorbing chains says the process reaches it with probability one. Conversely, an accessible state that could not reach a stop would trap a positive share of the mass forever. The condition is exactly "no accessible dead ends".

For the trimmed, substochastic view there is a matrix statement to match the allsum formula. With $\mathbf{T}'$ the transition matrix of a trimmed substochastic automaton, its spectral radius is below one, so $\mathbf{I} - \mathbf{T}'$ is invertible and the total mass on finite strings is

$$
\boldsymbol{\lambda}'^{\top} (\mathbf{I} - \mathbf{T}')^{-1} \boldsymbol{\rho}' \le 1 ,
$$

the same $(\mathbf{I} - \mathbf{T})^{-1}$ that computed the allsum, now measuring how much probability actually terminates. Read as a [[classical-language-models|language model]], a machine that fails this test is one that generates forever with positive probability, and the failure has a name there, non-tightness.
