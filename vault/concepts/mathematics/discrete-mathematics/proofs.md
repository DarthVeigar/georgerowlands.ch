---
title: Proofs
type: concept
created: 2026-08-10
updated: 2026-08-10
tags: [math, theory]
status: draft
sources: ["src:d70ae4b071"]
---

# Proofs

A **proof** shows that a statement is true beyond any doubt, by giving a logical argument in the sense of [[propositional-logic]]: a chain of steps from things already accepted to the claim in question. Mathematical statements come in three states depending on what is known about them.

1. A **theorem** is a statement that has been proved true.
2. A **conjecture** is a statement believed true or false, with no proof either way.
3. A **disproof** establishes that a statement is false.

Writing a proof is turning a conjecture into a theorem. Two smaller words appear alongside: a **lemma** is a theorem proved mainly as a step toward a bigger one, and a **corollary** is a theorem that follows quickly from one just proved.

## Proving conditional statements

Almost every claim worth proving can be phrased as a conditional, "if $P$ then $Q$", written $P \implies Q$. Here $P$ is the **hypothesis** and $Q$ the **conclusion**. Getting a statement into this form is the first move, and it is nearly always possible.

The reason to aim for this shape is that the truth table of the conditional says exactly what work is required.

| $p$ | $q$ | $p \implies q$ |
| :-: | :-: | :-: |
| $0$ | $0$ | $1$ |
| $0$ | $1$ | $1$ |
| $1$ | $0$ | $0$ |
| $1$ | $1$ | $1$ |

Only one row makes the conditional false, the one with a true hypothesis and a false conclusion. The rows with a false hypothesis are true for free. So proving $P \implies Q$ means ruling out that single row: assume $P$ holds, and show $Q$ is forced. Nothing needs to be said about the case where $P$ fails.

Once the conditional is established, modus ponens is what makes it useful, since knowing $P \implies Q$ and $P$ yields $Q$:

$$
\begin{array}{c}
P \implies Q \\
P \\
\hline
\therefore\, Q
\end{array}
$$

:::example
Typical conditional statements to prove:

- If $n$ is an integer and $n$ is even, then $n^2$ is even.
- If $n$ is an integer and $n$ is odd, then $n^2$ is odd.
:::

Two definitions carry most of the examples below. An integer $n$ is **even** when $n = 2k$ for some integer $k$, and **odd** when $n = 2k+1$ for some integer $k$. Unpacking a definition into an equation like this is usually the first line of a proof and often most of the work.

### Direct proof

A **direct proof** starts from the hypothesis and reaches the conclusion through known facts, definitions and inference rules. The layout is fixed enough to be worth memorizing: state what is assumed, do the steps, then announce the conclusion with a word like "therefore" or "thus". The end is marked with $\blacksquare$ or with QED, short for *quod erat demonstrandum*, "which was to be demonstrated".

:::proof
**If $P$, then $Q$.**

Proof: Suppose $P$ is true.

- Some logical steps.

Therefore $Q$ is true. $\blacksquare$
:::

:::example
**If $n$ is an integer and $n$ is odd, then $n^2$ is odd.**

Proof: Suppose $n$ is an integer and $n$ is odd.

- Then $n = 2k+1$ for some integer $k$, by the definition of an odd integer.
- Thus $n^2 = (2k+1)^2 = 4k^2 + 4k + 1 = 2(2k^2 + 2k) + 1$.
- So $n^2 = 2m+1$ where $m = 2k^2 + 2k$, which is an integer.

Therefore $n^2$ is odd, by the definition of an odd integer. $\blacksquare$

The whole proof is three moves: replace "odd" by what it means, do algebra until the target shape appears, and read the definition backwards. Notice the last step names $m$ explicitly rather than gesturing at it, because the definition of odd demands an integer and $2k^2+2k$ has to be shown to be one.
:::

#### Proof by cases

Sometimes no single argument covers every possibility, and the proof splits into **cases**. Each case gets its own argument, and the conclusion follows once all of them are done. The one requirement, and the only place this technique goes wrong, is that the cases must be **exhaustive**: together they must cover every situation the hypothesis allows.

