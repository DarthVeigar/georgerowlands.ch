---
title: Probability Spaces
type: concept
created: 2026-07-03
updated: 2026-07-15
tags: [math, probability, theory]
status: draft
sources: ["src:ab7f426fc9", "src:73dc53b763", "src:6f36d06d5c", "src:7681d21f68"]
---

# Probability spaces

Many systems are too complex to describe outcome by outcome: the motion of water molecules, the stock market, a quantum measurement. Instead of a deterministic model we use a **probabilistic model**, built on the rules of probability theory. The central object is the **probability space**, a triple

$$
(\Omega, \mathcal{F}, \mathbb{P})
$$

with three parts, each defined below:

- the **sample space** $\Omega$, the set of all possible outcomes,
- the **event space** $\mathcal{F}$, the collection of events we can assign probabilities to,
- the **probability measure** $\mathbb{P}$, which assigns each event a number in $[0, 1]$.

This page defines each part and the axioms tying them together. It is the foundation for [[conditional-probability]] and [[independence]], and the equally-likely (Laplace) case is where [[combinatorics]] does the counting.

## Random experiments

A **random experiment** (or **trial**) is a procedure that can in principle be repeated as often as we like and whose outcomes are **mutually exclusive** and **exhaustive**. Mutually exclusive means only one outcome happens per trial (a coin cannot land heads and tails at once). Exhaustive means the listed outcomes cover every possibility. The defining feature is that the outcome is **not predictable with certainty** in advance, which is exactly why we need probability. Flipping a coin and rolling a die are the standard examples (assumed fair, no cheating).

### Frequentist and Bayesian views

What does "the probability of heads is $0.5$" actually mean? Two interpretations:

- The **frequentist** view defines a probability as the long-run relative frequency of an event over many independent trials. Flip a fair coin many times and the fraction of heads tends to $0.5$. This ties to the [[law-of-large-numbers]].
- The **Bayesian** view treats probability as a degree of belief, formed from prior knowledge and updated as evidence arrives. Useful when repetition is impossible, like the probability that a particular horse wins a particular race.

These notes follow the **axiomatic approach** of Kolmogorov, which is compatible with the frequentist reading. Probabilities are treated as known properties of the experiment (a fair die has $\mathbb{P}(\{i\}) = 1/6$) rather than beliefs to be updated.

## Sample space

The **sample space** $\Omega$ is the set of all possible outcomes of the experiment. Its elements $\omega \in \Omega$ are the mutually exclusive, exhaustive outcomes, called **elementary events** or **states**. For a single coin flip,

$$
\Omega = \{\text{Heads}, \text{Tails}\}
$$

How much detail to include is a modelling choice. If a coin landing on its edge matters, use $\Omega = \{\text{Heads}, \text{Tails}, \text{Side}\}$. If not, agree to ignore that outcome. The space only needs to be exhaustive for the questions being asked.

## Events

We are usually interested not in single outcomes but in **groupings** of them: "the die shows an even number". An **event** is a set of outcomes, that is a subset $A \subseteq \Omega$. After a trial produces outcome $\omega$, we say $A$ **occurred** if $\omega \in A$, and did not occur if $\omega \notin A$. Two events sit at the extremes:

- the **impossible event** is the empty set $\emptyset$, which never occurs,
- the **certain event** is the whole sample space $\Omega$, which always occurs.

:::example
For a six-sided die, $\Omega = \{1,2,3,4,5,6\}$, and events are its subsets:

- even number: $A = \{2,4,6\}$
- divisible by 3: $A = \{3,6\}$
- greater than 2: $A = \{3,4,5,6\}$
- a seven: $A = \emptyset$ (impossible)
- between 1 and 6: $A = \Omega$ (certain)
:::

### The event space is a sigma-algebra

The collection of events we work with is the **event space** $\mathcal{F}$. The obvious choice is the **power set** $\mathscr{P}(\Omega)$, the set of all subsets, but that has $2^{|\Omega|}$ elements and becomes unusable for large or infinite $\Omega$ (and, as shown at the end, is not even a valid choice when $\Omega$ is uncountable). So in general $\mathcal{F}$ is a **sigma-algebra**: a collection of events closed under the operations we need. It must satisfy three axioms:

$$
\Omega \in \mathcal{F} \qquad A \in \mathcal{F} \Rightarrow A^c \in \mathcal{F} \qquad A_1, A_2, \ldots \in \mathcal{F} \Rightarrow \bigcup_{i=1}^{\infty} A_i \in \mathcal{F}
$$

That is: the certain event is included, the collection is closed under **complement**, and it is closed under **countable union**. These guarantee that any event we can describe by combining others through "not", "or", and "and" is itself assigned a probability.

