---
title: Kolmogorov complexity
type: concept
created: 2026-07-01
updated: 2026-07-01
tags: [theory, math]
status: draft
sources: ["src:affa8c9017"]
---

# Kolmogorov complexity

Kolmogorov complexity measures the information content of a single string by the length of the shortest program that produces it. A string with a pattern (`0` repeated a million times) has a tiny generating program and so is "simple"; a string with no exploitable structure needs a program essentially as long as the string itself and is "random". It makes the intuitive idea of compressibility precise, and it gives a clean, counting-based way to prove that certain [[decision-problems|languages]] are hard, including the non-regularity arguments in [[pumping-lemma]].

## Definition

For a word $x \in (\Sigma_{\text{bool}})^*$, the **Kolmogorov complexity** $K(x)$ is the minimum, over all programs (say Pascal programs) that [[decision-problems|generate]] $x$, of the program's length in bits:

$$
K(x) = \min \{\, |P| \;\mid\; P \text{ is a program that outputs } x \,\}.
$$

Here a program "generates $x$" means it prints $x$ when run on the empty input. Small $K(x)$ means $x$ has a short description; large $K(x)$ means it does not.

## An upper bound: nothing is much harder than itself

No word needs a program much longer than the word itself (**Lemma 2.4**): there is a constant $d$ with

$$
K(x) \leq |x| + d \quad \text{for every } x.
$$

:::proof
Take the trivial "print the literal" program:

```python
def A():
    print(x)   # x written out in full
```

Its length is $|x|$ (the literal) plus a fixed amount of scaffolding, the boilerplate `def`, `print`, and so on. That scaffolding does not change with $x$, so it is the constant $d$; the total is $|x| + d$.
:::

Complexity of a number is defined through its binary encoding: $K(n) = K(\mathrm{Bin}(n))$, where $\mathrm{Bin}(n)$ has length $\lfloor \log_2 (n + 1) \rfloor$ (one bit is saved because the leading digit of a binary number is always $1$). So a number's complexity is on the order of $\log_2 n$, not $n$.

## Incompressible words exist

The interesting direction is the lower bound: some words are genuinely incompressible. For every length $n$ there is a word $w_n \in (\Sigma_{\text{bool}})^n$ with (**Lemma 2.5**)

$$
K(w_n) \geq |w_n| = n.
$$

:::proof Counting argument
There are $2^n$ words of length exactly $n$. The number of programs *shorter than* $n$ bits is

$$
\sum_{i=0}^{n-1} 2^i = 2^n - 1,
$$

which is strictly fewer than $2^n$. Each program generates at most one word, so the short programs cannot cover all $2^n$ words. At least one word of length $n$ therefore has no program shorter than $n$, giving $K(w_n) \geq n$.
:::

The same pigeonhole reasoning shows most words are close to incompressible: short programs are a scarce resource, so they can only be spent on a small fraction of words.

## Random strings and numbers

This motivates a definition of randomness that needs no probability at all. A word $x$ is **random** if it cannot be compressed:

$$
K(x) \geq |x|.
$$

A number $n$ is random if $K(n) \geq \lfloor \log_2 (n + 1) \rfloor - 1$, that is, its shortest description is essentially its own binary length. A random object is one with no shorter description than itself: no pattern, no structure to exploit.

## The choice of language does not matter

A natural worry: does $K(x)$ depend on which programming language we count in? Only up to an additive constant (**Satz 2.1**). For any two languages $A$ and $B$ there is a constant $c_{A,B}$, depending only on $A$ and $B$ (not on $x$), with

$$
|K_A(x) - K_B(x)| \leq c_{A,B}.
$$

:::proof Interpreter argument
Write an interpreter $U_{A \to B}$: a fixed $B$-program that reads any $A$-program and simulates it. Prepending it to an $A$-program of length $K_A(x)$ yields a $B$-program that outputs $x$, so $K_B(x) \leq K_A(x) + c_{A \to B}$, where $c_{A \to B}$ is the interpreter's length. Swapping the roles gives $K_A(x) \leq K_B(x) + c_{B \to A}$. Taking $c_{A,B} = \max(c_{A \to B}, c_{B \to A})$ bounds the difference both ways.
:::

Because this constant is fixed, it disappears into the asymptotics, which is why we can speak of *the* Kolmogorov complexity without pinning down a language.

## Why it proves lower bounds

The payoff is a proof technique. If a language $L$ can be decided, then its $n$-th word $z_n$ must be *compressible*, describable in about $\log_2 n$ bits, because "the $n$-th word $L$ accepts" is itself a short specification ([[decision-problems]], Satz 2.2). Contrapositively, if a language is structured so that its $n$-th word is forced to be incompressible, no decider of the required kind can exist. [[pumping-lemma]] turns exactly this into a proof that specific languages are not regular.