:::proof
**If $P$, then $Q$.**

Proof: Suppose $P$ is true. Then consider the following cases.

**Case 1:** Suppose something.

- Some logical steps.

**Case 2:** Suppose something else.

- Some logical steps.

These cases are exhaustive and each gives $Q$, so $Q$ is true. $\blacksquare$
:::

:::example
**If $n$ is an integer, then $1 + (-1)^n(2n-1)$ is a multiple of 4.**

Proof: Suppose $n$ is an integer. Every integer is either even or odd, so these two cases are exhaustive.

**Case 1:** Suppose $n$ is even.

- Then $n = 2k$ for some integer $k$, and $(-1)^n = 1$.
- Thus $1 + (-1)^n(2n-1) = 1 + (2(2k)-1) = 1 + 4k - 1 = 4k$, a multiple of 4.

**Case 2:** Suppose $n$ is odd.

- Then $n = 2k+1$ for some integer $k$, and $(-1)^n = -1$.
- Thus $1 + (-1)^n(2n-1) = 1 - (2(2k+1)-1) = 1 - (4k+1) = -4k$, also a multiple of 4.

Therefore $1 + (-1)^n(2n-1)$ is always a multiple of 4. $\blacksquare$

The case split is doing real work here. The term $(-1)^n$ has no single algebraic form, and splitting on the parity of $n$ is what turns it into a number.
:::

#### Without loss of generality

When two cases are the same argument with the labels swapped, writing both out is noise. The phrase **without loss of generality**, abbreviated WLOG, handles one case and states that the other is identical after renaming. It is only honest when the situation really is symmetric.

:::example
**If two integers $a$ and $b$ have opposite parity, then $a + b$ is odd.**

Proof: Suppose $a$ and $b$ are integers of opposite parity. Without loss of generality, take $a$ even and $b$ odd, since addition is commutative and the other case is this one with the names exchanged.

- Then $a = 2k$ and $b = 2m+1$ for some integers $k$ and $m$.
- Thus $a + b = 2k + 2m + 1 = 2(k+m) + 1$, which is odd.

Therefore the sum of two integers of opposite parity is odd. $\blacksquare$
:::

### Contrapositive proof

A **contrapositive proof** is a direct proof of a different statement, chosen because it is easier. Instead of proving $P \implies Q$, it proves $\lnot Q \implies \lnot P$, which the contrapositive law says is the same statement:

| $p$ | $q$ | $\lnot p$ | $\lnot q$ | $p \implies q$ | $\lnot q \implies \lnot p$ |
| :-: | :-: | :-: | :-: | :-: | :-: |
| $0$ | $0$ | $1$ | $1$ | $1$ | $1$ |
| $0$ | $1$ | $1$ | $0$ | $1$ | $1$ |
| $1$ | $0$ | $0$ | $1$ | $0$ | $0$ |
| $1$ | $1$ | $0$ | $0$ | $1$ | $1$ |

The last two columns agree in every row, so proving either one proves the other.

The risk is in forming the contrapositive, since negating a compound hypothesis correctly needs De Morgan's laws:

$$
\begin{align*}
\lnot(p \land q) &\equiv \lnot p \lor \lnot q \\
\lnot(p \lor q) &\equiv \lnot p \land \lnot q
\end{align*}
$$

A hypothesis with an "and" in it becomes an "or" when negated, and forgetting that produces a proof of the wrong claim.

:::proof
**If $P$, then $Q$.**

Proof: Suppose $Q$ is false.

- Some logical steps.

Therefore $P$ is false, so by contraposition $P \implies Q$. $\blacksquare$
:::

Note carefully which statement is assumed and which is derived. A contrapositive proof assumes the negated **conclusion** and derives the negated **hypothesis**, which is the reverse of the direction the original claim runs in.

:::example
Compare the two approaches on: **if $n$ is an integer and $7n + 9$ is even, then $n$ is odd.**

**Direct proof:** Suppose $n$ is an integer and $7n+9$ is even.

