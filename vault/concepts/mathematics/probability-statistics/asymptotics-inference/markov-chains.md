---
title: Markov Chains
type: concept
created: 2026-07-03
updated: 2026-07-28
tags: [math, probability, linear-algebra]
status: draft
sources: ["src:edcb231150"]
---

# Markov chains

A **Markov chain** is a random process that moves between states where **only the present state matters** for what happens next. This one assumption makes them both tractable and widely applicable: Google's PageRank ranks web pages as the long-run behaviour of a random walk over links, and diffusion models generate images by a Markov process that gradually turns noise into structure.

## From deterministic to stochastic processes

A **deterministic process** evolves with certainty by a fixed rule. In discrete time the state $x_n$ updates as $x_{n+1} = f(x_n)$ from a given $x_0$; in continuous time an ODE $\tfrac{dx}{dt} = g(x)$ plays the same role. Given the start, the entire future is fixed.

A **stochastic process** evolves with randomness. Instead of one trajectory it is a family of [[random-variables|random variables]] $\{X_t : t \in T\}$ on a common [[probability-spaces|probability space]], indexed by time $T$ (discrete or continuous), each taking values in a **state space** $S$. Now the next state is not determined but *distributed*, and we can only speak of

$$
\mathbb{P}(X_{n+1} = x \mid X_n, X_{n-1}, \ldots, X_0)
$$

## The Markov property

Repeated coin flips are the simplest stochastic process: each flip is independent of the past, so the next outcome depends on nothing that came before. A Markov chain relaxes "independent of the past" to the weaker **memorylessness** that the next state depends on the past *only through the current state*. This is the **Markov property**:

$$
\mathbb{P}(X_{n+1} \mid X_n, X_{n-1}, \ldots, X_0) = \mathbb{P}(X_{n+1} \mid X_n)
$$

The whole history is summarized by the present. Not every process qualifies: modelling weather as depending on the last several days, not just today, breaks the property. It is the process-level version of the memorylessness seen in the [[geometric-distribution]].

![A Markov chain is a set of states with transition probabilities; here each step moves right with probability $p$ and left with $1-p$.|540](../../../../assets/markov-chains/chain-generic.png)

## The transition matrix

For a **discrete-time, finite-state** chain, the dynamics are captured by the **transition probabilities**

$$
p_{ij} := \mathbb{P}(X_{n+1} = j \mid X_n = i)
$$

When these do not depend on the time step $n$ the chain is **time-homogeneous**, the standard and much simpler case (a seasonal weather model, whose probabilities drift over the year, would be inhomogeneous). Each starting state has a full distribution over next states, so

$$
p_{ij} \geq 0 \qquad \sum_{j=1}^{m} p_{ij} = 1 \quad \text{for each } i
$$

Collecting them gives the **[[matrices|transition matrix]]** $\mathbf{P} = (p_{ij})$, whose rows are probability distributions, so it is **row-stochastic**. This is essentially a weighted adjacency matrix: a Markov chain **is** a random walk on a directed graph whose edge weights are transition probabilities, which is what connects it to graph theory and linear algebra.

:::example Weather chain
With states Sunny, Cloudy, Rainy, the transition matrix (rows = today, columns = tomorrow) is

$$
\mathbf{P} = \begin{bmatrix} 0.8 & 0.1 & 0.1 \\ 0.4 & 0.4 & 0.2 \\ 0.2 & 0.3 & 0.5 \end{bmatrix}
$$

so a sunny day stays sunny with probability $0.8$, and each row sums to one.

![The weather chain as a directed graph: nodes are the three states and edge weights are the transition probabilities (self-loops for staying put).|400](../../../../assets/markov-chains/weather-graph.webp)
:::

## Evolving the distribution

Represent uncertainty about the state at time $n$ as a **row vector** $\mathbf{q}^{(n)}$ with $q^{(n)}_i = \mathbb{P}(X_n = i)$ (a one-hot vector if the state is known). By the law of total probability (see [[conditional-probability]]),

$$
q^{(n+1)}_j = \sum_{i=1}^m \mathbb{P}(X_{n+1} = j \mid X_n = i)\,\mathbb{P}(X_n = i) = \sum_{i=1}^m p_{ij}\,q^{(n)}_i
$$