:::example
For the die, some **valid** sigma-algebras:

- $\{\emptyset, \Omega\}$, the smallest one (the trivial sigma-algebra),
- $\mathscr{P}(\Omega)$, the power set, with $2^6 = 64$ events, the largest one,
- $\{\emptyset, \{1,2\}, \{3,4,5,6\}, \Omega\}$.

And some **invalid** ones:

- $\{\emptyset, \{1,2\}, \{3,4,5,6\}\}$ is missing $\Omega$,
- $\{\emptyset, \{1,2\}, \{3,4\}, \{5,6\}, \Omega\}$ is not closed under union ($\{3,4\} \cup \{5,6\}$ is absent),
- $\{\emptyset, \{1,2,4,5,6\}, \Omega\}$ is not closed under complement ($\{3\}$ is absent).
:::

### What closure gives us

The three axioms force more than they state. Since $\Omega \in \mathcal{F}$ and $\Omega^c = \emptyset$, the impossible event is always present. Countable union covers **finite** union too: to take $A \cup B$, pad the sequence with empty sets, $A \cup B \cup \emptyset \cup \emptyset \cup \cdots$, which does not change the union. Intersections come from **De Morgan's laws**, so closure under complement and union gives closure under intersection for free:

$$
A \cap B = (A^c \cup B^c)^c \qquad \bigcap_{i=1}^{\infty} A_i = \Big(\bigcup_{i=1}^{\infty} A_i^c\Big)^c
$$

### Visualizing events

Events are sets, so the set operations (complement, union, intersection, symmetric difference) each have a plain-language reading, and the relations between events (one implies another, two are exclusive, several partition $\Omega$) do too.

![Event operations and their probabilistic meaning: complement is "A does not occur", intersection is "A and B", union is "A or B", symmetric difference is "exactly one of A or B".|520](../../../../assets/probability-spaces/event-operations.png)

![Relations between events: A inside B means A implies B, disjoint circles mean A and B are mutually exclusive, and a tiling of the box is a partition of the sample space.|520](../../../../assets/probability-spaces/event-relations.png)

The full grid below shows every basic combination of two events, including the two **De Morgan** identities in the bottom row, "not (A and B)" equals "(not A) or (not B)", and its dual. (De Morgan is really a set-theoretic identity from [[combinatorics]], but it is used constantly with events.)

![All combinations of two events A and B shaded inside the sample space, ending with the two De Morgan identities.|560](../../../../assets/probability-spaces/set-operations-venn.png)

## Probability measure

So far nothing carries a probability. The **probability measure** $\mathbb{P}$ is the function that assigns each event a number between $0$ (impossible) and $1$ (certain):

$$
\mathbb{P}: \mathcal{F} \to [0,1], \qquad A \mapsto \mathbb{P}(A)
$$

To behave like a probability it must satisfy the **Kolmogorov axioms** (Andrey Kolmogorov, 1933). The first is that the certain event has probability one:

$$
\mathbb{P}(\Omega) = 1
$$

### Countable additivity

The second axiom is **countable additivity** (or **$\sigma$-additivity**): for pairwise disjoint events, the probability of the union is the sum of the probabilities.

$$
\mathbb{P}\Big(\bigcup_{i=1}^{\infty} A_i\Big) = \sum_{i=1}^{\infty} \mathbb{P}(A_i) \quad\text{whenever } A_i \cap A_j = \emptyset \text{ for } i \neq j
$$

This is what lets us compute complex events by breaking them into disjoint pieces, ultimately into individual outcomes.

:::example
For a fair die each outcome has probability $\tfrac{1}{6}$, and disjoint outcomes add:

$$
\mathbb{P}(\{2,4,6\}) = \mathbb{P}(\{2\}) + \mathbb{P}(\{4\}) + \mathbb{P}(\{6\}) = \tfrac{1}{6} + \tfrac{1}{6} + \tfrac{1}{6} = \tfrac{1}{2}
$$
:::

### Complementary events

Because $A$ and $A^c$ are disjoint and cover $\Omega$, their probabilities add to one, which gives the constantly used **complement rule**:

$$
\mathbb{P}(A) + \mathbb{P}(A^c) = \mathbb{P}(\Omega) = 1 \implies \mathbb{P}(A^c) = 1 - \mathbb{P}(A)
$$

### Monotonicity and the union bound

A first consequence is **monotonicity**: a smaller event cannot be more probable than one containing it.

$$
A \subseteq B \implies \mathbb{P}(A) \leq \mathbb{P}(B)
$$

