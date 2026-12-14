---
title: Score Matching
type: concept
created: 2026-08-29
updated: 2026-12-13
tags: [generative, diffusion, probability, training, theory]
status: draft
sources: ["src:99d4a91e45", "src:3e03b415e5", "src:9283c89151"]
---

# Score Matching

[[stochastic-differential-equations#langevin-dynamics|Langevin dynamics]] shows that knowing the score function $\nabla_X \log P^*(X)$ is enough to sample from any distribution: follow the score and add noise. Two problems stand in the way of using that directly.

1. **The density is unknown.** In practice we have samples from the data distribution, the training set, and not the density $P^*(X)$ itself. Without the density there is no gradient to compute.
2. **Normalization is intractable.** Even modelling the density explicitly runs into the partition function. A density of the form $P^*(X) = \frac{1}{Z}e^{-E(X)}$ needs $Z = \int e^{-E(X)}dX$, which is hopeless in high dimensions.

**Score matching** solves both. Rather than modelling the density, it learns the score directly from samples, training a network $s_\theta(X)$ with

$$
s_\theta(X) \approx \nabla_X \log P^*(X)
$$

## Hyvärinen's objective

The natural starting point is the mean squared error between the true and predicted score:

$$
L(\theta) = \frac{1}{2}\mathbb{E}_{X \sim P^*}\left[\lVert s_\theta(X) - \nabla_X \log P^*(X)\rVert^2\right]
$$

which still needs the true score. Hyvärinen showed in 2005 that it can be rewritten without it, using integration by parts.

Expanding the squared norm:

$$
\begin{align*}
L(\theta) &= \frac{1}{2}\mathbb{E}_{X \sim P^*}\left[\lVert s_\theta(X) - \nabla_X \log P^*(X)\rVert^2\right] \\
&= \frac{1}{2}\mathbb{E}_{X \sim P^*}\left[\lVert s_\theta(X)\rVert^2\right] - \mathbb{E}_{X \sim P^*}\left[s_\theta(X)\cdot\nabla_X \log P^*(X)\right] + \frac{1}{2}\mathbb{E}_{X \sim P^*}\left[\lVert\nabla_X \log P^*(X)\rVert^2\right]
\end{align*}
$$

The last term does not depend on $\theta$ and can be dropped. The middle term is the one to simplify. Writing the expectation as an integral and using $\nabla_X \log P^* = \frac{\nabla_X P^*}{P^*}$, the density cancels:

$$
\begin{align*}
\mathbb{E}_{X \sim P^*}\left[s_\theta(X)\cdot\nabla_X \log P^*(X)\right] &= \int_{\mathbb{R}^d} s_\theta(X)\cdot\nabla_X \log P^*(X)\,P^*(X)\,dX \\
&= \int_{\mathbb{R}^d} s_\theta(X)\cdot\frac{\nabla_X P^*(X)}{P^*(X)}P^*(X)\,dX \\
&= \int_{\mathbb{R}^d} s_\theta(X)\cdot\nabla_X P^*(X)\,dX
\end{align*}
$$

Now integrate by parts. For a vector field $v$ and a scalar field $f$ the divergence theorem gives

$$
\int_{\mathbb{R}^d} v(X)\cdot\nabla_X f(X)\,dX = -\int_{\mathbb{R}^d} f(X)\,\nabla_X \cdot v(X)\,dX
$$

assuming the boundary terms vanish, which holds for densities decaying to zero at infinity. Setting $f = P^*$ and $v = s_\theta$:

$$
\begin{align*}
\int_{\mathbb{R}^d} s_\theta(X)\cdot\nabla_X P^*(X)\,dX &= -\int_{\mathbb{R}^d} P^*(X)\,\nabla_X \cdot s_\theta(X)\,dX \\
&= -\mathbb{E}_{X \sim P^*}\left[\nabla_X \cdot s_\theta(X)\right]
\end{align*}
$$

Substituting back gives the **score matching objective**, or Hyvärinen's objective:

$$
L(\theta) = \mathbb{E}_{X \sim P^*}\left[\frac{1}{2}\lVert s_\theta(X)\rVert^2 + \nabla_X \cdot s_\theta(X)\right]
$$

This is a remarkable result. The unknown true score has vanished. What remains needs only the predicted score and its divergence

$$
\nabla_X \cdot s_\theta(X) = \sum_{i=1}^{d}\frac{\partial s_\theta^{(i)}(X)}{\partial X_i}
$$

both computable from the network by [[automatic-differentiation|automatic differentiation]].

The two terms have readable meanings. The first, $\lVert s_\theta(X)\rVert^2$, penalizes large scores. Near data points, which sit in high-density regions close to local maxima of the density, the gradient of the log density should be small, so the score should be small there. The second, the divergence of the score field, fixes its structure, pushing the vectors to point towards higher density rather than away from it.

Two challenges remain, and they are what motivates everything that follows.

**The divergence is expensive.** The term

$$
\nabla_X \cdot s_\theta(X) = \mathrm{tr}\left(\frac{\partial s_\theta(X)}{\partial X}\right) = \sum_{i=1}^{d}\frac{\partial s_\theta^{(i)}(X)}{\partial X_i}
$$

is the trace of the Jacobian of the score model. For images, where $d$ can run to millions, a naive implementation needs one backward pass per input dimension to get the diagonal, which makes training infeasible.

**Scores are unreliable away from the data.** The learned score is only accurate near regions with training samples. Far from the data manifold there is no training signal, so the score may point anywhere. That is fatal for generation, because sampling starts from random noise, which is exactly such a region: a particle starting far from any data has nothing to guide it towards the data.

![Score vectors that are accurate and consistent near the data manifold, and disordered in the empty regions away from it where no training samples constrain them.|700](../../../assets/score-matching/low-density-pitfall.png)

## Noise conditional score matching

**Noise conditional score matching (NCSM)** addresses both at once. Add Gaussian noise to the data and train the model to predict the score of the perturbed distribution:

$$
\tilde{X} = X + \boldsymbol{\epsilon} \qquad \text{where} \qquad \boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0}, \sigma^2\mathbf{I})
$$

