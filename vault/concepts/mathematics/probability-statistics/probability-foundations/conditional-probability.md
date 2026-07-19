---
title: Conditional Probability
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability]
status: draft
sources: ["src:8d450ba905"]
---

# Conditional probability

Often we already hold partial information about a random experiment and want a probability *in light of it*. Roll a die, and a friend tells you the result is even. Given that, what is the probability it is a 6? The extra knowledge shrinks the world of possibilities, and **conditional probability** is how we update.

For events $A$ and $B$ in a [[probability-spaces|probability space]], the probability of $A$ **given** $B$, written $\mathbb{P}(A \mid B)$, is

$$
\mathbb{P}(A \mid B) = \frac{\mathbb{P}(A \cap B)}{\mathbb{P}(B)}, \qquad \mathbb{P}(B) \neq 0
$$

The condition $\mathbb{P}(B) \neq 0$ avoids dividing by zero. The formula has a clean reading: **restrict the universe to $B$** (the outcomes now known to be possible), and ask what fraction of that restricted world also lies in $A$. The numerator counts outcomes that are in both $A$ and $B$ (what we want and can still happen), the denominator counts all outcomes still possible (everything in $B$).

![Conditioning on B discards everything outside B and rescales: B is the new sample space, and only the A-and-B slice counts toward A.|420](../../../../assets/conditional-probability/conditional-restrict.svg)

:::example
Roll a fair die. Let $A = \{6\}$ (shows a six) and $B = \{2,4,6\}$ (shows even), so $A \cap B = \{6\}$. Since the die is a Laplace experiment,

$$
\mathbb{P}(A \mid B) = \frac{\mathbb{P}(A \cap B)}{\mathbb{P}(B)} = \frac{1/6}{3/6} = \frac{1}{3}
$$

Once you know the result is even there are three equally likely possibilities and one is a six, so the probability rises from $\tfrac{1}{6}$ to $\tfrac{1}{3}$.
:::

A few limiting cases confirm the definition matches intuition. If the condition **is** the event ($A = B$) it is certain, $\mathbb{P}(A \mid A) = 1$. If the condition is the whole sample space it tells you nothing, $\mathbb{P}(A \mid \Omega) = \mathbb{P}(A)$. If the condition rules the event out ($A \cap B = \emptyset$), then $\mathbb{P}(A \mid B) = 0$.

