---
title: Denoising Diffusion Implicit Models
type: concept
created: 2026-08-29
updated: 2026-08-29
tags: [generative, diffusion, probability]
status: draft
sources: ["src:99d4a91e45"]
---

# Denoising Diffusion Implicit Models

Sampling from a [[diffusion-models|diffusion model]] means simulating the reverse process step by step, and DDPM typically needs 1000 steps for good samples, which makes generation slow. [Denoising Diffusion Implicit Models (DDIM)](https://arxiv.org/abs/2010.02502), introduced by Song, Meng and Ermon in 2020, removes that cost by defining a **non-Markovian** generative process that samples far faster while reusing the same trained model.

The insight is that the DDPM training objective depends only on the **marginals** $q(\mathbf{x}_t \mid \mathbf{x}_0)$ at each step, not on the full joint $q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)$ over the whole trajectory. Many different forward processes share those marginals, so they can all use the same trained network, and DDIM exploits that freedom to build a more efficient reverse process.

Where DDPM uses a Markovian forward process, in which $q(\mathbf{x}_t \mid \mathbf{x}_{t-1}, \mathbf{x}_0) = q(\mathbf{x}_t \mid \mathbf{x}_{t-1})$ depends only on the previous step, DDIM uses a **non-Markovian** one whose transition depends on both the current noisy state and the original clean data:

$$
q_\sigma(\mathbf{x}_{t-1} \mid \mathbf{x}_t, \mathbf{x}_0) = \mathcal{N}\left(\mathbf{x}_{t-1};\ \sqrt{\bar{\alpha}_{t-1}}\frac{\mathbf{x}_t - \sqrt{1-\bar{\alpha}_t}\,\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)}{\sqrt{\bar{\alpha}_t}} + \sqrt{1-\bar{\alpha}_{t-1}-\sigma_t^2}\,\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t),\ \sigma_t^2\mathbf{I}\right)
$$

where $\boldsymbol{\epsilon}_\theta$ is the trained noise-prediction model and $\sigma_t$ controls how much stochasticity remains. As a sampling update this reads

$$
\mathbf{x}_{t-1} = \sqrt{\bar{\alpha}_{t-1}}\underbrace{\frac{\mathbf{x}_t - \sqrt{1-\bar{\alpha}_t}\,\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)}{\sqrt{\bar{\alpha}_t}}}_{\text{predicted } \mathbf{x}_0} + \underbrace{\sqrt{1-\bar{\alpha}_{t-1}-\sigma_t^2}\,\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)}_{\text{direction pointing to } \mathbf{x}_t} + \underbrace{\sigma_t\boldsymbol{\epsilon}}_{\text{random noise}}
$$

with $\boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0},\mathbf{I})$. The three parts are a prediction of the clean image, a direction pointing from that prediction back towards the current noisy state, and a noise term.

## The stochasticity parameter

Everything turns on $\sigma_t$, usually set as $\sigma_t^2 = \eta\,\tilde{\beta}_t$ with $\eta$ controlling stochasticity and $\tilde{\beta}_t$ tied to the noise schedule.

At $\eta = 1$, with

$$
\sigma_t = \sqrt{\frac{1-\bar{\alpha}_{t-1}}{1-\bar{\alpha}_t}}\sqrt{1-\frac{\bar{\alpha}_t}{\bar{\alpha}_{t-1}}}
$$

the original DDPM is recovered.

At $\eta = 0$, so $\sigma_t = 0$, the noise term vanishes and the process becomes **deterministic**:

$$
\mathbf{x}_{t-1} = \sqrt{\bar{\alpha}_{t-1}}\frac{\mathbf{x}_t - \sqrt{1-\bar{\alpha}_t}\,\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)}{\sqrt{\bar{\alpha}_t}} + \sqrt{1-\bar{\alpha}_{t-1}}\,\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)
$$

The same starting noise $\mathbf{x}_T$ now always produces the same $\mathbf{x}_0$, which matters wherever consistency and reproducibility do.

![Stochastic DDPM trajectories wandering between steps, beside the smooth deterministic path DDIM takes from the same starting noise.](../../../assets/denoising-diffusion-implicit-models/ddim-vs-ddpm.png)

## Accelerated sampling

The practical payoff is that steps can be **skipped**. Because the process is non-Markovian, a subsequence $\tau = (\tau_1, \tau_2, \dots, \tau_S)$ with $\tau_1 = T$ and $\tau_S = 0$ can be chosen and updates performed only at those steps. Instead of all 1000 steps, 50 or 100 may be enough, and DDIM produces high-quality samples **10 to 50 times faster** in wall-clock terms than DDPM with this strided schedule.

The deterministic process also has a reading in the [[score-matching|score-based framework]]: it discretizes a **probability flow ODE**, an ordinary differential equation with no stochastic term whose marginals match those of the reverse SDE. For the VP-SDE it is

$$
dX_t = \left[f(X_t,t) - \frac{1}{2}g(t)^2\nabla_X \log p_t(X_t)\right]dt
$$

with no $dW_t$ term, generating samples along deterministic trajectories.

In practice deterministic sampling often gives slightly sharper images, because the trajectory follows the high-probability path more directly. The cost is slightly less diversity, since the noise in stochastic sampling is what lets different modes be reached. The parameter $\eta$ interpolates between the two, trading speed and determinism against diversity.
