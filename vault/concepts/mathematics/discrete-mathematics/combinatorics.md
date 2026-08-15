---
title: Combinatorics
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability]
status: draft
sources: ["src:dfccdae8f9"]
---

# Combinatorics

Combinatorics is the art of counting: how many ways can you arrange, select, or group objects under a set of rules? The question sounds simple, but subtle patterns and formulas arise quickly. The goal of this page is to focus on **why** each formula holds, building every one from two elementary principles rather than memorizing a table.

## Fundamental counting principles

Before any of the named formulas, everything rests on two ideas: the **multiplication principle** and the **addition principle**.

### Multiplication principle

Suppose you perform several actions in sequence, and each step is **independent** of the previous ones, meaning the choices available at one step do not depend on how the earlier steps came out. Then the number of ways to do the whole sequence is the product of the per-step counts.

If the first action can be done in $n_1$ ways and the second in $n_2$ ways (regardless of how you did the first), then the pair can be done in $n_1 \cdot n_2$ ways. Picture picking a shirt (3 options) and then pants (2 options): for every one of the 3 shirts you may pick either of the 2 pants, so $3 \cdot 2 = 6$ outfits.

Generalizing to $k$ steps, where step $i$ has $n_i$ options, the total is their product:

$$
n_1 \cdot n_2 \cdots n_k
$$

### Addition principle

If a task splits into **mutually exclusive** cases (you do exactly one, and the option sets do not overlap), you add the counts instead of multiplying. Formally, if task A can be done in $n_1$ ways and task B in $n_2$ ways, and the two cannot both happen, there are $n_1 + n_2$ possible outcomes. You can take the bus (3 routes) or the train (2 routes) to work but not both, so there are $3 + 2 = 5$ ways to get there.

The two principles are the "and" and the "or" of counting: **and** multiplies, **or** (exclusive) adds.

:::example
You have 2 hats (black, blue) and 3 scarves (red, green, yellow).

How many ways to choose **either** a hat **or** a scarf? Choosing a hat can happen 2 ways and choosing a scarf 3 ways, and you pick just one item, so by the addition principle there are $2 + 3 = 5$ ways.

How many ways to choose **a hat and a scarf**? Now both happen, so by the multiplication principle there are $2 \cdot 3 = 6$ hat-scarf pairs.
:::

## Permutations

A **permutation** is an arrangement of objects **in order**. Order is the whole point: the arrangement "ABC" is different from "CAB". Suppose you have $n$ **distinct** objects and want to arrange all of them in a row. How many arrangements are there? This is a **full permutation**.

Build one arrangement spot by spot:

- First spot: $n$ choices (any object).
- Second spot: $n - 1$ choices (one is used up).
- Third spot: $n - 2$ choices.
- ...
- Last spot: $1$ choice (only one object remains).

Each time you place an object the pool shrinks by one, since no object repeats. By the multiplication principle the total is

$$
n \cdot (n-1) \cdot (n-2) \cdots 2 \cdot 1 = n!
$$

read "$n$ factorial" (see [[factorial]]).

:::example
How many ways can you arrange 4 books on a shelf?

$$
4! = 4 \cdot 3 \cdot 2 \cdot 1 = 24
$$
:::

### Partial permutations

Often you have more objects than spots. A **partial permutation** (or **$k$-permutation**) arranges only $k$ of the $n$ objects in order. The step-by-step count is the same as before, just cut short at $k$ spots:

- First spot: $n$ choices.
- Second spot: $n - 1$.
- ...
- $k$-th spot: $n - (k-1) = n - k + 1$ choices.

So the count is the first $k$ factors of $n!$:

$$
n \cdot (n-1) \cdots (n-k+1)
$$

To write this compactly, multiply and divide by the leftover factors $(n-k)!$, which cancels everything past the $k$-th term:

$$
P(n, k) = \frac{n!}{(n-k)!}
$$

:::example
Ten runners race, and you award gold, silver, and bronze to the top three. How many ways can the medals land?

Gold can go to any of 10 runners, silver to any of the remaining 9, bronze to any of the remaining 8:

$$
P(10, 3) = 10 \cdot 9 \cdot 8 = 720
$$

The formula agrees, with the shared $7!$ cancelling:

$$
P(10, 3) = \frac{10!}{(10-3)!} = \frac{10!}{7!} = \frac{10 \cdot 9 \cdot 8 \cdot 7!}{7!} = 720
$$
:::

### Permutations with repetition

What if you may reuse the same object at every spot? Then after each pick you "replace" it, so every spot still has all $n$ choices. With $k$ spots the multiplication principle gives

$$
n \cdot n \cdots n = n^k
$$

:::example
How many 4-digit PIN codes use the digits 0-9 with repeats allowed?

Each of the 4 positions independently has 10 choices, so $10^4 = 10{,}000$ codes.
:::

