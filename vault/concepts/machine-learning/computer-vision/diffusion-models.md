---
title: Diffusion Models
type: concept
created: 2026-08-29
updated: 2026-12-12
tags: [generative, diffusion, probability, training, math]
status: draft
sources: ["src:99d4a91e45", "src:f8de44d159", "src:e0f71f0222"]
---

# Diffusion Models

A common goal in machine learning is to learn generative models that produce new samples resembling a given dataset, or in other words that produce new and realistic samples matching the world we know. Given data samples $\{\mathbf{x}_1, \mathbf{x}_2, \dots, \mathbf{x}_N\}$ drawn from an unknown data distribution $q$ on $\mathbb{R}^d$, the goal is to learn a model $p_\theta$ parameterized by $\theta$ that can generate new samples $\hat{\mathbf{x}} \sim p_\theta$ such that the distribution of generated samples closely approximates the true one, so $p_\theta \approx q$.

For images, the data samples could be all the images on the internet, and the dimension $d$ is very high. A $64 \times 64$ black and white image already gives $d = 64 \times 64 = 4{,}096$, with pixel values usually rescaled to $[-1,1]$ rather than $[0,255]$. This $d$-dimensional space is the **pixel space**, where each dimension is the intensity of one pixel. Nothing restricts the idea to images: the same construction is used for video in [Video Diffusion Models](https://arxiv.org/abs/2204.03458) and for proteins in [RF Diffusion](https://www.nature.com/articles/s41586-023-06415-8).

![A sample generated with the open-source FLUX.1-dev model, the kind of output a trained diffusion model produces from pure noise.|300](../../../assets/diffusion-models/flux-example.png)

Modelling such high-dimensional distributions is hard, because of the **curse of dimensionality** and the complex structure of real-world data. The space is also mostly empty with respect to the region of interest, the **data manifold**. For images, the easy way to think about this is that we are only interested in pictures of humans with two eyes, two arms and two legs, while pixel space also contains every image with three eyes or five arms, none of which exist in the world. The data distribution $q$ is concentrated on a very small part of the space.

This is the **data manifold hypothesis**: real-world high-dimensional data such as images, audio or text lies on a low-dimensional manifold embedded in the high-dimensional **ambient space**. Although the data lives in a high-dimensional space, its intrinsic dimensionality is much lower because of the structure and correlations in real data. Natural images have strong spatial correlations and repeated patterns that can be exploited to represent them more efficiently. The implication for machine learning is that we can learn better representations and models by focusing on the low-dimensional manifold rather than the whole ambient space.

![A high-dimensional space that is mostly empty, with the data concentrated on a dense low-dimensional sheet running through it, drawn here as the Swiss roll projected into two dimensions.](../../../assets/diffusion-models/data-manifold.png)

## Denoising diffusion probabilistic models

As is common in computer science, a hard problem is often easier once broken into smaller subproblems. Rather than learning to generate samples from the complex distribution $q$ directly, we can learn to improve a sample gradually, step by step. Think of painting a picture by starting from a blank canvas and layering detail until the work is finished, rather than trying to paint it in one stroke.

Diffusion models use a stochastic process to transform a simple known distribution, Gaussian noise, into the complex data distribution $q$. **The main idea is to define a forward diffusion process that gradually adds noise to the data until it becomes pure noise, and then to learn a neural network that reverses this process and denoises noisy samples back towards the data distribution.** Applying the denoising process iteratively, starting from pure noise, generates new samples resembling the data.

:::note Sources used
| Type | Author | Resource |
|------|--------|----------|
| Paper | Ho et al. | [Denoising Diffusion Probabilistic Models](https://arxiv.org/abs/2006.11239) |
| Paper | Dhariwal & Nichol | [Diffusion Models Beat GANs on Image Synthesis](https://arxiv.org/abs/2105.05233) |
| Paper | Nichol & Dhariwal | [Improved Denoising Diffusion Probabilistic Models](https://arxiv.org/abs/2102.09672) |
| Paper | Song et al. | [Denoising Diffusion Implicit Models](https://arxiv.org/abs/2010.02502) |
| Paper | Rombach et al. | [High-Resolution Image Synthesis with Latent Diffusion Models](https://arxiv.org/abs/2112.10752) |
| Repo | diff-usion | [Awesome Diffusion Models Resources](https://github.com/diff-usion/Awesome-Diffusion-Models) |
| Article | Karagiannakos & Adaloglou | [How diffusion models work: the math from scratch](https://theaisummer.com/diffusion-models/) |
| Article | Ayan Das | [An introduction to Diffusion Probabilistic Models](https://ayandas.me/blogs/2021-12-04-diffusion-prob-models.html) |
| Article | Lilian Weng | [What are Diffusion Models?](https://lilianweng.github.io/posts/2021-07-11-diffusion-models/) |
| Article | Pramod Goyal | [Demystifying Diffusion Models](https://goyalpramod.github.io/blogs/demysitifying_diffusion_models/) |
| Article | Yuan & Permenter | [Diffusion models from scratch, from a new theoretical perspective](https://www.chenyang.co/diffusion.html) |
| Article | Rogge & Rasul | [Annotated Diffusion Models](https://huggingface.co/blog/annotated-diffusion) |
| Article | Sander Dieleman | [Generative Modeling in latent space](https://sander.ai/2025/04/15/latents.html) |
| Video | Outlier | [Diffusion Models - Paper Explanation - Math Explained](https://youtu.be/HoKDTa5jHvg) |
| Video | Deepia | [Diffusion Models: DDPM - Generative AI Animated](https://youtu.be/EhndHhIvWWw) |
| Video | 3Blue1Brown | [But how do AI images and videos actually work?](https://youtu.be/iv-5mZ_9CPY) |
| Video | AI Coffee Break with Letitia | [How does Stable Diffusion work? Latent Diffusion Models EXPLAINED](https://youtu.be/J87hffSMB60) |
| Video | Depth First | [More Than Image Generators: A Science of Problem-Solving using Probability](https://youtu.be/Fk2I6pa6UeA) |
:::

## Forward diffusion process

First we define the forward diffusion process, which gradually perturbs and destroys the data sample and moves it to a simple known distribution. Here that distribution is a Gaussian.

The forward process is a [[markov-chains|Markov chain]] that adds small amounts of Gaussian noise over $T$ time steps. Letting $\mathbf{x}_0$ be a data sample drawn from the true distribution, $\mathbf{x}_0 \sim q(\mathbf{x})$, the process produces a sequence of increasingly noisy samples $\mathbf{x}_1, \mathbf{x}_2, \dots, \mathbf{x}_T$, where each $\mathbf{x}_t$ is obtained by adding Gaussian noise to $\mathbf{x}_{t-1}$.

![A clean image at the left, progressively corrupted by noise across T steps until nothing but static remains at the right.](../../../assets/diffusion-models/forward-process.png)

![A toy two-dimensional distribution dissolving into an isotropic Gaussian blob as noise accumulates.](../../../assets/diffusion-models/forward-process.gif)

The amount of noise added at each step is controlled by the **variance schedule** or **noise schedule** $\beta_1, \beta_2, \dots, \beta_T$, where each $\beta_t$ is a small positive value, since a variance must be positive. The choice of schedule and this particular construction of the forward process is a design choice that works well in practice, and it can also be linked to physics and [[stochastic-differential-equations#langevin-dynamics|Langevin dynamics]].

The schedule is usually a monotonically increasing function with values in $[0,1]$, so that more noise is added at later steps. The noise is isotropic, meaning the covariance is a scaled identity $\beta_t \mathbf{I}$. A linear schedule increases $\beta_t$ from something small like $0.0001$ to something larger like $0.02$ over $T$ steps, and a cosine schedule was proposed in [Improved Denoising Diffusion Probabilistic Models](https://arxiv.org/abs/2102.09672).

![A linear schedule against a cosine schedule, the cosine one holding the signal longer before destroying it late.](../../../assets/diffusion-models/noise-schedule.png)

The intuition for why the cosine schedule works better is that we do not want the image destroyed too quickly. Most of the structure should survive the early stages, so noise is added slowly at first and then more rapidly towards the end, once the image is already mostly gone.

The forward process is then

$$
\mathbf{x}_t = \sqrt{1 - \beta_t}\,\mathbf{x}_{t-1} + \boldsymbol{\epsilon}_t
\qquad \text{where} \qquad
\boldsymbol{\epsilon}_t \sim \mathcal{N}(\mathbf{0}, \beta_t \mathbf{I})
$$

The previous sample is scaled down by $\sqrt{1-\beta_t}$, which keeps the overall variance of $\mathbf{x}_t$ from exploding while still forcing the original signal to decay. Without that scaling, the independent variances simply accumulate:

$$
\mathrm{Var}(\mathbf{x}_t) = \mathrm{Var}(\mathbf{x}_{t-1}) + \mathrm{Var}(\boldsymbol{\epsilon}_t) = \mathrm{Var}(\mathbf{x}_{t-1}) + \beta_t \mathbf{I}
$$

Since variance is positive, it grows without bound. Scaling $\mathbf{x}_{t-1}$ down keeps it stable, which is why the construction is called **variance preserving**. If $\mathrm{Var}(\mathbf{x}_{t-1}) = \mathbf{I}$ the variance is exactly constant:

$$
\mathrm{Var}(\mathbf{x}_t) = (1-\beta_t)\mathrm{Var}(\mathbf{x}_{t-1}) + \beta_t \mathbf{I} = (1-\beta_t)\mathbf{I} + \beta_t\mathbf{I} = \mathbf{I}
$$

Because this is a Markov chain, each sample depends only on its immediate predecessor:

$$
q(\mathbf{x}_t \mid \mathbf{x}_{t-1}, \mathbf{x}_{t-2}, \dots, \mathbf{x}_0) = q(\mathbf{x}_t \mid \mathbf{x}_{t-1})
$$

which lets the whole **forward process be written as a joint distribution** over the trajectory, using the product rule together with the Markov property:

$$
q(\mathbf{x}_{1:T} \mid \mathbf{x}_0) = \prod_{t=1}^{T} q(\mathbf{x}_t \mid \mathbf{x}_{t-1})
$$

where $\mathbf{x}_{1:T}$ is the sequence of noisy samples from step $1$ to $T$. From the recurrence, each **conditional step is a Gaussian**:

$$
q(\mathbf{x}_t \mid \mathbf{x}_{t-1}) = \mathcal{N}(\mathbf{x}_t;\ \sqrt{1-\beta_t}\,\mathbf{x}_{t-1},\ \beta_t \mathbf{I})
$$

evaluated at $\mathbf{x}_t$, with the mean being the scaled-down previous sample and the covariance the noise added at this step.

### A closed form for any time step

Because the forward process is a linear Gaussian Markov process, built from linear maps and Gaussian noise, we can **derive a closed form for $\mathbf{x}_t$ given $\mathbf{x}_0$** by unrolling the recurrence and reparameterizing. Some notation first:

- $\alpha_t = 1 - \beta_t$, the scaling factor applied at step $t$,
- $\bar{\alpha}_t = \prod_{s=1}^{t}\alpha_s$, the cumulative product of those factors,
- the noise $\boldsymbol{\epsilon}_t \sim \mathcal{N}(\mathbf{0}, \beta_t\mathbf{I})$ written as $\boldsymbol{\epsilon}_t = \sqrt{\beta_t}\,\mathbf{z}_t$ with $\mathbf{z}_t \sim \mathcal{N}(\mathbf{0},\mathbf{I})$ standard normal.

Unrolling:

$$
\begin{align*}
\mathbf{x}_t &= \sqrt{1-\beta_t}\,\mathbf{x}_{t-1} + \boldsymbol{\epsilon}_t \\
&= \sqrt{\alpha_t}\,\mathbf{x}_{t-1} + \sqrt{\beta_t}\,\mathbf{z}_t \\
&= \sqrt{\alpha_t}\left(\sqrt{\alpha_{t-1}}\,\mathbf{x}_{t-2} + \sqrt{\beta_{t-1}}\,\mathbf{z}_{t-1}\right) + \sqrt{\beta_t}\,\mathbf{z}_t \\
&= \sqrt{\alpha_t\alpha_{t-1}}\,\mathbf{x}_{t-2} + \sqrt{\alpha_t\beta_{t-1}}\,\mathbf{z}_{t-1} + \sqrt{\beta_t}\,\mathbf{z}_t \\
&= \ \dots \\
&= \sqrt{\prod_{j=1}^{t}\alpha_j}\ \mathbf{x}_0 + \sum_{s=1}^{t}\left(\sqrt{\beta_s}\prod_{j=s+1}^{t}\sqrt{\alpha_j}\right)\mathbf{z}_s
\end{align*}
$$

The product inside the sum simplifies through the definition of $\bar{\alpha}_t$:

$$
\prod_{j=s+1}^{t}\alpha_j = \frac{\bar{\alpha}_t}{\bar{\alpha}_s}
$$

so that

$$
\mathbf{x}_t = \sqrt{\bar{\alpha}_t}\,\mathbf{x}_0 + \sum_{s=1}^{t}\left(\sqrt{\beta_s}\sqrt{\frac{\bar{\alpha}_t}{\bar{\alpha}_s}}\right)\mathbf{z}_s
$$

which collapses into a single noise term:

$$
\mathbf{x}_t = \sqrt{\bar{\alpha}_t}\,\mathbf{x}_0 + \sqrt{1-\bar{\alpha}_t}\,\boldsymbol{\epsilon}
\qquad \text{where} \qquad
\boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0},\mathbf{I})
$$

To see that, build the Gaussian $q(\mathbf{x}_t \mid \mathbf{x}_0)$ from its mean and variance. Since $\mathbb{E}[\mathbf{z}_s] = \mathbf{0}$ for every $s$, the mean is

$$
\mathbb{E}[\mathbf{x}_t \mid \mathbf{x}_0] = \sqrt{\bar{\alpha}_t}\,\mathbf{x}_0
$$

For the variance, only the noise terms contribute, since the first term is deterministic given $\mathbf{x}_0$. The noise terms are independent, so their variances add. Each contributes

$$
\mathrm{Var}\left(\sqrt{\beta_s}\sqrt{\frac{\bar{\alpha}_t}{\bar{\alpha}_s}}\,\mathbf{z}_s\right) = \beta_s\frac{\bar{\alpha}_t}{\bar{\alpha}_s}\mathbf{I}
$$

giving a total of

$$
\mathrm{Var}(\mathbf{x}_t \mid \mathbf{x}_0) = \sum_{s=1}^{t}\beta_s\frac{\bar{\alpha}_t}{\bar{\alpha}_s}\mathbf{I}
$$

and the identity

$$
\sum_{s=1}^{t}\beta_s\frac{\bar{\alpha}_t}{\bar{\alpha}_s} = 1 - \bar{\alpha}_t
$$

reduces this to

$$
\mathrm{Var}(\mathbf{x}_t \mid \mathbf{x}_0) = (1-\bar{\alpha}_t)\mathbf{I}
$$

Putting the two together:

$$
q(\mathbf{x}_t \mid \mathbf{x}_0) = \mathcal{N}\big(\mathbf{x}_t;\ \sqrt{\bar{\alpha}_t}\,\mathbf{x}_0,\ (1-\bar{\alpha}_t)\mathbf{I}\big)
$$

The sum of Gaussians has been reparameterized into a single Gaussian depending only on $\mathbf{x}_0$ and $\bar{\alpha}_t$. Picking a step $t$ and sampling from $q(\mathbf{x}_t \mid \mathbf{x}_0)$ therefore amounts to scaling the original sample by $\sqrt{\bar{\alpha}_t}$ and adding Gaussian noise of variance $(1-\bar{\alpha}_t)\mathbf{I}$. This is what lets us **sample a noisy image at any step $t$ directly, without iterating the forward process** from $1$ to $t$, which would be expensive for large $T$.

Under mild assumptions on the schedule, such as $0 < \beta_t < 1$, this defines an **ergodic** Markov chain: as $T$ grows, the distribution of $\mathbf{x}_T$ becomes independent of the starting sample and converges to the stationary distribution, here a standard normal:

$$
\lim_{T \to \infty} q(\mathbf{x}_T \mid \mathbf{x}_0) = \mathcal{N}(\mathbf{0},\mathbf{I})
$$

After enough steps the data is indistinguishable from pure Gaussian noise. This is what we want, and it is why the schedule is chosen so that $\sqrt{\bar{\alpha}_T} \to 0$ and $(1-\bar{\alpha}_T) \to 1$: the original signal is scaled to nothing while random noise keeps accumulating, so eventually only noise remains. That is the property diffusion models rely on, because it means generation can start from pure Gaussian noise.

### Noise as convolution

It helps to see what the forward process does to the whole data distribution rather than to one image. Adding Gaussian noise to a single sample $\mathbf{x}_0$ is sampling: its distribution goes from a spike at $\mathbf{x}_0$ (a Dirac delta, all the probability on one point) to a Gaussian bump centred on the scaled point $\sqrt{\bar{\alpha}_t}\,\mathbf{x}_0$. The noisy image is "the image with a bit of noise", and the bump says how much.

Doing that to every sample of the dataset gives the marginal of $\mathbf{x}_t$, the **diffused data distribution**, by averaging the bump over where the clean sample came from:

$$
q(\mathbf{x}_t) = \int q(\mathbf{x}_0)\,q(\mathbf{x}_t \mid \mathbf{x}_0)\,d\mathbf{x}_0 = \int q(\mathbf{x}_0)\,\mathcal{N}\big(\mathbf{x}_t;\ \sqrt{\bar{\alpha}_t}\,\mathbf{x}_0,\ (1-\bar{\alpha}_t)\mathbf{I}\big)\,d\mathbf{x}_0
$$

Each data point contributes one Gaussian bump, so this is the (scaled) data distribution **convolved with a Gaussian kernel** of variance $1-\bar{\alpha}_t$: every bit of probability mass is smeared out by the same bell curve. For a dataset of $N$ points the integral is a sum, and $q(\mathbf{x}_t) = \frac{1}{N}\sum_{i} \mathcal{N}(\mathbf{x}_t; \sqrt{\bar{\alpha}_t}\,\mathbf{x}^{(i)}_0, (1-\bar{\alpha}_t)\mathbf{I})$ is a [[gaussian-mixture-models|Gaussian mixture]] with one component per data point.

![Three data points on a line, drawn as spikes, and the exact marginal q(x_t) of the forward process at three noise levels. Each point first becomes a narrow bump, then the bumps widen until the two nearby points merge into one hill (the faint curves are the individual bumps under their sum), and at the end nothing is left but the standard normal.|760](../../../assets/diffusion-models/diffused-marginals.webp)

As $t$ grows the kernel widens and the bumps merge, until the structure of the data is gone and $q(\mathbf{x}_T)$ is the standard normal. Generation runs this picture backwards, sharpening a single Gaussian step by step until it has the shape of the data again.

In Bayesian terms, the complex target $q(\mathbf{x}_0)$ plays the role of the posterior and the known Gaussian the role of the prior.

![The distribution at successive time steps flattening out until it is indistinguishable from an isotropic Gaussian.|500](../../../assets/diffusion-models/noise-convergence.png)

## Reverse denoising process

With the forward process defined, we can define the reverse process that undoes it. **The key idea is that because the forward process ends in pure Gaussian noise, we can start from pure noise and iteratively denoise to generate new samples.** We want to learn a Markov chain that starts from $\mathbf{x}_T \sim \mathcal{N}(\mathbf{0},\mathbf{I})$ and applies denoising steps to obtain $\mathbf{x}_{T-1}, \mathbf{x}_{T-2}, \dots, \mathbf{x}_0$, with $\mathbf{x}_0$ resembling a sample from the true distribution.

![Static at the left resolving step by step into a coherent image at the right.](../../../assets/diffusion-models/reverse-process.png)

![An isotropic Gaussian blob contracting back onto the structure of a toy two-dimensional distribution.](../../../assets/diffusion-models/reverse-process.gif)

The reverse process is also a Markov chain, so each $\mathbf{x}_{t-1}$ depends only on $\mathbf{x}_t$, and the product rule gives the joint:

$$
q(\mathbf{x}_{0:T}) = q(\mathbf{x}_T)\prod_{t=1}^{T} q(\mathbf{x}_{t-1} \mid \mathbf{x}_t, \mathbf{x}_{t+1}, \dots, \mathbf{x}_T) = q(\mathbf{x}_T)\prod_{t=1}^{T} q(\mathbf{x}_{t-1} \mid \mathbf{x}_t)
$$

We already know the initial distribution $q(\mathbf{x}_T) = \mathcal{N}(\mathbf{0},\mathbf{I})$, so what is missing is the reverse conditional $q(\mathbf{x}_{t-1} \mid \mathbf{x}_t)$, the probability of the slightly less noisy sample given the current one. Bayes' theorem gives

$$
q(\mathbf{x}_{t-1} \mid \mathbf{x}_t) = \frac{q(\mathbf{x}_t \mid \mathbf{x}_{t-1})\,q(\mathbf{x}_{t-1})}{q(\mathbf{x}_t)}
$$

and this is intractable, because we have access to neither the true marginal $q(\mathbf{x}_{t-1})$ nor $q(\mathbf{x}_t)$. Both are the diffused data distributions from above, $q(\mathbf{x}_t) = \int q(\mathbf{x}_0)\,q(\mathbf{x}_t \mid \mathbf{x}_0)\,d\mathbf{x}_0$, an integral over the whole data distribution $q(\mathbf{x}_0)$, which we only ever see through samples. The forward step $q(\mathbf{x}_t \mid \mathbf{x}_{t-1})$ is simple, and reversing it needs to know how likely every possible $\mathbf{x}_{t-1}$ was to begin with.

It was shown, however, that the reverse conditional becomes tractable if we **additionally condition on the original sample $\mathbf{x}_0$**. Given both the current noisy sample and the clean one as a hint, there is a chance of computing it, exactly as the forward process gave a closed-form Gaussian for $q(\mathbf{x}_t \mid \mathbf{x}_0)$. Assuming an isotropic Gaussian noise model as in the forward direction:

$$
q(\mathbf{x}_{t-1} \mid \mathbf{x}_t, \mathbf{x}_0) = \mathcal{N}\big(\mathbf{x}_{t-1};\ \tilde{\boldsymbol{\mu}}(\mathbf{x}_t, \mathbf{x}_0),\ \tilde{\beta}_t(\mathbf{x}_t,\mathbf{x}_0)\mathbf{I}\big)
$$

and if the variance depends only on the step and not on the samples, this simplifies to

$$
q(\mathbf{x}_{t-1} \mid \mathbf{x}_t, \mathbf{x}_0) = \mathcal{N}\big(\mathbf{x}_{t-1};\ \tilde{\boldsymbol{\mu}}(\mathbf{x}_t,\mathbf{x}_0),\ \tilde{\beta}_t\mathbf{I}\big)
$$

The catch is that $\mathbf{x}_0$ is available at training time and not at sampling time, when we start from pure noise. So instead we learn a network $p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t)$ to approximate the reverse conditional:

$$
p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t) \approx q(\mathbf{x}_{t-1} \mid \mathbf{x}_t, \mathbf{x}_0)
$$

Making these two match as closely as possible is the learning objective, and it can be written as minimizing a [[kullback-leibler-divergence|KL divergence]], which also falls out of the derivation below:

$$
p_\theta^* = \arg\min_\theta D_{\mathrm{KL}}\big(q(\mathbf{x}_{t-1} \mid \mathbf{x}_t,\mathbf{x}_0)\ \|\ p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t)\big)
$$

So we want to learn mean and covariance functions $\boldsymbol{\mu}_\theta(\mathbf{x}_t,t)$ and $\boldsymbol{\Sigma}_\theta(\mathbf{x}_t,t)$. The whole reverse process is then the trajectory distribution

$$
p_\theta(\mathbf{x}_{0:T}) = p(\mathbf{x}_T)\prod_{t=1}^{T}p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t)
$$

with $p(\mathbf{x}_T) = \mathcal{N}(\mathbf{0},\mathbf{I})$ set to match the stationary distribution of the forward process.

As usual we would like to find the $\theta$ maximizing the likelihood of the observed data, $p_\theta(\mathbf{x}_0)$. Direct maximization is intractable, because it requires marginalizing over every trajectory from $\mathbf{x}_T$ to $\mathbf{x}_0$, that is over every way the noise could have been added:

$$
p_\theta(\mathbf{x}_0) = \int p_\theta(\mathbf{x}_{0:T})\,d\mathbf{x}_{1:T}
$$

Instead of the likelihood we maximize a lower bound on the log likelihood, the **evidence lower bound (ELBO)**, using [[variational-inference|variational inference]]. Because minimization is the more convenient convention, the objective below is derived as the **negative** ELBO. The DDPM literature writes that loss as $L_{\mathrm{VLB}}$, after the other name for the same bound, the **variational lower bound**.

![Variational inference pictured as pulling an approximating distribution towards the true posterior by minimizing the KL divergence between them.|400](../../../assets/diffusion-models/variational-inference.png)

![The ELBO sitting below the log likelihood, the gap between them being the KL divergence.|400](../../../assets/diffusion-models/elbo.png)

Compared with standard Bayesian inference, where a posterior is inferred from a prior and a likelihood, diffusion models are learning the reverse process that best explains how the observed data could be generated. The roles map across as:

- **Prior:** the forward process $p_\theta(\mathbf{x}_{1:T})$, one particular trajectory of adding noise,
- **Likelihood:** the reverse process $p_\theta(\mathbf{x}_0 \mid \mathbf{x}_{1:T})$, how noise is removed to recover data,
- **Posterior:** the forward trajectory distribution $q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)$, the true way noise was added starting from $\mathbf{x}_0$.

By Bayes' theorem,

$$
p_\theta(\mathbf{x}_{1:T} \mid \mathbf{x}_0) = \frac{p_\theta(\mathbf{x}_0 \mid \mathbf{x}_{1:T})\,p_\theta(\mathbf{x}_{1:T})}{p_\theta(\mathbf{x}_0)} = \frac{1}{Z_\theta}p_\theta(\mathbf{x}_0 \mid \mathbf{x}_{1:T})\,p_\theta(\mathbf{x}_{1:T})
$$

where $Z_\theta = p_\theta(\mathbf{x}_0) = \int p_\theta(\mathbf{x}_0 \mid \mathbf{x}_{1:T})p_\theta(\mathbf{x}_{1:T})d\mathbf{x}_{1:T}$ is the normalizing constant. Both it and the marginal are intractable, because they integrate over every noise trajectory in a high-dimensional space. That is why the ELBO is used as a tractable surrogate.

There are two standard derivations of it. The first uses [[entropy#relation-to-cross-entropy-kl-and-perplexity|cross entropy]] and Jensen's inequality, the second a KL decomposition. Both are given here.

### ELBO derivation via Jensen's inequality

The cross entropy between the true data distribution and the model is

$$
H(q, p_\theta) = -\mathbb{E}_{\mathbf{x}_0 \sim q(\mathbf{x}_0)}[\log p_\theta(\mathbf{x}_0)]
$$

Minimizing it is the same as maximizing the expected log likelihood of the data under the model. As noted, $\log p_\theta(\mathbf{x}_0)$ is intractable on its own.

[[concentration-inequalities#jensens-inequality|Jensen's inequality]] states that for a concave $f$ and a random variable $X$,

$$
f(\mathbb{E}[X]) \geq \mathbb{E}[f(X)]
$$

The logarithm is concave, so introducing the forward trajectory distribution as an importance sampling distribution and applying it gives a lower bound:

$$
\begin{align*}
\log p_\theta(\mathbf{x}_0) &= \log \int p_\theta(\mathbf{x}_{0:T})\,d\mathbf{x}_{1:T} \\
&= \log \int q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)\frac{p_\theta(\mathbf{x}_{0:T})}{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\,d\mathbf{x}_{1:T} \\
&= \log \mathbb{E}_{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\left[\frac{p_\theta(\mathbf{x}_{0:T})}{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\right] \\
&\geq \mathbb{E}_{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\left[\log \frac{p_\theta(\mathbf{x}_{0:T})}{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\right] \qquad \text{(Jensen)}
\end{align*}
$$

The final expression is the ELBO:

$$
\text{ELBO} = \mathbb{E}_{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\left[\log \frac{p_\theta(\mathbf{x}_{0:T})}{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\right]
$$

so $\log p_\theta(\mathbf{x}_0) \geq \text{ELBO}$, and maximizing the ELBO pushes the log likelihood up.

### ELBO derivation via KL divergence

The second derivation starts from the KL divergence between the true forward trajectory distribution and the model trajectory distribution:

$$
D_{\mathrm{KL}}\big(q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)\ \|\ p_\theta(\mathbf{x}_{1:T} \mid \mathbf{x}_0)\big) = \mathbb{E}_{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\left[\log\frac{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}{p_\theta(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\right]
$$

A KL divergence is always non-negative, and that alone gives the bound. Expanding the denominator by Bayes, using $p_\theta(\mathbf{x}_{1:T} \mid \mathbf{x}_0) = \frac{p_\theta(\mathbf{x}_{0:T})}{p_\theta(\mathbf{x}_0)}$:

$$
\begin{align*}
\mathbb{E}_{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\left[\log\frac{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}{p_\theta(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\right] &\geq 0 \\
\mathbb{E}_{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\left[\log\frac{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}{p_\theta(\mathbf{x}_{0:T})} + \log p_\theta(\mathbf{x}_0)\right] &\geq 0 \\
\mathbb{E}_{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\left[\log\frac{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}{p_\theta(\mathbf{x}_{0:T})}\right] + \log p_\theta(\mathbf{x}_0) &\geq 0
\end{align*}
$$

the last step using that $\log p_\theta(\mathbf{x}_0)$ does not depend on $\mathbf{x}_{1:T}$ and so leaves the expectation. Rearranging recovers the same bound as before.

That route only used $D_{\mathrm{KL}} \geq 0$, replacing the divergence by zero, which is why it produces an inequality. Starting from the definition instead and performing the same substitution gives an exact statement, every line an equality:

$$
\begin{align*}
D_{\mathrm{KL}}\big(q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)\ \|\ p_\theta(\mathbf{x}_{1:T} \mid \mathbf{x}_0)\big)
&= \mathbb{E}_{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\left[\log\frac{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}{p_\theta(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\right] \\
&= \mathbb{E}_{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\left[\log\frac{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}{p_\theta(\mathbf{x}_{0:T})} + \log p_\theta(\mathbf{x}_0)\right] \\
&= \mathbb{E}_{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\left[\log\frac{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}{p_\theta(\mathbf{x}_{0:T})}\right] + \log p_\theta(\mathbf{x}_0) \\
&= -\text{ELBO} + \log p_\theta(\mathbf{x}_0)
\end{align*}
$$

Rearranging gives the exact decomposition:

$$
\log p_\theta(\mathbf{x}_0) = D_{\mathrm{KL}}\big(q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)\ \|\ p_\theta(\mathbf{x}_{1:T} \mid \mathbf{x}_0)\big) + \text{ELBO}
$$

Since the divergence is non-negative, the ELBO can never exceed the log likelihood, which recovers the bound. It **equals** the log likelihood exactly when the divergence vanishes, which happens only when the learned reverse process matches the true forward trajectory distribution.

### Expanding the ELBO for optimization

Because $\log p_\theta(\mathbf{x}_0)$ is fixed with respect to $\theta$, the decomposition says that maximizing the ELBO is the same as minimizing the KL divergence between the forward and reverse processes, which is exactly what we want.

To make it tractable we expand it into computable terms. The key is that at training time we have $\mathbf{x}_0$, and conditioning on it sharply reduces the variance of the estimates:

$$
\begin{align*}
L_{\text{ELBO}} &= \mathbb{E}_{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}\left[\log\frac{q(\mathbf{x}_{1:T} \mid \mathbf{x}_0)}{p_\theta(\mathbf{x}_{0:T})}\right] \\
&= \mathbb{E}_{q(\cdot \mid \mathbf{x}_0)}\left[\log\frac{\prod_{t=1}^{T}q(\mathbf{x}_t \mid \mathbf{x}_{t-1})}{p(\mathbf{x}_T)\prod_{t=1}^{T}p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t)}\right] && \text{(joint distributions)} \\
&= \mathbb{E}_{q(\cdot \mid \mathbf{x}_0)}\left[-\log p(\mathbf{x}_T) + \log\frac{\prod_{t=1}^{T}q(\mathbf{x}_t \mid \mathbf{x}_{t-1})}{\prod_{t=1}^{T}p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t)}\right] && \text{(log of a quotient)} \\
&= \mathbb{E}_{q(\cdot \mid \mathbf{x}_0)}\left[-\log p(\mathbf{x}_T) + \sum_{t=1}^{T}\log\frac{q(\mathbf{x}_t \mid \mathbf{x}_{t-1})}{p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t)}\right] && \text{(log of a product)} \\
&= \mathbb{E}_{q(\cdot \mid \mathbf{x}_0)}\left[-\log p(\mathbf{x}_T) + \sum_{t=2}^{T}\log\frac{q(\mathbf{x}_t \mid \mathbf{x}_{t-1})}{p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t)} + \log\frac{q(\mathbf{x}_1 \mid \mathbf{x}_0)}{p_\theta(\mathbf{x}_0 \mid \mathbf{x}_1)}\right] && \text{(separating the last term)} \\
&= \mathbb{E}_{q(\cdot \mid \mathbf{x}_0)}\left[-\log p(\mathbf{x}_T) + \sum_{t=2}^{T}\log\frac{\frac{q(\mathbf{x}_{t-1} \mid \mathbf{x}_t)q(\mathbf{x}_t)}{q(\mathbf{x}_{t-1})}}{p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t)} + \log\frac{q(\mathbf{x}_1 \mid \mathbf{x}_0)}{p_\theta(\mathbf{x}_0 \mid \mathbf{x}_1)}\right] && \text{(Bayes)} \\
&= \mathbb{E}_{q(\cdot \mid \mathbf{x}_0)}\left[-\log p(\mathbf{x}_T) + \sum_{t=2}^{T}\log\frac{\frac{q(\mathbf{x}_{t-1} \mid \mathbf{x}_t,\mathbf{x}_0)q(\mathbf{x}_t \mid \mathbf{x}_0)}{q(\mathbf{x}_{t-1} \mid \mathbf{x}_0)}}{p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t)} + \log\frac{q(\mathbf{x}_1 \mid \mathbf{x}_0)}{p_\theta(\mathbf{x}_0 \mid \mathbf{x}_1)}\right] && \text{(conditioning on } \mathbf{x}_0) \\
&= \mathbb{E}_{q(\cdot \mid \mathbf{x}_0)}\left[-\log p(\mathbf{x}_T) + \sum_{t=2}^{T}\log\frac{q(\mathbf{x}_{t-1} \mid \mathbf{x}_t,\mathbf{x}_0)}{p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t)} + \sum_{t=2}^{T}\log\frac{q(\mathbf{x}_t \mid \mathbf{x}_0)}{q(\mathbf{x}_{t-1} \mid \mathbf{x}_0)} + \log\frac{q(\mathbf{x}_1 \mid \mathbf{x}_0)}{p_\theta(\mathbf{x}_0 \mid \mathbf{x}_1)}\right] \\
&= \mathbb{E}_{q(\cdot \mid \mathbf{x}_0)}\left[-\log p(\mathbf{x}_T) + \sum_{t=2}^{T}\log\frac{q(\mathbf{x}_{t-1} \mid \mathbf{x}_t,\mathbf{x}_0)}{p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t)} + \log\frac{q(\mathbf{x}_T \mid \mathbf{x}_0)}{q(\mathbf{x}_1 \mid \mathbf{x}_0)} + \log\frac{q(\mathbf{x}_1 \mid \mathbf{x}_0)}{p_\theta(\mathbf{x}_0 \mid \mathbf{x}_1)}\right] && \text{(telescoping)} \\
&= \mathbb{E}_{q(\cdot \mid \mathbf{x}_0)}\left[\log\frac{q(\mathbf{x}_T \mid \mathbf{x}_0)}{p(\mathbf{x}_T)} + \sum_{t=2}^{T}\log\frac{q(\mathbf{x}_{t-1} \mid \mathbf{x}_t,\mathbf{x}_0)}{p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t)} - \log p_\theta(\mathbf{x}_0 \mid \mathbf{x}_1)\right] \\
&= \mathbb{E}_{q(\cdot \mid \mathbf{x}_0)}\Bigg[\underbrace{D_{\mathrm{KL}}\big(q(\mathbf{x}_T \mid \mathbf{x}_0)\|p(\mathbf{x}_T)\big)}_{L_T} + \sum_{t=2}^{T}\underbrace{D_{\mathrm{KL}}\big(q(\mathbf{x}_{t-1} \mid \mathbf{x}_t,\mathbf{x}_0)\|p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t)\big)}_{L_{t-1}} \underbrace{-\log p_\theta(\mathbf{x}_0 \mid \mathbf{x}_1)}_{L_0}\Bigg]
\end{align*}
$$

Three components come out of this.

**Prior matching,** $L_T = D_{\mathrm{KL}}(q(\mathbf{x}_T \mid \mathbf{x}_0)\|p(\mathbf{x}_T))$, measures how well the final noisy sample matches the prior. It can be ignored during training because it has no learnable parameters: with a large enough $T$ and an appropriate schedule, ergodicity ensures $q(\mathbf{x}_T \mid \mathbf{x}_0) \approx \mathcal{N}(\mathbf{0},\mathbf{I})$ whatever $\mathbf{x}_0$ was, and $p(\mathbf{x}_T)$ was set to match, so the divergence is approximately zero and independent of $\theta$.

**Denoising steps,** $L_{t-1} = D_{\mathrm{KL}}(q(\mathbf{x}_{t-1} \mid \mathbf{x}_t,\mathbf{x}_0)\|p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t))$ for $t = 2, \dots, T$, measure how well the learned reverse process matches the true reverse conditional at each step. This is the core of the objective and states the goal directly.

**Reconstruction,** $L_0 = -\log p_\theta(\mathbf{x}_0 \mid \mathbf{x}_1)$, is the final step from the slightly noisy $\mathbf{x}_1$ to the clean $\mathbf{x}_0$. In practice it is simplified or handled separately, since the discrete nature of pixel values needs special treatment, usually as post-processing.

What remains is the objective

$$
\min_\theta \sum_{t=2}^{T} D_{\mathrm{KL}}\big(q(\mathbf{x}_{t-1} \mid \mathbf{x}_t,\mathbf{x}_0)\ \|\ p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t)\big)
$$

which is exactly the original goal of learning the reverse process by matching the true reverse transitions step by step.

## Parameterizing the reverse process

Conditioning on $\mathbf{x}_0$ made the reverse conditional a Gaussian. Bayes' theorem expresses it in terms of quantities already known:

$$
q(\mathbf{x}_{t-1} \mid \mathbf{x}_t, \mathbf{x}_0) = \frac{q(\mathbf{x}_t \mid \mathbf{x}_{t-1})\,q(\mathbf{x}_{t-1} \mid \mathbf{x}_0)}{q(\mathbf{x}_t \mid \mathbf{x}_0)}
$$

Every component is Gaussian. The forward step is $q(\mathbf{x}_t \mid \mathbf{x}_{t-1}) = \mathcal{N}(\mathbf{x}_t; \sqrt{\alpha_t}\mathbf{x}_{t-1}, \beta_t\mathbf{I})$, the marginal is $q(\mathbf{x}_t \mid \mathbf{x}_0) = \mathcal{N}(\mathbf{x}_t; \sqrt{\bar{\alpha}_t}\mathbf{x}_0, (1-\bar{\alpha}_t)\mathbf{I})$, and the same derivation one step earlier gives $q(\mathbf{x}_{t-1} \mid \mathbf{x}_0) = \mathcal{N}(\mathbf{x}_{t-1}; \sqrt{\bar{\alpha}_{t-1}}\mathbf{x}_0, (1-\bar{\alpha}_{t-1})\mathbf{I})$.

A product of Gaussians is proportional to another Gaussian, so the closed form follows from computing the resulting mean and variance as functions of $\mathbf{x}_t$ and $\mathbf{x}_0$:

$$
q(\mathbf{x}_{t-1} \mid \mathbf{x}_t, \mathbf{x}_0) \propto q(\mathbf{x}_t \mid \mathbf{x}_{t-1})\,q(\mathbf{x}_{t-1} \mid \mathbf{x}_0)
$$

The denominator $q(\mathbf{x}_t \mid \mathbf{x}_0)$ does not involve $\mathbf{x}_{t-1}$, so it only rescales. Reading the mean and variance off the product is a matter of **completing the square**.

:::proof Completing the square for the reverse conditional
All covariances are multiples of $\mathbf{I}$, so the computation is the same in every coordinate, and writing the Gaussian densities out up to constants gives

$$
\begin{align*}
q(\mathbf{x}_{t-1} \mid \mathbf{x}_t, \mathbf{x}_0)
&\propto \exp\left(-\frac{1}{2}\left(\frac{\lVert\mathbf{x}_t - \sqrt{\alpha_t}\,\mathbf{x}_{t-1}\rVert^2}{\beta_t} + \frac{\lVert\mathbf{x}_{t-1} - \sqrt{\bar{\alpha}_{t-1}}\,\mathbf{x}_0\rVert^2}{1-\bar{\alpha}_{t-1}}\right)\right) \\
&= \exp\left(-\frac{1}{2}\left(\left(\frac{\alpha_t}{\beta_t} + \frac{1}{1-\bar{\alpha}_{t-1}}\right)\lVert\mathbf{x}_{t-1}\rVert^2 - 2\left(\frac{\sqrt{\alpha_t}}{\beta_t}\mathbf{x}_t + \frac{\sqrt{\bar{\alpha}_{t-1}}}{1-\bar{\alpha}_{t-1}}\mathbf{x}_0\right)^{\!\top}\mathbf{x}_{t-1} + C(\mathbf{x}_t,\mathbf{x}_0)\right)\right)
\end{align*}
$$

where $C(\mathbf{x}_t,\mathbf{x}_0)$ collects every term without $\mathbf{x}_{t-1}$. A Gaussian $\mathcal{N}(\tilde{\boldsymbol{\mu}}, \tilde{\beta}\mathbf{I})$ expands the same way, as $\exp\big(-\frac{1}{2}\big(\frac{1}{\tilde{\beta}}\lVert\mathbf{x}\rVert^2 - \frac{2}{\tilde{\beta}}\tilde{\boldsymbol{\mu}}^\top\mathbf{x} + \dots\big)\big)$. Matching the two, the coefficient of $\lVert\mathbf{x}_{t-1}\rVert^2$ is the inverse variance, and the linear coefficient is the mean divided by the variance.

The inverse variance simplifies with $\alpha_t = 1-\beta_t$ and $\alpha_t\bar{\alpha}_{t-1} = \bar{\alpha}_t$:

$$
\frac{1}{\tilde{\beta}_t} = \frac{\alpha_t}{\beta_t} + \frac{1}{1-\bar{\alpha}_{t-1}} = \frac{\alpha_t(1-\bar{\alpha}_{t-1}) + \beta_t}{\beta_t(1-\bar{\alpha}_{t-1})} = \frac{\alpha_t - \bar{\alpha}_t + 1 - \alpha_t}{\beta_t(1-\bar{\alpha}_{t-1})} = \frac{1-\bar{\alpha}_t}{\beta_t(1-\bar{\alpha}_{t-1})}
$$

and the mean is the linear coefficient times that variance:

$$
\tilde{\boldsymbol{\mu}}(\mathbf{x}_t,\mathbf{x}_0) = \left(\frac{\sqrt{\alpha_t}}{\beta_t}\mathbf{x}_t + \frac{\sqrt{\bar{\alpha}_{t-1}}}{1-\bar{\alpha}_{t-1}}\mathbf{x}_0\right)\frac{1-\bar{\alpha}_{t-1}}{1-\bar{\alpha}_t}\beta_t = \frac{\sqrt{\alpha_t}(1-\bar{\alpha}_{t-1})}{1-\bar{\alpha}_t}\mathbf{x}_t + \frac{\sqrt{\bar{\alpha}_{t-1}}\beta_t}{1-\bar{\alpha}_t}\mathbf{x}_0
$$
:::

The **variance** comes out as

$$
\tilde{\beta}_t = \frac{1-\bar{\alpha}_{t-1}}{1-\bar{\alpha}_t}\beta_t
$$

which depends on the step but no longer on $\mathbf{x}_t$ or $\mathbf{x}_0$, exactly what is needed to sample without knowing $\mathbf{x}_0$. In the [DDPM paper](https://arxiv.org/abs/2006.11239) the authors tried several choices and found that setting $\tilde{\beta}_t = \beta_t$ works well in practice, and $\beta_t$ is known from the schedule.

The **mean** comes out as

$$
\tilde{\boldsymbol{\mu}}(\mathbf{x}_t,\mathbf{x}_0) = \frac{\sqrt{\alpha_t}(1-\bar{\alpha}_{t-1})}{1-\bar{\alpha}_t}\mathbf{x}_t + \frac{\sqrt{\bar{\alpha}_{t-1}}\beta_t}{1-\bar{\alpha}_t}\mathbf{x}_0
$$

and still depends on $\mathbf{x}_0$, which is unavailable at sampling time. The closed form from the forward process is what removes it. Rearranging

$$
\mathbf{x}_t = \sqrt{\bar{\alpha}_t}\mathbf{x}_0 + \sqrt{1-\bar{\alpha}_t}\boldsymbol{\epsilon}
\qquad\Longrightarrow\qquad
\mathbf{x}_0 = \frac{1}{\sqrt{\bar{\alpha}_t}}\left(\mathbf{x}_t - \sqrt{1-\bar{\alpha}_t}\,\boldsymbol{\epsilon}\right)
$$

and substituting, the mean can be **expressed without $\mathbf{x}_0$, in terms of $\mathbf{x}_t$ and the noise alone**, showing that it really is just a scaled version of the current sample with a noise term subtracted:

$$
\begin{align*}
\tilde{\boldsymbol{\mu}}_t(\mathbf{x}_t) &= \frac{\sqrt{\alpha_t}(1-\bar{\alpha}_{t-1})}{1-\bar{\alpha}_t}\mathbf{x}_t + \frac{\sqrt{\bar{\alpha}_{t-1}}\beta_t}{1-\bar{\alpha}_t}\mathbf{x}_0 \\
&= \frac{\sqrt{\alpha_t}(1-\bar{\alpha}_{t-1})}{1-\bar{\alpha}_t}\mathbf{x}_t + \frac{\sqrt{\bar{\alpha}_{t-1}}\beta_t}{1-\bar{\alpha}_t}\left(\frac{1}{\sqrt{\bar{\alpha}_t}}\left(\mathbf{x}_t - \sqrt{1-\bar{\alpha}_t}\,\boldsymbol{\epsilon}_t\right)\right) \\
&= \frac{\sqrt{\alpha_t}(1-\bar{\alpha}_{t-1})}{1-\bar{\alpha}_t}\mathbf{x}_t + \frac{\beta_t}{(1-\bar{\alpha}_t)\sqrt{\alpha_t}}\left(\mathbf{x}_t - \sqrt{1-\bar{\alpha}_t}\,\boldsymbol{\epsilon}_t\right) && \left(\tfrac{\sqrt{\bar{\alpha}_{t-1}}}{\sqrt{\bar{\alpha}_t}} = \tfrac{1}{\sqrt{\alpha_t}}\right) \\
&= \frac{\alpha_t(1-\bar{\alpha}_{t-1}) + \beta_t}{(1-\bar{\alpha}_t)\sqrt{\alpha_t}}\mathbf{x}_t - \frac{\beta_t\sqrt{1-\bar{\alpha}_t}}{(1-\bar{\alpha}_t)\sqrt{\alpha_t}}\boldsymbol{\epsilon}_t \\
&= \frac{1}{\sqrt{\alpha_t}}\left(\mathbf{x}_t - \frac{\beta_t}{\sqrt{1-\bar{\alpha}_t}}\boldsymbol{\epsilon}_t\right) && \big(\alpha_t(1-\bar{\alpha}_{t-1}) + \beta_t = 1-\bar{\alpha}_t\big)
\end{align*}
$$

Training $p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t)$ therefore reduces to learning the mean, since

$$
p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t) = \mathcal{N}\big(\mathbf{x}_{t-1};\ \boldsymbol{\mu}_\theta(\mathbf{x}_t,t),\ \boldsymbol{\Sigma}_\theta(\mathbf{x}_t,t)\big)
$$

with $\boldsymbol{\Sigma}_\theta(\mathbf{x}_t,t) = \sigma_t^2\mathbf{I}$ and $\sigma_t^2 = \beta_t$ as above. So $\boldsymbol{\mu}_\theta$ should estimate

$$
\boldsymbol{\mu}_\theta(\mathbf{x}_t,t) \approx \tilde{\boldsymbol{\mu}}(\mathbf{x}_t,t) = \frac{1}{\sqrt{\alpha_t}}\left(\mathbf{x}_t - \frac{\beta_t}{\sqrt{1-\bar{\alpha}_t}}\boldsymbol{\epsilon}_t\right)
$$

Since $\mathbf{x}_t$ is available at training time, **the network can instead be reparameterized to predict the noise $\boldsymbol{\epsilon}_t$ from $\mathbf{x}_t$ and $t$.** This works better in practice, because predicting the noise is easier than predicting the whole denoised sample:

$$
\boldsymbol{\mu}_\theta(\mathbf{x}_t,t) = \frac{1}{\sqrt{\alpha_t}}\left(\mathbf{x}_t - \frac{\beta_t}{\sqrt{1-\bar{\alpha}_t}}\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)\right)
$$

where $\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)$ is the network predicting the noise added at step $t$. A slightly denoised sample is then

$$
\begin{align*}
\mathbf{x}_{t-1} &\sim \mathcal{N}\left(\mathbf{x}_{t-1};\ \frac{1}{\sqrt{\alpha_t}}\left(\mathbf{x}_t - \frac{\beta_t}{\sqrt{1-\bar{\alpha}_t}}\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)\right),\ \boldsymbol{\Sigma}_\theta(\mathbf{x}_t,t)\right) \\
&= \frac{1}{\sqrt{\alpha_t}}\left(\mathbf{x}_t - \frac{\beta_t}{\sqrt{1-\bar{\alpha}_t}}\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)\right) + \sqrt{\beta_t}\,\mathbf{z}_t
\qquad \mathbf{z}_t \sim \mathcal{N}(\mathbf{0},\mathbf{I})
\end{align*}
$$

Adding noise back at each step matters. It keeps the process stochastic and the samples diverse. Without it the model would only ever produce the mean of the reverse conditional, which collapses the variety of the output rather than exploring the full distribution.

## Deriving the training loss

The objective is the KL divergence between two Gaussians at each step. In general, for $\mathcal{N}(\boldsymbol{\mu}_1,\boldsymbol{\Sigma}_1)$ and $\mathcal{N}(\boldsymbol{\mu}_2,\boldsymbol{\Sigma}_2)$ in $\mathbb{R}^d$:

$$
D_{\mathrm{KL}}\big(\mathcal{N}(\boldsymbol{\mu}_1,\boldsymbol{\Sigma}_1)\|\mathcal{N}(\boldsymbol{\mu}_2,\boldsymbol{\Sigma}_2)\big) = \frac{1}{2}\left(\log\frac{|\boldsymbol{\Sigma}_2|}{|\boldsymbol{\Sigma}_1|} - d + \mathrm{tr}(\boldsymbol{\Sigma}_2^{-1}\boldsymbol{\Sigma}_1) + (\boldsymbol{\mu}_2-\boldsymbol{\mu}_1)^\top\boldsymbol{\Sigma}_2^{-1}(\boldsymbol{\mu}_2-\boldsymbol{\mu}_1)\right)
$$

:::note KL divergence between Gaussians
For $p = \mathcal{N}(\boldsymbol{\mu}_1,\boldsymbol{\Sigma}_1)$ and $q = \mathcal{N}(\boldsymbol{\mu}_2,\boldsymbol{\Sigma}_2)$, start from the definition:

$$
\begin{align*}
D_{\mathrm{KL}}(p\|q) &= \mathbb{E}_{\mathbf{x} \sim p}\left[\log\frac{p(\mathbf{x})}{q(\mathbf{x})}\right] \\
&= \mathbb{E}_{\mathbf{x} \sim p}[\log p(\mathbf{x})] - \mathbb{E}_{\mathbf{x} \sim p}[\log q(\mathbf{x})]
\end{align*}
$$

The first term is the negative [[entropy]] of $p$, which for a Gaussian is $-H[p] = \frac{1}{2}\log|\boldsymbol{\Sigma}_1| + \frac{d}{2}\log(2\pi e)$. The second is the cross entropy. The log density of $q$ at $\mathbf{x}$ is

$$
\log q(\mathbf{x}) = -\frac{1}{2}\log|\boldsymbol{\Sigma}_2| - \frac{d}{2}\log(2\pi) - \frac{1}{2}(\mathbf{x}-\boldsymbol{\mu}_2)^\top\boldsymbol{\Sigma}_2^{-1}(\mathbf{x}-\boldsymbol{\mu}_2)
$$

Taking the expectation over $\mathbf{x} \sim p$ and using

$$
\mathbb{E}_p\big[(\mathbf{x}-\boldsymbol{\mu}_2)^\top\boldsymbol{\Sigma}_2^{-1}(\mathbf{x}-\boldsymbol{\mu}_2)\big] = \mathrm{tr}(\boldsymbol{\Sigma}_2^{-1}\boldsymbol{\Sigma}_1) + (\boldsymbol{\mu}_1-\boldsymbol{\mu}_2)^\top\boldsymbol{\Sigma}_2^{-1}(\boldsymbol{\mu}_1-\boldsymbol{\mu}_2)
$$

gives, after simplification,

$$
D_{\mathrm{KL}}(p\|q) = \frac{1}{2}\left(\log\frac{|\boldsymbol{\Sigma}_2|}{|\boldsymbol{\Sigma}_1|} - d + \mathrm{tr}(\boldsymbol{\Sigma}_2^{-1}\boldsymbol{\Sigma}_1) + (\boldsymbol{\mu}_1-\boldsymbol{\mu}_2)^\top\boldsymbol{\Sigma}_2^{-1}(\boldsymbol{\mu}_1-\boldsymbol{\mu}_2)\right)
$$
:::

Both distributions here are isotropic, with $\boldsymbol{\Sigma}_1 = \tilde{\beta}_t\mathbf{I}$ and $\boldsymbol{\Sigma}_2 = \sigma_t^2\mathbf{I}$, which simplifies things considerably. The trace becomes $\mathrm{tr}(\sigma_t^{-2}\mathbf{I}\cdot\tilde{\beta}_t\mathbf{I}) = \frac{d\tilde{\beta}_t}{\sigma_t^2}$ and the determinant ratio gives $d\log\frac{\sigma_t^2}{\tilde{\beta}_t}$, leaving

$$
D_{\mathrm{KL}}\big(q(\mathbf{x}_{t-1} \mid \mathbf{x}_t,\mathbf{x}_0)\|p_\theta(\mathbf{x}_{t-1} \mid \mathbf{x}_t)\big) = \frac{1}{2\sigma_t^2}\big\lVert\tilde{\boldsymbol{\mu}}(\mathbf{x}_t,\mathbf{x}_0) - \boldsymbol{\mu}_\theta(\mathbf{x}_t,t)\big\rVert^2 + C
$$

with $C$ collecting terms independent of $\theta$. Substituting the two means, which differ only in their noise term, almost everything cancels:

$$
\begin{align*}
L_t &= \mathbb{E}_{\mathbf{x}_0,\boldsymbol{\epsilon}}\left[\frac{1}{2\sigma_t^2}\big\lVert\tilde{\boldsymbol{\mu}}(\mathbf{x}_t,\mathbf{x}_0) - \boldsymbol{\mu}_\theta(\mathbf{x}_t,t)\big\rVert^2\right] \\
&= \mathbb{E}_{\mathbf{x}_0,\boldsymbol{\epsilon}}\left[\frac{1}{2\sigma_t^2}\left\lVert\frac{1}{\sqrt{\alpha_t}}\left(\mathbf{x}_t - \frac{\beta_t}{\sqrt{1-\bar{\alpha}_t}}\boldsymbol{\epsilon}\right) - \frac{1}{\sqrt{\alpha_t}}\left(\mathbf{x}_t - \frac{\beta_t}{\sqrt{1-\bar{\alpha}_t}}\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)\right)\right\rVert^2\right] \\
&= \mathbb{E}_{\mathbf{x}_0,\boldsymbol{\epsilon}}\left[\frac{1}{2\sigma_t^2}\left\lVert\frac{1}{\sqrt{\alpha_t}}\cdot\frac{\beta_t}{\sqrt{1-\bar{\alpha}_t}}\big(\boldsymbol{\epsilon} - \boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)\big)\right\rVert^2\right] \\
&= \mathbb{E}_{\mathbf{x}_0,\boldsymbol{\epsilon}}\left[\frac{\beta_t^2}{2\sigma_t^2\alpha_t(1-\bar{\alpha}_t)}\big\lVert\boldsymbol{\epsilon} - \boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)\big\rVert^2\right]
\end{align*}
$$

So minimizing the KL divergence is minimizing the mean squared error between the true noise and the predicted noise, weighted by $\frac{\beta_t^2}{2\sigma_t^2\alpha_t(1-\bar{\alpha}_t)}$.

The [DDPM paper](https://arxiv.org/abs/2006.11239) showed empirically that a simplified loss outperforms the full variational bound. Setting $\sigma_t^2 = \beta_t$ and dropping the time-dependent weighting gives the training objective actually used:

$$
L_t^{\text{simple}} = \mathbb{E}_{\mathbf{x}_0,\boldsymbol{\epsilon}}\left[\big\lVert\boldsymbol{\epsilon} - \boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)\big\rVert^2\right] = \mathbb{E}_{\mathbf{x}_0,\boldsymbol{\epsilon}}\left[\big\lVert\boldsymbol{\epsilon} - \boldsymbol{\epsilon}_\theta\big(\sqrt{\bar{\alpha}_t}\mathbf{x}_0 + \sqrt{1-\bar{\alpha}_t}\boldsymbol{\epsilon},\ t\big)\big\rVert^2\right]
$$

with $\boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0},\mathbf{I})$, and it can be scaled by a half to match the usual mean-squared-error convention:

$$
L_t^{\text{simple}} = \frac{1}{2}\mathbb{E}_{\mathbf{x}_0,\boldsymbol{\epsilon}}\left[\big\lVert\boldsymbol{\epsilon} - \boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)\big\rVert^2\right]
$$

This is the final objective, and it is remarkably simple: a mean squared error between the noise actually added and the noise the network predicts. It can be optimized with ordinary [[gradient-descent#stochastic-gradient-descent|stochastic gradient descent]] and [[backpropagation]].

## Training and sampling

The definitions above condense into two algorithms. Training uses mini-batch gradient descent with batch size $B$, sampling $B$ data points per step and computing the loss over the whole batch before updating, which is both more efficient and better behaved than processing single samples.

![Pseudocode for batched DDPM training: sample a batch, sample a time step per item, sample noise, and take a gradient step on the noise-prediction error.|600](../../../assets/diffusion-models/ddpm-training.png)

![Pseudocode for DDPM sampling: start from Gaussian noise and apply the learned reverse step T times, adding fresh noise at every step but the last.|600](../../../assets/diffusion-models/ddpm-sampling.png)

One detail matters in training: the time step $t$ is sampled uniformly at random from $\{1, 2, \dots, T\}$ for each data point in the batch. This makes the model learn to denoise equally well at every noise level. Computing the loss over all $T$ steps for each data point would need $T$ forward passes, so instead one step is sampled per data point, and because training is stochastic anyway that single step is an unbiased estimate of the full loss. This is a standard technique that cuts the cost sharply without hurting convergence.

For sampling, we start from $\mathbf{x}_T \sim \mathcal{N}(\mathbf{0},\mathbf{I})$ and apply the denoising step to reach $\mathbf{x}_{T-1}, \dots, \mathbf{x}_0$. The last step from $\mathbf{x}_1$ to $\mathbf{x}_0$ is treated specially: setting $\mathbf{z}_1 = \mathbf{0}$ turns off the noise addition and uses only the predicted mean, and the result is then clipped back into the valid data range, $[-1,1]$ for images scaled that way.

Two further developments build directly on this. [[denoising-diffusion-implicit-models|DDIM]] makes sampling an order of magnitude faster by giving up the Markov property, and the [[stochastic-differential-equations|score-based view]] shows that the whole construction is one discretization of a continuous stochastic process.
