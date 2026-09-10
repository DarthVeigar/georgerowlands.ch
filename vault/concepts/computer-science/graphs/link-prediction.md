---
title: Link Prediction
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:c9fb3c5a99"]
---

# Link Prediction

Given a [[graphs|network]] as it is now, which edge is most likely to appear next? That is **link prediction**, and it is what sits behind every "people you may know" and "customers who bought this also bought" panel.

The method is to score every non-adjacent pair with a number meant to capture how likely they are to become joined, then rank. What distinguishes the approaches is what the score measures. Throughout, $N(u)$ is the set of neighbours of $u$ and $\deg(u) = |N(u)|$.

:::warning Open, not closed, neighbourhoods
These scores use the **open** neighbourhood $N(u)$, which excludes $u$ itself, not the closed $N[u]$ which includes it. The distinction is not cosmetic: for an adjacent pair, $N[u] \cap N[v]$ contains both $u$ and $v$, inflating every count by two and rewarding pairs precisely for the edge the prediction is supposed to be guessing.
:::

## Neighbourhood methods

### Common neighbours

The simplest score counts shared neighbours:

$$
\mathrm{CN}(u,v) = |N(u) \cap N(v)|
$$

The intuition is that a friend of a friend is likelier to become a friend than a stranger. It works well and it is the baseline everything else is measured against.

### Jaccard index

Common neighbours favours busy vertices, since someone with a thousand connections shares neighbours with almost everyone. The **Jaccard index** normalizes by the size of the combined neighbourhood:

$$
\mathrm{Jaccard}(u,v) = \frac{|N(u) \cap N(v)|}{|N(u) \cup N(v)|}
$$

Five shared neighbours out of a union of ten is a much stronger signal than five out of a union of two hundred, and the ratio says so where the raw count does not. The same quantity is called **intersection over union** in computer vision, where it scores how well two bounding boxes overlap.

### Adamic-Adar and resource allocation

A different correction asks not how many neighbours a pair shares but how **informative** each shared neighbour is. Someone connected to everybody is weak evidence that any two of their contacts are related; someone with three connections is strong evidence.

The **resource allocation index** makes this literal. Imagine sending one unit of resource from $u$ to $v$ through their common neighbours, each of which splits what it receives equally among all its neighbours. A common neighbour with $10$ neighbours passes on $\tfrac{1}{10}$; one with $100$ passes on $\tfrac{1}{100}$:

$$
\mathrm{RA}(u,v) = \sum_{w \in N(u) \cap N(v)} \frac{1}{\deg(w)}
$$

The **Adamic-Adar index** is the same idea with a gentler penalty, dividing by the logarithm of the degree rather than the degree:

$$
\mathrm{AA}(u,v) = \sum_{w \in N(u) \cap N(v)} \frac{1}{\ln \deg(w)}
$$

Since $\ln \deg(w)$ grows far more slowly than $\deg(w)$, high-degree common neighbours are discounted less severely and the resulting scores are larger.

:::note An open question from the source
The source records that it does not know why the logarithm is taken, calling it a complication with no explanation found. That question is left open here.
:::

### Soundarajan-Hopcroft

Where the [[graphs|network's]] community structure is already known, a shared neighbour **inside** the pair's own community counts for more than one outside it. The **Soundarajan-Hopcroft** score adds that bonus on top of the plain count:

$$
\mathrm{SH}(u,v) = |N(u) \cap N(v)| + \sum_{w \in N(u) \cap N(v)} f(w)
$$

where $f(w) = 1$ when $w$ belongs to the same community as $u$ and $v$, and $0$ otherwise. The function is of $w$, the neighbour being summed over, not of the pair, which is what makes the sum do anything: two pairs with equally many common neighbours are separated by how many of those neighbours are community insiders.

### Preferential attachment

The last method ignores shared neighbours entirely. **Preferential attachment** says that busy vertices get busier, and scores a pair by the product of their degrees:

$$
\mathrm{PA}(u,v) = \deg(u)\cdot\deg(v)
$$

It needs no overlap at all, which makes it the only score here that can predict an edge between two vertices with nothing in common, and it is the mechanism behind the heavy-tailed degree distributions observed in real networks.

## Does any of it work

Liben-Nowell and Kleinberg tested these scores in [The Link Prediction Problem for Social Networks](https://www.cs.cornell.edu/home/kleinber/link-pred.pdf) (2004), on co-authorship networks drawn from physics preprints.

The setup separates training from test by **time** rather than at random, which is the only honest way to evaluate a prediction about the future. Papers from 1994 to 1996 built the training network and papers from 1997 to 1999 the test network. To keep the comparison meaningful they restricted attention to a **core** of authors with at least three papers in each window, so that both the input and the answer were substantial. Each score then proposed its top-ranked pairs within that core, and the proportion that really did go on to co-author was compared against the common-neighbours baseline.

:::note Not yet illustrated
The source marks this page as wanting worked visual examples of the scores on a small graph, and none are supplied. That is left open here.
:::
