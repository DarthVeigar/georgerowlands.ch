---
title: Computational complexity
type: concept
created: 2026-07-26
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:affa8c9017"]
---

# Computational complexity

[[undecidability|Computability theory]] sorts problems into solvable and unsolvable. Complexity theory refines the solvable half, separating what a computer can actually finish from what would outlast the universe. To do that it needs a way to charge a computation for what it consumes, and two resources turn out to matter:

- **time**, the number of elementary steps taken, which is proportional to the energy the run costs,
- **space**, the amount of memory written, counted in tape cells.

The model is the **multi-tape Turing machine** rather than the one-tape version, because the one-tape machine merges input and memory. Real computers keep input, program, and working memory apart, and only with that separation does it make sense to use *less* space than the input length, as an algorithm that scans a long input while keeping a few counters does.

## Time and space of a run

Let $M$ be a [[turing-machine|$k$-tape machine]] that always halts, and let $C_1 \vdash_M C_2 \vdash_M \cdots \vdash_M C_\ell$ be its computation on input $x$.

The **time complexity on $x$** is the number of steps taken,

$$
\mathrm{Time}_M(x) = \ell - 1 .
$$

A configuration of such a machine records the state $q$, the input $x$ with its read head at position $i$, and each work tape's contents $\alpha_j$ with its head at position $i_j$. The **space complexity of a configuration** $C = (q, x, i, \alpha_1, i_1, \ldots, \alpha_k, i_k)$ is the length of its longest **work** tape,

$$
\mathrm{Space}_M(C) = \max\{ |\alpha_j| \mid j = 1, \ldots, k \},
$$

and the space used on $x$ is the largest such value over the whole run, $\mathrm{Space}_M(x) = \max_t \mathrm{Space}_M(C_t)$. The read-only input tape is deliberately excluded from the count, which is what allows a machine to use, say, $\log n$ space on an input of length $n$.

Both are lifted from single inputs to input **lengths** by taking the worst case:

$$
\mathrm{Time}_M(n) = \max\{\mathrm{Time}_M(x) \mid x \in \Sigma^n\},
\qquad
\mathrm{Space}_M(n) = \max\{\mathrm{Space}_M(x) \mid x \in \Sigma^n\} .
$$

Worst case, not average, because a guarantee should hold for every input of that size, and because the average needs a distribution over inputs that usually nobody can justify.

## Why constant factors do not count

Any measure this concrete invites a question: is a machine that runs in $2n^2$ steps genuinely better than one taking $4n^2$? It is not, and the reason is not vagueness but a theorem. Constant factors can be bought back by enlarging the tape alphabet, an operation that is free in this model.

Space is robust in one further way, which time is not. For every $k$-tape machine $A$ that always halts there is an equivalent **one-tape** machine $B$ with $\mathrm{Space}_B(n) \leq \mathrm{Space}_A(n)$ (**Lemma 6.1**), by the [[turing-machine|tracks construction]]: stacking the $k$ work tapes as tracks of one tape makes the alphabet larger but the tape no longer. Time is not robust in this way, since the single head has to travel between the tracks, which is why the multi-tape model is kept.

**Space compression** (**Lemma 6.2**). For every $k$-tape machine $A$ there is an equivalent $k$-tape machine $B$ with

$$
\mathrm{Space}_B(n) \leq \frac{\mathrm{Space}_A(n)}{2} + 2 .
$$

$B$ uses the alphabet $\Gamma \times \Gamma$, so a single cell of $B$ holds two consecutive cells of $A$, and $B$ tracks in its finite control which half of the pair the simulated head is on. The tape is half as long and twice as tall. Packing $m$ symbols instead of two divides the space by $m$, so **any** constant factor of space can be squeezed out.

**Linear speedup.** The same packing works for time. For a multi-tape $A$ there is an equivalent $B$ with

$$
\mathrm{Time}_B(n) \leq \frac{\mathrm{Time}_A(n)}{2} + 2n .
$$

The mechanism deserves spelling out, because the constants look arbitrary until you see it. Fix a block size $m$ and let $B$ store $m$ of $A$'s cells per cell. In $m$ consecutive steps, $A$'s head cannot leave the block it starts in together with its two neighbouring blocks, since it moves at most one cell per step. So $B$ can simulate $m$ steps of $A$ like this:

