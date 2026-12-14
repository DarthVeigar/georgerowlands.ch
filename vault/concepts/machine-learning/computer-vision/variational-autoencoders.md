---
title: Variational Autoencoders
type: concept
created: 2026-08-29
updated: 2026-12-13
tags: [generative, probability, embeddings, training, theory]
status: draft
sources: ["src:1bdf5336f0", "src:f8de44d159", "src:e0f71f0222"]
---

# Variational Autoencoders

A standard [[autoencoders|autoencoder]] is informative by construction but its latent space is irregular, which makes generating new samples or interpolating unreliable. **Variational autoencoders** fix that with a Bayesian treatment: instead of a deterministic mapping from input to code, they learn a *distribution* over codes for each input. That probabilistic framing is what lets them generate, and what regularizes the latent space.

The distinction is exactly this. A traditional autoencoder learns maps $\mathbf{z} = g_\phi(\mathbf{x})$ and $\hat{\mathbf{x}} = f_\theta(\mathbf{z})$. A VAE instead learns:

- an **encoder**, also called the recognition or inference network, outputting parameters of a distribution over codes, $q_\phi(\mathbf{z} \mid \mathbf{x})$,
- a **decoder**, also called the generative network, outputting parameters of a distribution over reconstructions, $p_\theta(\mathbf{x} \mid \mathbf{z})$.