The noise smooths the distribution, making the score well defined everywhere in $\mathbb{R}^d$ and improving generalization into the low-density regions.

![A sharp data manifold beside a noise-blurred version of it, the blurred one spreading density across the whole space so the score is defined everywhere.|700](../../../assets/score-matching/perturbed-score.png)

The objective becomes

$$
L(\theta) = \frac{1}{2}\mathbb{E}_{\tilde{X} \sim P_\sigma}\left[\lVert s_\theta(\tilde{X},\sigma) - \nabla_{\tilde{X}}\log P_\sigma(\tilde{X})\rVert^2\right]
$$

The model now takes the noise level $\sigma$ as an extra input, since the score of the perturbed distribution depends on how much noise was added.

Splitting it as before and discarding the term independent of $\theta$ leaves

$$
L(\theta) = \frac{1}{2}\mathbb{E}_{\tilde{X} \sim P_\sigma}\left[\lVert s_\theta(\tilde{X},\sigma)\rVert^2\right] - \mathbb{E}_{\tilde{X} \sim P_\sigma}\left[s_\theta(\tilde{X},\sigma)\cdot\nabla_{\tilde{X}}\log P_\sigma(\tilde{X})\right]
$$

and the second term is where the divergence is avoided. Writing the expectation as an integral over the marginal and then expanding that marginal:

$$
\begin{align*}
\mathbb{E}_{\tilde{X} \sim P_\sigma}\left[s_\theta(\tilde{X},\sigma)\cdot\nabla_{\tilde{X}}\log P_\sigma(\tilde{X})\right]
&= \int s_\theta(\tilde{X},\sigma)\cdot\nabla_{\tilde{X}}\log P_\sigma(\tilde{X})\,P_\sigma(\tilde{X})\,d\tilde{X} \\
&= \int s_\theta(\tilde{X},\sigma)\cdot\nabla_{\tilde{X}}P_\sigma(\tilde{X})\,d\tilde{X} \\
&= \int s_\theta(\tilde{X},\sigma)\cdot\nabla_{\tilde{X}}\int P^*(X)\,P_\sigma(\tilde{X} \mid X)\,dX\,d\tilde{X} && \text{(marginalization)} \\
&= \int s_\theta(\tilde{X},\sigma)\cdot\int P^*(X)\,\nabla_{\tilde{X}}P_\sigma(\tilde{X} \mid X)\,dX\,d\tilde{X} && \text{(Leibniz rule)} \\
&= \int\!\!\int s_\theta(\tilde{X},\sigma)\cdot\nabla_{\tilde{X}}P_\sigma(\tilde{X} \mid X)\,P^*(X)\,dX\,d\tilde{X} \\
&= \int\!\!\int s_\theta(\tilde{X},\sigma)\cdot\nabla_{\tilde{X}}\log P_\sigma(\tilde{X} \mid X)\,P_\sigma(\tilde{X} \mid X)\,P^*(X)\,dX\,d\tilde{X} && \text{(chain rule)} \\
&= \mathbb{E}_{X,\,\tilde{X} \mid X}\left[s_\theta(\tilde{X},\sigma)\cdot\nabla_{\tilde{X}}\log P_\sigma(\tilde{X} \mid X)\right]
\end{align*}
$$