### Permutations of indistinguishable objects

Now suppose some objects are **indistinguishable**, so the collection is a multiset rather than a set. Swapping two identical objects does not produce a new arrangement. The word "BALLOON" has 7 letters, but its two L's are interchangeable and so are its two O's, so swapping the L's leaves the same word.

Say you have $n$ objects split into $r$ groups of identical objects of sizes $n_1, n_2, \ldots, n_r$ with $n_1 + n_2 + \cdots + n_r = n$. The count is

$$
\frac{n!}{n_1!\, n_2! \cdots n_r!}
$$

Here is the intuition behind the division. Pretend for a moment that the identical objects carry hidden labels, so all $n$ are distinct: that gives $n!$ arrangements. Now peel the labels off. Within a group of $n_i$ identical objects, the $n_i!$ internal orderings were counted as different but are really the same arrangement. So the honest count is overcounted by a factor of $n_i!$ for each group, and dividing by every $n_i!$ removes exactly that overcount. This is why the same formula reappears as the **multinomial coefficient**.

:::example
"BALLOON" has 7 letters with 2 identical L's and 2 identical O's (the B, A, N appear once each):

$$
\frac{7!}{2!\,2!} = \frac{5040}{4} = 1260
$$

distinct words. Contrast this with a word of 4 **distinct** letters like "BALO", where every group has size 1, so $1! = 1$ everywhere and the formula collapses back to an ordinary full permutation:

$$
\frac{4!}{1!\,1!\,1!\,1!} = 4! = 24
$$

Distinctness is just the special case where no division is needed.
:::

## Combinations

Permutations count ordered arrangements. A **combination** counts **selections**, where order is irrelevant: choosing the group $\{A, B, C\}$ is the same whether you name them "ABC" or "CAB". Suppose you select $k$ of $n$ **distinct** objects, with no repeats and order ignored.

Start from the ordered count and correct for the order you do not care about. There are $P(n, k) = \tfrac{n!}{(n-k)!}$ ways to pick $k$ objects in order. But each unordered group of $k$ objects can be internally ordered in $k!$ ways, and all of those orderings are the same selection. So the ordered count overcounts every group by exactly $k!$, and dividing removes it:

$$
C(n, k) = \frac{P(n,k)}{k!} = \frac{n!}{k!\,(n-k)!} = \binom{n}{k}
$$