:::proof Monotonicity
If $A \subseteq B$, split $B$ into two disjoint pieces $B = A \cup (B \setminus A)$. Additivity gives $\mathbb{P}(B) = \mathbb{P}(A) + \mathbb{P}(B \setminus A)$, and since $\mathbb{P}(B \setminus A) \geq 0$ we get $\mathbb{P}(A) \leq \mathbb{P}(B)$.
:::

For two events, the exact probability of a union subtracts the double-counted overlap (the inclusion-exclusion rule for two sets, from [[combinatorics]]):

$$
\mathbb{P}(A \cup B) = \mathbb{P}(A) + \mathbb{P}(B) - \mathbb{P}(A \cap B)
$$

Dropping the non-negative overlap term gives a simple upper bound, **subadditivity**, which extends to any countable collection as **Boole's inequality**, better known as the **union bound**:

$$
\mathbb{P}(A \cup B) \leq \mathbb{P}(A) + \mathbb{P}(B) \qquad \mathbb{P}\Big(\bigcup_{i=1}^{\infty} A_i\Big) \leq \sum_{i=1}^{\infty} \mathbb{P}(A_i)
$$

The union bound is one of the most used inequalities in probability: it bounds the chance that *any* of many (possibly overlapping) bad events happens, without needing their intersections.

:::proof Union bound, by induction
The base case $\mathbb{P}(A_1) \leq \mathbb{P}(A_1)$ is trivial. Assume $\mathbb{P}(\bigcup_{i=1}^{n} A_i) \leq \sum_{i=1}^{n}\mathbb{P}(A_i)$. Splitting off the last event and applying subadditivity,

$$
\mathbb{P}\Big(\bigcup_{i=1}^{n+1} A_i\Big) = \mathbb{P}\Big(\big(\bigcup_{i=1}^{n} A_i\big) \cup A_{n+1}\Big) \leq \mathbb{P}\Big(\bigcup_{i=1}^{n} A_i\Big) + \mathbb{P}(A_{n+1}) \leq \sum_{i=1}^{n+1} \mathbb{P}(A_i)
$$

so the bound holds for $n+1$. The infinite case follows by padding with $A_i = \emptyset$ for $i > n$.
:::

:::example Long runs of 1's are rare
Roll a die $n \geq 2$ times. We bound the probability of ever seeing $\ell = \lceil 7 \log n \rceil$ **consecutive** 1's. Let $A_k$ be the event that the block of throws starting at position $k$ is all 1's, so the target event is $A = \bigcup_{k=1}^{n-\ell+1} A_k$. The $A_k$ overlap, so we use the union bound rather than adding. Each block of $\ell$ independent 1's has probability $(1/6)^\ell$, so

$$
\mathbb{P}(A) \leq (n - \ell + 1)\left(\tfrac{1}{6}\right)^{\ell} \leq n \left(\tfrac{1}{6}\right)^{7\log n} = n \cdot n^{-7\log 6} = n^{1 - 7\log 6}
$$

using $a^{b\log n} = n^{b\log a}$. Since $1 - 7\log 6 < 0$, this vanishes as $n$ grows: long runs become negligibly unlikely.
:::

### Continuity

Probability behaves well under limits of nested events. For an **increasing** chain $A_1 \subseteq A_2 \subseteq \cdots$ and a **decreasing** chain $B_1 \supseteq B_2 \supseteq \cdots$,

$$
\lim_{n\to\infty} \mathbb{P}(A_n) = \mathbb{P}\Big(\bigcup_{n=1}^{\infty} A_n\Big) \qquad \lim_{n\to\infty} \mathbb{P}(B_n) = \mathbb{P}\Big(\bigcap_{n=1}^{\infty} B_n\Big)
$$

Growing events approach the probability of their union, shrinking events approach the probability of their intersection, with no jump.

:::proof Continuity
For the increasing case, carve the chain into disjoint "new" pieces $\tilde{A}_1 = A_1$ and $\tilde{A}_n = A_n \setminus A_{n-1}$. These are disjoint with $\bigcup_n A_n = \bigcup_n \tilde{A}_n$, so countable additivity gives

$$
\mathbb{P}\Big(\bigcup_{n=1}^{\infty} A_n\Big) = \sum_{n=1}^{\infty}\mathbb{P}(\tilde{A}_n) = \lim_{N\to\infty}\sum_{n=1}^{N}\mathbb{P}(\tilde{A}_n) = \lim_{N\to\infty}\mathbb{P}(A_N)
$$

The decreasing case follows by complements: $B_n^c$ is increasing, so $\mathbb{P}(\bigcap_n B_n) = 1 - \mathbb{P}(\bigcup_n B_n^c) = 1 - \lim_n \mathbb{P}(B_n^c) = \lim_n \mathbb{P}(B_n)$.
:::

