---
title: Bayesian nonparametrics
type: concept
created: 2026-07-29
updated: 2026-12-07
tags: [probability, generative, theory]
status: mature
sources: ["src:34e220cb2f"]
---

# Bayesian nonparametrics

**Bayesian nonparametrics** uses prior distributions over objects whose effective complexity can grow with the data. The word nonparametric does not mean that the model has no parameters. It means there is no fixed finite parameter dimension chosen once and for all.

Clustering illustrates the motivation. A finite Gaussian mixture assumes a fixed number $K$ of components before observing data. Choosing $K$ too small merges distinct groups. Choosing it too large introduces unnecessary components and a difficult model-selection problem. A Bayesian nonparametric mixture allows the number of occupied clusters to grow as observations arrive.

The basic construction connects four ideas:

1. The Chinese restaurant process defines a distribution over partitions.
2. Exchangeability makes the order of observations irrelevant.
3. De Finetti's theorem represents an exchangeable sequence as conditionally independent draws from a random probability measure.
4. The Dirichlet process is a distribution over that random measure.

## Chinese restaurant process

The **Chinese restaurant process (CRP)** generates a random partition sequentially. Imagine customers entering a restaurant with an unlimited number of tables. The first customer starts the first table. Customer $i$ joins an occupied table $k$ with probability

$$
p(z_i=k\mid\mathbf{z}_{1:i-1})
=
\frac{n_k}{\alpha+i-1},
$$

and starts a new table with probability

$$
p(z_i=\text{new}\mid\mathbf{z}_{1:i-1})
=
\frac{\alpha}{\alpha+i-1}.
$$

Here $n_k$ is the number of earlier customers at table $k$, and $\alpha>0$ is the concentration parameter.

The update implements **rich get richer** behavior. Large clusters attract more points because they have more members. Yet the new-table probability remains positive, so model complexity can increase.

:::example CRP seating

Let $\alpha=1$. Customer 1 must start table 1. Customer 2 joins table 1 with probability $1/2$ or starts table 2 with probability $1/2$.

Suppose customer 2 starts a new table, giving counts $(1,1)$. Customer 3 then has probabilities

$$
p(z_3=1)=\frac{1}{3},
\qquad
p(z_3=2)=\frac{1}{3},
\qquad
p(z_3=\text{new})=\frac{1}{3}.
$$

If customer 3 instead joins table 1, the counts become $(2,1)$. Customer 4 has

$$
p(z_4=1)=\frac{2}{4},
\qquad
p(z_4=2)=\frac{1}{4},
\qquad
p(z_4=\text{new})=\frac{1}{4}.
$$

The process defines cluster membership without fixing the final number of clusters.
:::

## Number of clusters

Let $K_n$ be the number of occupied tables after $n$ customers. A new table is created at step $i$ with probability $\alpha/(\alpha+i-1)$, so

$$
\mathbb{E}[K_n]
=
\sum_{i=1}^{n}
\frac{\alpha}{\alpha+i-1}.
$$

For large $n$,

$$
\mathbb{E}[K_n]
\approx
\alpha\log\left(1+\frac{n}{\alpha}\right).
$$

The number of occupied clusters grows logarithmically rather than staying fixed or growing linearly. Larger $\alpha$ favors more clusters. It also makes cluster sizes more even in distribution, though the realized partition can still be unbalanced.

## Exchangeability

The CRP is described sequentially, but the induced partition is **exchangeable**. Its probability depends on cluster sizes, not on arrival order.

For a partition of $n$ observations into $K$ nonempty clusters with sizes $n_1,\ldots,n_K$, the exchangeable partition probability function is

$$
p(\mathbf{z})
=
\frac{\alpha^K\Gamma(\alpha)}
{\Gamma(\alpha+n)}
\prod_{k=1}^{K}\Gamma(n_k).
$$

Since the expression contains only the multiset of cluster sizes, permuting observation indices leaves the probability unchanged.

Exchangeability is weaker than independence. CRP assignments are dependent because earlier cluster counts influence later assignments. They are nevertheless order-invariant jointly.

## De Finetti's theorem

For an infinitely exchangeable sequence $\theta_1,\theta_2,\ldots$, de Finetti's theorem states that there exists a random probability measure $G$ such that, conditionally on $G$,

$$
\theta_i\mid G
\overset{\mathrm{iid}}{\sim}G.
$$

Marginally,

$$
p(\theta_1,\ldots,\theta_n)
=
\int
\prod_{i=1}^{n}G(d\theta_i)
\,p(dG).
$$

The sequence is dependent because every observation shares the same uncertain $G$. Once $G$ is known, the observations are independent and identically distributed.

This converts an order-invariant predictive rule into a hierarchical Bayesian model. The CRP will arise by integrating out a Dirichlet-process-distributed $G$.

## Dirichlet process

A **Dirichlet process (DP)** is a distribution over probability measures. Write

$$
G\sim\operatorname{DP}(\alpha,H),
$$

where $H$ is a base probability measure and $\alpha$ is the concentration.

The defining property is that for every measurable finite partition $A_1,\ldots,A_m$ of the sample space,

$$
\left(
G(A_1),\ldots,G(A_m)
\right)
\sim
\operatorname{Dirichlet}
\left(
\alpha H(A_1),\ldots,\alpha H(A_m)
\right).
$$

Consequently,

$$
\mathbb{E}[G(A)]=H(A),
$$

and

$$
\operatorname{Var}(G(A))
=
\frac{H(A)(1-H(A))}{\alpha+1}.
$$

The base measure gives the prior mean distribution. The concentration controls variability around it. Large $\alpha$ makes $G$ concentrate near $H$. Small $\alpha$ produces more uneven random measures.

