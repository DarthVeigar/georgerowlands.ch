---
title: PageRank
type: concept
created: 2026-09-11
updated: 2026-12-30
tags: [theory, math, probability]
status: draft
sources: ["src:7cc55d1338", "src:3e3b3e152e"]
---

# PageRank

> A page is important if important pages link to it.

In the early web the organizing problem was finding anything at all. The first answer was the human-curated directory, Yahoo and DMOZ and LookSmart, which does not scale past a few thousand editors. The second was search, and the difficulty there is that the web is enormous, largely untrusted, and full of pages written specifically to be found.

Two questions fall out of that, and both have the same shape:

- **Which pages can be trusted?** Trustworthy pages tend to point at each other.
- **Which page best answers a query?** A page that knows a subject tends to point at many other pages about it.

Both are answered by looking at the **links** rather than at the text, which is the idea two Stanford students, Larry Page and Sergey Brin, turned into Google.

Model the web as a directed [[graphs|graph]]: pages are vertices, hyperlinks are edges. Treat pages as static, and hyperlinks as navigational rather than transactional, so "buy now" is not what is being counted. Wikipedia is the clean example of such a graph.

PageRank is then a [[centrality]] measure on that graph, and everything below is one way or another of computing it.

## The flow formulation

Links are **votes**. A page with many links pointing at it is important. In-links count, not out-links, because a page controls its own out-links and cannot control who points at it.

But not all votes are equal, and this is where it becomes interesting: a vote from an important page should count for more. That makes the definition **recursive**, since importance is defined in terms of importance.

Make it precise. If page $j$ has importance $r_j$ and $d_j$ out-links, each of its links carries $r_j / d_j$ of importance. A page's own importance is the sum of what arrives:

$$
r_i = \sum_{j \to i} \frac{r_j}{d_j}
$$

An importance split among out-links and summed over in-links. A page with one in-link from a very important page can outrank a page with many in-links from unimportant ones, which is exactly the behaviour wanted.

This is $n$ equations in $n$ unknowns with no constants, so it has no unique solution: any multiple of a solution is a solution. Adding the normalization

$$
\sum_i r_i = 1
$$

pins it down.

:::note Rank, importance, score
The source uses *importance* and *rank* interchangeably and says so. They are the same quantity throughout.
:::

Gaussian elimination solves the small case and nothing else. On a web graph with billions of vertices it is hopeless: the matrix is enormous, and although it is sparse, elimination fills it in. A different formulation is needed.

## The matrix formulation

Collect the equations into a matrix. Define the **column-stochastic adjacency matrix** $\mathbf{M}$ by

$$
M_{ji} = \begin{cases} 1/d_i & \text{if } i \to j \\ 0 & \text{otherwise} \end{cases}
$$

so column $i$ spreads page $i$'s importance evenly over the pages it links to, and every column sums to $1$. Collect the scores into the **rank vector** $\mathbf{r}$, which sums to $1$. The whole system is then

$$
\mathbf{r} = \mathbf{M}\mathbf{r}
$$

the **flow equation**. Written this way the answer is immediate: $\mathbf{r}$ is an eigenvector of $\mathbf{M}$ with eigenvalue $1$.

:::info Why the eigenvalue is exactly 1
A column-stochastic matrix always has $1$ as an eigenvalue, since $\mathbf{1}^\top \mathbf{M} = \mathbf{1}^\top$, and never has an eigenvalue larger in modulus, because no column can amplify the $\ell_1$ norm. The Perron-Frobenius theorem adds that if $\mathbf{M}$ is additionally non-negative and irreducible, which for a strongly connected graph it is, the eigenvalue $1$ is simple and its eigenvector can be chosen strictly positive.

That is what makes the answer well posed: the dominant eigenvector is unique up to scale, and the normalization $\sum_i r_i = 1$ fixes the scale. The source asks this question twice, marked "Perron-Frobenius???" and "largest eigenvalue which is 1 here, why?", and it is the reason PageRank has an answer at all.
:::

## The random surfer

The same equation reads as a walk. A surfer sits on a page and, at each step, follows one of its out-links uniformly at random. Let $\mathbf{p}(t)$ be the distribution over pages at time $t$. Then

$$
\mathbf{p}(t+1) = \mathbf{M}\,\mathbf{p}(t)
$$

which is the flow equation again, and the walk is a [[markov-chains|Markov chain]] whose transition matrix is $\mathbf{M}$. If the distribution stops changing, $\mathbf{p}(t+1) = \mathbf{p}(t) = \mathbf{p}$, then $\mathbf{p}$ is a **stationary distribution**, satisfying $\mathbf{p} = \mathbf{M}\mathbf{p}$.