![The VAE end to end. The encoder maps x to the mean and standard deviation of a Gaussian rather than to a point, the code z is drawn from it by the reparameterization z = μ + σ ⊙ ε, and the decoder maps z to the reconstruction x̂. One standard normal does two jobs: it is the prior p(z), and it supplies the noise ε. The two terms of the ELBO are brackets pointing at what each compares: the KL regularizer at the encoder's output distribution, its mean and standard deviation framed together, and at the prior, over the top, and the reconstruction term at x and x̂, along the bottom.|760](../../../assets/variational-autoencoders/vae-architecture.webp)

## The generative model

Start from how the data is imagined to be created. Each point $\mathbf{x}$ is generated in two steps.

1. A latent variable $\mathbf{z}$ is drawn from a prior $p(\mathbf{z})$, representing the underlying factors that generate the data. For faces, $\mathbf{z}$ might encode age, expression, pose and lighting. The prior is normally something simple, a standard Gaussian $\mathcal{N}(\mathbf{0},\mathbf{I})$, which encourages a regular latent space that is easy to sample from.
2. The observation is generated from the latent according to a likelihood $p_\theta(\mathbf{x} \mid \mathbf{z})$, parameterized by the decoder network. For continuous data this is often Gaussian with the decoder output as its mean, $p_\theta(\mathbf{x} \mid \mathbf{z}) = \mathcal{N}(\mathbf{x} \mid \boldsymbol{\mu}_\theta(\mathbf{z}), \sigma^2\mathbf{I})$ with $\boldsymbol{\mu}_\theta(\mathbf{z}) = f_\theta(\mathbf{z})$.

The joint distribution is

$$
p_\theta(\mathbf{x},\mathbf{z}) = p_\theta(\mathbf{x} \mid \mathbf{z})\,p(\mathbf{z})
$$

The prior represents the initial belief about the structure of the latent space, and the likelihood the decoder's ability to turn latents into data.

Training seeks parameters making this model assign high probability to the observed data, which needs the **marginal likelihood**, or evidence, obtained by integrating the latent out:

$$
p_\theta(\mathbf{x}) = \int p_\theta(\mathbf{x} \mid \mathbf{z})\,p(\mathbf{z})\,d\mathbf{z}
$$

It says how probable $\mathbf{x}$ is under the model, averaging over every latent that could have produced it, and it is intractable: the integral runs over all latents, and for a high-dimensional latent space with a neural decoder it cannot be done analytically or approximated efficiently.

## The inference model

The reverse question is **inference**: given $\mathbf{x}$, which $\mathbf{z}$ is likely to have generated it? That is the posterior, and Bayes' rule gives

$$
p_\theta(\mathbf{z} \mid \mathbf{x}) = \frac{p_\theta(\mathbf{x} \mid \mathbf{z})\,p(\mathbf{z})}{p_\theta(\mathbf{x})}
$$

which is intractable for the same reason: the denominator is the integral above. This is where [[variational-inference|variational inference]] enters. Introduce a **variational distribution**, the encoder $q_\phi(\mathbf{z} \mid \mathbf{x})$, approximating the true posterior. It takes a data point and outputs distribution parameters, typically the mean and variance of a diagonal Gaussian:

$$
q_\phi(\mathbf{z} \mid \mathbf{x}) = \mathcal{N}\big(\mathbf{z} \mid \boldsymbol{\mu}_\phi(\mathbf{x}), \boldsymbol{\sigma}_\phi^2(\mathbf{x})\mathbf{I}\big)
$$

The diagonal Gaussians the encoder can output form the **variational family** $\mathcal{Q}$. Training moves $q_\phi$ through that family towards the true posterior $p_\theta(\mathbf{z} \mid \mathbf{x})$, which in general lies outside it, so the best member still differs from the posterior by some KL divergence. In the general notation of [[variational-inference]], with $q$ for the encoder's distribution:

![Variational inference as a search through a family Q of tractable distributions. The optimization starts at q_init in the middle of the family, winds towards the posterior the way gradient ascent with momentum does, and stops at q*, the member closest to the posterior p(z | x). The posterior lies outside the family, and the KL divergence between it and q* is what the choice of family costs.|500](../../../assets/variational-inference/variational-family.webp)

## The ELBO objective

We would like to maximize the log-likelihood $\log p_\theta(\mathbf{x})$, the standard principle of maximum likelihood, with the log taken for convenience (products become sums) and numerical stability. Since it is intractable, we maximize a tractable lower bound instead, the **evidence lower bound**.

:::proof Deriving the ELBO from the log-likelihood
The trick is to introduce the encoder as an auxiliary distribution and rewrite the log-likelihood as an expectation under it. Since $\log p_\theta(\mathbf{x})$ does not depend on $\mathbf{z}$, taking the expectation changes nothing:

$$
\log p_\theta(\mathbf{x}) = \mathbb{E}_{q_\phi(\mathbf{z} \mid \mathbf{x})}\big[\log p_\theta(\mathbf{x})\big]
$$

Now use $p_\theta(\mathbf{x}) = \frac{p_\theta(\mathbf{x},\mathbf{z})}{p_\theta(\mathbf{z} \mid \mathbf{x})}$ and multiply inside the logarithm by $\frac{q_\phi(\mathbf{z} \mid \mathbf{x})}{q_\phi(\mathbf{z} \mid \mathbf{x})} = 1$:

$$
\log p_\theta(\mathbf{x}) = \mathbb{E}_{q_\phi}\left[\log\frac{p_\theta(\mathbf{x},\mathbf{z})}{p_\theta(\mathbf{z} \mid \mathbf{x})}\right] = \mathbb{E}_{q_\phi}\left[\log\frac{p_\theta(\mathbf{x},\mathbf{z})}{q_\phi(\mathbf{z} \mid \mathbf{x})}\cdot\frac{q_\phi(\mathbf{z} \mid \mathbf{x})}{p_\theta(\mathbf{z} \mid \mathbf{x})}\right]
$$

Splitting the logarithm separates a tractable term from an intractable one:

$$
\log p_\theta(\mathbf{x}) = \underbrace{\mathbb{E}_{q_\phi}\left[\log\frac{p_\theta(\mathbf{x},\mathbf{z})}{q_\phi(\mathbf{z} \mid \mathbf{x})}\right]}_{\mathcal{J}(\theta,\phi;\mathbf{x})} + \underbrace{\mathbb{E}_{q_\phi}\left[\log\frac{q_\phi(\mathbf{z} \mid \mathbf{x})}{p_\theta(\mathbf{z} \mid \mathbf{x})}\right]}_{D_{\mathrm{KL}}(q_\phi \| p_\theta(\mathbf{z} \mid \mathbf{x}))\ \geq\ 0}
$$

The second term is the [[kullback-leibler-divergence|KL divergence]] from the encoder to the true posterior. It is non-negative, and it cannot be computed because the posterior is intractable. Dropping it gives the bound:

$$
\log p_\theta(\mathbf{x}) \geq \mathbb{E}_{q_\phi}\big[\log p_\theta(\mathbf{x},\mathbf{z}) - \log q_\phi(\mathbf{z} \mid \mathbf{x})\big] =: \mathcal{J}(\theta,\phi;\mathbf{x})
$$
:::

The same bound also follows in one line from Jensen's inequality, by writing $\log p_\theta(\mathbf{x}) = \log \mathbb{E}_{q_\phi}\big[p_\theta(\mathbf{x},\mathbf{z}) / q_\phi(\mathbf{z} \mid \mathbf{x})\big]$ and moving the concave logarithm inside the expectation. [[variational-inference#a-second-derivation-with-jensens-inequality|Variational inference]] gives both routes side by side: the Jensen one shows quickly that it is a bound, and the one above shows what the gap is.

Written as a decomposition, that is

$$
\log p_\theta(\mathbf{x}) = D_{\mathrm{KL}}\big(q_\phi(\mathbf{z} \mid \mathbf{x})\ \|\ p_\theta(\mathbf{z} \mid \mathbf{x})\big) + \mathcal{J}(\theta,\phi;\mathbf{x})
$$

![The evidence log p(x) as a flat line, since it does not depend on q, and the ELBO as a curve below it, over the members q of the family. At every q the gap between them is the KL divergence from q to the posterior. The posterior here has two modes and the family holds Gaussians of one width, so the ELBO has two maxima, one per mode: the global maximum q* leaves the smallest gap, the local one a larger gap, and neither closes it. The curves are computed, the KL by quadrature.|600](../../../assets/variational-inference/elbo-gap.webp)

and the ELBO in the form actually optimized is

$$
\mathcal{J}(\theta,\phi;\mathbf{x}) = \mathbb{E}_{\mathbf{z} \sim q_\phi(\mathbf{z} \mid \mathbf{x})}\big[\log p_\theta(\mathbf{x} \mid \mathbf{z})\big] - D_{\mathrm{KL}}\big(q_\phi(\mathbf{z} \mid \mathbf{x})\ \|\ p(\mathbf{z})\big)
$$

This **reconstruction minus regularization** form follows from the joint form by factorizing $p_\theta(\mathbf{x},\mathbf{z}) = p_\theta(\mathbf{x} \mid \mathbf{z})p(\mathbf{z})$ and regrouping:

$$
\mathcal{J}(\theta,\phi;\mathbf{x}) = \underbrace{\mathbb{E}_{q_\phi}[\log p_\theta(\mathbf{x} \mid \mathbf{z})]}_{\text{reconstruction}} - \underbrace{\mathbb{E}_{q_\phi}\left[\log\frac{q_\phi(\mathbf{z} \mid \mathbf{x})}{p(\mathbf{z})}\right]}_{D_{\mathrm{KL}}(q_\phi \| p(\mathbf{z}))}
$$

The two forms play different roles. The KL-to-the-posterior form shows **why** it is a lower bound, and this one is what gets optimized. Rearranging the decomposition,

$$
\mathcal{J}(\theta,\phi;\mathbf{x}) = \log p_\theta(\mathbf{x}) - D_{\mathrm{KL}}\big(q_\phi(\mathbf{z} \mid \mathbf{x})\ \|\ p_\theta(\mathbf{z} \mid \mathbf{x})\big)
$$

and since a KL divergence is non-negative, the ELBO never exceeds the log-likelihood. The bound is tight exactly when the divergence is zero, that is when the encoder matches the true posterior.

Maximizing the ELBO therefore does two things at once: it raises the approximate marginal likelihood, and it reduces the approximation error between encoder and true posterior.

### The two terms

The **reconstruction term** $\mathbb{E}_{q_\phi}[\log p_\theta(\mathbf{x} \mid \mathbf{z})]$ measures how well the decoder rebuilds the input from codes drawn from the encoder. It is what makes the representation informative.

For a Gaussian likelihood it becomes mean squared error. The log density is

$$
\log p_\theta(\mathbf{x} \mid \mathbf{z}) = -\frac{D}{2}\log(2\pi\sigma^2) - \frac{1}{2\sigma^2}\lVert\mathbf{x}-\boldsymbol{\mu}_\theta(\mathbf{z})\rVert^2
$$

with $D$ the data dimensionality. The first term is constant in the parameters and can be dropped, leaving

$$
\mathbb{E}_{\mathbf{z} \sim q_\phi(\mathbf{z} \mid \mathbf{x})}\big[\log p_\theta(\mathbf{x} \mid \mathbf{z})\big] \propto -\mathbb{E}_{\mathbf{z} \sim q_\phi(\mathbf{z} \mid \mathbf{x})}\big[\lVert\mathbf{x}-\boldsymbol{\mu}_\theta(\mathbf{z})\rVert^2\big]
$$

so maximizing reconstruction is minimizing squared error.

The **regularization term** $D_{\mathrm{KL}}(q_\phi(\mathbf{z} \mid \mathbf{x}) \| p(\mathbf{z}))$ measures how far the encoder strays from the prior, and it does three things. It stops the encoder learning an arbitrary encoding, by forcing the codes to follow a known distribution. It promotes disentanglement, since the prior is factorized. And it enables generation, by making prior samples decode to something plausible.

The balance matters. Reconstruction alone would overfit, with the encoder mapping each input to a unique but arbitrary point. The KL term alone would force the posterior onto the prior exactly, losing all information about the input. The ELBO holds the two in tension, giving a latent space that is both informative and regular.

For diagonal Gaussians on both sides the KL has a closed form:

$$
D_{\mathrm{KL}}\big(q_\phi(\mathbf{z} \mid \mathbf{x})\ \|\ p(\mathbf{z})\big) = \frac{1}{2}\sum_{j=1}^{d}\left(\mu_j^2 + \sigma_j^2 - \log\sigma_j^2 - 1\right)
$$

with $d$ the latent dimensionality. This matters computationally. Without it the KL would need Monte Carlo estimation, drawing samples and averaging $\log q_\phi - \log p$, which is slow, noisy in the gradients, and wasteful when an exact formula exists. The closed form gives the exact value instantly from the encoder outputs alone, and it is a large part of why Gaussians are the standard choice for both prior and variational family.

## The reparameterization trick

Training needs gradients of the ELBO with respect to both $\theta$ and $\phi$, and the two are not equally difficult. Seeing why isolates the problem exactly.

The **decoder gradient is easy**. The expectation is over $q_\phi$, which does not depend on $\theta$, so the gradient passes inside and a single sample suffices:

$$
\nabla_\theta\mathcal{J}(\theta,\phi;\mathbf{x}) = \mathbb{E}_{q_\phi(\mathbf{z} \mid \mathbf{x})}\big[\nabla_\theta\log p_\theta(\mathbf{x} \mid \mathbf{z})\big] \approx \nabla_\theta\log p_\theta(\mathbf{x} \mid \mathbf{z}), \qquad \mathbf{z} \sim q_\phi(\mathbf{z} \mid \mathbf{x})
$$

with $\mathbf{z}$ treated as a fixed sample.

The **encoder gradient is the hard one**. The reconstruction term is an expectation over $q_\phi$, and now the distribution being averaged over *itself* depends on the parameter being differentiated. The gradient cannot move inside the expectation, and we cannot backpropagate through the sampling step, because drawing a sample is not a differentiable operation with respect to $\phi$. A naive Monte Carlo estimate

$$
\mathbb{E}_{\mathbf{z} \sim q_\phi(\mathbf{z} \mid \mathbf{x})}\big[\log p_\theta(\mathbf{x} \mid \mathbf{z})\big] \approx \frac{1}{L}\sum_{l=1}^{L}\log p_\theta(\mathbf{x} \mid \mathbf{z}^{(l)})
$$

blocks the gradient, since the samples come from a distribution depending on $\phi$ in a non-differentiable way.

The **reparameterization trick** rewrites $\mathbf{z}$ as a deterministic function of $\phi$, $\mathbf{x}$ and an auxiliary noise variable that does not depend on $\phi$. For a Gaussian variational distribution,

$$
\mathbf{z} = \boldsymbol{\mu}_\phi(\mathbf{x}) + \boldsymbol{\sigma}_\phi(\mathbf{x}) \odot \boldsymbol{\epsilon}, \qquad \boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0},\mathbf{I})
$$

