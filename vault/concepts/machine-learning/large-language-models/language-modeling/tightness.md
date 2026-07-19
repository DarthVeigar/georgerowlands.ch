---
title: Tightness
type: concept
created: 2026-07-15
updated: 2026-07-15
tags: [theory, probability, generative]
status: draft
sources: ["src:851bfe2049", "src:3e0ad312ac", "src:2760f6c54a"]
---

# Tightness

A [[language-modeling|locally normalized model]] hands you a normalized distribution over the next symbol at every prefix. Multiply those distributions along a string and you get a number for each finite string. Nothing so far forces those numbers to sum to one.

**Tightness** is the property that they do. A model that has it is a language model. A model that lacks it is not, however normalized each of its next-token distributions looks, because the missing probability has gone somewhere that no finite string can reach.

Everything below uses the notation of [[language-modeling]]: a vocabulary $\Sigma$, the augmented vocabulary $\Sigma_{\mathrm{EOS}} = \Sigma \cup \{\mathrm{EOS}\}$, a string $\mathbf{y} = (y_1,\dots,y_n) \in \Sigma^*$ with prefix $\mathbf{y}_{<t}$, the empty string $\epsilon$, and a sequence model $p_{\mathrm{SM}}(a \mid \mathbf{y}_{<t})$ giving the next-symbol distribution.

## Two products, and the difference between them

Two quantities recur throughout. The **prefix weight** of a string is the product of the conditionals that generate its symbols, with no stopping factor:

$$
\pi(\mathbf{y})
\coloneqq
\prod_{t=1}^{n}
p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t}),
\qquad
\pi(\epsilon) = 1 .
$$

The **string probability** appends the decision to stop:

$$
p_{\mathrm{LN}}(\mathbf{y})
\coloneqq
\pi(\mathbf{y})\,
p_{\mathrm{SM}}(\mathrm{EOS} \mid \mathbf{y}).
$$

The model is **tight** when the string probabilities exhaust the mass:

$$
\sum_{\mathbf{y}\in\Sigma^*} p_{\mathrm{LN}}(\mathbf{y}) = 1 .
$$

Only then may we set $p_{\mathrm{LM}} = p_{\mathrm{LN}}$ and call the thing a language model. Otherwise the sum is strictly less than one, and the deficit is real: it is the probability that generation never stops.

Read $\pi(\mathbf{y})$ as the weight the model puts on *getting as far as* $\mathbf{y}$, whether or not it stops there or ever stops at all. That reading is an intuition for now. Making it a theorem is what the rest of this page is for, and it is where the deficit turns out to live.

## What can go wrong

:::example A bigram model that leaks two thirds of its mass
Take $\Sigma = \{a,b\}$ and a model whose next-symbol distribution depends only on the last symbol emitted:

$$
\begin{aligned}
p_{\mathrm{SM}}(a \mid \epsilon) &= 1, \\
p_{\mathrm{SM}}(a \mid \cdots a) &= 0.7,
&
p_{\mathrm{SM}}(b \mid \cdots a) &= 0.2,
&
p_{\mathrm{SM}}(\mathrm{EOS} \mid \cdots a) &= 0.1, \\
p_{\mathrm{SM}}(b \mid \cdots b) &= 1,
&
p_{\mathrm{SM}}(a \mid \cdots b) &= 0,
&
p_{\mathrm{SM}}(\mathrm{EOS} \mid \cdots b) &= 0.
\end{aligned}
$$

![Two bigram models drawn as state machines. On the left the b state loops to itself with probability 1 and has no EOS arc, so only one third of the mass reaches a finite string. On the right the b state loops with probability 0.9 and exits to EOS with probability 0.1, and all of the mass reaches a finite string.|700](../../../../assets/tightness/tight-vs-non-tight-bigram.svg)

Every one of these distributions sums to one. But $b$ is a trap: once emitted, only $b$ can follow, forever. So every finite string containing $b$ has probability zero, and the only finite strings left are $a^n$ for $n \ge 1$:

$$
\sum_{\mathbf{y}\in\Sigma^*} p_{\mathrm{LN}}(\mathbf{y})
=
\sum_{n=1}^{\infty} (0.7)^{n-1} (0.1)
=
\frac{0.1}{1-0.7}
=
\frac{1}{3}.
$$