1. read the current block and its two neighbours, four head moves, and hold all $3m$ symbols in the finite control (legal, since $m$ is a fixed constant, so this is a finite amount of state),
2. work out internally, in one transition, what $A$ would do over the next $m$ steps,
3. write back the at most two blocks that changed and leave the head in the right place, another four moves.

Eight steps of $B$ per $m$ steps of $A$, plus one initial pass of about $2n$ steps to copy the input into packed form. Taking $m = 16$ gives the factor $\tfrac{1}{2}$ above, and larger $m$ gives any constant factor.

Both results buy a constant, and only a constant. The additive $2n$ never disappears (reading the input is unavoidable), and $n^2$ never becomes $n \log n$ this way. Since the parts of the measure a bigger alphabet can change are exactly the parts that should not count, the measure itself has to be stated in a form that ignores them.

## Asymptotic notation

Asymptotic notation compares functions by how fast they **grow**, ignoring constant factors and small inputs. Each of the symbols below is a **set of functions**, so $r \in O(f)$ is the honest way to write it. The near-universal $r(n) = O(f(n))$ is a convenient abuse of the equals sign and is not symmetric: it may never be read right to left. Throughout $f, g, h: \mathbb{N} \to \mathbb{R}^+$ are the functions compared against, and $r$ is the member of the set being defined.

**Upper bound.** $r$ grows asymptotically no faster than $f$:

$$
O(f(n)) := \{\, r: \mathbb{N} \to \mathbb{R}^+ \mid \exists c > 0,\ \exists n_0 \in \mathbb{N},\ \forall n \geq n_0:\ r(n) \leq c \cdot f(n) \,\} .
$$

**Lower bound.** $r$ grows asymptotically at least as fast as $g$:

$$
\Omega(g(n)) := \{\, r: \mathbb{N} \to \mathbb{R}^+ \mid \exists c > 0,\ \exists n_0 \in \mathbb{N},\ \forall n \geq n_0:\ r(n) \geq \tfrac{1}{c} \cdot g(n) \,\} .
$$

**Tight bound.** $r$ grows at the same rate as $h$, squeezed from both sides:

$$
\Theta(h(n)) := O(h(n)) \cap \Omega(h(n)) .
$$

The two quantifiers carry all the meaning, and they are the two the speedup theorems just showed to be necessary. "There exists $c$" is what discards constant factors, so $3n^2$ and $10^6 n^2$ are the same object. "For all $n \geq n_0$" is what discards the small cases, so a method that is slow until $n = 1000$ and fast afterwards counts as fast.

![Three panels showing f of n equal to one and a half n squared minus six n plus eight against g of n equal to n squared. The upper bound with c equals two holds from n around one point two, the lower bound with c equals one only from n around ten and a half, and the tight bound needs the later of the two thresholds.|720](../../../assets/computational-complexity/asymptotic-bounds.png)

The thresholds are worth taking seriously rather than assuming they are $1$. Here the same pair of functions needs $n_0 \approx 1.2$ for the upper bound and $n_0 \approx 10.5$ for the lower one, because the $-6n$ term holds $f$ below $g$ for a long stretch before the quadratic term takes over. $\Theta$ requires both, so its threshold is the later of the two.

**Strict growth.** A fourth symbol says one function is genuinely outgrown, with no constant able to rescue it:

$$
f(n) = o(g(n)) \quad :\iff \quad \lim_{n \to \infty} \frac{f(n)}{g(n)} = 0 .
$$

So $n^2 \in O(n^2)$ and $n^2 \in \Theta(n^2)$, but $n^2 = o(n^3)$: no constant multiple of $n^2$ ever catches $n^3$. This strict version is what the separation results below need, since $\subseteq$ is free and only $\subsetneq$ says something.

:::example Reading a bound correctly
For $r(n) = 5n^2 + 100n + 7$:

- $r \in O(n^2)$, taking $c = 6$ and $n_0 = 101$, since $100n + 7 \leq n^2$ from there on,
- $r \in \Omega(n^2)$, since $r(n) \geq 5n^2$ everywhere, hence $r \in \Theta(n^2)$,
- $r \in O(n^3)$ as well, which is true but weak. $O$ is an upper bound, not a promise of tightness, so "this algorithm is $O(2^n)$" is compatible with it being linear.
:::

### Why the polynomial line is drawn where it is

Constants get dropped because growth rate eventually swamps them, and on real input sizes "eventually" arrives fast.