- Then $7n + 9 = 2k$ for some integer $k$.
- Subtracting $6n + 9$ from both sides gives $n = 2k - 6n - 9$.
- Thus $n = 2k - 6n - 10 + 1 = 2(k - 3n - 5) + 1$.
- So $n = 2m + 1$ where $m = k - 3n - 5$, an integer.

Therefore $n$ is odd. $\blacksquare$

**Contrapositive proof:** Suppose $n$ is not odd, so $n$ is even.

- Then $n = 2k$ for some integer $k$.
- Then $7n + 9 = 14k + 9 = 2(7k + 4) + 1$.
- So $7n + 9 = 2m + 1$ where $m = 7k+4$, an integer.

Therefore $7n+9$ is odd and so not even, which is the negated hypothesis. $\blacksquare$

Both are correct, and the second is easier to follow. The direct version has to carry $n$ on both sides of its own expression, an awkward step, while the contrapositive gets to start from the clean substitution $n = 2k$. Which direction is easier is usually decided by which side has the more useful definition to unpack.
:::

## Proof by contradiction

Direct and contrapositive proofs need a conditional to work on. **Proof by contradiction** does not, and can attack any statement at all. To prove $P$, assume $\lnot P$ and derive an absurdity, some statement $C$ together with its own negation. Since a true assumption cannot lead to a false conclusion, the assumption must have been wrong.

:::proof
**$P$.**

Proof: Suppose for the sake of contradiction that $\lnot P$ is true.

- Some logical steps.

This gives the contradiction $C \land \lnot C$. Therefore $P$ is true. $\blacksquare$
:::

What such a proof establishes is $\lnot P \implies (C \land \lnot C)$, and the table shows why that is the same as establishing $P$. The consequent $C \land \lnot C$ is false in every row, so the implication can only hold when $\lnot P$ is false as well:

| $P$ | $C$ | $\lnot P$ | $C \land \lnot C$ | $\lnot P \implies C \land \lnot C$ |
| :-: | :-: | :-: | :-: | :-: |
| $1$ | $1$ | $0$ | $0$ | $1$ |
| $1$ | $0$ | $0$ | $0$ | $1$ |
| $0$ | $1$ | $1$ | $0$ | $0$ |
| $0$ | $0$ | $1$ | $0$ | $0$ |

The implication column is true exactly in the rows where $P$ is true.

:::example
**The square root of 2 is irrational.**

Proof: Suppose for the sake of contradiction that $\sqrt{2}$ is rational.

- Then $\sqrt{2} = \tfrac{a}{b}$ for integers $a$ and $b$, and we may take the fraction to be fully reduced, so $a$ and $b$ have no common factors.
- In particular $a$ and $b$ are not both even, since two even numbers share the factor 2.
- Squaring gives $2 = \tfrac{a^2}{b^2}$, so $a^2 = 2b^2$.
- So $a^2$ is even, which forces $a$ to be even, because the square of an odd number is odd. Since $a$ and $b$ are not both even, $b$ is odd.
- Being even, $a = 2k$ for some integer $k$. Substituting into $a^2 = 2b^2$ gives $4k^2 = 2b^2$, so $b^2 = 2k^2$.
- So $b^2$ is even, which forces $b$ to be even.

This contradicts $b$ being odd. Therefore $\sqrt{2}$ is irrational. $\blacksquare$

The proof leans on a lemma proved above by contraposition, that $a^2$ even implies $a$ even, which is the contrapositive of "$a$ odd implies $a^2$ odd". This is what lemmas are for.
:::

### Contradiction for conditional statements

The technique also applies to conditionals, and here the truth table does the setup. To assume $\lnot(P \implies Q)$ is to assume the one row that makes a conditional false, so the assumption is that $P$ is true **and** $Q$ is false. That is more to work with than either a direct or a contrapositive proof gets, which is the appeal.

:::proof
**If $P$, then $Q$.**

Proof: Suppose for the sake of contradiction that $P$ is true and $Q$ is false.

- Some logical steps.

This gives the contradiction $C \land \lnot C$. Therefore $P \implies Q$. $\blacksquare$
:::

:::example
**If $n$ is an integer and $n^2$ is even, then $n$ is even.**