The expectation over the marginal has become an expectation over the joint $P_\sigma(X,\tilde{X}) = P^*(X)P_\sigma(\tilde{X} \mid X)$, and that is the point: the **conditional** is known exactly, because it is just our own noise model. Its density is

$$
P_\sigma(\tilde{X} \mid X) = \frac{1}{(2\pi\sigma^2)^{d/2}}\exp\left(-\frac{\lVert\tilde{X}-X\rVert^2}{2\sigma^2}\right)
$$

whose score follows by differentiating the log:

$$
\nabla_{\tilde{X}}\log P_\sigma(\tilde{X} \mid X) = -\frac{1}{\sigma^2}(\tilde{X}-X) = -\frac{1}{\sigma^2}\boldsymbol{\epsilon}
$$

So the score of the conditional is available in closed form and no divergence is needed anywhere. The **NCSM objective** is

$$
L_{\text{NCSM}}(\theta) = \frac{1}{2}\mathbb{E}_{X,\tilde{X} \mid X}\left[\left\lVert s_\theta(\tilde{X},\sigma) + \frac{1}{\sigma^2}(\tilde{X}-X)\right\rVert^2\right] = \frac{1}{2}\mathbb{E}_{X,\boldsymbol{\epsilon}}\left[\left\lVert s_\theta(X+\boldsymbol{\epsilon},\sigma) + \frac{1}{\sigma^2}\boldsymbol{\epsilon}\right\rVert^2\right]
$$

with $\boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0},\sigma^2\mathbf{I})$. The model can now be trained on samples from the data with noise added, and it reads as follows:

- $\tilde{X} = X + \boldsymbol{\epsilon}$ is a noisy version of a real data point,
- the term $\frac{1}{\sigma^2}\boldsymbol{\epsilon}$ is the score, so it gives the direction to move $\tilde{X}$ to raise its likelihood under the perturbed distribution, which is to say how to denoise it back towards $X$.

## Annealed Langevin dynamics

NCSM learns the score at a single noise level $\sigma$, which leaves the question of which $\sigma$. Too small and we are back to a score defined only near the data. Too large and the perturbed distribution is so diffuse that its score says little about the real data.

The answer is to train at many noise levels at once, borrowing **annealing** from physics: use a sequence of levels from large to small. At high noise the perturbed distribution covers the space smoothly and the score is defined everywhere. At low noise it is close to the data and the score is accurate there. Using several scales gets both.

Take a decreasing sequence

$$
\sigma_1 > \sigma_2 > \cdots > \sigma_K > 0
$$

with $\sigma_1$ large enough that $P_{\sigma_1}$ roughly fills the ambient space and $\sigma_K$ small enough that $P_{\sigma_K}$ is close to the data distribution. A geometric sequence $\sigma_k = \sigma_1 r^{k-1}$ with ratio $r < 1$ is the usual choice.

![The same score field computed at several noise levels, growing smoother and more global as the variance increases.|600](../../../assets/score-matching/variance-scales.gif)

The objective is a weighted sum over the levels:

$$
L_{\text{multi}}(\theta) = \sum_{k=1}^{K}\lambda(\sigma_k)\,\mathbb{E}_{X,\boldsymbol{\epsilon}}\left[\left\lVert s_\theta(X+\sigma_k\boldsymbol{\epsilon},\ \sigma_k) + \frac{1}{\sigma_k}\boldsymbol{\epsilon}\right\rVert^2\right] = \sum_{k=1}^{K}\lambda(\sigma_k)\,L_{\text{NCSM}}(\theta;\sigma_k)
$$

with $\boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0},\mathbf{I})$ standard normal, so that the perturbation is $\sigma_k\boldsymbol{\epsilon}$ and the conditional score is $-\frac{1}{\sigma_k}\boldsymbol{\epsilon}$.

The weighting $\lambda(\sigma_k)$ balances the levels, and $\lambda(\sigma_k) = \sigma_k^2$ is a common choice. It makes the levels contribute comparably to the gradient, because the score magnitude scales as $\frac{1}{\sigma}$ and squaring the error turns that into $\frac{1}{\sigma^2}$, which the weight then cancels.