![Log-scale plot of log n, n, n log n, n squared, n cubed and 2 to the n against input size, with reference lines marking one second and one year at a billion steps per second|680](../../../assets/computational-complexity/growth-rates.png)

The vertical axis is logarithmic, so a straight line is exponential growth and the curves that flatten are the polynomials. At a billion steps per second, an $n^3$ method handles $n = 60$ in a fifth of a millisecond, while $2^n$ has already used its second by $n \approx 30$ and needs roughly a year by $n \approx 55$. Doubling the machine speed moves the exponential curve one step to the right, and only one.

That gap is why the practical dividing line is drawn between polynomial and exponential rather than anywhere else. The line is a convention with known flaws (an $n^{100}$ algorithm is useless, and a $2^{n/1000}$ one may be fine), but it is robust: polynomials are closed under composition, so chaining polynomial procedures stays polynomial, which no coarser division of this kind achieves.

## Upper bounds, lower bounds, and optimality

For a language $L$ and functions $f, g$:

- $O(g(n))$ is an **upper bound** on the time complexity of $L$ if some multi-tape machine decides $L$ with $\mathrm{Time}(n) \in O(g(n))$. This is an existence claim: exhibit one algorithm.
- $\Omega(f(n))$ is a **lower bound** if **every** machine deciding $L$ has $\mathrm{Time}(n) \in \Omega(f(n))$. This is a universal claim over all conceivable algorithms.
- A machine deciding $L$ is **optimal for $L$** if its running time matches a lower bound, that is $\mathrm{Time}(n) \in O(f(n))$ where $\Omega(f(n))$ is a lower bound for $L$.

The asymmetry in difficulty is severe. Upper bounds need one clever algorithm, lower bounds an argument about all of them, which is the same species of problem as the [[pumping-lemma|non-existence proofs]] for finite automata, and for most interesting problems no non-trivial lower bound is known at all. That is why complexity theory works so heavily with [[np-completeness|reductions between problems]] instead: relative statements are provable where absolute ones are not.

### Some problems have no best algorithm

Optimality can fail in a stronger way than "we do not know one". **Blum's speedup theorem** (**Satz 6.1**) says there is a [[decision-problems|decision problem]] $(\Sigma_{\text{bool}}, L)$ such that for **every** machine $A$ deciding it there exists another machine $B$ deciding it with

$$
\mathrm{Time}_B(n) \leq \log_2\big(\mathrm{Time}_A(n)\big)
$$

for infinitely many $n$. Every algorithm has an exponentially faster rival, so there is no optimal one, and the sequence of ever-better algorithms never converges.

The language is not natural. It is constructed by [[undecidability|diagonalization]] precisely to have this property, designed so that any decider necessarily spends effort on cases that a successor machine can absorb into a bigger finite lookup table, deferring the real computation to still larger inputs, and this improvement can be repeated forever. The moral is not that fast algorithms are illusory but that "the complexity of a problem" cannot always be a single function. It is a family of upper and lower bounds, which is how the definitions above are phrased.

## Charging for arithmetic

One convention remains hidden in "number of elementary steps". Two costings are in use:

- **uniform cost**, where every elementary operation costs $1$ regardless of the size of the numbers involved,
- **logarithmic cost**, where an operation on a number $v$ costs about $\log v$, the number of bits it takes to write down.

Uniform cost matches a real processor with fixed-width registers and is the default for most algorithm analysis. Logarithmic cost is the honest one when values grow with the input, since adding two thousand-bit integers genuinely takes longer than adding two small ones. A Turing machine is logarithmic by construction: it manipulates symbols on a tape, so a large number costs its whole representation. Assuming uniform cost where numbers can grow unboundedly is how an algorithm gets accidentally reported as polynomial when it is not.

## Complexity classes

Grouping problems by the resources they need gives a **complexity class**, a set of languages. The classification is coarse by design: it asks not how fast a particular program is but what any program for the problem must spend.

$$
\mathrm{TIME}(f) = \{ L(M) \mid M \text{ is a multi-tape TM with } \mathrm{Time}_M(n) \in O(f(n)) \},
$$
$$
\mathrm{SPACE}(g) = \{ L(M) \mid M \text{ is a multi-tape TM with } \mathrm{Space}_M(n) \in O(g(n)) \} .
$$

The named classes are unions over all polynomials or exponents, which is what makes them independent of the machine details:

- $\mathbf{DLOG} = \mathrm{SPACE}(\log_2 n)$, memory logarithmic in the input, room for a constant number of pointers into it,
- $\mathbf{P} = \bigcup_{c \in \mathbb{N}} \mathrm{TIME}(n^c)$, polynomial time,
- $\mathbf{PSPACE} = \bigcup_{c \in \mathbb{N}} \mathrm{SPACE}(n^c)$, polynomial space,
- $\mathbf{EXPTIME} = \bigcup_{c \in \mathbb{N}} \mathrm{TIME}(2^{n^c})$, exponential time.

The first relation between them is immediate. A machine cannot write on more cells than it takes steps, so (**Lemma 6.3**)

$$
\mathrm{TIME}(t(n)) \subseteq \mathrm{SPACE}(t(n)),
\qquad\text{hence}\qquad
\mathbf{P} \subseteq \mathbf{PSPACE} .
$$

### Space is exponentially more valuable than time

The converse trade is much worse, and quantifying it needs one technical notion.

A function $s: \mathbb{N} \to \mathbb{N}$ is **space-constructible** if some one-tape machine, on input $0^n$, writes $0^{s(n)}$ and halts while using at most $s(n)$ cells. A function $t$ is **time-constructible** if some machine writes $0^{t(n)}$ within $O(t(n))$ steps. The point is that the bound can be *marked out in advance*: a simulation can lay down a fence of the right length and abort if the computation crosses it. Without this, classes defined by weird bounds behave pathologically. Every function anyone uses in practice ($\log n$, $n$, $n^2$, $2^n$) is constructible.

Constructibility also makes the definitions robust (**Lemmas 6.4, 6.5**): whether $\mathrm{Space}_M(n)$ maximizes over all inputs of length $n$ or only over the accepted ones does not change the class, because a machine can be modified to enforce its own bound, rejecting when the fence is crossed.

**Satz 6.2.** For every $s$ with $s(n) \geq \log_2 n$,

$$
\mathrm{SPACE}(s(n)) \subseteq \bigcup_{c \in \mathbb{N}} \mathrm{TIME}(c^{s(n)}) .
$$

:::proof Counting configurations
Let $M$ be a one-tape machine with $\mathrm{Space}_M(n) \leq d \cdot s(n)$ that always halts. Its **inner configuration** is everything that can change during a run,

$$
\mathrm{In}(C) = (q,\ i,\ \alpha,\ j),
$$

the state, the input-head position, the work-tape contents, and the work-head position. The input word itself never changes, so it need not be counted. Each component is bounded:

$$
|\mathrm{InKonf}_M(n)| \;\leq\; \underbrace{|Q|}_{\text{states}} \cdot \underbrace{(n + 2)}_{\text{input positions}} \cdot \underbrace{|\Gamma|^{d\,s(n)}}_{\text{tape contents}} \cdot \underbrace{(d\,s(n) + 1)}_{\text{work positions}} .
$$

Now use $s(n) \geq \log_2 n$ to write every factor as something to the power $s(n)$: since $4^{\log_2 n} = n^2 \geq n + 2$ for $n \geq 2$, the second factor is at most $4^{s(n)}$, and $d\,s(n) + 1 \leq 2^{d\,s(n)}$. Collecting the bases,

$$
|\mathrm{InKonf}_M(n)| \leq \big(|Q| \cdot 4 \cdot |\Gamma|^{d} \cdot 2^{d}\big)^{s(n)} = c^{s(n)} .
$$

Because $M$ always halts, no inner configuration can repeat: a repeat would mean the machine is in an identical situation twice and would loop forever. So the computation has fewer than $c^{s(n)}$ steps.
:::

Two consequences (**Korollar 6.2**): $\mathbf{DLOG} \subseteq \mathbf{P}$, since $c^{\log_2 n}$ is a polynomial, and $\mathbf{PSPACE} \subseteq \mathbf{EXPTIME}$. Together with the earlier inclusion this gives the deterministic hierarchy

$$
\mathbf{DLOG} \subseteq \mathbf{P} \subseteq \mathbf{PSPACE} \subseteq \mathbf{EXPTIME} .
$$

Read the theorem as an exchange rate: an algorithm using $s(n)$ memory can be forced to run for $c^{s(n)}$ steps but never longer. Memory is the more powerful resource, since reusing a cell is free while a step spent is gone.