Proof: Suppose for the sake of contradiction that $n$ is an integer, $n^2$ is even, and $n$ is not even, so $n$ is odd.

- Then $n = 2k+1$ for some integer $k$.
- Thus $n^2 = (2k+1)^2 = 4k^2 + 4k + 1 = 2(2k^2+2k) + 1$.
- So $n^2 = 2m+1$ where $m = 2k^2+2k$, and $n^2$ is odd.

This contradicts $n^2$ being even. Therefore if $n^2$ is even then $n$ is even. $\blacksquare$
:::

## Proving biconditional statements

Some claims are biconditionals, "$P$ if and only if $Q$", written $P \iff Q$. Since

$$
P \iff Q \equiv (P \implies Q) \land (Q \implies P)
$$

a biconditional is proved by proving two conditionals, one in each direction. Each direction may use whichever technique suits it, and often they use different ones.

:::proof
**$P$ if and only if $Q$.**

Proof:

**If $P$, then $Q$:** Suppose $P$ is true.

- Some logical steps.

**Conversely, if $Q$, then $P$:** Suppose $Q$ is true.

- Some logical steps.

Therefore $P$ if and only if $Q$. $\blacksquare$
:::

:::example
**An integer $n$ is odd if and only if $n^2$ is odd.**

Proof:

**If $n$ is odd, then $n^2$ is odd:** Suppose $n$ is odd.

- Then $n = 2k+1$ for some integer $k$.
- Thus $n^2 = (2k+1)^2 = 2(2k^2+2k) + 1$, so $n^2$ is odd.

**Conversely, if $n^2$ is odd, then $n$ is odd:** Suppose for the sake of contradiction that $n^2$ is odd and $n$ is even.

- Then $n = 2k$ for some integer $k$.
- Thus $n^2 = 4k^2 = 2(2k^2)$, so $n^2$ is even.
- This contradicts $n^2$ being odd.

Therefore $n$ is odd if and only if $n^2$ is odd. $\blacksquare$

The two halves used different techniques, a direct proof forward and a contradiction backward, which is typical. The forward direction had a definition to expand and the backward direction did not.
:::

## Quantified statements

Every proof so far has been quietly universal. "If $n$ is an integer and $n$ is odd, then $n^2$ is odd" makes a claim about all integers at once, so in the notation of [[predicate-logic]] the real statement is

$$
\forall n,\ P(n) \implies Q(n)
$$

and the proof handled it by taking an arbitrary $n$ and never using anything specific about it. That is the standard method for a universal claim: fix an element about which nothing is assumed, and the argument then applies to every element.

### Existence proofs

An existential statement $\exists x,\ P(x)$ asks for less. One witness settles it.

:::example
**There exists an even prime number.**

Proof: The number 2 is prime and even. $\blacksquare$
:::

A proof that exhibits a witness is **constructive**. A proof that shows a witness must exist without producing one is **non-constructive**, and these are typically the harder and more interesting arguments.

:::example
**If $a, b \in \mathbb{N}$, then there exist integers $k$ and $l$ with $\gcd(a,b) = ak + bl$**, where $\gcd(a,b)$ is the greatest common divisor.

This is a conditional with an existential inside it:

$$
a, b \in \mathbb{N} \implies \exists k, l \in \mathbb{Z},\ \gcd(a,b) = ak + bl
$$

Proof: Suppose $a, b \in \mathbb{N}$.

- Let $S = \{ak + bl \mid k, l \in \mathbb{Z}\}$, the set of all integer combinations of $a$ and $b$. It contains positive numbers, since $a \in S$.
- Let $d$ be the smallest positive element of $S$. Such a $d$ exists because every non-empty set of positive integers has a least element, a fact equivalent to induction. Write $d = ak + bl$.
- Divide $a$ by $d$, giving $a = dq + r$ with $0 \leq r < d$. Then

  $$
  r = a - dq = a - q(ak + bl) = a(1 - qk) + b(-ql)
  $$

  so $r$ is itself an integer combination of $a$ and $b$ and lies in $S$. Since $0 \leq r < d$ and $d$ is the smallest positive element of $S$, we get $r = 0$, so $d$ divides $a$. The same argument gives that $d$ divides $b$.