Two thirds of the probability is gone. Change one thing, giving $b$ its own exit with $p_{\mathrm{SM}}(b \mid \cdots b) = 0.9$ and $p_{\mathrm{SM}}(\mathrm{EOS} \mid \cdots b) = 0.1$, and the sum becomes

$$
\sum_{n=1}^\infty\!\left(
\underbrace{0.1 \cdot (0.7)^{n-1}}_{\text{stop after } a^n}
+
\underbrace{(0.7)^{n-1} \cdot 0.2 \cdot \tfrac{1}{1-0.9} \cdot 0.1}_{\text{through } b}
\right)
=
\sum_{n=1}^{\infty} 0.3 \cdot (0.7)^{n-1}
= 1 .
$$
:::

## The obvious guess is wrong in both directions

Looking at that example, the natural diagnosis is that $\mathrm{EOS}$ had probability zero somewhere, and that insisting on

$$
p_{\mathrm{SM}}(\mathrm{EOS} \mid \mathbf{y}_{<t}) > 0
\quad\text{for every prefix}
$$

would fix it. It is neither necessary nor sufficient.

It is not **necessary**: let the model offer $p_{\mathrm{SM}}(\mathrm{EOS} \mid \mathbf{y}_{<t}) = 0.1$ when $t$ is even and $0$ when $t$ is odd. It can only stop at even positions, so it emits odd-length strings and nothing else, and half of its prefixes refuse to stop at all. It is still tight, because the chances it does offer keep coming and they add up.