which is exactly a [[matrix-multiplication|vector-matrix product]]. So one step is a multiplication by $\mathbf{P}$, and $n$ steps are $n$ powers of it:

$$
\mathbf{q}^{(n+1)} = \mathbf{q}^{(n)}\mathbf{P} \qquad\Longrightarrow\qquad \mathbf{q}^{(n)} = \mathbf{q}^{(0)}\mathbf{P}^n
$$

The entire time evolution lives in the powers of $\mathbf{P}$, computable efficiently by repeated squaring.

## Stationary distributions and long-run behaviour

The central question is what happens as $n \to \infty$. A **stationary** (or **invariant**, or **equilibrium**) distribution is one that the chain leaves unchanged:

$$
\boldsymbol{\pi} = \boldsymbol{\pi}\mathbf{P}
$$

In linear-algebra terms $\boldsymbol{\pi}$ is a **[[eigenvalues-and-eigenvectors|left eigenvector]] of $\mathbf{P}$ with eigenvalue $1$**, normalized to sum to one (a row-stochastic matrix always has $1$ as an eigenvalue). Start in $\boldsymbol{\pi}$ and you stay in $\boldsymbol{\pi}$ forever; the interesting question is whether starting *anywhere* converges to it.

### When convergence happens

Convergence is not automatic (a chain can cycle forever), but two structural conditions guarantee it for a finite chain:

- **Irreducible**: every state can reach every other (the graph is strongly connected), so the chain cannot get trapped in a sub-part.
- **Aperiodic**: the return times to a state share no common divisor $> 1$, so it does not lock into a fixed cycle (any self-loop forces this).

A chain with both properties is **regular**, equivalently some power $\mathbf{P}^k$ has all-positive entries. For such a chain there is a **unique** stationary distribution $\boldsymbol{\pi}$, and $\mathbf{q}^{(n)} \to \boldsymbol{\pi}$ from **any** start. The reason is spectral (Perron-Frobenius): eigenvalue $1$ is simple and strictly dominates all others in magnitude, so every other eigen-component decays under repeated multiplication by $\mathbf{P}$, leaving only the $\boldsymbol{\pi}$ direction.

:::example Long-run weather
Solving $\boldsymbol{\pi} = \boldsymbol{\pi}\mathbf{P}$ with $\sum \pi_i = 1$ for the weather matrix gives

$$
\boldsymbol{\pi} = (0.6,\ 0.2,\ 0.2)
$$

So in the long run it is sunny $60\%$ of days, cloudy $20\%$, and rainy $20\%$, regardless of today's weather. The chain is regular (every state reaches every other and the self-loops make it aperiodic), so any starting distribution settles to this.
:::

### Detailed balance

A convenient sufficient condition for $\boldsymbol{\pi}$ to be stationary is **detailed balance** (**reversibility**): the probability flow between each pair of states balances,

$$
\pi_i\, p_{ij} = \pi_j\, p_{ji} \quad \text{for all } i, j
$$

Summing over $i$ recovers $\boldsymbol{\pi} = \boldsymbol{\pi}\mathbf{P}$, so any $\boldsymbol{\pi}$ satisfying detailed balance is automatically stationary (the converse need not hold). It is far easier to check pairwise than to solve the full eigenvector equation, which is why it underpins the design of sampling algorithms.

## Where this is used

- **PageRank** models a web surfer who follows a random outbound link at each step. The importance of a page is its stationary probability. Real link graphs are not regular (dead-end pages, disconnected parts), so PageRank adds a small "teleport" probability of jumping to a random page, which makes the chain irreducible and aperiodic and thus guarantees a unique $\boldsymbol{\pi}$.
- **Markov chain Monte Carlo (MCMC)** turns the logic around: to sample from a hard target distribution, *design* a chain (via detailed balance) whose stationary distribution is that target, then run it until it converges and collect states as samples.

:::note Beyond this page
When the state is not observed directly but only through noisy emissions, the model becomes a **hidden Markov model**, with its own inference machinery (the forward and Viterbi algorithms, and Baum-Welch for learning). That is a substantial topic deserving its own treatment.
:::