This is the **binomial coefficient**, read "$n$ choose $k$", and its own identities (Pascal's triangle, the binomial theorem) live on the [[binomial-coefficient]] page. Combinations select from distinct objects. Selecting a multiset of $k$ items from indistinguishable copies is the different problem handled by [combinations with repetition](#combinations-with-repetition) below.

:::example
Choose 3 students from a class of 10 to form a committee. Order does not matter, so this is a combination:

$$
\binom{10}{3} = \frac{10!}{3!\,7!} = \frac{10 \cdot 9 \cdot 8}{3 \cdot 2 \cdot 1} = 120
$$

Step by step: pick the first member 10 ways, the second 9, the third 8, giving $720$ ordered picks, then divide by the $3! = 6$ orders of the same three people, since a committee has no first or second member: $720 / 6 = 120$.
:::

:::example Lottery and Enigma rotors
In a 6-from-49 lottery, six numbers are drawn without replacement and order is not recorded:

$$
\binom{49}{6} = 13{,}983{,}816
$$

distinct draws. The blow-up with the pool size is steep. An Enigma machine is set up by choosing 3 rotors from a kit and placing them, but if we only count **which** rotors are chosen (order aside), a 5-rotor kit gives $\binom{5}{3} = 10$ selections while an 8-rotor kit gives $\binom{8}{3} = 56$, more than five times as many from just three extra rotors.
:::

### Combinations with repetition

Now allow the same object to be chosen more than once, with order still irrelevant. Picture assigning 3 chores to a pool of 10 students where a student may take several chores, or scooping 3 balls of ice cream from 5 flavors where flavors may repeat. Choosing $k$ items from $n$ types with repetition uses a classic trick called **stars and bars**.

Represent the $k$ picks as $k$ indistinguishable **stars**, and separate the $n$ types with $n - 1$ **bars**. Reading left to right, the stars before the first bar go to type 1, those between the first and second bar to type 2, and so on, and a bar with nothing next to it means that type was not picked. Every selection corresponds to exactly one arrangement of $k$ stars and $n-1$ bars in a row, and vice versa. There are $k + (n-1)$ symbols in the row, and a selection is fixed once you choose which $k$ of those positions hold stars:

$$
C^{*}(n, k) = \binom{n + k - 1}{k} = \frac{(n+k-1)!}{k!\,(n-1)!}
$$

![Three stars and four bars in a row encode one way to take 3 scoops from 5 flavors: two of flavor A, one of B, none of C, D, or E.|470](../../../assets/combinatorics/stars-and-bars.svg)

:::example
Take 3 scoops of ice cream from 5 flavors, order irrelevant, repeats allowed. With $n = 5$ flavors and $k = 3$ scoops there are 3 stars and $5 - 1 = 4$ bars, so 7 positions:

$$
C^{*}(5, 3) = \binom{5 + 3 - 1}{3} = \binom{7}{3} = \frac{7!}{3!\,4!} = 35
$$

selections. The figure above shows one of them, the row $\star\,\star\,\vert\,\star\,\vert\,\vert\,\vert$, which reads as two scoops of A, one of B, and none of C, D, E. Moving a star into a different bin, or a bar past a star, gives a different one of the 35 selections.
:::

:::example Gummy-bear oracle
A bag holds gummy bears in 5 colors (the total count is unknown but large). You pull out 5 bears and record only the color mix, not the order. This is 5 picks from 5 types with repetition:

$$
\binom{5 + 5 - 1}{5} = \binom{9}{5} = 126
$$

color combinations. Rolling a die three times and recording the multiset of pips is the same shape of problem, $\binom{6+3-1}{3} = \binom{8}{3} = 56$.
:::

## Inclusion-exclusion principle

To count the elements in a union of **overlapping** sets you cannot just add their sizes, because anything lying in two sets gets counted twice. The **inclusion-exclusion principle** corrects the double counting. For two sets,

$$
|\mathcal{A} \cup \mathcal{B}| = |\mathcal{A}| + |\mathcal{B}| - |\mathcal{A} \cap \mathcal{B}|
$$

Adding $|\mathcal{A}|$ and $|\mathcal{B}|$ counts each shared element twice, so you subtract the overlap once. The name says the recipe: **include** the set sizes, then **exclude** the intersection. For three sets the overlaps stack up, so you subtract every pairwise intersection and then add the triple intersection back, because it was included three times and excluded three times, leaving it uncounted:

$$
|\mathcal{A} \cup \mathcal{B} \cup \mathcal{C}| = |\mathcal{A}| + |\mathcal{B}| + |\mathcal{C}| - |\mathcal{A} \cap \mathcal{B}| - |\mathcal{A} \cap \mathcal{C}| - |\mathcal{B} \cap \mathcal{C}| + |\mathcal{A} \cap \mathcal{B} \cap \mathcal{C}|
$$

![Three sets: each singleton region is added once (+), each pairwise overlap is removed once (−), and the triple overlap is added back (+).|360](../../../assets/combinatorics/inclusion-exclusion-venn.svg)

The Venn diagram shows why the signs alternate: track any region and check that its net coefficient is exactly $+1$. The center is added 3 times, subtracted 3 times, then added once, for a net of $+1$. For $n$ sets the pattern continues as an alternating sum over all levels of intersection:

$$
\begin{align*}
\Big| \bigcup_{i=1}^{n} \mathcal{A}_i \Big| &= \sum_{i} |\mathcal{A}_i| - \sum_{i < j} |\mathcal{A}_i \cap \mathcal{A}_j| \\
&\quad + \sum_{i < j < l} |\mathcal{A}_i \cap \mathcal{A}_j \cap \mathcal{A}_l| - \cdots + (-1)^{n+1} \Big| \bigcap_{i=1}^{n} \mathcal{A}_i \Big|
\end{align*}
$$

This is also called the **sieve** formula, since it sieves the overlaps back out. Computed literally it has $2^n - 1$ terms (one per nonempty subset of the sets), so it grows exponentially and is practical only when $n$ is small or when most higher-order intersections are empty and drop out.

:::example
In a class of 30 students, 20 play football, 15 play basketball, and 10 play both. How many play at least one sport? The 10 who play both are counted in each single total, so subtract them once:

$$
|\text{football} \cup \text{basketball}| = 20 + 15 - 10 = 25
$$

So 25 students play at least one sport, and the remaining 5 play neither.
:::

## Pigeonhole principle

The **pigeonhole principle** is a short but surprisingly powerful counting argument. If you place $n$ items into $k$ containers and $n > k$, then some container holds at least two items, because if every container held at most one you could fit only $k$ items in total. More precisely, some container holds at least $\lceil n/k \rceil$ items. The name is literal: 10 pigeons in 9 pigeonholes force some hole to hold at least 2 pigeons.

:::example
Put 13 people in a room, each born in one of the 12 months. By the pigeonhole principle at least two share a birth month: 12 months can give at most 12 people distinct months, so the 13th must double up with someone.
:::

## Derangements

A **derangement** is a permutation in which **no** object sits in its original position. It is a permutation with every fixed point forbidden, written $!n$ for $n$ objects. The classic phrasing: how many ways can $n$ letters go into $n$ addressed envelopes so that **no letter lands in its own envelope**?

Count the complement with inclusion-exclusion. Let $\mathcal{A}_i$ be the arrangements where letter $i$ **is** in its correct envelope. You want the arrangements in none of the $\mathcal{A}_i$, that is total permutations minus $|\mathcal{A}_1 \cup \cdots \cup \mathcal{A}_n|$. Fixing any chosen $j$ letters and permuting the rest gives $(n-j)!$ arrangements, and there are $\binom{n}{j}$ ways to choose which $j$ are fixed, so the sieve collapses to

$$
!n = n! \sum_{k=0}^{n} \frac{(-1)^k}{k!}
$$

The alternating sum is the inclusion-exclusion correction: add back all arrangements, remove those fixing at least one letter, restore those fixing at least two, and so on. The sum is the truncated series for $e^{-1}$, so the fraction of permutations that are derangements settles quickly onto

$$
\frac{!n}{n!} \to \frac{1}{e} \approx 0.3679
$$

meaning roughly $37\%$ of all shufflings leave nothing in place, almost independent of $n$.

:::example
For 3 letters A, B, C in their envelopes:

$$
\begin{align*}
!3 &= 3!\left( \frac{1}{0!} - \frac{1}{1!} + \frac{1}{2!} - \frac{1}{3!} \right) \\
&= 6\left( 1 - 1 + \tfrac{1}{2} - \tfrac{1}{6} \right) = 6 \cdot \tfrac{1}{3} = 2
\end{align*}
$$

The two derangements are $(B, C, A)$ and $(C, A, B)$: in each, no letter occupies its own slot.
:::

## De Morgan's laws for counting

**De Morgan's laws** relate complements of unions and intersections:

$$
(\mathcal{A} \cup \mathcal{B})^c = \mathcal{A}^c \cap \mathcal{B}^c \qquad (\mathcal{A} \cap \mathcal{B})^c = \mathcal{A}^c \cup \mathcal{B}^c
$$

In words, "not in either" is the same as "outside both", and "not in both" is the same as "outside at least one". For counting they let you flip a hard "none of" question into an easier "at least one of" question, which pairs naturally with inclusion-exclusion.

:::example
Among $N = 70$ people, 30 drink coffee ($\mathcal{A}$), 20 drink tea ($\mathcal{B}$), and 10 drink both. How many drink neither? "Neither" is the complement of the union, $\mathcal{A}^c \cap \mathcal{B}^c$, so by De Morgan and inclusion-exclusion:

$$
|\mathcal{A}^c \cap \mathcal{B}^c| = N - |\mathcal{A} \cup \mathcal{B}| = 70 - (30 + 20 - 10) = 30
$$

So 30 people drink neither coffee nor tea.
:::

## Urn model

The **urn model** is a single picture that captures almost every count above. Imagine an urn of $n$ distinct balls, and you draw $k$ of them. Two yes-or-no choices fix which formula applies: do you draw **with or without replacement** (may a ball repeat?), and does the **order** of the draw matter? The four combinations are exactly the four counting rules:

| Selection | With replacement | Without replacement |
| --- | --- | --- |
| Ordered | $n^k$ | $P(n, k) = \dfrac{n!}{(n-k)!}$ |
| Unordered | $\dbinom{n+k-1}{k}$ | $\dbinom{n}{k}$ |

The urn is also the bridge to probability: drawing **with replacement** so that every ball is equally likely to come out makes each of the $n^k$ ordered outcomes equiprobable, which is the classical **equally-likely** (Laplace) model of probability, where an event's probability is its count of favorable outcomes over the total count. (This is the discrete uniform setup Laplace named, not the continuous "Laplace distribution", which is an unrelated object.) So the counting rules on this page are precisely the denominators in classical probability problems.

For quick reference, the full toolkit on one line each:

| Problem | Formula | When |
| --- | --- | --- |
| Permutations (all $n$) | $n!$ | arrange all $n$ in order, no repeats |
| Partial permutations ($k$ of $n$) | $P(n,k) = \dfrac{n!}{(n-k)!}$ | arrange $k$ of $n$ in order, no repeats |
| Permutations with repeats | $n^k$ | $k$ spots, $n$ choices each, repeats allowed |
| Combinations | $\dbinom{n}{k}$ | select $k$ of $n$, order irrelevant, no repeats |
| Combinations with repeats | $\dbinom{n+k-1}{k}$ | select $k$ of $n$, order irrelevant, repeats allowed |
| Multiset permutations | $\dfrac{n!}{n_1!\,n_2!\cdots n_r!}$ | $n$ objects, $n_i$ identical of each type |
| Derangements | $!n = n!\sum_{k=0}^{n}\dfrac{(-1)^k}{k!}$ | no object in its original place |