Once the model works across levels, **annealed Langevin dynamics** samples from it. Start at the highest noise level, where the distribution is nearly uniform over the space, and lower the level while running Langevin dynamics at each:

1. Initialize $X_0 \sim \mathcal{N}(\mathbf{0}, \sigma_1^2\mathbf{I})$ from the prior at the highest level.
2. For each level $k = 1, 2, \dots, K$, run $M$ steps of Langevin dynamics with the score at that level:

   $$
   X_{i+1} = X_i + \alpha_k s_\theta(X_i,\sigma_k) + \sqrt{2\alpha_k}\,\mathbf{z}_i \qquad i = 0, 1, \dots, M-1
   $$

   with $\mathbf{z}_i \sim \mathcal{N}(\mathbf{0},\mathbf{I})$ and step size $\alpha_k$.
3. Use the final $X_M$ to initialize the next level $\sigma_{k+1}$.

The step size is usually taken proportional to the noise level, $\alpha_k = \varepsilon\frac{\sigma_k^2}{\sigma_K^2}$ for a small constant $\varepsilon$, so that steps stay in proportion to the current noise.

Annealing from high to low, the samples refine from coarse structure to fine detail, and this multi-scale idea is what makes score-based models practical.

## Anderson's reversal and the reverse SDE

The pieces are now in place:

- **Langevin dynamics** shows that the score plus noise is enough to sample from any target, so generative modelling through score functions is possible at all.
- **Score matching** shows the score can be learned from data without the density, integration by parts removing the intractable normalizer.
- **NCSM** shows it can be learned at multiple noise levels, which makes the score well defined everywhere and avoids the divergence.
- **Annealed Langevin dynamics** shows that sweeping the noise level from high to low generates good samples from pure noise.

What unifies them is a result of Brian Anderson from 1982 on the time reversal of stochastic processes. **Anderson's theorem** states that if a forward diffusion is described by an SDE, the time-reversed process is also described by an SDE, of a specific form involving the score.

Take a **forward SDE** carrying data into noise:

$$
dX_t = f(X_t,t)\,dt + g(t)\,dW_t
$$

It induces a family of **marginal distributions** $p_t(X)$. At $t=0$ we have $p_0(X) = q_{\text{data}}(X)$, and as time runs the distribution spreads until at $t=T$ the parameters are chosen so that $p_T(X) \approx \mathcal{N}(\mathbf{0}, \sigma_T^2\mathbf{I})$ is a simple prior.

Anderson's theorem says the process running backwards from $T$ to $0$ satisfies the **reverse-time SDE**

$$
dX_t = \left[f(X_t,t) - g(t)^2\nabla_X \log p_t(X_t)\right]dt + g(t)\,d\tilde{W}_t
$$

where $\tilde{W}_t$ is Brownian motion running backwards in time.

The striking feature is the **score function** appearing in the drift. The original drift is corrected by subtracting $g(t)^2\nabla_X \log p_t(X_t)$, and that correction steers the reverse process towards high density at every instant. The score tells the process which way to move to denoise.

The theorem can be derived from the Fokker-Planck equation by considering the time-reversed evolution of the density and matching it to an SDE, and the score emerges as exactly the correction that reversal requires.

This gives a recipe for **generation**. If the score can be estimated at each $t$, simulate the reverse SDE: start from $X_T \sim \mathcal{N}(\mathbf{0},\sigma_T^2\mathbf{I})$, integrate backwards to $t=0$ with Euler-Maruyama, and the final $X_0$ is a sample from the data distribution.

![Noise resolving into structured samples as the reverse SDE integrates backwards, the score field steering the trajectories onto the data.|600](../../../assets/score-matching/reverse-sde.gif)

With steps $T = t_0 > t_1 > \cdots > t_N = 0$ and $\Delta t = t_i - t_{i+1}$, the discretized reverse update is

$$
X_{i+1} = X_i + \left[f(X_i,t_i) - g(t_i)^2 s_\theta(X_i,t_i)\right]\Delta t + g(t_i)\sqrt{\Delta t}\,\boldsymbol{\epsilon}_i
$$

with $\boldsymbol{\epsilon}_i \sim \mathcal{N}(\mathbf{0},\mathbf{I})$ and $s_\theta$ the learned score model.