- So $d$ is a common divisor of $a$ and $b$, and therefore $d \leq \gcd(a,b)$.
- Conversely $\gcd(a,b)$ divides both $a$ and $b$, so it divides $ak + bl = d$, and therefore $\gcd(a,b) \leq d$.

The two inequalities give $d = \gcd(a,b)$, and $d$ was written as $ak + bl$. $\blacksquare$

Nowhere did the argument say what $k$ and $l$ are. It located them as the coefficients of an element defined by a minimality property, which is what makes the proof non-constructive. A constructive version exists, since the extended Euclidean algorithm computes $k$ and $l$ outright, but it takes more work than showing they are there.
:::

### Uniqueness proofs

A claim of the form "there exists a unique $x$ with $P(x)$", written $\exists!\, x,\ P(x)$, has two halves, and the proof has to do both: produce something satisfying $P$, then show anything satisfying $P$ equals it.

:::example
**If $a, b \in \mathbb{R}$ and $a \neq 0$, then there is a unique real $x$ with $ax + b = 0$.**

Proof: Suppose $a, b \in \mathbb{R}$ with $a \neq 0$.

- **Existence:** $x = -\tfrac{b}{a}$ is a real number, using $a \neq 0$, and $a\left(-\tfrac{b}{a}\right) + b = 0$.
- **Uniqueness:** suppose $s$ also satisfies $as + b = 0$. Then $as + b = ax + b$, so $as = ax$, and dividing by $a \neq 0$ gives $s = x$.

Therefore there is exactly one such $x$. $\blacksquare$

Both halves need $a \neq 0$, and dropping it breaks each in a different way. With $a = 0$ and $b \neq 0$ there is no solution, and with $a = b = 0$ every real number is one.
:::

## Disproving statements

Failing to find a proof does not make a statement false. Showing it is false is its own task, called **disproving**, and the method is to prove the negation. To disprove $P$, prove $\lnot P$. What that takes depends entirely on which quantifier $P$ leads with, and the quantifier negation rules from [[predicate-logic]] say which:

$$
\begin{align*}
\lnot \forall x,\ P(x) &\equiv \exists x,\ \lnot P(x) \\
\lnot \exists x,\ P(x) &\equiv \forall x,\ \lnot P(x)
\end{align*}
$$

### Disproving a universal statement

The negation of a universal is an existential, so disproving "for all $x$, $P(x)$" takes exactly one $x$ where $P$ fails. That is a **counterexample**, and it is the cheapest disproof there is. Presenting one is better with a word about where it came from, since a counterexample that appears from nowhere teaches nothing.

:::example
**For all integers $n$, $f(n) = n^2 - n + 11$ is prime.**

Tabulating suggests the claim is right for a while:

| $n$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| $f(n)$ | 11 | 11 | 13 | 17 | 23 | 31 | 41 | 53 | 67 | 83 | 101 | 121 |

Disproof: the statement is false. At $n = 11$ every term of $n^2 - n + 11$ is a multiple of 11, so $f(11) = 121 = 11^2$, which is not prime. $\blacksquare$

Eleven consecutive successes are worth nothing against a universal claim, and the structure of the formula says where to look: the constant term is 11, so feeding in $n = 11$ makes 11 a factor of everything.
:::

The same applies to a conditional claim, since a conditional is universally quantified. A counterexample there is an instance where the hypothesis holds and the conclusion fails, which is the single false row of the truth table.

:::example
**If $A$, $B$ and $C$ are sets, then $A \setminus (B \cap C) = (A \setminus B) \cap (A \setminus C)$.**

Disproof: the statement is false. Take $A = \{1,2,3\}$, $B = \{1,2\}$ and $C = \{2,3\}$. Then $B \cap C = \{2\}$, so

$$
A \setminus (B \cap C) = \{1,3\}
\qquad\text{while}\qquad
(A \setminus B) \cap (A \setminus C) = \{3\} \cap \{1\} = \emptyset
$$

so the two sides differ. $\blacksquare$

