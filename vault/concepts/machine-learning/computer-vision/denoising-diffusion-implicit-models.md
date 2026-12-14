---
title: Denoising Diffusion Implicit Models
type: concept
created: 2026-08-29
updated: 2026-12-13
tags: [generative, diffusion, probability]
status: draft
sources: ["src:99d4a91e45", "src:07cb8796d7"]
---

# Denoising Diffusion Implicit Models

Sampling from a [[diffusion-models|diffusion model]] means simulating the reverse process step by step, and DDPM typically needs 1000 steps for good samples, which makes generation slow. [Denoising Diffusion Implicit Models (DDIM)](https://arxiv.org/abs/2010.02502), introduced by Song, Meng and Ermon in 2020, removes that cost by defining a **non-Markovian** generative process that samples far faster while reusing the same trained model.

The insight is that the DDPM training objective depends only on the **marginals** $q(\mathbf{x}_t \mid \mathbf{x}_0)$ at each step, not on the full joint $q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)$ over the whole trajectory. Many different forward processes share those marginals, so they can all use the same trained network, and DDIM exploits that freedom to build a more efficient reverse process.

The reason is visible in how the loss is computed. Each training example draws one $t$ and one noise $\boldsymbol{\epsilon}$, and builds $\mathbf{x}_t = \sqrt{\bar{\alpha}_t}\,\mathbf{x}_0 + \sqrt{1-\bar{\alpha}_t}\,\boldsymbol{\epsilon}$ directly from $\mathbf{x}_0$, a sample of the marginal $q(\mathbf{x}_t \mid \mathbf{x}_0)$. It never builds $\mathbf{x}_{t-1}$ and $\mathbf{x}_t$ together, so how consecutive steps are related never enters [[diffusion-models#deriving-the-training-loss|the loss]]:

![DDPM's forward process as a Markov chain x_0 → x_1 → x_2 → x_3, beside DDIM's, which starts from x_0, jumps to x_3 and walks back down, each step depending on the step before and on x_0 itself. The two processes have different edges, but the dashed marginals q(x_t | x_0) under each chain are the same Gaussians, and those marginals are all the training loss ever samples.|760](../../../assets/denoising-diffusion-implicit-models/same-marginals.webp)

Where DDPM uses a Markovian forward process, in which $q(\mathbf{x}_t \mid \mathbf{x}_{t-1}, \mathbf{x}_0) = q(\mathbf{x}_t \mid \mathbf{x}_{t-1})$ depends only on the previous step, DDIM uses a **non-Markovian** one whose transition depends on both the current noisy state and the original clean data:

$$
q_\sigma(\mathbf{x}_{t-1} \mid \mathbf{x}_t, \mathbf{x}_0) = \mathcal{N}\left(\mathbf{x}_{t-1};\ \sqrt{\bar{\alpha}_{t-1}}\frac{\mathbf{x}_t - \sqrt{1-\bar{\alpha}_t}\,\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)}{\sqrt{\bar{\alpha}_t}} + \sqrt{1-\bar{\alpha}_{t-1}-\sigma_t^2}\,\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t),\ \sigma_t^2\mathbf{I}\right)
$$

where $\boldsymbol{\epsilon}_\theta$ is the trained noise-prediction model and $\sigma_t$ controls how much stochasticity remains. As a sampling update this reads

$$
\mathbf{x}_{t-1} = \sqrt{\bar{\alpha}_{t-1}}\underbrace{\frac{\mathbf{x}_t - \sqrt{1-\bar{\alpha}_t}\,\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)}{\sqrt{\bar{\alpha}_t}}}_{\text{predicted } \mathbf{x}_0} + \underbrace{\sqrt{1-\bar{\alpha}_{t-1}-\sigma_t^2}\,\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)}_{\text{direction pointing to } \mathbf{x}_t} + \underbrace{\sigma_t\boldsymbol{\epsilon}}_{\text{random noise}}
$$

with $\boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0},\mathbf{I})$. The three parts are a prediction of the clean image, a direction pointing from that prediction back towards the current noisy state, and a noise term.

## What a step does

Write $\hat{\mathbf{x}}_0$ for the predicted clean image, the first underbrace above. Solving its definition for $\mathbf{x}_t$ shows that the current point splits exactly into the two predictions:

$$
\mathbf{x}_t = \sqrt{\bar{\alpha}_t}\,\hat{\mathbf{x}}_0 + \sqrt{1-\bar{\alpha}_t}\,\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)
$$

The network has looked at $\mathbf{x}_t$ and said which part of it is image and which part is noise. The deterministic step, with $\sigma_t = 0$, keeps both parts and only changes the mix, from $\bar{\alpha}_t$ to $\bar{\alpha}_{t-1}$:

$$
\mathbf{x}_{t-1} = \sqrt{\bar{\alpha}_{t-1}}\,\hat{\mathbf{x}}_0 + \sqrt{1-\bar{\alpha}_{t-1}}\,\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)
$$

Both points lie on one curve, the mixes $\sqrt{\bar{\alpha}}\,\hat{\mathbf{x}}_0 + \sqrt{1-\bar{\alpha}}\,\boldsymbol{\epsilon}_\theta$ of the two predictions for every $\bar{\alpha}$ from $0$ to $1$, and a step slides along it towards $\hat{\mathbf{x}}_0$:

![One deterministic DDIM step, drawn in the plane spanned by the two predictions. The current point x_t splits into √ᾱ_t times the predicted clean image x̂_0 and √(1 − ᾱ_t) times the predicted noise ε_θ, shown by the dashed parallelogram. Every mix of the two lies on the dashed quarter circle, from pure noise at ᾱ = 0 to the clean prediction at ᾱ = 1. One step moves along it to x_t−1, and a skip moves further along the same curve to an earlier x_s. The curve is a quarter circle because x̂_0 and ε_θ are drawn orthogonal and equally long, which in high dimensions they nearly are.|600](../../../assets/denoising-diffusion-implicit-models/ddim-step.webp)

This is a sound way to denoise. If both predictions were exact, $\hat{\mathbf{x}}_0 = \mathbf{x}_0$ and $\boldsymbol{\epsilon}_\theta = \boldsymbol{\epsilon}$, the step would produce $\sqrt{\bar{\alpha}_{t-1}}\,\mathbf{x}_0 + \sqrt{1-\bar{\alpha}_{t-1}}\,\boldsymbol{\epsilon}$, which is exactly a sample of $q(\mathbf{x}_{t-1} \mid \mathbf{x}_0)$, the kind of input the network was trained on at step $t-1$. So the step **re-noises the current guess to the next noise level**, reusing the noise the network found rather than drawing fresh noise. The predictions are not exact, so the next step makes new ones from $\mathbf{x}_{t-1}$, and the guess $\hat{\mathbf{x}}_0$ sharpens as the noise share falls.

Nothing in that argument needs the next level to be $t-1$. The same formula with $\bar{\alpha}_s$ in place of $\bar{\alpha}_{t-1}$ lands on the marginal at any earlier step $s$, which is why DDIM can skip steps, as the sections below show. DDPM's step cannot be stretched like this: it is a Gaussian approximation of the reverse transition that only holds for small steps, and it replaces part of the predicted noise with fresh noise every time.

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
