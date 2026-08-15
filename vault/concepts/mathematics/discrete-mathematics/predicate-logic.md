---
title: Predicate Logic
type: concept
created: 2026-08-10
updated: 2026-08-10
tags: [math, theory]
status: draft
sources: ["src:bdc8c7b128"]
---

# Predicate Logic

"$x$ is greater than 5" is not a statement. It has no truth value until $x$ is given one, and it is true for some values and false for others. A sentence like this is an **open sentence**, and it is what [[propositional-logic]] cannot express: every statement there is a fixed atom, so a claim about *all* numbers or *some* number has no form to be written in. Predicate logic adds the missing machinery, and with it the language that essentially every mathematical definition is written in.

## Predicates

An open sentence is more often called a **predicate**: a function that takes values for its variables and returns a statement. Writing "$x$ is greater than 5" as $P(x)$ makes the dependence explicit, and $P(6)$ is then a statement (true) while $P(4)$ is another (false). A predicate may take several variables at once,

$$
P(x_1, x_2, \ldots, x_n)
$$

and it becomes a statement only when all of them are supplied. The set the variables are drawn from is the predicate's **domain of discourse**, and it must be given for the predicate to mean anything. "$x$ is greater than 5" is a perfectly good predicate over the integers and a nonsensical one over the set of colors.

:::example
Let $P(x, y)$ be the predicate $x + y > 5$ over the integers.

Substituting $x = 2$ and $y = 4$ gives the statement $2 + 4 > 5$, which is true. Substituting $x = 1$ and $y = 4$ gives $1 + 4 > 5$, which is false.

The predicate itself is neither. It is the pattern that turns into a statement once its inputs arrive.
:::

## Quantifiers

Predicates become statements in a second way, without fixing the variables: by saying *how many* values make them true. The two operators that do this are the **quantifiers**.

### The universal quantifier

To claim a predicate holds for every element of a set $X = \{x_1, x_2, \ldots, x_n\}$, one could write out the conjunction

$$
P(x_1) \land P(x_2) \land \ldots \land P(x_n)
$$

which is unwieldy for a large $X$ and impossible for an infinite one. The **universal quantifier** $\forall$, read "for all" or "for every", abbreviates it:

$$
\forall x \in X, P(x)
$$

The name says what it claims, that the predicate holds universally across $X$. The quantifier is a generalized conjunction, and it inherits the behavior of one: a single element where $P$ fails makes the whole statement false.

In code the pattern is a loop that returns early on the first failure.

```java
int[] X = {1, 2, 3, 4, 5};

for (int x : X) {
    if (!P(x)) {
        return false;
    }
}
return true;
```

:::example
"For every integer $x$, the number $2x$ is even" becomes

$$
\forall x \in \mathbb{Z},\ 2x \text{ is even}
$$

with the domain of discourse $\mathbb{Z}$ written into the quantifier itself.
:::

### The existential quantifier

The mirror image claims a predicate holds for at least one element, which written out is a disjunction:

$$
P(x_1) \lor P(x_2) \lor \ldots \lor P(x_n)
$$

The **existential quantifier** $\exists$, read "there exists" or "for some", abbreviates that:

$$
\exists x \in X, P(x)
$$

The statement asserts the existence of a witness, and one is enough. Being a generalized disjunction, it is false only when the predicate fails for every element.

The loop now returns early on the first success.

```java
int[] X = {1, 2, 3, 4, 5};

for (int x : X) {
    if (P(x)) {
        return true;
    }
}
return false;
```

:::example
"There exists an integer $x$ such that $x > 5$" becomes

$$
\exists x \in \mathbb{Z},\ x > 5
$$

and $x = 6$ is a witness, which settles it.
:::

A third quantifier is common enough to have its own symbol. Writing $\exists!\, x \in X, P(x)$ claims there exists **exactly one** such $x$. It is not a new primitive, since it abbreviates existence together with uniqueness,

$$
\exists!\, x \in X, P(x) \quad\equiv\quad \exists x \in X, \big[ P(x) \land \forall y \in X, (P(y) \implies y = x) \big]
$$

and that two-part shape is exactly how a uniqueness claim gets proved: produce a witness, then show any other candidate equals it. Uniqueness [[proofs]] follow this template directly.

## Negating quantifiers

Negation is where quantifiers earn their keep, because the rule for pushing $\lnot$ through them turns a hard claim into an easy one.

Consider $\lnot (\forall x \in X, P(x))$, which says it is not the case that $P$ holds for every $x$. For that to fail, at least one element must break it, so there is an $x$ with $\lnot P(x)$:

$$
\lnot (\forall x \in X, P(x)) \equiv \exists x \in X, \lnot P(x)
$$

Now consider $\lnot (\exists x \in X, P(x))$, which says no element satisfies $P$. Then every element fails it:

$$
\lnot (\exists x \in X, P(x)) \equiv \forall x \in X, \lnot P(x)
$$

These are De Morgan's laws again, in the form the quantifiers demand. That is not a coincidence but the same statement at a different size: $\forall$ is a conjunction over $X$ and $\exists$ is a disjunction, so $\lnot(p \land q) \equiv \lnot p \lor \lnot q$ read across an entire set becomes the first rule, and $\lnot(p \lor q) \equiv \lnot p \land \lnot q$ becomes the second. Together:

$$
\begin{align*}
\lnot (\forall x \in X, P(x)) &\equiv \exists x \in X, \lnot P(x) \\
\lnot (\exists x \in X, P(x)) &\equiv \forall x \in X, \lnot P(x)
\end{align*}
$$

The practical reading of the first rule is that the negation of a universal claim is a **counterexample**. This is why disproving "every $n$ has property $P$" takes one bad $n$ and nothing more, while proving it requires an argument covering all of them. The asymmetry between proof and disproof, worked out in full on [[proofs]], is this rule and only this rule.

:::example
Negate "every prime number is odd".

Written formally the claim is $\forall p \in \mathbb{P},\ p \text{ is odd}$, where $\mathbb{P}$ is the set of primes. Its negation moves the $\lnot$ inward:

$$
\lnot \big(\forall p \in \mathbb{P},\ p \text{ is odd}\big) \equiv \exists p \in \mathbb{P},\ p \text{ is even}
$$

and $p = 2$ is the witness, so the original claim is false. Note that the negation is not "every prime is even", which is a much stronger and also false statement. Negating a universal gives an existential, never another universal.
:::

## Nested quantifiers

Quantifiers can be stacked, and most real definitions stack at least two. The statement

$$
\forall x \in X, \exists y \in Y, P(x, y)
$$

reads "for every $x$ in $X$ there is a $y$ in $Y$ with $P(x,y)$". Evaluating it means taking the first $x$, searching $Y$ for some $y$ that works, and moving on to the next $x$ if one is found. The statement is true when every $x$ has such a partner, and false as soon as one $x$ has none.

Reversing the two quantifiers changes the claim:

$$
\exists y \in Y, \forall x \in X, P(x, y)
$$

Now a single $y$ is fixed first, and it must work for every $x$ at once. The search runs the other way: take a $y$, test it against all of $X$, and move to the next $y$ if any $x$ defeats it.

The difference is that in the first form the choice of $y$ may depend on $x$, while in the second it may not. One $y$ has to serve the whole of $X$. So $\exists\forall$ implies $\forall\exists$, since a witness that works for everything in particular works for each thing, but the converse fails.

:::example
Let $X = Y = \mathbb{Z}$ and let $P(x, y)$ be $x + y = 0$.

The statement $\forall x \exists y,\ x + y = 0$ is true: given any integer $x$, the choice $y = -x$ works. The witness is allowed to depend on $x$, and it does.

The statement $\exists y \forall x,\ x + y = 0$ is false. It would need a single integer $y$ with $x + y = 0$ for every $x$ at once, which would force $y = -x$ for all $x$ simultaneously.

"Everyone has a mother" and "someone is everyone's mother" is the same pair of sentences in English, and the ordering is the whole difference between them.
:::

The nested loops make the two evaluation procedures concrete. The first needs a flag, because a failure is only confirmed after the entire inner loop has run.

```java
boolean universalExistential() {
    for (int x : X) {
        boolean found = false;
        for (int y : Y) {
            if (P(x, y)) {
                found = true;
                break;
            }
        }
        if (!found) {
            return false;
        }
    }
    return true;
}

boolean existentialUniversal() {
    for (int y : Y) {
        boolean worksForAll = true;
        for (int x : X) {
            if (!P(x, y)) {
                worksForAll = false;
                break;
            }
        }
        if (worksForAll) {
            return true;
        }
    }
    return false;
}
```

Quantifiers of the same kind do commute, so $\forall x \forall y$ is the same as $\forall y \forall x$, and likewise for two existentials. Only a mixed pair is order-sensitive. This is what lets $\forall x, y \in X$ be written as a shorthand for two universal quantifiers without ambiguity.

Negation of a nested statement is done one quantifier at a time, each flipping as it is passed:

$$
\lnot \big( \forall x \in X, \exists y \in Y, P(x,y) \big)
\equiv \exists x \in X, \lnot \big( \exists y \in Y, P(x,y) \big)
\equiv \exists x \in X, \forall y \in Y, \lnot P(x,y)
$$

Read the result as the shape of a counterexample: to refute "every $x$ has a partner", exhibit one $x$ that no $y$ can partner. Definitions with three or four alternating quantifiers, such as the epsilon-delta definitions in analysis, are negated by the same mechanical process, and it is the only reliable way to work out what refuting them requires.