where $\odot$ is the [[hadamard-product|elementwise product]]. It is elementwise because all three quantities are vectors in $\mathbb{R}^d$: each latent dimension has its own mean and standard deviation, and independent noise is drawn for each, so $z_j = \mu_j + \sigma_j\epsilon_j$. That is exactly what a diagonal Gaussian means.

The randomness now lives in $\boldsymbol{\epsilon}$, drawn from a fixed distribution, while the transformation from $\boldsymbol{\epsilon}$ to $\mathbf{z}$ is deterministic and differentiable in $\phi$. So the expectation becomes

$$
\mathbb{E}_{\mathbf{z} \sim q_\phi(\mathbf{z} \mid \mathbf{x})}\big[\log p_\theta(\mathbf{x} \mid \mathbf{z})\big] = \mathbb{E}_{\boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0},\mathbf{I})}\big[\log p_\theta\big(\mathbf{x} \mid \boldsymbol{\mu}_\phi(\mathbf{x}) + \boldsymbol{\sigma}_\phi(\mathbf{x}) \odot \boldsymbol{\epsilon}\big)\big]
$$

an expectation over a **fixed** distribution, which can be estimated by sampling $\boldsymbol{\epsilon}$ and differentiating through $g_\phi(\mathbf{x},\boldsymbol{\epsilon}) = \boldsymbol{\mu}_\phi(\mathbf{x}) + \boldsymbol{\sigma}_\phi(\mathbf{x}) \odot \boldsymbol{\epsilon}$:

$$
\mathbb{E}_{\boldsymbol{\epsilon}}\big[\log p_\theta(\mathbf{x} \mid g_\phi(\mathbf{x},\boldsymbol{\epsilon}))\big] \approx \frac{1}{L}\sum_{l=1}^{L}\log p_\theta\big(\mathbf{x} \mid g_\phi(\mathbf{x},\boldsymbol{\epsilon}^{(l)})\big)
$$

This is fully differentiable in both $\theta$ and $\phi$, so standard [[backpropagation|backpropagation]] applies. Kingma and Welling found that a single sample, $L = 1$, suffices with mini-batch SGD at reasonable batch sizes: more samples would estimate the expectation better, but the mini-batch already provides enough variance reduction.

:::example Reparameterization in practice
Encoding a face, the encoder outputs $\boldsymbol{\mu}_\phi(\mathbf{x}) = [0.5, -0.3, 1.2]$ and $\boldsymbol{\sigma}_\phi(\mathbf{x}) = [0.1, 0.2, 0.15]$ for a three-dimensional latent space.

Sample noise $\boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0},\mathbf{I})$, say $\boldsymbol{\epsilon} = [0.8, -1.2, 0.3]$, and compute

$$
\mathbf{z} = [0.5, -0.3, 1.2] + [0.1, 0.2, 0.15] \odot [0.8, -1.2, 0.3] = [0.58, -0.54, 1.245]
$$