### Inclusion-exclusion

Countable additivity only adds *disjoint* events. For overlapping events the correction is the **inclusion-exclusion principle**, the same alternating sum derived for set sizes in [[combinatorics]], now with $\mathbb{P}$ in place of cardinality:

$$
\mathbb{P}\Big(\bigcup_{i=1}^{n} A_i\Big) = \sum_{i}\mathbb{P}(A_i) - \sum_{i<j}\mathbb{P}(A_i \cap A_j) + \sum_{i<j<k}\mathbb{P}(A_i \cap A_j \cap A_k) - \cdots
$$

It is exact but has $2^n - 1$ terms, so for many events it is often replaced by the cheaper union bound when only an upper estimate is needed.

## Laplace experiments

A **Laplace experiment** is one where every outcome is **equally likely**. For a finite sample space with $|\Omega| = m$ outcomes, each single outcome has the **counting density**

$$
\mathbb{P}(\{\omega_i\}) = \frac{1}{m}
$$

and any event's probability is favorable outcomes over total outcomes:

$$
\mathbb{P}(A) = \frac{|A|}{m}
$$

This is the classical model of probability, and it is exactly where [[combinatorics]] earns its keep: computing $|A|$ and $m$ is a counting problem. Drawing with replacement from an urn so that every ball is equally likely is the prototypical Laplace setup.

:::example
A fair die is a Laplace experiment with $m = 6$. The event "even", $A = \{2,4,6\}$, has

$$
\mathbb{P}(A) = \frac{|A|}{m} = \frac{3}{6} = \frac{1}{2}
$$
:::

## Bernoulli experiments

A **Bernoulli experiment** has exactly **two** outcomes, usually read as success/failure (or hit/miss). A coin flip is the archetype. Unlike a Laplace experiment the two outcomes need not be equally likely: a fair coin is both Bernoulli and Laplace, but a biased coin (or "roll a 6 vs not", success $\tfrac{1}{6}$, failure $\tfrac{5}{6}$) is Bernoulli but not Laplace.

## Choosing the event space

Why bother with sigma-algebras instead of always taking the power set? Because the right event space depends on the size of $\Omega$.

**Finite.** With $\Omega = \{\omega_1, \ldots, \omega_n\}$ the power set is fine. Rolling a fair 20-sided die, $\Omega = \{1, \ldots, 20\}$, $\mathcal{F} = \mathscr{P}(\Omega)$, and $\mathbb{P}(\{\omega_i\}) = \tfrac{1}{20}$.

**Countably infinite.** If $\Omega$ can be listed like $\mathbb{N}$, the power set still works and a probability measure can still sum to one.

:::example
Flip a biased coin (heads with probability $p$) until the first tails, and record the number of flips. Then $\Omega = \mathbb{N} = \{1, 2, 3, \ldots\}$, and getting the first tails on flip $k$ needs $k-1$ heads then a tails:

$$
p_k = p^{k-1}(1-p)
$$

This is a valid measure because the geometric series sums to one, $\sum_{k=1}^{\infty} p^{k-1}(1-p) = 1$.
:::

**Uncountable.** If $\Omega$ cannot be listed, like $[0,1]$ or $\mathbb{R}^n$, the power set is **too big**. Assigning every single point a positive probability would sum past one, and assigning them all zero gives total zero, so a point-by-point sum cannot work. Here we must restrict to a smaller sigma-algebra, the **Borel sigma-algebra** (generated by intervals), and use the **Lebesgue measure** rather than a counting density. This is the reason the sigma-algebra is part of the definition at all: it is the machinery that keeps probability well-defined once the sample space is continuous.

:::example
A droplet lands at a random position in $[0,1]$. The sample space is uncountable, so we take the Borel sigma-algebra and measure events (intervals and their combinations) with the Lebesgue measure, assigning length rather than summing point probabilities.
:::

## Algebras and pre-measures

Two phrases in that last answer were doing a great deal of unexamined work. The Borel sigma-algebra was *generated by* intervals, and the Lebesgue measure was introduced as *length*. Both are promises rather than constructions. A Borel set need not look remotely like an interval, and once it does not, there is no length to read off it. Nor can we write $\mathbb{P}$ down set by set and be done: the sigma-algebra over an uncountable $\Omega$ is vast, and plenty of its members are far too intricate to assign a number by inspection.

What rescues the situation is that we never have to. Probability gets pinned down on a small, tame family of sets where the answer really is obvious, and a theorem then carries it to everything reachable from that family, leaving no choices open. This section builds the two objects the first stage needs, and states the theorem that does the second.