### Hierarchy theorems: more resource decides more

The **hierarchy theorems** (**Sätze 6.3, 6.4**) show the chain does not collapse everywhere. If $s_2$ is space-constructible with $s_2(n) \geq \log_2 n$ and $s_1(n) = o(s_2(n))$, then

$$
\mathrm{SPACE}(s_1) \subsetneq \mathrm{SPACE}(s_2),
$$

and if $t_2$ is time-constructible with $t_1(n) \log_2 t_1(n) = o(t_2(n))$, then $\mathrm{TIME}(t_1) \subsetneq \mathrm{TIME}(t_2)$. Strictly more of a resource decides strictly more languages. The proofs are diagonal arguments run inside a budget: simulate the $i$-th machine on its own encoding within the larger bound and do the opposite, which the smaller bound has no room to catch. The extra $\log$ in the time version is the cost of that simulation.

The theorems give arbitrarily hard decidable problems, and they make the outer inclusions above strict:

$$
\mathbf{DLOG} \subsetneq \mathbf{PSPACE},
\qquad
\mathbf{P} \subsetneq \mathbf{EXPTIME} .
$$

They also justify where the practical line is drawn. An algorithm with $\mathrm{Time}_A(n) \in O(n^c)$ is a **polynomial algorithm**, and:

:::quote The Cobham-Edmonds thesis
A problem is practically solvable exactly when it admits a polynomial algorithm. $\mathbf{P}$ is the class of practically decidable problems.
:::

This is a **tractability convention**, not a theorem that predicts wall-clock time. An $n^{100}$ algorithm is polynomial and unusable, while an exponential algorithm may be fine when $n$ never exceeds $20$. The boundary remains useful because polynomial time is stable under ordinary changes of encoding and under composition: a polynomial number of polynomial-time steps is still polynomial. It separates growth rates that hardware improvements can usually move through from rates that rapidly outrun any fixed improvement.

## Nondeterministic measures

A [[turing-machine|nondeterministic machine]] branches, so it has no single running time and the definition must choose. The convention is optimistic, and it applies only to accepted inputs:

$$
\mathrm{Time}_M(x) = \min\{ \ell \mid \text{some accepting computation of } M \text{ on } x \text{ has length } \ell \},
\qquad
\mathrm{Space}_M(x) = \min_{\mathcal{C} \text{ accepting}} \max_t \mathrm{Space}_M(C_t) .
$$

Lifting to input length then takes the worst case as usual, over $x \in L(M)$ only:

$$
\mathrm{Time}_M(n) = \max\big(\{ \mathrm{Time}_M(x) \mid x \in L(M),\ |x| = n \} \cup \{0\}\big),
$$

and likewise for space.

:::note Best branch, worst input
The two extremes point in opposite directions on purpose. Over the *branches* the measure is a minimum, because a nondeterministic machine is charged only for the lucky path, the one a guess would find. Over the *inputs* it is a maximum, the usual worst case. Rejected inputs are excluded entirely, which is why nondeterministic complexity is a statement about how cheaply a "yes" can be confirmed, and says nothing about how expensive a "no" is. That asymmetry is the whole content of $\mathbf{NP}$, and the reason $\mathbf{NP}$ is not obviously closed under complement.
:::

The classes mirror the deterministic ones: $\mathrm{NTIME}(f)$ and $\mathrm{NSPACE}(g)$, with $\mathbf{NLOG} = \mathrm{NSPACE}(\log_2 n)$, $\mathbf{NP} = \bigcup_{c \in \mathbb{N}} \mathrm{NTIME}(n^c)$, and $\mathbf{NPSPACE} = \bigcup_{c \in \mathbb{N}} \mathrm{NSPACE}(n^c)$. The same easy relations hold (**Lemma 6.6**), and since a deterministic machine is a nondeterministic one that never branches, $\mathrm{TIME}(t) \subseteq \mathrm{NTIME}(t)$ and $\mathrm{SPACE}(s) \subseteq \mathrm{NSPACE}(s)$.

### Removing nondeterminism costs time, not space

Three simulation results measure the price of guessing.

**Nondeterministic time becomes deterministic space** (**Satz 6.5**). For space-constructible $s(n) \geq \log_2 n$,

$$
\mathrm{NTIME}(s(n)) \subseteq \mathrm{SPACE}(s(n)) .
$$