Drawing both sides as Venn diagrams is how the counterexample is found rather than guessed, and it also shows what the correct identity is. De Morgan's law on [[sets]] gives $A \setminus (B \cap C) = (A \setminus B) \cup (A \setminus C)$, with a union where the claim had an intersection.
:::

### Disproving an existential statement

The negation of an existential is a universal, so no single example helps. Disproving "there exists an $x$ with $P(x)$" means proving that $P$ fails for **every** $x$, which is a full proof and usually done by contradiction.

:::example
**There exists a real number $x$ with $x^4 < x < x^2$.**

Disproof: suppose for the sake of contradiction that such an $x$ exists.

- Then $x > x^4 \geq 0$, so $x$ is positive.
- Dividing the chain $x^4 < x < x^2$ by $x > 0$ gives $x^3 < 1 < x$.
- Subtracting 1 throughout gives $x^3 - 1 < 0 < x - 1$.
- Factoring the left side gives $(x-1)(x^2 + x + 1) < 0$, and since $x - 1 > 0$ we may divide by it, leaving $x^2 + x + 1 < 0$.
- But $x$ is positive, so $x^2 + x + 1 > 0$.

This contradicts the previous line. Therefore no such real number exists. $\blacksquare$
:::

:::info
That disproof used contradiction to prove a negation, which reads like double work but is not. To disprove $P$ we prove $\lnot P$, and to prove $\lnot P$ by contradiction we assume $\lnot \lnot P$, which is $P$, and derive an absurdity. So the proof opens by assuming the very statement being disproved, which is exactly what it did.
:::

## Proofs involving sets

Set identities are proved by **element chasing**. To show $A \subseteq B$, take an arbitrary $x \in A$ and derive $x \in B$, which is a direct proof of the conditional inside the definition of $\subseteq$. To show $A = B$ there are two standard routes:

- prove $A \subseteq B$ and $B \subseteq A$ separately, which is the biconditional method applied to sets, or
- run a single chain of equivalences, $x \in A \iff \cdots \iff x \in B$, which proves both inclusions at once.

The second is shorter when every step reverses, and the worked proofs of distributivity and De Morgan on [[sets]] are both of this kind. The first is needed when the two directions genuinely differ, or when one inclusion holds and the other does not.

## Combinatorial proofs

A **combinatorial proof**, or double counting, proves an identity between two expressions by showing they count the same collection in two ways. No algebra is involved, and the argument usually explains why the identity is true in a way that manipulation does not.

The identity $\sum_{k=0}^{n} \binom{n}{k} = 2^n$ is the standard example. The left side counts the subsets of an $n$-element set by size, and the right counts them by making $n$ independent in-or-out decisions, so both count the power set. Pascal's rule has a proof of the same kind on [[binomial-coefficient]], and [[combinatorics]] is built almost entirely from arguments like these.

## Resolution

The proofs above are written for a human reader. **Resolution** is a proof method built for a machine, and it works on statements in conjunctive normal form, meaning a conjunction of clauses where each clause is a disjunction of variables and negated variables. It has exactly one inference rule: two clauses containing a variable in opposite polarities can be merged, dropping that variable.

$$
\begin{array}{c}
p \lor \alpha \\
\lnot p \lor \beta \\
\hline
\therefore\, \alpha \lor \beta
\end{array}
$$

The rule is sound because $p$ must be either true or false, and whichever it is, one of the two clauses forces $\alpha$ or $\beta$. To prove that a set of premises entails a conclusion, a resolution prover negates the conclusion, adds it to the premises, and resolves repeatedly. Deriving the empty clause, a disjunction with nothing left in it and therefore unsatisfiable, means the premises together with the negated conclusion cannot all hold, which is proof by contradiction carried out mechanically.

This is the engine inside SAT solvers, and it is why satisfiability sits at the center of complexity theory, as [[np-completeness]] describes.

## Induction

One family of statements has a technique of its own. A claim about every natural number is really an infinite list of claims, and proving them one at a time is not an option. **Mathematical induction** proves the whole list from a base case and a single implication, and it is on [[mathematical-induction]].