This $\mathbf{z}$ goes through the decoder, and during backpropagation gradients flow through the multiplication and addition back to the encoder parameters that produced the mean and standard deviation.
:::

## Training

Training jointly optimizes both networks to maximize the ELBO over the dataset $\mathcal{D} = \{\mathbf{x}_1,\dots,\mathbf{x}_n\}$:

$$
\max_{\theta,\phi}\sum_{i=1}^{n}\mathcal{J}(\theta,\phi;\mathbf{x}_i)
$$

With the reparameterization, the per-point objective is

$$
\mathcal{J}(\theta,\phi;\mathbf{x}) = \mathbb{E}_{\boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0},\mathbf{I})}\big[\log p_\theta(\mathbf{x} \mid g_\phi(\mathbf{x},\boldsymbol{\epsilon}))\big] - D_{\mathrm{KL}}\big(q_\phi(\mathbf{z} \mid \mathbf{x})\ \|\ p(\mathbf{z})\big)
$$

In practice this is stochastic gradient **ascent**, since the ELBO is being maximized rather than a loss minimized. For each mini-batch: compute the encoder outputs for each point, sample noise and form the latent code, compute the reconstruction log-likelihood and the KL in closed form, then average over the batch and take a gradient step.

The form of the reconstruction term depends on the data. For continuous data such as images with values in $[0,1]$, a Gaussian likelihood with identity covariance gives

$$
\log p_\theta(\mathbf{x} \mid \mathbf{z}) = -\frac{1}{2}\lVert\mathbf{x}-\boldsymbol{\mu}_\theta(\mathbf{z})\rVert_2^2 + \text{const}
$$

which is a mean squared error reconstruction loss.

Pixel intensities in $[0,1]$ also suit a **Bernoulli likelihood**: each pixel is treated as a coin flip whose probability is the decoder's output, so $-\log p_\theta(\mathbf{x} \mid \mathbf{z})$ is the binary cross-entropy (BCE) between the image and its reconstruction. The implementation below uses it, with a small multilayer perceptron (MLP) for each network. The encoder returns $\boldsymbol{\mu}_\phi(\mathbf{x})$ and $\log\boldsymbol{\sigma}_\phi^2(\mathbf{x})$ (a log-variance can take any real value, while a variance must stay positive), and `reparameterize` computes $\mathbf{z} = \boldsymbol{\mu}_\phi(\mathbf{x}) + \boldsymbol{\sigma}_\phi(\mathbf{x}) \odot \boldsymbol{\epsilon}$. The last four methods are what a trained model is for, from encoding to generation (the next section):

```notebook variational-autoencoders/explore.py
cells: vae_model
```

The loss is the negative ELBO summed over the batch, with the closed-form KL from above. Its `beta` argument stays at $1$ until the section on $\beta$-VAE. After every epoch `train_vae` also measures both terms on a **validation** set, held-out data the model never trains on, where overfitting would show as a gap:

```notebook variational-autoencoders/explore.py
cells: vae_loss, train_vae
```

A toy dataset makes the result easy to check, because its factors of variation are known. Each image is $16 \times 16$ pixels with a single blob at a random position, so exactly two numbers generate it, the blob's $x$ and $y$:

```notebook variational-autoencoders/explore.py
cells: blob_dataset
```

A VAE with a two-dimensional code (hidden width $256$) trains on $20{,}000$ such images for $15$ epochs, with $2{,}000$ more held out for validation. Its two loss terms, per epoch:

```notebook variational-autoencoders/explore.py
cells: blob_losses
```

The reconstruction loss per image falls from about $59$ to $24$ within five epochs. The KL starts near $0$, while the encoder still ignores its input, and settles near $4$: the price of encoding where the blob is. From the fifth epoch on, the validation curves lie on the training ones, as they should for $20{,}000$ samples of a family with only two parameters. In the first epochs validation even looks better, because each training value averages over an epoch in which the model was still improving, while validation is measured at the epoch's end.

## Sampling and generation

A trained VAE supports several operations.