### An algebra weakens exactly one axiom

The small tame family is an **algebra** (or *field*). Set its axioms beside the sigma-algebra axioms from earlier and only the last one moves:

$$
\begin{array}{lll}
\text{sigma-algebra } \mathcal{F}: &
\Omega \in \mathcal{F} &
A \in \mathcal{F} \Rightarrow A^c \in \mathcal{F}
\qquad
A_1, A_2, \ldots \in \mathcal{F} \Rightarrow \textstyle\bigcup_{i=1}^{\infty} A_i \in \mathcal{F}
\\[4pt]
\text{algebra } \mathcal{A}: &
\Omega \in \mathcal{A} &
A \in \mathcal{A} \Rightarrow A^c \in \mathcal{A}
\qquad
A, B \in \mathcal{A} \Rightarrow A \cup B \in \mathcal{A}
\end{array}
$$

So the answer to "closed under finite union *instead of what*" is: instead of **countable** union. A sigma-algebra must absorb an entire infinite sequence $A_1, A_2, A_3, \ldots$ of its members at once. An algebra only has to absorb two at a time, and therefore (by applying the rule repeatedly) any finite number, but it is allowed to break the moment you hand it infinitely many.

That is the only difference. Everything the earlier section derived from closure, such as $\emptyset \in \mathcal{A}$ and closure under intersection via De Morgan, holds for an algebra too, in the finite case. Every sigma-algebra is automatically an algebra. The converse is what fails, and that failure is the entire reason algebras are useful: the weaker demand is one we can actually meet.

:::example An algebra that is not a sigma-algebra
Take $\Omega = (0,1]$ and let $\mathcal{A}$ be all **finite unions of half-open intervals** $(a,b] \subseteq (0,1]$. A typical member:

$$
A = (0.1,\, 0.3] \cup (0.6,\, 0.9]
$$

Check the axioms. $\Omega = (0,1]$ is itself such an interval. Complements stay inside, since cutting finitely many half-open pieces out of $(0,1]$ leaves finitely many half-open pieces:

$$
A^c = (0,\, 0.1] \cup (0.3,\, 0.6] \cup (0.9,\, 1]
$$

And gluing two finite unions of intervals together gives a finite union of intervals. So $\mathcal{A}$ is an algebra. (The half-open convention is what keeps this tidy. With closed intervals the complement of $[0.1, 0.3]$ would be open, and we would need to carry every kind of interval around.)

Now watch countable union break it. Each of the sets $\left(\tfrac{1}{2n+1},\, \tfrac{1}{2n}\right]$ is a single interval, hence in $\mathcal{A}$. Their union is not:

$$
E = \bigcup_{n=1}^{\infty} \left(\tfrac{1}{2n+1},\ \tfrac{1}{2n}\right]
= \left(\tfrac13, \tfrac12\right] \cup \left(\tfrac15, \tfrac14\right] \cup \left(\tfrac17, \tfrac16\right] \cup \cdots
$$

$E$ is an infinite comb of intervals with infinitely many gaps, piling up ever more densely as it approaches $0$. Every member of $\mathcal{A}$ has only *finitely* many gaps, so no member of $\mathcal{A}$ equals $E$. The collection is closed under two-at-a-time union and still loses this set.

This is exactly the trade being made. $\mathcal{A}$ is small enough that we can describe every one of its members in a single phrase, and that is why we will be able to measure them all. It is also too small to be an event space.
:::

### Why "finite unions of" intervals

That example smuggled something past. The sets whose length is genuinely obvious are the **intervals**. So why did $\mathcal{A}$ have to be finite *unions* of them rather than the intervals themselves?

Because the intervals are not an algebra. They contain $\emptyset = (a,a]$ and $\Omega = (0,1]$, and intersecting two of them gives another one,

$$
(a,b] \cap (c,d] = \big(\max(a,c),\ \min(b,d)\big],
$$

but they fail on unions, since $(0, 0.1] \cup (0.5, 0.6]$ is plainly not an interval. What they satisfy instead is weaker and oddly specific: a set difference of two intervals is not an interval, but it is always a *finite union* of them.

$$
(0,1] \setminus (0.3, 0.6] = (0,\, 0.3] \cup (0.6,\, 1]
$$

Cutting one interval out of another leaves the two pieces either side. A collection closed under intersection whose differences break into finitely many members like this is called a **semiring**, and the intervals are the motivating example of one.

So there is a ladder, and each step asks for more:

| collection | $\emptyset$ | $\Omega$ | $A \cap B$ | $B \setminus A$ | $A \cup B$ | $\bigcup_{i=1}^{\infty} A_i$ |
| --- | --- | --- | --- | --- | --- | --- |
| **semiring** | yes | | yes | finite union of members | | |
| **ring** | yes | | yes | yes | yes | |
| **field** (= algebra) | yes | yes | yes | yes | yes | |
| **sigma-field** (= sigma-algebra) | yes | yes | yes | yes | yes | yes |

Reading it as a ladder: a ring is a semiring whose differences land properly inside, a field is a ring that contains the whole space, and a sigma-field is a field that survives infinite unions. The intervals sit at the bottom, closing under finite unions lifts them to a field, and $\sigma(\cdot)$ lifts that to the top.

**On names.** *Field* and *algebra* are the same thing, as are *sigma-field* and *sigma-algebra*. Which you see is a matter of the author's training rather than any difference in content, and the same author often prefers one and defines the other in a footnote. This page says algebra.

The reason to notice that bottom level is that it is where the *judgement* lives. You know the length of an interval. You never separately decide the length of $(0.1, 0.3] \cup (0.6, 0.9]$: once the pieces are disjoint, additivity forces it to be $0.2 + 0.3$. Climbing from semiring to field costs no new opinions, only bookkeeping. The theorem below is the claim that climbing the last step, from field to sigma-field, is also free.

### What a set function can be

Before defining anything on that algebra, it pays to name the properties such a thing can have. A **set function** is any $\mu$ that eats a set and returns a non-negative number. Nothing more. It need not be a measure, and most of the ones below are not.

Four properties, in rough order of strength. Throughout, $A, B$ and the $A_i$ are members of the collection $\mathcal{A}$:

- **Increasing** (or *monotone*): if $A \subseteq B$ then $\mu(A) \le \mu(B)$. A bigger set is not smaller.
- **Additive**: if $A$ and $B$ are disjoint, $\mu(A \cup B) = \mu(A) + \mu(B)$. Two separate pieces add.
- **Countably additive**: if $A_1, A_2, \ldots$ are pairwise disjoint and $\bigcup_i A_i \in \mathcal{A}$, then $\mu\big(\bigcup_i A_i\big) = \sum_i \mu(A_i)$. Infinitely many separate pieces add.
- **Countably subadditive**: if $A_1, A_2, \ldots$ have $\bigcup_i A_i \in \mathcal{A}$, then $\mu\big(\bigcup_i A_i\big) \le \sum_i \mu(A_i)$.

Read the last two side by side, because the difference between them is the hinge of everything that follows. Countable additivity demands the pieces be **disjoint** and demands **equality**. Subadditivity drops the disjointness and settles for an **inequality**, and it settles for exactly the right one: if the pieces are allowed to overlap, then adding up their sizes double-counts the overlaps, so the total can only come out too big. Never too small.

That asymmetry is worth holding onto. **Subadditivity is cheap and additivity is expensive.** Any time you measure something by covering it with pieces you already understand, subadditivity comes for free, because covers overlap. Getting equality out is the hard part, and the theorem below is essentially a story about where it can be had.

With the vocabulary in place the definitions are one-liners. A **measure** is a countably additive set function on a sigma-field with $\mu(\emptyset) = 0$, and it is a **probability measure** when $\mu(\Omega) = 1$, which is the definition from the top of this page in different words. A **pre-measure** is the same thing on an algebra.

### A pre-measure is the same axioms on that smaller domain

A **pre-measure** $\mathbb{P}_0 : \mathcal{A} \to [0,1]$ is, to answer the obvious question directly, the probability measure axioms verbatim, just asked of an algebra:

- $\mathbb{P}_0(\Omega) = 1$,
- if $A_1, A_2, \ldots \in \mathcal{A}$ are disjoint **and $\bigcup_n A_n$ also lies in $\mathcal{A}$**, then $\mathbb{P}_0\big(\bigcup_n A_n\big) = \sum_n \mathbb{P}_0(A_n)$.