It is not **sufficient** either, and that is the interesting half. A model can leave a strictly positive exit at every single prefix and still never stop, if the exits shrink fast enough. The counterexample is at the [bottom of this page](#characterizing-tightness), because stating what "fast enough" means requires the machinery in between.

So tightness is not a property you can read off any one conditional. It is a property of the whole infinite collection of them, which is why it takes some work to pin down.

## Why this needs measure theory

The deficit lives on infinite sequences, and $\Sigma^\infty$ is uncountable whenever $|\Sigma| \ge 2$. Assigning probabilities to *individual* infinite sequences and adding up is not available to us.

:::example The infinite coin toss paradox
Toss a fair coin forever, and try to put a distribution on $\{\texttt{H},\texttt{T}\}^\infty$ directly. Each particular infinite sequence has probability $\lim_{n\to\infty}(\tfrac12)^n = 0$. Then

$$
1
=
\mathbb{P}\left(\{\texttt{H},\texttt{T}\}^\infty\right)
=
\mathbb{P}\left(\bigcup_{\boldsymbol{\omega}} \{\boldsymbol{\omega}\}\right)
\overset{?}{=}
\sum_{\boldsymbol{\omega}} \mathbb{P}(\{\boldsymbol{\omega}\})
=
\sum_{\boldsymbol{\omega}} 0
=
0.
$$

The false step is the third. Countable additivity licenses breaking an event into a *countable* family of disjoint pieces, and this union is uncountable. See [[probability-spaces]], where the same point rules out the power set as an event space on $[0,1]$.
:::

The fix is the one measure theory always makes: do not try to define probability outcome by outcome. Pick a manageable family of sets, define probability there, and extend. For sequences the manageable family is the one you can name by looking at finitely many symbols.

## Building the probability space

The goal is to turn a locally normalized model into an honest probability space over $\Sigma^* \cup \Sigma^\infty$, finite strings and infinite ones together. Following [[probability-spaces]], that means producing a triple $(\Omega, \mathcal{F}, \mathbb{P})$. It takes four steps.

![The four-step chain. The set of all infinite sequences over the augmented vocabulary becomes an algebra via cylinder sets, then a pre-measure via the sequence model's conditionals, then a measure via Caratheodory's extension theorem, then a sequence model over finite and infinite strings via a random variable that cuts each sequence at its first EOS.|420](../../../../assets/tightness/measure-construction.svg)

We start from

$$
\Omega \coloneqq \Sigma_{\mathrm{EOS}}^{\infty},
$$

the set of infinite sequences over the augmented vocabulary. Two remarks on why this odd-looking choice is the right one. Sequences here are *always* infinite, which spares us a space that mixes lengths before we have any measure at all. And they may contain $\mathrm{EOS}$ anywhere, including in the middle, which is what lets a single space hold both the strings that stop and the strings that do not.

:::note What happens after EOS
For this to be well defined, $p_{\mathrm{SM}}$ must say something about histories that already contain $\mathrm{EOS}$. The convention is that $\mathrm{EOS}$ is absorbing:

$$
p_{\mathrm{SM}}(\mathrm{EOS} \mid \bar{\mathbf{y}}) = 1
\quad\text{whenever } \bar{\mathbf{y}} \text{ contains } \mathrm{EOS}.
$$

A model that has stopped keeps stopping. This is the self-loop drawn on the $\mathrm{EOS}$ state of the machines above. It is bookkeeping, not modeling: step 4 throws away everything from the first $\mathrm{EOS}$ onward, so the convention never touches an answer.
:::

### Step 1: cylinder sets give us an algebra

Given a set $\mathcal{H} \subseteq \Sigma_{\mathrm{EOS}}^k$ of length-$k$ prefixes, its **cylinder set** is every infinite sequence that starts with one of them:

$$
C_{\mathrm{EOS}}(\mathcal{H})
\coloneqq
\left\{
\bar{\mathbf{y}}\boldsymbol{\omega}
\ :\
\bar{\mathbf{y}} \in \mathcal{H},\
\boldsymbol{\omega} \in \Sigma_{\mathrm{EOS}}^{\infty}
\right\}.
$$

![A prefix tree over the alphabet a, b. The path taking a then b is highlighted, and the entire subtree hanging below it is shaded: that subtree is the cylinder set of the prefix ab, the set of all infinite sequences beginning with a, b.|520](../../../../assets/tightness/cylinder-set.svg)

A cylinder set is what you can pin down by committing to finitely many symbols and letting the rest run free. Draw the sequences as an infinite tree and a cylinder is a whole subtree. Write $\mathcal{C}_{\mathrm{EOS},k}$ for the rank-$k$ cylinder sets and

$$
\mathcal{C}_{\mathrm{EOS}} \coloneqq \bigcup_{k=1}^{\infty} \mathcal{C}_{\mathrm{EOS},k}
$$

for all of them.

Note that $\mathcal{H}$ is an arbitrary *set* of prefixes rather than a single one. Committing to one prefix gives a **thin cylinder** $C_{\mathrm{EOS}}(\bar{\mathbf{y}})$, and since $\Sigma_{\mathrm{EOS}}$ is finite there are only finitely many prefixes of each length, so a general rank-$k$ cylinder is a *finite union* of thin cylinders. Thin cylinders are the analogue of intervals here, and the definition above has quietly already taken the step that [[probability-spaces#why-finite-unions-of-intervals|finite unions of intervals]] had to take by hand. That is why this collection lands on the algebra rung directly.

So it is an **algebra**: closed under complement and *finite* union, but not necessarily countable union (see [[probability-spaces#algebras-and-pre-measures]]). That is exactly the weaker structure we can get honestly here, and it is enough to start.

:::proof $\mathcal{C}_{\mathrm{EOS}}$ is an algebra over $\Omega$
The whole space is a cylinder of every rank, since $\Sigma_{\mathrm{EOS}}^\infty = C_{\mathrm{EOS}}(\Sigma_{\mathrm{EOS}}^k)$ for any $k$: every sequence starts with *some* length-$k$ prefix.

Complements stay inside, because complementing a cylinder just complements its prefix set at the same rank:

$$
C_{\mathrm{EOS}}(\mathcal{H})^c
=
C_{\mathrm{EOS}}\left(\Sigma_{\mathrm{EOS}}^k \setminus \mathcal{H}\right).
$$

For finite unions, note that a rank-$k_1$ cylinder is also a rank-$k_2$ cylinder for any $k_2 \ge k_1$ (pad every prefix with all possible continuations), so any two cylinders can be put at a common rank, where their union is again a cylinder of that rank.
:::

### Step 2: the conditionals give us a pre-measure

Now put the model's numbers on this algebra. Define

$$
\mathbb{P}_0\left(C_{\mathrm{EOS}}(\mathcal{H})\right)
\coloneqq
\sum_{\bar{\mathbf{y}} \in \mathcal{H}}
\pi(\bar{\mathbf{y}}),
$$

the total prefix weight of the prefixes that generate the cylinder. A **pre-measure** is a probability measure's axioms asked of an algebra rather than a sigma-algebra: total mass one, and countable additivity *whenever the countable union happens to land back in the algebra*.

One subtlety has to be cleared first. The same cylinder has many prefix sets, so the formula could in principle give two answers. It does not, and the reason is exactly local normalization: refining a prefix set from rank $k_1$ to rank $k_2$ replaces each $\bar{\mathbf{y}}$ by all its extensions $\bar{\mathbf{y}}\bar{\mathbf{y}}'$, whose prefix weights sum back to $\pi(\bar{\mathbf{y}})$ because each conditional distribution sums to one. Local normalization is what makes the bookkeeping consistent across ranks. Total mass is the same fact at rank one:

$$
\mathbb{P}_0(\Omega)
=
\mathbb{P}_0\left(C_{\mathrm{EOS}}(\Sigma_{\mathrm{EOS}})\right)
=
\sum_{a \in \Sigma_{\mathrm{EOS}}} p_{\mathrm{SM}}(a \mid \epsilon)
= 1 .
$$

Countable additivity is the one genuinely hard part, and it turns on a topological accident worth naming: $\Sigma_{\mathrm{EOS}}$ is **finite**. Give it the discrete topology and it is compact, so $\Sigma_{\mathrm{EOS}}^\infty$ is compact by Tychonoff's theorem, and so is every cylinder. A decreasing sequence of nonempty compact sets has nonempty intersection (Cantor), so a decreasing sequence of cylinders with *empty* intersection must have had empty members, hence measure zero in the limit. Continuity at $\emptyset$ upgrades finite additivity to countable additivity. A finite vocabulary is not a convenience assumption here. It is load-bearing.

### Step 3: Carathéodory extends it to a measure

A pre-measure on an algebra is not yet what we want, because the events we care about are not cylinders. "This sequence never contains $\mathrm{EOS}$" is not decided by any finite prefix. It is a countable intersection of cylinders, and the algebra need not contain it.

**Carathéodory's extension theorem** closes the gap: a pre-measure on an algebra $\mathcal{A}$ extends to a genuine probability measure on the sigma-algebra $\sigma(\mathcal{A})$ it generates, and both the sigma-algebra and the extension are unique. Applied here it delivers

$$
\left(\Sigma_{\mathrm{EOS}}^{\infty},\ \sigma(\mathcal{C}_{\mathrm{EOS}}),\ \mathbb{P}\right),
$$

a probability space that agrees with the model on every cylinder and now also measures the events built out of countably many of them. The non-termination event is one of those.

### Step 4: cut at the first EOS

One mismatch is left. The space is over $\Sigma_{\mathrm{EOS}}^\infty$, but a language model talks about $\Sigma^*$: strings that are finite and contain no $\mathrm{EOS}$. Repeat the cylinder construction over the target space, with suffixes now drawn from $\Sigma^* \cup \Sigma^\infty$,

$$
C(\mathcal{H})
\coloneqq
\left\{
\mathbf{y}\boldsymbol{\omega}
\ :\
\mathbf{y} \in \mathcal{H},\
\boldsymbol{\omega} \in \Sigma^* \cup \Sigma^\infty
\right\},
$$

so that elements of $C(\mathcal{H})$ carry no $\mathrm{EOS}$ and may be finite. Collect these into $\mathcal{C}$ exactly as before, and $\sigma(\mathcal{C})$ is a sigma-algebra by the same argument. The subscript is the whole difference: $\mathcal{C}_{\mathrm{EOS}}$ lives over the augmented vocabulary, $\mathcal{C}$ over the plain one.

Then map across with a [[random-variables|random variable]]:

$$
X(\boldsymbol{\omega})
\coloneqq
\begin{cases}
\boldsymbol{\omega}_{<k} & \text{if the first } \mathrm{EOS} \text{ in } \boldsymbol{\omega} \text{ is at position } k, \\
\boldsymbol{\omega} & \text{if } \boldsymbol{\omega} \text{ contains no } \mathrm{EOS}.
\end{cases}
$$

$X$ reads a sequence and returns what the model would actually have emitted: the stretch before it first said stop, or the whole infinite thing if it never did. It is measurable, and pushing $\mathbb{P}$ forward through it gives

$$
\left(\Sigma^* \cup \Sigma^\infty,\ \sigma(\mathcal{C}),\ \mathbb{P}'\right),
\qquad
\mathbb{P}'(X \in \mathcal{E}) \coloneqq \mathbb{P}\left(X^{-1}(\mathcal{E})\right),
$$

which is the space we wanted. The construction is done.

## What the construction buys

The point of the work is that quantities we could previously only gesture at are now genuinely defined. Three of them.

**The prefix weight is a probability.** Chasing $X^{-1}$ through the definitions, an infinite sequence maps into $C(\mathbf{y})$ exactly when it starts with $\mathbf{y}$ and says nothing about stopping until after $\mathbf{y}$ is complete. That is precisely the cylinder $C_{\mathrm{EOS}}(\mathbf{y})$, so

$$
\mathbb{P}'\left(X \in C(\mathbf{y})\right)
=
\mathbb{P}\left(C_{\mathrm{EOS}}(\mathbf{y})\right)
=
\pi(\mathbf{y}).
$$

The intuition promised at the top is now a theorem: $\pi(\mathbf{y})$ *is* the probability that the model's output begins with $\mathbf{y}$, terminating or not.

This is worth comparing with the [[language-modeling#every-language-model-can-be-locally-normalized|prefix probability]] $\sum_{\mathbf{y}'} p_{\mathrm{LM}}(\mathbf{y}\mathbf{y}')$ defined for a language model, which sums only over *finite* extensions. On a tight model the two agree, and the name transfers. On a non-tight one they come apart, and their gap is exactly the leak, localized to $\mathbf{y}$. Defining the prefix probability as a sum over finite extensions is only available once you already know the model is tight, which is why the product is the primitive here and the sum is the derived quantity.

**A finite string gets the probability we expected.** The sequences mapping to $\mathbf{y}$ are those of the form $\mathbf{y}\,\mathrm{EOS}\,\boldsymbol{\omega}'$, that is the cylinder $C_{\mathrm{EOS}}(\mathbf{y}\,\mathrm{EOS})$, so

$$
\mathbb{P}'(X = \mathbf{y})
=
\pi(\mathbf{y})\,p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y})
=
p_{\mathrm{LN}}(\mathbf{y}).
$$

The familiar formula was right. It just needed a space to be right *in*.

**Tightness becomes a statement about an event.** Both $\{\mathbf{y}\}$ and $\Sigma^\infty$ are measurable in $\sigma(\mathcal{C})$, and they partition the space, so

$$
\mathbb{P}'\left(X \in \Sigma^\infty\right)
+
\sum_{\mathbf{y}\in\Sigma^*}
\mathbb{P}'(X = \mathbf{y})
= 1 .
$$

A model is tight exactly when $\mathbb{P}'(X \in \Sigma^\infty) = 0$, and then it is a language model. The deficit was never mysterious. It is the probability of the event "generation runs forever", which we can now name.

:::note EOS is not an axiom
The construction also explains where $\mathrm{EOS}$ comes from, rather than positing it. Divide the two displays above:

$$
p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y})
=
\frac{\mathbb{P}'(X = \mathbf{y})}{\mathbb{P}'\left(X \in C(\mathbf{y})\right)}
=
\mathbb{P}'\left(X = \mathbf{y} \mid X \in C(\mathbf{y})\right).
$$

The $\mathrm{EOS}$ probability is a conditional probability that was there all along: given that the output starts with $\mathbf{y}$, the chance that it is *exactly* $\mathbf{y}$ rather than any continuation of it. A stop symbol is the only way a locally normalized model can express that number, which is why it needs one and a globally normalized model does not.
:::

## Characterizing tightness

We can now answer the question the examples raised: given the conditionals, when is the model tight?

Work in $(\Sigma_{\mathrm{EOS}}^\infty, \sigma(\mathcal{C}_{\mathrm{EOS}}), \mathbb{P})$ and let

$$
\mathcal{A}_k \coloneqq \left\{\boldsymbol{\omega} \in \Sigma_{\mathrm{EOS}}^\infty : \omega_k = \mathrm{EOS}\right\}
$$

be the event that $\mathrm{EOS}$ appears at position $k$. Each $\mathcal{A}_k$ is a rank-$k$ cylinder, so it is measurable. Generation terminates on $\bigcup_k \mathcal{A}_k$, and therefore runs forever on the complement:

$$
\mathbb{P}'\left(X \in \Sigma^\infty\right)
=
\mathbb{P}\left(\bigcap_{k=1}^{\infty} \mathcal{A}_k^c\right).
$$

The quantity that controls this is the $\mathrm{EOS}$ probability at step $t$ *given that the model has not already stopped*:

$$
\tilde{p}_{\mathrm{EOS}}(t)
\coloneqq
\mathbb{P}\left(\mathcal{A}_t \mid \mathcal{A}_1^c \cap \cdots \cap \mathcal{A}_{t-1}^c\right)
=
\frac{
\sum_{\mathbf{y}\in\Sigma^{t-1}} \pi(\mathbf{y})\, p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y})
}{
\sum_{\mathbf{y}\in\Sigma^{t-1}} \pi(\mathbf{y})
}.
$$

The right-hand side says what it is concretely: the average $\mathrm{EOS}$ probability over all prefixes of length $t-1$, each weighted by how likely the model was to produce it. This is the honest per-step exit probability, as opposed to the exit probability after any one prefix.

### The exact condition

The characterization is due to [Du et al. 2023](https://arxiv.org/abs/2212.10502), and it is an equivalence:

$$
\text{the model is tight}
\iff
\tilde{p}_{\mathrm{EOS}}(t) = 1 \text{ for some } t
\quad\text{or}\quad
\sum_{t=1}^{\infty} \tilde{p}_{\mathrm{EOS}}(t) = \infty .
$$

The first case is the trivial one: at some step the model stops with certainty, so it cannot run past $t$. The second is the substance. Since

$$
\mathbb{P}\left(\bigcap_{t=1}^\infty \mathcal{A}_t^c\right)
=
\prod_{t=1}^{\infty}\left(1 - \tilde{p}_{\mathrm{EOS}}(t)\right),
$$

tightness is the statement that this infinite product vanishes, and an infinite product $\prod_t (1-p_t)$ with $p_t \in [0,1)$ is zero if and only if $\sum_t p_t$ diverges. (That equivalence is a standard consequence of the Borel-Cantelli lemmata, applied to an independent sequence of events with those probabilities.)

So the right mental image is not "is there an exit?" but "do the exits add up?". Termination is certain exactly when the per-step chances of stopping form a divergent series. Each one may be tiny. What matters is the total.

### The condition you can actually check

$\tilde{p}_{\mathrm{EOS}}(t)$ has a sum over $\Sigma^{t-1}$ in it, which is a partition function and generally intractable. The usable result replaces it with a lower bound that ignores *which* prefix the model is at and looks only at how long it is. Suppose some function $f$ of the length alone floors the stopping probability,

$$
p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y}) \ge f(t)
\quad\text{for every } \mathbf{y}\in\Sigma^{t} \text{ and every } t .
$$

If $\sum_{t=1}^{\infty} f(t) = \infty$, the model is tight.

This follows from the equivalence: a uniform lower bound on the $\mathrm{EOS}$ probability at length $t$ survives the weighted average, so $\tilde{p}_{\mathrm{EOS}}$ inherits it, and a series dominating a divergent series diverges. It is what one reaches for in practice, because checking a bound per length is tractable where computing $\tilde{p}_{\mathrm{EOS}}$ is not.

The uniform floor $p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y}_{<t}) \ge \varepsilon > 0$ is the special case $f(t) = \varepsilon$, whose series $\sum_t \varepsilon$ diverges immediately. That is the whole content of the constant-floor argument: not that $\varepsilon$ is positive, but that adding it to itself forever diverges. Seen this way it is obviously far from necessary, since $f$ may go to zero as long as it does so slowly.

