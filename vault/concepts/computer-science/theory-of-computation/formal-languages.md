---
title: Formal languages
type: concept
created: 2026-07-01
updated: 2026-07-23
tags: [theory, math]
status: draft
sources: ["src:affa8c9017"]
---

# Formal languages

Everything a computer reads, stores, or outputs is ultimately a finite string of symbols. Formal language theory takes that seriously and builds its whole vocabulary from one starting point: a finite set of symbols. A **problem** then becomes a **set of strings** (the inputs for which the answer is "yes"), which is why this handful of definitions underpins [[decision-problems]], [[finite-automata]], and, less obviously, sequence models in ML, where a vocabulary is an alphabet and a corpus is a sequence over it (see [[language-modeling]] and [[tokenization]]).

## Alphabets, letters, words

An **alphabet** $\Sigma$ is a finite, nonempty set. Its elements are called **letters** (or symbols). The choice of $\Sigma$ fixes what strings are allowed to be made of.

:::example
- $\Sigma_{\text{bool}} = \{0, 1\}$, the binary alphabet.
- $\Sigma_{\text{lat}} = \{a, b, c, \ldots, z\}$, the lowercase Latin letters.
- A model's token vocabulary is an alphabet too, just a large one.
:::

A **word** (or string) over $\Sigma$ is a finite, possibly empty, sequence of letters from $\Sigma$. The **empty word** is written $\epsilon$ (the sequence of length zero). The **length** $|w|$ is the number of letters in $w$, so $|\epsilon| = 0$. The number of occurrences of a specific letter $a$ in $w$ is written $|w|_a$; for example $|0100|_0 = 3$.

Two sets collect all words:

$$
\Sigma^* = \{\text{all words over } \Sigma\}, \qquad \Sigma^+ = \Sigma^* \setminus \{\epsilon\}.
$$

So $\Sigma^*$ includes the empty word and $\Sigma^+$ excludes it. $\Sigma^*$ is the object almost every later definition ranges over.

## Operations on words

- **Concatenation** glues two words end to end. It is the map $\mathrm{Kon}: \Sigma^* \times \Sigma^* \to \Sigma^*$ with $\mathrm{Kon}(x, y) = x \cdot y = xy$. It is associative, and $\epsilon$ is its identity ($\epsilon w = w \epsilon = w$), so $(\Sigma^*, \cdot)$ is a monoid (in fact the *free* monoid on $\Sigma$).
- **Reversal**: for $w = a_1 a_2 \cdots a_n$, the reversal is $w^R = a_n a_{n-1} \cdots a_1$.
- **Iteration** (power): $w^n$ is $w$ concatenated with itself $n$ times, with $w^0 = \epsilon$. So $(01)^3 = 010101$.

### Subwords, prefixes, suffixes

$v$ is a **subword** of $w$ if $w = xvy$ for some $x, y \in \Sigma^*$ (the surrounding pieces may be empty). It is a **prefix** if $w = vy$, and a **suffix** if $w = xv$. A subword, prefix, or suffix is **proper** if it is neither the whole word nor $\epsilon$ (that is $v \neq w$ and $v \neq \epsilon$). The empty word is a subword of every word.

## $\Sigma^*$ is countably infinite

Although $\Sigma^*$ is infinite, we can list its words one after another without missing any, which is what "countable" means (see the bijection view in [[decision-problems]]). The trick is the **canonical order**: sort first by length, then alphabetically within each length.

$$
\epsilon,\ 0,\ 1,\ 00,\ 01,\ 10,\ 11,\ 000,\ \ldots
$$

Assign $\epsilon \mapsto 0$, then number all length-1 words, then all length-2 words, and so on. Every word has a finite length, so it appears at some finite position; this gives a bijection $\Sigma^* \to \mathbb{N}$. (Sorting *purely* alphabetically would fail, since infinitely many words, $0, 00, 000, \ldots$, would come before $1$.) This canonical order is reused constantly: "the $n$-th word of a language" always means the $n$-th in this order.

## $\Sigma^\infty$ is uncountable

Everything so far has been about *finite* words. Allowing a word to run forever changes the size of the set completely. Write

$$
\Sigma^\infty = \{\text{all infinite words } a_1 a_2 a_3 \cdots \text{ over } \Sigma\}
$$

for the set of one-way infinite sequences over $\Sigma$ (some texts write $\Sigma^\omega$). It is disjoint from $\Sigma^*$: every member of $\Sigma^*$ has finite length, every member of $\Sigma^\infty$ has none. And where $\Sigma^*$ could be listed, $\Sigma^\infty$ cannot: as soon as $\Sigma$ has at least two letters, $\Sigma^\infty$ is **uncountable**. Two letters are needed for that. A one-letter alphabet gives $\Sigma^\infty$ a single element, the constant sequence $aaa\cdots$, which is a *finite* set and so trivially countable; the size jump only appears once each position carries a genuine choice. The proof for $|\Sigma|\ge 2$ is **Cantor's diagonal argument**, the archetypal way to show a set is too big to enumerate.