Let $b$ be the largest number of choices at any step, the branching factor of the computation tree. A computation of length $\ell$ is then fully described by the choice string $z = z_1 z_2 \cdots z_\ell$ with $z_t \in \{1, \ldots, b\}$, and $\ell \leq d \cdot s(n)$, so $z$ fits in $O(s(n))$ cells. The deterministic machine writes down the bound, then enumerates every $z$ in canonical order, running the simulation each time with the choices dictated by $z$, and accepting as soon as one run accepts. There are exponentially many candidates, so this is slow, but each is tried in the **same reused space**. Space is recyclable, which is exactly why nondeterminism is cheap in space and expensive in time.

**Nondeterministic space becomes deterministic time** (**Satz 6.6**). For space-constructible $s(n) \geq \log_2 n$,

$$
\mathrm{NSPACE}(s(n)) \subseteq \bigcup_{c \in \mathbb{N}} \mathrm{TIME}(c^{s(n)}) .
$$

Turn the computation into a graph. The at most $c^{s(n)}$ inner configurations are the vertices, and an edge joins $C_i$ to $C_j$ when one step of the machine can lead from one to the other. Normalizing to a single accepting configuration (clear the tapes and move every head left before accepting) makes acceptance a plain **reachability** question: is $C_{\text{accept}}$ reachable from $C_{\text{start}}$? The deterministic machine enumerates the configurations, builds the adjacency matrix by checking each pair, and runs a breadth-first search. Each phase is polynomial in the number of configurations, hence still of the form $c'^{\,s(n)}$. So $\mathbf{NLOG} \subseteq \mathbf{P}$ and $\mathbf{NPSPACE} \subseteq \mathbf{EXPTIME}$.

**Savitch's theorem** (**Satz 6.7**). For space-constructible $s(n) \geq \log_2 n$,

$$
\mathrm{NSPACE}(s(n)) \subseteq \mathrm{SPACE}(s(n)^2) .
$$

Reachability again, but solved without ever storing the graph. Since no accepting run needs more than $c^{s(n)}$ steps, ask a divide-and-conquer question: is $D$ reachable from $C$ within $m$ steps?

```python
def reachable(C, D, m):
    if m == 1:
        return C == D or one_step(C, D)
    for K in inner_configurations(n):   # every midpoint, tried in turn
        if reachable(C, K, m // 2) and reachable(K, D, m // 2):
            return True
    return False
```

Called as `reachable(C_start, C_accept, c**s(n))`, the recursion halves $m$ each level, so it is $\log_2 c^{s(n)} = O(s(n))$ deep, and each stack frame holds a constant number of configurations, $O(s(n))$ cells each. The midpoints are tried one at a time and their space reused, so total space is $O(s(n)) \cdot O(s(n)) = O(s(n)^2)$.

Squaring is a mild price, and it settles for space what remains wide open for time (**Korollar 6.5**):

$$
\mathbf{PSPACE} = \mathbf{NPSPACE} .
$$

## The fundamental hierarchy

Collecting everything:

$$
\mathbf{DLOG} \subseteq \mathbf{NLOG} \subseteq \mathbf{P} \subseteq \mathbf{NP} \subseteq \mathbf{PSPACE} \subseteq \mathbf{EXPTIME} .
$$

![Nested regions from DLOG through NLOG, P, NP, PSPACE equals NPSPACE, out to EXPTIME. Only the hierarchy theorems make an inclusion known strict, DLOG strictly inside PSPACE and P strictly inside EXPTIME, so somewhere in each chain an inclusion must be proper, though which one is open. P versus NP is the famous instance.|660](../../../assets/computational-complexity/class-hierarchy.svg)

The state of knowledge is embarrassing and worth stating plainly. Every inclusion above is proved. **Not one of them is known to be strict.** The hierarchy theorems force strictness somewhere inside $\mathbf{DLOG} \subsetneq \mathbf{PSPACE}$ and $\mathbf{P} \subsetneq \mathbf{EXPTIME}$, so at least one link in each chain is proper, but no proof identifies which.

The link everything is aimed at is $\mathbf{P} \subseteq \mathbf{NP}$: whether checking a solution is genuinely easier than finding one. [[np-completeness|NP-completeness]] is the machinery built to attack it, by locating the hardest problems inside $\mathbf{NP}$ and showing they all stand or fall together.