So the PageRank vector *is* the stationary distribution of a random walk on the web graph. A page's score is the fraction of its time a surfer who wanders forever spends there. Both readings, the recursive vote and the long-run visit frequency, describe the same numbers.

## Power iteration

The dominant eigenvector of a huge sparse matrix is found by [[centrality#power-iteration|power iteration]], which is also just the surfer taking steps.

Start with every page equally likely, $\mathbf{r}^{(0)} = \tfrac{1}{n}\mathbf{1}$, and iterate

$$
\mathbf{r}^{(t+1)} = \mathbf{M}\mathbf{r}^{(t)}
$$

so that $\mathbf{r}^{(t)} = \mathbf{M}^t \mathbf{r}^{(0)}$, stopping when $\lVert \mathbf{r}^{(t+1)} - \mathbf{r}^{(t)} \rVert_1 < \varepsilon$. Components along smaller eigenvalues shrink relative to the dominant one, so what survives is the eigenvector with eigenvalue $1$.

Around $50$ iterations is typical for the web. Each one is a sparse matrix-vector product, which is the reason this scales and Gaussian elimination does not.

## Dead ends and spider traps

The iteration above does not always converge to anything useful, and there are exactly two ways it fails.

**Dead ends**, or sinks, are pages with no out-links. The surfer falls off the edge: probability mass arrives and never leaves, so it drains out of the system and every score decays toward zero. A dead end also breaks column stochasticity outright, since its column sums to $0$.

**Spider traps** are groups of pages whose out-links all stay inside the group. The surfer walks in and never walks out, so the trap eventually absorbs all the importance, and the ranking says the trap is the entire web.

Both are solved by letting the surfer stop following links.

At each step, with probability $\beta$ the surfer follows a random out-link, and with probability $1 - \beta$ it **teleports** to a page chosen uniformly at random. Typical $\beta$ is $0.8$ to $0.9$. A trap can no longer hold the surfer, because there is always a way out.

Dead ends need a second patch, because teleporting does not help if the surfer can never leave. A page with no out-links simply teleports with probability $1$: its column, all zeros, is replaced by all $1/n$. This restores column stochasticity, and it can in principle teleport back to the same page, with probability $1/n$.

:::note $\beta$ is the damping factor
The source calls $\beta$ "a teleporting factor" and then, in the same sentence, "the probability of following a link". The second is right; $1 - \beta$ is the teleport probability. The usual name for $\beta$ is the **damping factor**.
:::

Folding both patches in gives the **Google matrix**

$$
\mathbf{G} = \beta \mathbf{M} + (1 - \beta)\,\frac{1}{n}\mathbf{1}\mathbf{1}^\top
$$

a convex combination of the link matrix and a uniform teleport matrix. $\mathbf{G}$ is column-stochastic and strictly positive, so Perron-Frobenius applies without caveats: the stationary distribution exists, is unique, and power iteration converges to it. PageRank is then just $\mathbf{r} = \mathbf{G}\mathbf{r}$.

:::info Never actually form $\mathbf{G}$
$\mathbf{G}$ is dense, so writing it down would defeat the purpose. The teleport term is rank one, so the iteration is computed as
$$
\mathbf{r}^{(t+1)} = \beta \mathbf{M}\mathbf{r}^{(t)} + \frac{1 - \beta}{n}\mathbf{1}
$$
with $\mathbf{M}$ kept sparse. This is written out here because the source presents $\mathbf{G}$ as the thing to solve without noting that it is never built.
:::

## Doing this on a web-sized graph

A billion pages does not fit in memory, and the algorithm has to be arranged around that.

**Exploit the sparsity.** Instead of a matrix, store for each source page its degree and its list of destinations. That is $O(|E|)$ rather than $O(n^2)$.

**Stream the edges.** Keep $\mathbf{r}^{(t)}$ and the link structure on disk and $\mathbf{r}^{(t+1)}$ in memory, then read the links once, scattering each page's contribution into the new vector. One sequential pass per iteration, and the matrix is never resident.

**Block the destination vector.** If even $\mathbf{r}^{(t+1)}$ does not fit, split it into blocks and make one pass per block, updating only the entries in that block. This works, but it rescans the entire link structure and all of $\mathbf{r}^{(t)}$ once per block.

**Stripe the links.** The refinement is to pre-partition the link data into stripes, one per block of $\mathbf{r}^{(t+1)}$, each holding only the edges whose destination lies in that block. Then each pass reads only its own stripe, and the total work returns to roughly one pass over the data.

## What PageRank does not do

Three limitations, each with its own fix.

- it measures **generic** popularity, with no notion of what a page is popular *for*. Topic-specific PageRank addresses this;
- it uses a **single** notion of importance, where a directory page and a reference page are importance of different kinds. HITS addresses this;
- it is **gameable**, since links can be manufactured. TrustRank addresses this.

## Topic-specific PageRank

"Jaguar" is a car, an animal, and an operating system. Generic popularity cannot choose between them, but a user's interests can.

The change is small: teleport into a **topic-specific set** $S$ rather than uniformly. Pages near $S$ in the link graph now collect more probability, because the surfer keeps being dropped back into that neighbourhood.

$$
\mathbf{r} = \beta \mathbf{M}\mathbf{r} + (1 - \beta)\,\mathbf{v}_S
$$

where $\mathbf{v}_S$ puts its mass on $S$ instead of spreading it over everything. Nothing else about the computation changes, and one PageRank vector per topic can be precomputed.

The same machinery answers a different question when $S$ is small.

**Personalized PageRank** takes $S$ to be the pages a particular user has visited, which turns the algorithm into a recommender: given a bipartite graph of users and items with purchases as edges, teleporting into a user's purchased items ranks all items by proximity to that user's history.

**Random walk with restart** is the case where $S$ is a *single* page. The resulting scores rank every page by proximity to that one, and what they measure is how often a walker from that page passes through each other page.

:::info Why this is a good notion of proximity
The source records "Random Walk with Restart. makes no sense" and elsewhere asks what similarity this captures, so it is worth saying plainly.

Two pages are similar when a restarting walker visits them together often. That single number quietly accounts for several things at once: the number of connecting paths, their lengths, whether they run through high-degree hub pages, and the direction of the links. The alternatives do worse. **Shortest path** uses only the single best route, ignoring that ten paths of length three are better evidence than one, and it is expensive at scale. Counting paths without discounting makes long chains dominate.
:::

## Hubs and authorities

**HITS**, hypertext-induced topic selection, splits importance in two rather than using one score.

- an **authority** is a page with good information on a subject;
- a **hub** is a page that points at good authorities, a course bulletin or a link list.

The two are defined in terms of each other, the same recursive move as before: a good hub points at good authorities, and a good authority is pointed at by good hubs. With $\mathbf{A}$ the adjacency matrix,

$$
\mathbf{a} = \mathbf{A}^\top \mathbf{h}, \qquad \mathbf{h} = \mathbf{A}\,\mathbf{a}
$$

Start every page with hub score $1$, let authorities collect the votes of their hubs, let hubs collect the scores of the authorities they point at, and **normalize** after each round so the scores do not simply grow. Substituting one equation into the other shows the authority vector is the dominant eigenvector of $\mathbf{A}^\top\mathbf{A}$, so this too is power iteration.

The practical difference from PageRank is when it runs. HITS is computed on the subgraph around a *query's* results, so it is query-dependent; PageRank is computed once for the whole web and is query-independent.

## Link spam and TrustRank

**Web spam** is any deliberate manipulation of a page's position in results, and the history is an arms race.

Early engines counted how often a query term appeared and how prominently it was placed, so spammers repeated keywords thousands of times in invisible text. The counter was to stop trusting what a page says about itself and start trusting what *others* say about it, in particular the anchor text of links pointing to it.

Spammers moved to links. A **spam farm** is a structure built to funnel rank into a target page, with three kinds of page in it: the target's owned pages, accessible pages such as blog comment fields where a link can be inserted, and inaccessible pages which cannot be touched.

**TrustRank** is topic-specific PageRank with trust as the topic. A seed set of pages known to be good, chosen by hand and often drawn from `.edu` and `.gov` domains, becomes the teleport set. The intuition is that trustworthy pages rarely link to spam, so trust propagates along links while spam is starved of it. Two refinements matter in practice: **trust attenuation**, where trust decays with distance from the seed, and **trust splitting**, where a page divides its trust among its out-links rather than handing each a full share.

**Spam mass** turns this into a per-page diagnostic. Let $r_p$ be the ordinary PageRank of page $p$ and $r_p^+$ its TrustRank. The difference $r_p - r_p^+$ is the rank arriving from pages that trust does not reach, and the ratio

$$
\frac{r_p - r_p^+}{r_p}
$$

is the fraction of a page's standing that comes from untrusted sources. A page whose rank is almost entirely spam mass is almost certainly spam.

:::note Network flow as a measure of proximity
Another idea would be to use the maximum flow between two pages as a measure of proximity, where every edge has capacity $1$. This counts the paths between them that do not share an edge, so many separate connections give a high value. However, it does not punish long paths. A path with ten edges counts as much as a direct edge. A random walk with restart takes both into account.
:::

Where PageRank ranks nodes by structure alone, the same graph can instead be turned into vectors: [[node-embeddings]] does that, and the source's closing line, that approximating the adjacency matrix by a product of an embedding matrix and its transpose is the matrix-factorization view of the same idea, is picked up there.