:::proof Cantor's diagonal argument
Two letters are enough: fix $\{0,1\} \subseteq \Sigma$, so a listing of $\Sigma^\infty$ would in particular list all of $\{0,1\}^\infty$. Suppose, for contradiction, that $\{0,1\}^\infty$ *is* countable, so its members can be arranged in a single infinite list $s_1, s_2, s_3, \ldots$, each $s_n = s_{n,1}\, s_{n,2}\, s_{n,3} \cdots$ an infinite binary string. Line them up and read down the diagonal, the $n$-th bit of the $n$-th string:

$$
\begin{aligned}
s_1 &= \underline{s_{1,1}}\, s_{1,2}\, s_{1,3}\, \cdots \\
s_2 &= s_{2,1}\, \underline{s_{2,2}}\, s_{2,3}\, \cdots \\
s_3 &= s_{3,1}\, s_{3,2}\, \underline{s_{3,3}}\, \cdots \\
&\ \ \vdots
\end{aligned}
$$

Now build one string $d \in \{0,1\}^\infty$ by flipping every diagonal bit,

$$
d_n = 1 - s_{n,n},
$$

so $d$ disagrees with $s_n$ in position $n$, for every $n$. Then $d$ cannot equal any $s_n$: whatever row you check, they already differ at the diagonal. So $d$ is an infinite binary string missing from a list that was supposed to contain them all, a contradiction. No enumeration of $\{0,1\}^\infty$ exists, hence none of $\Sigma^\infty$, so $\Sigma^\infty$ is uncountable.
:::

The flipped diagonal $d$ can be read as the binary expansion of a real number, which is the same construction that makes the interval $[0,1]$, and therefore $\mathbb{R}$, uncountable: there are strictly more infinite binary strings than natural numbers. The single step from "finite words" to "infinite words" is thus the jump from countable to uncountable. That jump has teeth in [[language-modeling]]: a distribution over $\Sigma^*$ is an ordinary discrete distribution, but the probability mass a sequence model can leak onto never-terminating outputs lives on $\Sigma^\infty$, an uncountable set, which is exactly why reasoning about it needs the measure-theoretic machinery of [[probability-spaces]].

## Languages

A **language** $L$ over $\Sigma$ is any subset $L \subseteq \Sigma^*$. That is the whole definition: a language is a set of words. Its **complement** (relative to $\Sigma$) is $L^C = \Sigma^* \setminus L$. Two trivial languages recur: the empty language $L_\emptyset = \emptyset$ and the one-word language $L_\epsilon = \{\epsilon\}$ (note these differ: $\emptyset$ contains nothing, $\{\epsilon\}$ contains the empty word).

Because languages are sets, the set operations $\cup$, $\cap$, and $\setminus$ apply directly. Two more operations are specific to languages:

- **Concatenation** of languages: $L_1 L_2 = \{ xy \mid x \in L_1,\ y \in L_2 \}$, every way to follow a word of $L_1$ with a word of $L_2$. A language times itself is a power, $L^2 = LL$, and generally $L^0 = \{\epsilon\}$, $L^{n+1} = L^n L$.
- **Kleene star**: $L^* = \bigcup_{n \geq 0} L^n$, any number (including zero) of words from $L$ concatenated. Writing $\Sigma^*$ with the star is no accident: it is exactly the star of the language $\Sigma = \{ a \mid a \in \Sigma \}$ of single letters.

:::warning Words can disappear under concatenation
$|L_1 L_2|$ is not $|L_1| \cdot |L_2|$ in general: different pairs can produce the same word, so results collapse. And if either $L_1$ or $L_2$ is empty, then $L_1 L_2 = \emptyset$.
:::

### Algebraic laws

Concatenation distributes over union from the left (**Lemma 2.1**): for languages $L_1, L_2, L_3$,

$$
L_1 (L_2 \cup L_3) = L_1 L_2 \cup L_1 L_3.
$$

:::proof
Unfold both sides to the set-builder level and compare:

$$
\begin{aligned}
L_1 L_2 \cup L_1 L_3 &= \{ xy \mid x \in L_1,\ y \in L_2 \} \cup \{ xy \mid x \in L_1,\ y \in L_3 \} \\
&= \{ xy \mid x \in L_1,\ y \in L_2 \cup L_3 \} \\
&= L_1 (L_2 \cup L_3).
\end{aligned}
$$
:::

With intersection the two sides are not equal, only related by inclusion (**Lemma 2.2**):

$$
L_1 (L_2 \cap L_3) \subseteq L_1 L_2 \cap L_1 L_3.
$$

The inclusion can be strict: a word on the right can arise from two *different* factorizations, one using a $y \in L_2$ and another using a $y \in L_3$, without any single $y$ lying in both $L_2$ and $L_3$.

## Homomorphisms

A **homomorphism** is a concatenation-respecting translation between alphabets. Given alphabets $\Sigma_1, \Sigma_2$, a function $h: \Sigma_1^* \to \Sigma_2^*$ is a homomorphism if

$$
h(\epsilon) = \epsilon \qquad \text{and} \qquad h(uv) = h(u)\, h(v) \ \text{ for all } u, v \in \Sigma_1^*.
$$

The second condition means $h$ is fixed once you choose an image for each single letter: a word is translated letter by letter and the pieces concatenated. It does **not** have to preserve length. A letter may map to $\epsilon$, one symbol, or several symbols. Homomorphisms are the standard way to *encode* one alphabet in another, for instance mapping a three-symbol alphabet into binary so that everything can be studied over $\Sigma_{\text{bool}}$.
