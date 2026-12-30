---
title: Pumping lemma
type: concept
created: 2026-07-01
updated: 2026-12-30
tags: [theory, math]
status: draft
sources: ["src:affa8c9017"]
---

# Pumping lemma

Showing that a language *is* [[finite-automata|regular]] is easy: build an automaton. Showing a language is *not* regular is a proof of non-existence, that no finite automaton whatsoever works, which is genuinely harder. The pumping lemma is the standard tool for it. Its engine is a counting argument: a [[finite-automata|DFA]] has only finitely many states, so on any sufficiently long input it must revisit a state, and a revisited state is a loop that can be traversed any number of times. If repeating that loop ever produces a word the language should reject, the language cannot have been regular.

:::warning These methods only prove non-regularity
Every technique here can show a language is *not* regular. None can show it *is* regular, so a failed attempt proves nothing. To prove regularity, exhibit an automaton or a regular expression.
:::

## The pigeonhole core: indistinguishability

The underlying fact (**Lemma 3.3**) is that a DFA cannot tell apart two words that drive it into the same state. If $\hat{\delta}(q_0, x) = \hat{\delta}(q_0, y) = p$, then reading any continuation $z$ from $p$ lands both in the same final state, so

$$
xz \in L(A) \iff yz \in L(A) \quad \text{for every } z \in \Sigma^*.
$$

That gives a proof recipe. Suppose $L$ were regular, recognized by a DFA with $m$ states. Consider $m + 1$ carefully chosen words. By the pigeonhole principle two of them, $x \neq y$, reach the same state. Now append a suffix $z$ chosen so that exactly one of $xz$, $yz$ is in $L$. That contradicts the equivalence above, so no such DFA exists.

:::example A language that is not regular
Let $L = \{ a^m b^n c^n \mid m \geq 1,\ n \geq 0 \} \cup \{b, c\}^*$. Assume a DFA with $m = |Q|$ states recognizes it, and feed it the $m+1$ words $ab^0, ab^1, \ldots, ab^m$. Two of them collide: $\hat{\delta}(q_0, ab^i) = \hat{\delta}(q_0, ab^j)$ with $i \neq j$. Appending $z = c^i$ gives $ab^i c^i \in L$ but $ab^j c^i \notin L$, a contradiction. The DFA cannot remember the unbounded count $i$ that it must later match.
:::

## The pumping lemma

The pumping lemma packages that loop into a reusable statement. If $L$ is regular, there is a constant $n_0$ (essentially the number of states) such that every word $w \in L$ with $|w| \geq n_0$ can be split into three parts

$$
w = y\,x\,z \quad \text{with} \quad |yx| \leq n_0,\quad |x| \geq 1,\quad \text{and}\quad y x^k z \in L \ \text{ for all } k \geq 0.
$$

The middle part $x$ is the loop; $y$ leads into it and $z$ leads out. "Pumping" $x$ up ($k \geq 2$) or down ($k = 0$, cutting the loop) must keep the word in $L$.

![A path from the start state through y to a repeated state p, a loop x on p, then z to an accepting state; the split satisfies $|yx| \le n_0$ and $|x| \ge 1$|520](../../../assets/pumping-lemma/pumping-loop.webp)

Why the split exists: reading the first $n_0$ letters of $w$ passes through $n_0 + 1$ states, so by pigeonhole one state $p$ repeats within those first $n_0$ letters. Let $y$ be read up to the first visit of $p$, $x$ the (nonempty, length $\leq n_0$) piece read between the two visits, and $z$ the rest. Since $x$ returns the DFA to $p$, looping it any number of times leaves the final state unchanged, so every $yx^kz$ is accepted iff $w$ is.

:::proof $\{0^n 1^n \mid n \in \mathbb{N}\}$ is not regular
Assume it is regular with pumping constant $n_0$, and take $w = 0^{n_0} 1^{n_0} \in L$ (length $\geq n_0$). Any valid split has $|yx| \leq n_0$, so $yx$ lies entirely in the leading block of $0$s; thus $x = 0^m$ with $m \geq 1$. Pumping once more,

$$
y x^2 z = 0^{n_0 + m} 1^{n_0} \notin L,
$$

since the counts of $0$s and $1$s no longer match. This contradicts the lemma, so $L$ is not regular.
:::

:::proof A mirror-language pumping example
Let

$$
L_{\text{mirror}} = \{ uab u^R \mid u \in \{a,b\}^* \}.
$$

Assume $L_{\text{mirror}}$ is regular with pumping constant $n_0$, and choose

$$
w = a^{n_0}ab a^{n_0}.
$$

This word is in the language by taking $u = a^{n_0}$. For every valid split $w = yxz$ with $|yx| \leq n_0$ and $|x| \geq 1$, the pumped block $x$ sits inside the first run of $a$s, so $x = a^m$ for some $m \geq 1$. Pumping up gives

$$
yx^2z = a^{n_0 + m}ab a^{n_0}.
$$

Now the part before `ab` has more $a$s than the reversed part after `ab`, so the result is not in $L_{\text{mirror}}$. That contradicts the pumping lemma, hence the language is not regular.
:::

To use the lemma you get to *choose* the long word $w$ and the pump exponent $k$, but the adversary chooses the split $y, x, z$; a correct proof must defeat *every* admissible split, which the constraint $|yx| \leq n_0$ usually makes possible by forcing $x$ into a region you control.

## An alternative: the Kolmogorov-complexity method

A different route uses [[kolmogorov-complexity]] and is sometimes cleaner (**Satz 3.1**). If $L$ is regular, then for a fixed prefix $x$ the "continuation language" $L_x = \{ y \mid xy \in L \}$ is also decided by the same automaton, started from the state $\hat{\delta}(q_0, x)$. Encoding that state takes a *constant* number of bits (there are finitely many states), so by the [[decision-problems]] bound (Satz 2.2) the $n$-th word of $L_x$ has complexity

$$
K(y) \leq \lceil \log_2(n + 1) \rceil + c,
$$

with $c$ independent of the prefix. If some family of prefixes forces a word that violates this bound, $L$ is not regular.

:::example $\{ ww \mid w \in \{0,1\}^* \}$ is not regular
For each $m$, the word $0^m 1$ is the *first* word in the continuation language $L_{0^m 1} = \{ y \mid 0^m 1 y \in L \}$. The bound then gives $K(0^m 1) \leq \lfloor \log_2 2 \rfloor + c = 1 + c$, a constant. But there are only finitely many programs of length at most $1 + c$, yet infinitely many words $0^m 1$, each of which would need its own short program. That is impossible, so $L$ is not regular.
:::