**Encoding.** Pass a point through the encoder for $\boldsymbol{\mu}_\phi(\mathbf{x})$ and $\boldsymbol{\sigma}_\phi(\mathbf{x})$, then sample a code, or take the mean as a deterministic encoding.

**Reconstruction.** Encode, then decode through $\boldsymbol{\mu}_\theta(\mathbf{z})$. The result will not be identical to the input, because of the bottleneck and the stochastic encoder.

**Generation.** This is where VAEs go beyond ordinary autoencoders. Sample a code from the **prior**, $\mathbf{z} \sim \mathcal{N}(\mathbf{0},\mathbf{I})$, and decode it. Because training regularized the latent space towards that prior through the KL term, prior samples decode to plausible data, so an unlimited supply of new samples is available without ever having seen them.

**Interpolation.** Encode two points to $\mathbf{z}_1$ and $\mathbf{z}_2$ and interpolate, $\mathbf{z}_t = (1-t)\mathbf{z}_1 + t\mathbf{z}_2$ for $t \in [0,1]$. Decoding the path gives a smooth transition, because the KL regularization makes the latent space dense and well behaved rather than full of holes as a plain autoencoder's can be.

Generation from the prior is the capability that distinguishes VAEs from traditional autoencoders, and it comes directly from the probabilistic formulation and the KL term.

With a two-dimensional latent space the codes can be drawn directly. Place blobs on a regular grid of positions in the image (left: blue lines join blobs with the same $y$, orange ones blobs with the same $x$, and the black dot marks the first blob), and encode each one to its mean (middle). Decoding a regular grid of codes goes the other way (right):

```notebook variational-autoencoders/explore.py
cells: blob_latent
```

The grid comes out bent but whole, inside the patch around the origin that the prior asks for: neighbouring positions get neighbouring codes, so the code has captured both factors, and the decoded tiles move the blob smoothly across the image, with no holes. But each axis of $\mathbf{z}$ mixes the factors. The grid lies diagonally, so moving along $z_1$ alone shifts the blob in $x$ and $y$ at once. The section on factors of variation below comes back to this.

The same model on MNIST ($28 \times 28$ handwritten digits, hidden width $512$, still a two-dimensional code) trains for $20$ epochs, validated on the $10{,}000$ test images:

```notebook variational-autoencoders/explore.py
cells: mnist_losses
```

For ten epochs the validation reconstruction keeps pace with the training one; after that it stays about $1$ above it ($133.8$ against $132.6$ per image at the end). The model is starting to fit its own training images more closely than new ones, if only slightly next to the size of the loss. The KL keeps rising, from $4.5$ to $6.8$, as the code carries more about each digit. The model gives blurry but recognisable reconstructions and prior samples:

```notebook variational-autoencoders/explore.py
cells: mnist_samples
```

In its latent map each digit class occupies its own region, with similar digits such as $4$, $7$ and $9$ as neighbours, and the decoded grid shows the whole generative model at once:

```notebook variational-autoencoders/explore.py
cells: mnist_latent
```

The next cell runs in your browser. It decodes the code chosen with the sliders through the trained decoder (its weights as plain NumPy matrix products), so you can walk through the latent space and watch one digit turn into another. The code itself is editable too:

```notebook variational-autoencoders/explore.py
cells: mnist_explorer
setup: imports, plot_helpers, numpy_decoder, web_assets, web_figures, mnist_controls
interactive
```

## Controlling generation

Sampling from the prior gives no control over what appears, and there are two ways to get some.

**Conditional generation.** Train a **conditional VAE** with both encoder $q_\phi(\mathbf{z} \mid \mathbf{x}, c)$ and decoder $p_\theta(\mathbf{x} \mid \mathbf{z}, c)$ conditioned on side information $c$, such as a class label. Samples of a given class then come from sampling $\mathbf{z}$ from the prior and decoding with that $c$.

![The conditional VAE: the same network as before, with the condition c, such as a class label, fed both to the encoder q_φ(z | x, c) and to the decoder p_θ(x | z, c).|760](../../../assets/variational-autoencoders/cvae-architecture.webp)

In code the change is small: the `VAE` class above appends the one-hot label to the input of both networks when `num_classes > 0`. Trained on MNIST with its labels, each column below decodes one prior sample $\mathbf{z}$ with each of the ten labels:

```notebook variational-autoencoders/explore.py
cells: cvae_samples
```

Along a row the style changes and the digit stays, and down a column it is the other way round. The label now carries the class, which frees the two latent dimensions to encode style, mostly slant and width. Holding $\mathbf{z}$ fixed holds the style fixed across all ten digits:

```notebook variational-autoencoders/explore.py
cells: cvae_explorer
setup: imports, plot_helpers, numpy_decoder, web_assets, web_figures, cvae_controls
interactive
```

