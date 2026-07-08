---
title: Probability Spaces
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability, theory]
status: draft
sources: ["src:ab7f426fc9"]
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

![Event operations and their probabilistic meaning: complement is "A does not occur", intersection is "A and B", union is "A or B", symmetric difference is "exactly one of A or B".|520](../../../assets/probability-spaces/event-operations.png)

![Relations between events: A inside B means A implies B, disjoint circles mean A and B are mutually exclusive, and a tiling of the box is a partition of the sample space.|520](../../../assets/probability-spaces/event-relations.png)

The full grid below shows every basic combination of two events, including the two **De Morgan** identities in the bottom row, "not (A and B)" equals "(not A) or (not B)", and its dual. (De Morgan is really a set-theoretic identity from [[combinatorics]], but it is used constantly with events.)

![All combinations of two events A and B shaded inside the sample space, ending with the two De Morgan identities.|560](../../../assets/probability-spaces/set-operations-venn.png)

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