Compare these with the two axioms in the [probability measure definition](#probability-measure) above: normalization is identical, and countable additivity is identical apart from the bolded clause. That clause is forced rather than chosen. On a sigma-algebra, $\bigcup_n A_n$ is guaranteed to be an event, so $\mathbb{P}(\bigcup_n A_n)$ always means something. On an algebra it might not be, and an axiom cannot constrain a quantity that is undefined. So the requirement is simply not made in those cases.

It would be easy to read that clause as gutting the axiom and leaving only finite additivity. Enough survives it. Countable unions of algebra members land back in the algebra often enough for the requirement to have real force, as the next example shows.

:::example Length is a pre-measure
Keep $\Omega = (0,1]$ and the interval algebra. Define $\mathbb{P}_0$ on a member as the total length of its pieces:

$$
\mathbb{P}_0\big((0.1, 0.3] \cup (0.6, 0.9]\big) = 0.2 + 0.3 = 0.5
$$

This is the "obvious" part of the recipe. Nobody needs a theory to say how long an interval is. Normalization is immediate, $\mathbb{P}_0\big((0,1]\big) = 1$, and it agrees with the complement computed above: $\mathbb{P}_0(A^c) = 0.1 + 0.3 + 0.1 = 0.5$.

Now for the clause with teeth. The sets $\left(\tfrac{1}{n+1}, \tfrac1n\right]$ for $n = 1, 2, 3, \ldots$ are disjoint members of $\mathcal{A}$, and every $x \in (0,1]$ falls in exactly one of them, so this time the countable union *does* land back in $\mathcal{A}$:

$$
\bigcup_{n=1}^{\infty} \left(\tfrac{1}{n+1},\ \tfrac1n\right]
= \left(\tfrac12, 1\right] \cup \left(\tfrac13, \tfrac12\right] \cup \left(\tfrac14, \tfrac13\right] \cup \cdots
= (0,1]
$$

The axiom therefore applies, and it demands that infinitely many lengths add back to the whole. They do, by telescoping:

$$
\sum_{n=1}^{\infty}\left(\frac1n - \frac{1}{n+1}\right)
= \lim_{N\to\infty}\left(1 - \frac{1}{N+1}\right)
= 1 = \mathbb{P}_0\big((0,1]\big)
$$

Had we defined $\mathbb{P}_0$ in some way that failed here, it would not be a pre-measure and no extension would exist. The escape clause excuses $\mathbb{P}_0$ from the questions it cannot parse, not from the ones it can.
:::

### Carathéodory's extension theorem

We now have length on the comb's pieces but not on the comb. The theorem closes that gap in one step. First the notation.

Given any collection $\mathcal{A}$ of subsets, $\sigma(\mathcal{A})$ denotes the **sigma-algebra generated by** $\mathcal{A}$: the smallest sigma-algebra that contains every member of $\mathcal{A}$. Read $\sigma(\cdot)$ as an operator that takes a rough collection and returns the tidy one built around it.

"Smallest" needs an argument, since it is not obvious that a smallest one exists rather than several incomparable minimal ones. It does, by a trick worth seeing. Intersecting any family of sigma-algebras gives a sigma-algebra: if $\Omega$ is in all of them it is in the intersection, if $A$ is in all of them so is $A^c$, and likewise for countable unions. There is always at least one sigma-algebra containing $\mathcal{A}$, namely the power set. So define

$$
\sigma(\mathcal{A}) \coloneqq \bigcap \{\, \mathcal{F} : \mathcal{F} \text{ is a sigma-algebra over } \Omega,\ \mathcal{A} \subseteq \mathcal{F} \,\}
$$

This is a sigma-algebra, it contains $\mathcal{A}$, and being an intersection it sits inside every sigma-algebra that contains $\mathcal{A}$. Hence: smallest. Note the definition works from *above*, carving $\sigma(\mathcal{A})$ out of the power set, rather than from below by building sets up. There is a reason for that. You cannot reach $\sigma(\mathcal{A})$ by taking complements and countable unions of $\mathcal{A}$ once, or twice, or any finite number of times. Members of $\sigma(\mathcal{A})$ are the sets *reachable* from $\mathcal{A}$, but nobody can hand you the list.

For our interval algebra, $\sigma(\mathcal{A})$ is precisely the **Borel sigma-algebra** on $(0,1]$. This is what "generated by intervals" meant.

With that, the theorem:

:::theorem Carathéodory's extension theorem
Let $\mathcal{A}$ be an algebra over $\Omega$ and $\mathbb{P}_0$ a pre-measure on it. Then there is a probability measure $\mathbb{P}$ on $\sigma(\mathcal{A})$ with

$$
\mathbb{P}(A) = \mathbb{P}_0(A) \quad \text{for every } A \in \mathcal{A},
$$

and $\mathbb{P}$ is the **only** such measure.
:::

Three claims are bundled there, and each is doing work:

- **Existence.** Every set in $\sigma(\mathcal{A})$ gets a number, including the comb, and including sets nobody can picture.
- **Agreement.** On the sets we already had opinions about, the extension does not overrule us. An interval still has its length.
- **Uniqueness.** This is the strongest of the three and the easiest to skim past. It says the extension is not *a* choice but *the* choice. Once you have committed to the length of every interval, the measure of every Borel set is already determined, whether or not anyone has computed it. There is no room left for a second, differently behaved measure that happens to agree on intervals. Your judgement on the tame sets silently fixes everything else.

The intuition behind existence is the part worth carrying away, because it is genuinely simple. To measure an arbitrary set $E$, cover it with countably many sets you *can* measure, add up their sizes, and take the cheapest such cover:

$$
\mathbb{P}^*(E) \coloneqq \inf\left\{ \sum_{n=1}^{\infty}\mathbb{P}_0(A_n)\ :\ A_n \in \mathcal{A},\ E \subseteq \bigcup_{n=1}^{\infty} A_n \right\}
$$

That is the **outer measure**: the least you can spend on intervals to bury $E$ completely. Two of its properties fall out immediately, and they are exactly the cheap ones named above. It is **increasing**, because a subset inherits every cover of its superset, so it is choosing its infimum from a larger menu and can only end up lower. And it is **countably subadditive**, because covers overlap. What it is *not*, in general, is additive. It is defined on every single subset of $\Omega$, which should feel too good, and it is: pathological sets like the Vitali set are precisely the ones where cutting $E$ in two leaves the pieces measuring more than the whole.

So the outer measure hands us a number for everything and a *measure* for nothing. Carathéodory's move is to turn that defect into a definition. Call a set $B$ **measurable** when it cuts every other set cleanly:

$$
\mathbb{P}^*(E) = \mathbb{P}^*(E \cap B) + \mathbb{P}^*(E \cap B^c)
\qquad \text{for every } E \subseteq \Omega
$$

Read $B$ as a knife and $E$ as anything you like. Slice $E$ with $B$, measure the two halves separately, and demand that no mass appears or vanishes in the cut. Note that $\le$ is automatic here (that is just subadditivity again), so the whole content is the $\ge$: a measurable set is one that never leaves waste, no matter what it is used to cut.

The theorem's work is then to show that the sets passing this test form a sigma-algebra, that every member of $\mathcal{A}$ passes it, and that $\mathbb{P}^*$ really is countably additive on them. Since the passing sets form a sigma-algebra containing $\mathcal{A}$, they contain $\sigma(\mathcal{A})$, which is the smallest such. That is existence, and the picture of approximating from outside by cheap covers is the honest core of it.

Uniqueness comes from a different direction, and needs less than you might think: not that $\mathcal{A}$ is an algebra, only that it is closed under finite intersection. A collection with that one property is called a **$\pi$-system**, and **Dynkin's $\pi$-$\lambda$ theorem** says any two finite measures agreeing on a $\pi$-system agree on the sigma-algebra it generates. Every algebra is a $\pi$-system, so uniqueness applies here. The finiteness matters, though: for measures that are infinite in an uncontrolled way, the extension genuinely can fail to be unique.

:::example Measuring a set the algebra could not name
The extension does not just cover combs. Singletons are not in $\mathcal{A}$ at all, since $(a,a] = \emptyset$, yet each is in $\sigma(\mathcal{A})$, being a countable intersection of algebra members:

$$
\{q\} = \bigcap_{n=1}^{\infty}\left(q - \tfrac1n,\ q\right]
$$

So $\mathbb{Q} \cap (0,1]$, a countable union of singletons, is Borel and must have a measure. Uniqueness says that number is already decided. Here it is, straight from the cheapest-cover picture. Enumerate the rationals as $q_1, q_2, q_3, \ldots$ (we can, they are countable) and fix any $\varepsilon > 0$. Cover $q_n$ by an interval of length $\varepsilon/2^n$. This is a legal cover, so

$$
\mathbb{P}^*\big(\mathbb{Q} \cap (0,1]\big) \le \sum_{n=1}^{\infty}\frac{\varepsilon}{2^n} = \varepsilon
$$

That holds for *every* $\varepsilon > 0$, and the only non-negative number below them all is zero. So the rationals have measure zero. A droplet landing at a uniformly random point in $(0,1]$ hits a rational with probability $0$, and the irrationals carry the entire length even though we only ever specified the length of intervals.

Nothing about this was chosen. It fell out of the lengths of intervals plus the demand that the result be a measure.
:::

So the division of labour is clean. You supply judgement on the simple sets, the theorem returns a genuine measure on everything countably reachable from them, and it removes any freedom you might have thought you still had. This is how the Lebesgue measure is built: start with intervals and their lengths, and extend.

The construction is not only for continuous spaces, and the same three stages reappear whenever the sample space is too big to handle pointwise. Over infinite sequences the role of "interval" is played by the set of sequences sharing a given finite prefix, the role of "length" by the probability the model assigns that prefix, and the role of the comb by events like "this sequence never stops", which no finite prefix decides. That is what makes the notion of a tight language model well posed.