A draw $G$ from a DP is almost surely discrete, even when $H$ is continuous. It can be represented through stick breaking:

$$
G
=
\sum_{k=1}^{\infty}\pi_k\delta_{\phi_k},
$$

where

$$
v_k\sim\operatorname{Beta}(1,\alpha),
$$

$$
\pi_k
=v_k\prod_{j<k}(1-v_j),
$$

$$
\phi_k\sim H.
$$

The infinitely many weights sum to one almost surely. The process is not best understood as a vector with "mostly zero" coefficients. It is a random discrete probability measure with countably many atoms and typically infinitely many positive weights.

## From the DP to the CRP

Draw

$$
G\sim\operatorname{DP}(\alpha,H)
$$

and then

$$
\theta_i\mid G\overset{\mathrm{iid}}{\sim}G.
$$

Integrating out $G$ gives the Pólya-urn predictive distribution

$$
\theta_i\mid\theta_1,\ldots,\theta_{i-1}
\sim
\frac{\alpha}{\alpha+i-1}H
+
\frac{1}{\alpha+i-1}
\sum_{j=1}^{i-1}\delta_{\theta_j}.
$$

If the previous draws contain unique atoms $\phi_1,\ldots,\phi_K$ with counts $n_1,\ldots,n_K$, then

$$
p(\theta_i=\phi_k\mid\theta_{1:i-1})
=
\frac{n_k}{\alpha+i-1},
$$

while a fresh value is drawn from $H$ with mass

$$
\frac{\alpha}{\alpha+i-1}.
$$

When $H$ is nonatomic, a draw from $H$ is almost surely new, so these probabilities give the CRP exactly. If $H$ has atoms, a draw from the base measure can coincide with an existing value, and "new table" must be distinguished from "new unique parameter value."

## Dirichlet-process mixture

A DP draw is discrete. To model continuous observations, use it as a mixing distribution over component parameters:

$$
G\sim\operatorname{DP}(\alpha,H),
$$

$$
\boldsymbol{\theta}_i\mid G\sim G,
$$

$$
\mathbf{x}_i\mid\boldsymbol{\theta}_i
\sim p(\mathbf{x}_i\mid\boldsymbol{\theta}_i).
$$

Repeated values among the $\boldsymbol{\theta}_i$ create clusters. For a Gaussian mixture,

$$
\boldsymbol{\theta}_i
=(\boldsymbol{\mu}_{z_i},\boldsymbol{\Sigma}_{z_i})
$$

and

$$
p(\mathbf{x}_i\mid\boldsymbol{\theta}_i)
=
\mathcal{N}
(\mathbf{x}_i\mid\boldsymbol{\mu}_{z_i},\boldsymbol{\Sigma}_{z_i}).
$$

This is a **Dirichlet-process Gaussian mixture**. The number of components with nonzero weight is countably infinite, while a finite dataset occupies only finitely many of them.

## Collapsed Gibbs sampling

Choose an NIW base measure $H$ for Gaussian component parameters. Both $G$ and the component parameters can then be integrated out. The state consists only of cluster assignments.

Before updating observation $i$, remove it from its current cluster. Delete a cluster if it becomes empty. Let $n_{-i,k}$ be the remaining size of cluster $k$.

For an existing cluster,

$$
p(z_i=k\mid\mathbf{z}_{-i},\mathbf{X})
\propto
n_{-i,k}
\,p(\mathbf{x}_i\mid\mathbf{X}_{-i,k}),
$$

where the predictive density is a multivariate Student distribution obtained from the NIW posterior for that cluster.

For a new cluster,

$$
p(z_i=\text{new}\mid\mathbf{z}_{-i},\mathbf{X})
\propto
\alpha
\,p(\mathbf{x}_i\mid H).
$$

The prior predictive $p(\mathbf{x}_i\mid H)$ is the Student distribution obtained before assigning any data to the component.

Normalize these $K_{-i}+1$ weights and sample the new assignment. One complete sweep updates every observation.

The two forces are transparent:

- Cluster size $n_{-i,k}$ expresses the CRP preference for occupied clusters.
- Predictive density expresses how well the observation fits each cluster's data.
- Concentration $\alpha$ controls the prior willingness to create a new cluster.

Unlike a finite mixture, the update always includes a new-cluster option.

## Posterior summaries

Cluster labels are arbitrary, so posterior summaries should be permutation-invariant. The co-clustering matrix

$$
C_{ij}
=p(z_i=z_j\mid\mathcal{D})
$$

can be estimated from [[gibbs-sampling|Gibbs]] samples. A representative partition may be chosen to minimize a loss relative to this matrix.

The posterior distribution of $K_n$, predictive density for new observations, and probability that a new observation creates a cluster are also meaningful summaries. Reporting only one sampled partition hides substantial uncertainty.

## Model behavior and limitations

A Dirichlet-process mixture is flexible, but it is not assumption-free:

- $H$ determines plausible component locations and shapes.
- $\alpha$ strongly affects the cluster-count prior.
- Gaussian components can split a non-Gaussian group into several clusters.
- The posterior number of mixture components is not automatically a consistent estimate of a scientifically "true" number of populations.
- Collapsed Gibbs samplers can mix slowly between substantially different partitions.

Hyperpriors over $\alpha$ and base-measure parameters propagate uncertainty rather than fixing them. Split-merge moves can traverse partition space more effectively than single-observation updates.

The CRP seating construction, exchangeability formula, de Finetti representation, finite-partition definition of the DP, and collapsed nonparametric mixture sampler preserve the detailed conceptual sequence in the original note. The random-measure definition and expected cluster count are made precise.