Fixing the label instead, and decoding a whole grid of codes with it, generates the chosen digit in every style the model knows, and shows what the two style dimensions do. Choose the digit $c$:

```notebook variational-autoencoders/explore.py
cells: cvae_digit_explorer
setup: imports, plot_helpers, numpy_decoder, web_assets, web_figures, cvae_digit_controls
interactive
```

For $c = 3$ the digit keeps its class and changes its handwriting: towards the bottom left of the grid it leans to the right, towards the bottom right it stands upright and narrow, and towards the top it grows wide. Neither axis is slant or width on its own. The two style dimensions mix them, as the toy model's axes mixed $x$ and $y$.

The prior can be conditioned too. A conditional VAE that keeps $p(\mathbf{z}) = \mathcal{N}(\mathbf{0},\mathbf{I})$ asks every condition to share one latent distribution. A **learned conditional prior** $p_\theta(\mathbf{z} \mid c)$ instead lets a network predict a different Gaussian for each condition, $p_\theta(\mathbf{z} \mid c) = \mathcal{N}\big(\boldsymbol{\mu}_\theta(c), \mathrm{diag}(\boldsymbol{\sigma}_\theta^2(c))\big)$, sampled with the same reparameterization. The ELBO keeps its shape, with the condition added everywhere and the KL now pulling the encoder towards the condition's own prior rather than a fixed one:

$$
\log p_\theta(\mathbf{x} \mid c) \geq \mathbb{E}_{q_\phi(\mathbf{z} \mid \mathbf{x}, c)}\big[\log p_\theta(\mathbf{x} \mid \mathbf{z}, c)\big] - D_{\mathrm{KL}}\big(q_\phi(\mathbf{z} \mid \mathbf{x}, c)\ \|\ p_\theta(\mathbf{z} \mid c)\big)
$$

:::example A motion prior from a conditional VAE
HuMoR (Rempe et al., 2021) learns how people move, so that pose estimation can fill in what a camera does not see. When the legs are hidden, many 3D poses explain the visible image, and smoothness over time alone does not say which movements are plausible.

The model is a conditional VAE over **transitions** between consecutive body states, with the previous state as the condition, $c = \mathbf{x}_{t-1}$:

- during training the encoder $q_\phi(\mathbf{z}_t \mid \mathbf{x}_t, \mathbf{x}_{t-1})$ sees both states, the one before and the one after, and its code describes the transition,
- the learned prior $p_\theta(\mathbf{z}_t \mid \mathbf{x}_{t-1})$ predicts which transitions are likely from the current state alone, as a mean and a diagonal variance,
- the decoder predicts the change in state, $\hat{\mathbf{x}}_t = \mathbf{x}_{t-1} + \Delta_\theta(\mathbf{z}_t, \mathbf{x}_{t-1})$, together with the probability that each foot touches the ground.

It trains on pairs $(\mathbf{x}_{t-1}, \mathbf{x}_t)$ from a large motion-capture collection, with the conditional ELBO above. Generation needs only the prior: from one starting state, sample $\mathbf{z}_t \sim p_\theta(\mathbf{z}_t \mid \mathbf{x}_{t-1})$, decode the next state, feed it back in and repeat. Different samples give different futures from the same start. For pose estimation the prior becomes a regularizer: an optimization fits the observed 2D joints, partial 3D keypoints or depth points, while the prior's likelihood keeps the unobserved body moving plausibly, without forcing every motion to be slow.
:::

**Latent space manipulation.** If the dimensions are disentangled, individual attributes can be changed by modifying individual coordinates: encode a face, alter the dimension controlling "smiling", decode. Whether that works depends entirely on what the code has actually learned.

## Factors of variation and disentanglement

Why should a single dimension correspond to something interpretable like "smiling"? The answer is in the ELBO trade-off. The encoder compresses $\mathbf{x} \in \mathbb{R}^{H \times W \times 3}$ into $\mathbf{z} \in \mathbb{R}^d$ with $d \ll HW$, and the two terms pull on that code in opposite directions. Reconstruction forces it to retain enough to rebuild the image, while the KL pulls it towards the smooth factorized prior. Caught between them, the code cannot afford pixel-level detail, and is pushed towards the few underlying **factors of variation** that actually explain the data.

That connects to a broader hypothesis: real-world data is generated by a small number of independent causes. For faces, a handful of factors such as pose, expression, hair and lighting explain most of the variation. The hope is that each dimension of $\mathbf{z}$ captures one, so moving along a single axis changes one attribute and leaves the rest alone.

A representation with that property is **disentangled**. In an **entangled** one the axes are mixed, so a single coordinate changes several attributes at once, rotation *and* smile. There is a simple test:

1. Fix a point $\mathbf{z}$ corresponding to a specific generated example.
2. Vary one coordinate while holding the others fixed.
3. Decode and see whether exactly one interpretable attribute changes.