:::example Two models that differ only in an exponent
Let $\Sigma = \{a\}$, so the only strings are $a^n$ and the only prefix of length $t-1$ is $a^{t-1}$. The weighted average collapses, giving $\tilde{p}_{\mathrm{EOS}}(t) = p_{\mathrm{SM}}(\mathrm{EOS}\mid a^{t-1})$ exactly, and the theorem can be applied by hand.

**Tight.** For every $k \ge 0$ set

$$
p_{\mathrm{SM}}(\mathrm{EOS} \mid a^k) = \frac{1}{k+2},
\qquad
p_{\mathrm{SM}}(a \mid a^k) = \frac{k+1}{k+2}.
$$

Then $\tilde{p}_{\mathrm{EOS}}(t) = \tfrac{1}{t+1}$, and $\sum_{t\ge1}\tfrac{1}{t+1}$ is the harmonic series, which diverges. Tight. Confirm it directly: the prefix weight telescopes,

$$
\pi(a^n)
=
\prod_{k=0}^{n-1}\frac{k+1}{k+2}
=
\frac{1}{n+1},
\qquad
p_{\mathrm{LN}}(a^n)
=
\frac{1}{(n+1)(n+2)},
$$

and so does the total,

$$
\sum_{n=0}^{\infty}\frac{1}{(n+1)(n+2)}
=
\sum_{n=0}^{\infty}\left(\frac{1}{n+1}-\frac{1}{n+2}\right)
= 1 .
$$

