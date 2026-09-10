---
title: Network Statistics
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, probability, math]
status: draft
sources: ["src:368c4ee0b0"]
---

# Network Statistics

Suppose the vertices of a [[graphs|network]] carry attributes, and the question is whether two of them are related. Are well-connected people wealthier? Do students who study together also drink together? These are ordinary statistical questions, and the usual machinery does not apply to them.

The obstacle is **independence**. Almost every standard test assumes the observations are independent draws, and the whole point of a network is that they are not: a vertex's degree depends on its neighbours' degrees, and an edge's presence tells you something about nearby edges. Feeding network data to a test built on [[independence|independence]] produces confident answers that are wrong.

## Hypothesis testing, briefly

The frame is standard. The **null hypothesis** $H_0$ says there is no relationship; the **alternative** $H_1$ says there is. The test tries to reject $H_0$, and failing to reject it is not the same as accepting it: absence of evidence is what a failed rejection reports.

The **significance level** $\alpha$, conventionally $0.05$, is the probability of rejecting a true null hypothesis, a false positive. The **p-value** is the probability of observing a statistic at least as extreme as the one actually observed, **given that $H_0$ is true**. Reject when $p < \alpha$.

:::warning A p-value is not the probability of being wrong
It is tempting to read $p = 0.02$ as "a 2% chance this result is a false positive". It is not. The p-value is a statement about the data under an assumed null hypothesis, $P(\text{data this extreme} \mid H_0)$, and not a statement about the hypothesis given the data. Turning it around would need a prior on $H_0$, which the test never supplies.

For the same reason, $p > \alpha$ licenses "we do not reject $H_0$", never "we accept $H_0$" or "there is no relationship". A test that fails to reject may simply have been underpowered.
:::

## Permutation tests

The way around the independence problem is to stop assuming a distribution for the statistic and **build one from the data**.

Compute the statistic of interest on the network as it stands, say the [[correlation|Pearson correlation]] between degree and wealth. Then shuffle the network in a way that destroys the relationship being tested while preserving everything else, recompute the statistic, and repeat many times. The shuffled values trace out the distribution the statistic would have under $H_0$. The p-value is then simply the fraction of shuffles whose statistic was at least as extreme as the real one.

:::example Reading off a p-value
The observed Pearson correlation between degree centrality and a "happiness" attribute is $0.4$. Permuting the network $10{,}000$ times and recomputing, the correlation came out at least $0.4$ on $200$ of them.

$$
p = \frac{200}{10{,}000} = 0.02
$$

Since $0.02 < 0.05$, reject the null hypothesis: the correlation is larger than shuffling alone would readily produce.
:::

What counts as "extreme" is set by the alternative hypothesis, and getting the direction right matters. For a one-sided test that the correlation is **positive**, count the shuffles with $r \geq r_{\text{observed}}$. Counting $r \leq r_{\text{observed}}$ instead measures how often the shuffles were *less* correlated, which for a strong positive result is nearly all of them and produces a p-value close to $1$ where the truth is close to $0$.

## Monadic tests

A **monadic** test relates two **vertex attributes**: the hypothesis that rich people are well connected is monadic, since both degree and wealth are properties of a vertex.

:::example Degree against wealth
Take five vertices with

$$
\begin{align*}
\text{degree} &= [0.1,\ 0.2,\ 0.3,\ 0.5,\ 0.6] \\
\text{wealth} &= [100,\ 400,\ 300,\ 900,\ 300]
\end{align*}
$$

whose Pearson correlation is $r = 0.522$, a moderate positive relationship on the face of it.

Now shuffle the attributes across vertices, breaking any pairing while leaving both distributions intact:

$$
\begin{align*}
\text{degree} &= [0.5,\ 0.3,\ 0.1,\ 0.6,\ 0.2] \\
\text{wealth} &= [300,\ 300,\ 100,\ 400,\ 900]
\end{align*}
$$

which gives $r = -0.04$, essentially nothing. Repeating $10{,}000$ times and counting how often the shuffled correlation reached $0.522$ or beyond gives, say, $400$ occurrences, so

$$
p = \frac{400}{10{,}000} = 0.04
$$

Since $0.04 < 0.05$, reject the null hypothesis.
:::

## Dyadic tests

A **dyadic** test relates two **sets of edges** rather than two vertex attributes, so it needs a [[multirelational-graphs|multirelational network]], split into one layer per relation.

The statistic is computed on the adjacency matrices. Flatten each into a vector of its **off-diagonal** entries, dropping the diagonal because a vertex's relation to itself is not a relationship, then correlate the two vectors.

:::example Studying against drinking
Two layers over the same four people, one recording who studies with whom and one who drinks with whom:

$$
\begin{align*}
\text{study} &= \begin{bmatrix}
0 & 10 & 4 & 3 \\
10 & 0 & 2 & 0 \\
4 & 2 & 0 & 2 \\
3 & 0 & 2 & 0
\end{bmatrix} \Rightarrow [10,4,3,\ 10,2,0,\ 4,2,2,\ 3,0,2] \\[2mm]
\text{drink} &= \begin{bmatrix}
0 & 3 & 2 & 0 \\
3 & 0 & 1 & 0 \\
2 & 1 & 0 & 1 \\
0 & 0 & 1 & 0
\end{bmatrix} \Rightarrow [3,2,0,\ 3,1,0,\ 2,1,1,\ 0,0,1]
\end{align*}
$$

The correlation between those two vectors is the test statistic.
:::

### The quadratic assignment procedure

The permutation step cannot simply shuffle those vectors. Doing so would scatter the entries independently and destroy the network structure entirely, producing a null distribution for data that is not a network at all, and so a p-value that means nothing.

The **quadratic assignment procedure** (QAP) permutes the **vertices** instead. Choosing a permutation of the vertex labels and applying it to the rows **and** the corresponding columns together relabels who is who while leaving the pattern of relationships intact.

:::example Swapping two vertices
Exchanging the first and second vertices means swapping rows $1$ and $2$ and then columns $1$ and $2$:

$$
\begin{bmatrix}
0 & 10 & 4 & 3 \\
10 & 0 & 2 & 0 \\
4 & 2 & 0 & 2 \\
3 & 0 & 2 & 0
\end{bmatrix}
\;\Rightarrow\;
\begin{bmatrix}
0 & 10 & 2 & 0 \\
10 & 0 & 4 & 3 \\
2 & 4 & 0 & 2 \\
0 & 3 & 2 & 0
\end{bmatrix}
$$

The matrix still describes the same study network, with two people's names exchanged. Only the alignment with the *other* layer has changed, which is exactly the relationship the test is trying to detect.
:::

## Mixed tests

A **mixed** test relates a vertex attribute to the edges: do people of the same gender communicate more? Does age difference predict contact?

There is no third procedure for this. The trick is to turn the vertex attribute into a network of its own and then run an ordinary dyadic test:

- for a categorical attribute, build a layer joining two vertices exactly when they share the attribute value, so a "same gender" network;
- for a numeric attribute, build a complete weighted layer whose edge weights are the difference between the endpoints' values, so an "age gap" network.

Either way the question becomes a correlation between two edge sets, which QAP already handles.