What is left is **learning the score at every time**, and NCSM applies again with time playing the role of the noise level. Train a **time-conditional score model**

$$
s_\theta(X,t) \approx \nabla_X \log p_t(X)
$$

At each $t$ the forward process defines a conditional $p_t(X_t \mid X_0)$ whose score is available in closed form, exactly as for noise-perturbed data. Its precise form depends on the forward SDE.

![The score-matching objective in schematic form, relating the data, its noise-perturbed version, and the network that predicts the score.|700](../../../assets/score-matching/score-matching.png)

## Variance preserving SDE and DDPM

Finally, the discrete-time [[diffusion-models|DDPM]] formulation is a special case of this framework, obtained from a forward SDE whose discretization matches the DDPM forward process.

In DDPM the forward step is

$$
\mathbf{x}_t = \sqrt{1-\beta_t}\,\mathbf{x}_{t-1} + \sqrt{\beta_t}\,\boldsymbol{\epsilon}_t \qquad \boldsymbol{\epsilon}_t \sim \mathcal{N}(\mathbf{0},\mathbf{I})
$$

or with the cumulative product $\bar{\alpha}_t = \prod_{s=1}^{t}(1-\beta_s)$,

$$
\mathbf{x}_t = \sqrt{\bar{\alpha}_t}\,\mathbf{x}_0 + \sqrt{1-\bar{\alpha}_t}\,\boldsymbol{\epsilon} \qquad \boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0},\mathbf{I})
$$

This preserves variance: if $\mathbf{x}_0$ has unit variance and is independent of the noise, so does $\mathbf{x}_t$ for every $t$. Hence the name **variance preserving SDE**, or VP-SDE.

Taking the discrete process to the limit of vanishing step size, through a Taylor expansion of the forward step, gives

$$
dX_t = -\frac{1}{2}\beta(t)X_t\,dt + \sqrt{\beta(t)}\,dW_t
$$

for a continuous schedule $\beta(t)$. The drift $-\frac12\beta(t)X_t$ pulls the data towards zero and the diffusion term adds noise, the coefficients chosen so that variance is preserved from unit-variance data. Its marginal is Gaussian:

$$
p_t(X_t \mid X_0) = \mathcal{N}\big(X_t;\ \sqrt{\bar{\alpha}_t}X_0,\ (1-\bar{\alpha}_t)\mathbf{I}\big)
$$

with $\bar{\alpha}_t = \exp\left(-\int_0^t\beta(s)\,ds\right)$, matching the DDPM form exactly.

The key consequence is that **predicting noise and predicting the score are the same task**. Differentiating the log of that conditional:

$$
\begin{align*}
\nabla_{X_t}\log p_t(X_t \mid X_0) &= \nabla_{X_t}\log \mathcal{N}\big(X_t;\ \sqrt{\bar{\alpha}_t}X_0,\ (1-\bar{\alpha}_t)\mathbf{I}\big) \\
&= -\frac{X_t - \sqrt{\bar{\alpha}_t}X_0}{1-\bar{\alpha}_t} \\
&= -\frac{\boldsymbol{\epsilon}}{\sqrt{1-\bar{\alpha}_t}}
\end{align*}
$$

using $X_t = \sqrt{\bar{\alpha}_t}X_0 + \sqrt{1-\bar{\alpha}_t}\boldsymbol{\epsilon}$. So the score and the noise are related by

$$
\boldsymbol{\epsilon} = -\sqrt{1-\bar{\alpha}_t}\,\nabla_{X_t}\log p_t(X_t \mid X_0)
$$

and a noise model relates to a score model by

$$
s_\theta(X_t,t) = -\frac{\boldsymbol{\epsilon}_\theta(X_t,t)}{\sqrt{1-\bar{\alpha}_t}}
$$

The two training objectives therefore agree up to a weighting:

$$
\begin{align*}
L_{\text{DDPM}}(\theta) &= \mathbb{E}_{X_0,\boldsymbol{\epsilon},t}\left[\lVert\boldsymbol{\epsilon} - \boldsymbol{\epsilon}_\theta(X_t,t)\rVert^2\right] \\
L_{\text{score}}(\theta) &= \mathbb{E}_{X_0,\boldsymbol{\epsilon},t}\left[(1-\bar{\alpha}_t)\lVert s_\theta(X_t,t) - \nabla_{X_t}\log p_t(X_t \mid X_0)\rVert^2\right]
\end{align*}
$$

DDPM predicts noise and score-based models predict the score, and they are learning the same quantity in different clothes.