**Conditioning is not symmetric.** In general $\mathbb{P}(A \mid B) \neq \mathbb{P}(B \mid A)$. With $A = \{6\}$ and $B = \{2,4,6\}$ from above, $\mathbb{P}(A \mid B) = \tfrac{1}{3}$ but $\mathbb{P}(B \mid A) = 1$ (a six is certainly even). Confusing the two directions is a classic error, and correcting for it is exactly what [Bayes' theorem](#bayes-theorem) does.

## Conditional probability is a probability measure

Fixing $B$ with $\mathbb{P}(B) \neq 0$, the map $\mathbb{P}(\,\cdot \mid B): \mathcal{F} \to [0,1]$ is itself a valid probability measure. This is what makes conditioning a genuine "restriction to a smaller world" rather than a loose analogy, and it means every rule proved in [[probability-spaces]] applies inside the conditioned world too. It satisfies the Kolmogorov axioms:

- **Non-negative**: $\mathbb{P}(A \mid B) = \mathbb{P}(A \cap B)/\mathbb{P}(B) \geq 0$.
- **Normalized**: since $\Omega \cap B = B$, we get $\mathbb{P}(\Omega \mid B) = \mathbb{P}(B)/\mathbb{P}(B) = 1$.
- **Countably additive**: for disjoint $A_1, A_2, \ldots$, the sets $A_i \cap B$ are also disjoint, so

$$
\mathbb{P}\Big(\bigcup_i A_i \,\Big|\, B\Big) = \frac{\mathbb{P}\big(\bigcup_i (A_i \cap B)\big)}{\mathbb{P}(B)} = \frac{\sum_i \mathbb{P}(A_i \cap B)}{\mathbb{P}(B)} = \sum_i \mathbb{P}(A_i \mid B)
$$

## Product and chain rules

Rearranging the definition turns it into a formula for the probability that two events happen **together**, the **product rule**:

$$
\mathbb{P}(A \cap B) = \mathbb{P}(A \mid B)\,\mathbb{P}(B) = \mathbb{P}(B \mid A)\,\mathbb{P}(A)
$$

Both factorizations are valid (the intersection is symmetric even though conditioning is not), which is what will let Bayes' theorem swap the two directions. Iterating the product rule across many events gives the **chain rule**: peel one event off at a time, each conditioned on all the previous ones.

$$
\mathbb{P}(A_1 \cap \cdots \cap A_n) = \mathbb{P}(A_1)\,\mathbb{P}(A_2 \mid A_1)\,\mathbb{P}(A_3 \mid A_1 \cap A_2)\cdots\mathbb{P}(A_n \mid A_1 \cap \cdots \cap A_{n-1})
$$

:::proof Chain rule
Write each conditional as a ratio and the product telescopes, every numerator cancelling the next denominator:

$$
\frac{\mathbb{P}(A_1)}{1}\cdot\frac{\mathbb{P}(A_1 \cap A_2)}{\mathbb{P}(A_1)}\cdot\frac{\mathbb{P}(A_1 \cap A_2 \cap A_3)}{\mathbb{P}(A_1 \cap A_2)}\cdots\frac{\mathbb{P}(A_1 \cap \cdots \cap A_n)}{\mathbb{P}(A_1 \cap \cdots \cap A_{n-1})} = \mathbb{P}(A_1 \cap \cdots \cap A_n)
$$
:::

:::note
Do not confuse this **chain rule of probability** with the chain rule of calculus (differentiating a composition). They share a name and a "chaining" shape but are unrelated.
:::

:::example Two aces
Draw two cards from a shuffled 52-card deck without replacement. Probability both are aces? Let $A$ be "first card an ace" and $B$ "second an ace". There are 4 aces, so $\mathbb{P}(A) = \tfrac{4}{52}$. Given the first was an ace, 3 aces remain in 51 cards, so $\mathbb{P}(B \mid A) = \tfrac{3}{51}$. By the product rule,

$$
\mathbb{P}(A \cap B) = \mathbb{P}(A)\,\mathbb{P}(B \mid A) = \frac{4}{52}\cdot\frac{3}{51} = \frac{1}{221} \approx 0.45\%
$$
:::

## Multi-stage experiments

A **multi-stage experiment** runs several random steps in sequence, each possibly depending on earlier outcomes. A **tree diagram** captures it: branches are outcomes at each stage, and a full root-to-leaf path is one sequence. Two rules compute everything:

1. **Multiply along a path** (product rule): the probability of one full path is the product of the conditional probabilities on its branches.
2. **Add across paths** (countable additivity): if several disjoint paths lead to the same event, sum their probabilities.

:::note
For a model, "two coins at once", "one coin twice", and "two coins in a row" are the same experiment, because we model no interaction between the tosses. Their tree diagrams are identical.
:::

:::example Independent stages (with replacement)
Draw twice with replacement from an urn of 3 red and 2 blue balls. Replacement resets the urn, so the stages are independent with $\mathbb{P}(R) = \tfrac{3}{5}$, $\mathbb{P}(B) = \tfrac{2}{5}$ each time. Two reds:

$$
\mathbb{P}(R_1 \cap R_2) = \tfrac{3}{5}\cdot\tfrac{3}{5} = \tfrac{9}{25}
$$

For "at least one red", add the three disjoint paths that contain a red:

$$
\underbrace{\tfrac{3}{5}\cdot\tfrac{2}{5}}_{R,B} + \underbrace{\tfrac{2}{5}\cdot\tfrac{3}{5}}_{B,R} + \underbrace{\tfrac{3}{5}\cdot\tfrac{3}{5}}_{R,R} = \tfrac{6}{25} + \tfrac{6}{25} + \tfrac{9}{25} = \tfrac{21}{25}
$$
:::

:::example Dependent stages (without replacement)
Draw twice **without** replacement from an urn of 2 white (W) and 4 black (S) balls. The second stage depends on the first. After a white, 1 white and 4 black remain. After a black, 2 white and 3 black remain. The probability of two of the **same** colour multiplies along each matching path and adds:

$$
\mathbb{P}(\text{same}) = \mathbb{P}(WW) + \mathbb{P}(SS) = \tfrac{1}{3}\cdot\tfrac{1}{5} + \tfrac{2}{3}\cdot\tfrac{3}{5} = \tfrac{7}{15}
$$

Different colours is the complement, $\mathbb{P}(\text{different}) = 1 - \tfrac{7}{15} = \tfrac{8}{15}$, which also equals $\mathbb{P}(WS) + \mathbb{P}(SW)$.

![Tree for the two draws without replacement: the first draw (2/3 black, 1/3 white) sets the branch probabilities for the second, which differ per branch because the urn changed.|300](../../../../assets/conditional-probability/multi-stage-tree.png)
:::

## Law of total probability

Sometimes we know an event's probability only *within* each of several cases and want its overall probability. If events $B_1, \ldots, B_n$ **partition** the sample space (mutually exclusive and covering all of $\Omega$), then the **law of total probability** (also the **sum rule** or **marginalization**) reassembles $\mathbb{P}(A)$ from the pieces:

$$
\mathbb{P}(A) = \sum_{i=1}^{n} \mathbb{P}(A \mid B_i)\,\mathbb{P}(B_i) = \sum_{i=1}^{n} \mathbb{P}(A \cap B_i)
$$

:::proof
Since the $B_i$ partition $\Omega$, intersecting with $A$ splits $A$ into disjoint slices:

$$
A = A \cap \Omega = A \cap \Big(\bigcup_i B_i\Big) = \bigcup_i (A \cap B_i)
$$

The slices $A \cap B_i$ are disjoint, so countable additivity adds them, and the product rule rewrites each $\mathbb{P}(A \cap B_i) = \mathbb{P}(A \mid B_i)\,\mathbb{P}(B_i)$.
:::

:::example
A team wins 80% of home games and 30% of away games, and plays home 60% of the time. Let $A$ be "win", $B$ "home", $B^c$ "away". Then

$$
\mathbb{P}(A) = \mathbb{P}(A \mid B)\mathbb{P}(B) + \mathbb{P}(A \mid B^c)\mathbb{P}(B^c) = 0.8\cdot0.6 + 0.3\cdot0.4 = 0.6
$$

so the team wins 60% of its games overall.
:::

## Bayes' theorem

The law of total probability supplies the denominator that lets us **reverse** a conditional. Given $\mathbb{P}(A \mid B_i)$ we recover $\mathbb{P}(B_i \mid A)$. For a partition $B_1, \ldots, B_n$ of $\Omega$, **Bayes' theorem** is

$$
\mathbb{P}(B_i \mid A) = \frac{\mathbb{P}(A \mid B_i)\,\mathbb{P}(B_i)}{\sum_{j=1}^{n} \mathbb{P}(A \mid B_j)\,\mathbb{P}(B_j)}
$$

The numerator is the product rule and the denominator is the law of total probability, so Bayes' theorem is just those two facts combined. It flips a conditional from the direction you can measure (test result given disease) to the one you care about (disease given test result), which is why it is sometimes called **inverse probability**.

:::example The rare-disease test
A disease affects $\tfrac{1}{10000}$ of people, so $\mathbb{P}(S) = 0.0001$. A test is 99% accurate both ways: $\mathbb{P}(T \mid S) = 0.99$ and the false-positive rate is $\mathbb{P}(T \mid S^c) = 0.01$. You test positive. The probability you are actually sick is

$$
\mathbb{P}(S \mid T) = \frac{\mathbb{P}(T \mid S)\,\mathbb{P}(S)}{\mathbb{P}(T \mid S)\mathbb{P}(S) + \mathbb{P}(T \mid S^c)\mathbb{P}(S^c)} = \frac{0.99\cdot0.0001}{0.99\cdot0.0001 + 0.01\cdot0.9999} \approx 0.98\%
$$

Despite a 99%-accurate test, a positive result means under a 1% chance of being sick. The reason is base rates: the sick-and-correct group is about $0.01\%$ of people, while the healthy-but-false-positive group is about $1\%$, roughly a hundred times larger. When the condition is very rare, most positives are false positives, a counterintuitive result worth remembering when reading any test outcome.
:::

## Birthday problem

A famous case where intuition badly misjudges a probability: in a group of $k$ people, how likely is it that **at least two share a birthday**? It is easier to count the complement, that all $k$ birthdays are **distinct**, which is a "no repeats" count of the kind in [[combinatorics]]. Assuming 365 equally likely days, the first person is unconstrained, the second must avoid 1 day, the third 2 days, and so on:

$$
\mathbb{P}(\text{all distinct}) = \frac{365}{365}\cdot\frac{364}{365}\cdots\frac{365 - k + 1}{365} = \frac{365 \cdot 364 \cdots (365 - k + 1)}{365^{k}}
$$

so the probability of a shared birthday is the complement:

$$
\mathbb{P}(\text{shared}) = 1 - \frac{365 \cdot 364 \cdots (365 - k + 1)}{365^{k}}
$$

The surprise is how fast this grows. At just $k = 23$ people it already exceeds $50\%$, and by $k = 60$ it is over $99\%$. The intuition trap is comparing yourself to everyone else ($k - 1$ comparisons), when in fact every **pair** can match, and there are $\binom{k}{2}$ pairs, which grows quadratically.