**Non-tight.** Square the exit probability:

$$
p_{\mathrm{SM}}(\mathrm{EOS} \mid a^k) = \frac{1}{(k+2)^2},
\qquad
p_{\mathrm{SM}}(a \mid a^k) = 1 - \frac{1}{(k+2)^2}.
$$

Now $\tilde{p}_{\mathrm{EOS}}(t) = \tfrac{1}{(t+1)^2}$ and $\sum_{t\ge1}\tfrac{1}{(t+1)^2} = \tfrac{\pi^2}{6} - 1 \approx 0.645$, which converges. Non-tight. Directly again, using $1-\tfrac{1}{m^2} = \tfrac{(m-1)(m+1)}{m^2}$ so that the product telescopes twice:

$$
\pi(a^n)
=
\prod_{m=2}^{n+1}\left(1 - \frac{1}{m^2}\right)
=
\frac{1}{n+1}\cdot\frac{n+2}{2}
=
\frac{n+2}{2(n+1)},
$$

giving $p_{\mathrm{LN}}(a^n) = \tfrac{1}{2(n+1)(n+2)}$ and

$$
\sum_{n=0}^{\infty}\frac{1}{2(n+1)(n+2)}
=
\frac{1}{2}.
$$

Exactly half the probability sits on the single infinite sequence $a^\infty$, even though this model offers a way out at every prefix and never once sets $p_{\mathrm{SM}}(\mathrm{EOS}\mid\cdot)$ to zero. Its exits shrink quadratically, and quadratic exits do not add up. This is the promised counterexample to sufficiency, and it is the cleanest statement of what tightness measures: not whether the model can stop, but whether its chances to stop accumulate.
:::

## Why it matters in practice

None of this is hypothetical. Tightness is not guaranteed by training: an [[recurrent-neural-networks|RNN]] language model fit by gradient descent can land on parameters that are non-tight ([Chen et al. 2018](https://aclanthology.org/N18-1205/)), and the exact characterization above is what tells you which ones. Nor is it automatic for the classical models: whether an $n$-gram model estimated from data is tight is a question about its transition structure, of the kind the bigram example makes concrete.

The stakes are that a non-tight model quietly breaks the things built on top of it. Perplexity compares against a distribution that does not sum to one. Sampling has positive probability of never returning. Any claim of the form "the model assigns probability $p$ to this string" is measured against a total that is not one. The definitions in [[language-modeling]] assume $p_{\mathrm{LN}} = p_{\mathrm{LM}}$ throughout, and tightness is the hypothesis that earns that equality.

By contrast a globally normalized model with a finite normalizer is a language model for free, by construction, since it distributes a finite total over $\Sigma^*$ and nothing else. The trade is the one that made local normalization standard in the first place: local normalization buys a tractable normalizer at the price of a guarantee, and this page is the bill.