Vanilla VAEs do **not** guarantee this. The factorized prior nudges the dimensions towards being uncorrelated, but nothing in the objective forces each axis onto a distinct semantic factor. The toy VAE above is an example: its two dimensions together capture exactly the blob's position, yet each one mixes $x$ and $y$.

## Beta-VAE

**$\beta$-VAE** pushes harder on the KL term to encourage disentanglement:

$$
\mathcal{J}_\beta(\theta,\phi;\mathbf{x}) = \mathbb{E}_{\mathbf{z} \sim q_\phi(\mathbf{z} \mid \mathbf{x})}\big[\log p_\theta(\mathbf{x} \mid \mathbf{z})\big] - \beta\, D_{\mathrm{KL}}\big(q_\phi(\mathbf{z} \mid \mathbf{x})\ \|\ p(\mathbf{z})\big)
$$

with $\beta > 1$ applying stronger regularization. Higher $\beta$ pushes the posterior closer to the factorized prior, which encourages the dimensions to be more independent and so better disentangled.

The trade-off is reconstruction quality, since the model is forced to compress more aggressively. The right $\beta$ depends on the goal: $\beta = 1$, the standard VAE, tends to be best for generation quality, while higher values such as $\beta = 4$ or more suit learning interpretable representations where individual factors are to be manipulated.

The toy data makes the effect measurable. Give the model four latent dimensions for the two true factors, and train it once for each of several values of $\beta$. The KL of each dimension, averaged over the data, says whether that dimension carries information about the input: a dimension with KL near $0$ has a posterior equal to the prior for every input, so the decoder learns to ignore it.

```notebook variational-autoencoders/explore.py
cells: beta_sweep
```

- At $\beta = 0.1$ all four dimensions are in use, and the position is spread over all of them.
- At $\beta = 0.5$ and $\beta = 1$ one dimension is switched off, and three still share the two factors.
- At $\beta = 2$ and $\beta = 4$ exactly two dimensions remain, one per factor. Each correlates almost perfectly with one of $x$ and $y$ (absolute correlation $0.99$ or more) and hardly at all with the other.
- At $\beta = 8$ two dimensions remain, but both mix $x$ and $y$ again: the KL budget is too small to encode the position precisely, and the reconstructions blur.
- At $\beta = 16$ the KL is $0$: the code says nothing about the input, and the decoder outputs the same average image for every code. This is **posterior collapse**.

The right panel is the trade-off in numbers: each increase in $\beta$ buys a smaller KL with a worse reconstruction. Where each model puts the position shows in the same figure as for the toy VAE above, drawn in the two dimensions with the largest KL: the blobs on the grid of positions, encoded, and a grid of codes in those two dimensions, decoded with the other two at $0$. Choose $\beta$ to compare:

```notebook variational-autoencoders/explore.py
cells: beta_explorer
setup: imports, plot_helpers, numpy_decoder, web_assets, web_figures, beta_controls
interactive
```

At $\beta = 2$ and $\beta = 4$ the encoded grid stands straight: the lines of equal $y$ run along one axis and the lines of equal $x$ along the other, so each dimension moves the blob in one direction only. The representation is disentangled. At $\beta = 0.5$ and $\beta = 1$ the grid lies diagonally, as for the two-dimensional VAE above, so each axis mixes $x$ and $y$. At $\beta = 0.1$ it looks folded, because the position is spread over all four dimensions and the figure shows only two. At $\beta = 8$ it turns diagonal again, and at $\beta = 16$ every blob gets the same code, which decodes to the same faint smudge everywhere.

:::note What VAEs give, and what stays open
- **Strengths:** principled likelihood-based training through the ELBO, a structured latent space supporting smooth interpolation and latent arithmetic, and dimensions that can capture interpretable factors of variation.
- **Open issues:** samples are often blurry, because a Gaussian decoder averages over the modes consistent with a code rather than committing to one. Disentanglement is not guaranteed and needs variants such as $\beta$-VAE or stronger priors. And the ELBO is only a lower bound, so an unmeasured gap to the true log-likelihood remains.

Those limitations motivate the other generative families. [[generative-adversarial-networks|Generative adversarial networks]] drop the likelihood entirely for an adversarial objective, trading blurriness for sharper output at the cost of harder training. [[diffusion-models|Diffusion models]] keep the likelihood-based view but replace the single bottleneck with a long chain of denoising steps, currently giving the best sample quality. Extensions of the VAE itself include VQ-VAE with discrete latents, hierarchical VAEs, and normalizing-flow priors.

The VAE also reappears inside diffusion: [[latent-diffusion|latent diffusion models]] use a pretrained VAE purely as the compression step, running the diffusion process in its latent space.
:::
