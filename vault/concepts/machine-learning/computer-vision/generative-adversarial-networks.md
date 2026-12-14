---
title: Generative Adversarial Networks
type: concept
created: 2026-08-29
updated: 2026-12-13
tags: [generative, training, probability, theory]
status: draft
sources: ["src:a57317c40c", "src:f8de44d159", "src:e0f71f0222"]
---

# Generative Adversarial Networks

A **generative model** learns from samples drawn from an unknown data distribution $p(\mathbf{x})$ and tries to reproduce it with a model distribution $p_\theta(\mathbf{x})$ that new samples can be drawn from. The aim is for $p_\theta$ to be indistinguishable from $p$, so that generated samples look like real data.

![A real photograph of a face beside a synthetic one, with no visible cue distinguishing them.|480](../../../assets/generative-adversarial-networks/real-vs-fake.jpg)

The standard way to fit such a model is **maximum likelihood**, choosing $\theta$ to make the observed data as probable as possible, $\arg\max_\theta \log p_\theta(\mathbf{x})$. Most generative models follow it. Autoregressive models factor the likelihood with the chain rule, normalizing flows compute it exactly through invertible maps, and latent-variable models such as the [[variational-autoencoders|variational autoencoder]] and [[diffusion-models|diffusion models]] optimize a tractable lower bound, the ELBO.

It works, and it forces compromises. The likelihood has to stay tractable, which constrains the structure of the model, and the bound-based approaches optimize a surrogate rather than the likelihood itself.

**Generative adversarial networks**, introduced by Goodfellow et al. in 2014, drop the likelihood entirely. Instead of asking how probable the data is under the model, a GAN sets up a game between two competing networks and lets the competition drive $p_\theta$ towards $p$.

## The adversarial game

The setup is a contest between a **counterfeiter** and a **detective**. The counterfeiter produces fakes and tries to pass them off as real, the detective tries to tell them apart. As the detective sharpens, the counterfeiter is forced to produce more convincing fakes, and the two improve until the fakes cannot be told from the real thing. Both players are neural networks:

- The counterfeiter is the **generator** $G_\theta: \mathbb{R}^k \to \mathbb{R}^D$, mapping a noise vector $\mathbf{z} \sim p(\mathbf{z})$, typically $\mathcal{N}(\mathbf{0},\mathbf{I})$, to a sample $\mathbf{x} = G_\theta(\mathbf{z})$. It is an ordinary network, a stack of linear layers with non-linear activations, or transposed convolutions for images. Passing the fixed noise distribution through it induces the model distribution $p_\theta$.
- The detective is the **discriminator** $D_\phi: \mathbb{R}^D \to [0,1]$, a binary classifier ending in a sigmoid, outputting the probability that its input is real rather than generated.

![The GAN game. Noise z from p(z) goes through the generator G_θ to become a sample G_θ(z). The discriminator D_φ sees both kinds of input, real samples x from p(x) and generated ones, and outputs the probability that its input is real. The generator never sees real data: its only training signal is the gradient of the discriminator's verdict, passed back through D_φ.|760](../../../assets/generative-adversarial-networks/gan-architecture.webp)

### Generation as classification

To turn the contest into an objective, frame it as **binary classification**. Imagine a dataset built by flipping a fair coin per example: heads draws a real sample from $p$, tails a generated one from $p_\theta$. Let $Y \in \{0,1\}$ record the source, $Y = 1$ for real. The joint distribution of an example and its label is the mixture

$$
p(\mathbf{x}, Y; \theta) = \underbrace{\frac{Y}{2}p(\mathbf{x})}_{\text{real},\ Y=1} + \underbrace{\frac{1-Y}{2}p_\theta(\mathbf{x})}_{\text{generated},\ Y=0}
$$

where the halves are the coin probabilities. The discriminator is a classifier on this dataset, scored with the **classification log-likelihood**:

$$
\ell(\theta,\phi) = \mathbb{E}_{(\mathbf{x},Y) \sim p(\mathbf{x},Y;\theta)}\big[Y\ln D_\phi(\mathbf{x}) + (1-Y)\ln(1 - D_\phi(\mathbf{x}))\big]
$$

Taking the expectation over the coin flip splits this into a real term and a generated term, each weighted by a half:

$$
\ell(\theta,\phi) = \frac{1}{2}\mathbb{E}_{\mathbf{x} \sim p}\big[\ln D_\phi(\mathbf{x})\big] + \frac{1}{2}\mathbb{E}_{\mathbf{x} \sim p_\theta}\big[\ln(1 - D_\phi(\mathbf{x}))\big]
$$

The first term rewards the discriminator for assigning high probability to real data, and does not involve $\theta$ at all. The second is the only one the generator can influence. The discriminator wants the whole quantity **high**, meaning it is classifying well, and the generator wants it **low**, meaning its samples are being called real. Putting both wishes together gives a single **minimax** objective, in which the generator minimizes exactly what the discriminator maximizes:

$$
\underbrace{\min_\theta}_{\text{generator}}\ \underbrace{\max_\phi}_{\text{discriminator}}\ \ell(\theta,\phi)
$$

The inner maximization sharpens the discriminator against the current generator, the worst case for it, and the outer minimization improves the generator against that sharpened opponent. The two are **adversaries** optimizing one shared objective in opposite directions, which is where the name comes from.

This is a two-player game, and its solution is a **Nash equilibrium**: a pair at which neither player can improve by changing only its own parameters. At the ideal equilibrium the generator has matched the data, $p_\theta = p$, and the discriminator is reduced to guessing, $D_\phi = \frac12$ for every input, because the two are genuinely indistinguishable.

Many presentations, including the original paper, write the same game as a **value function** without the halves and with the generator made explicit:

$$
\min_G \max_D V(D, G), \qquad V(D,G) = \mathbb{E}_{\mathbf{x} \sim p}\big[\log D(\mathbf{x})\big] + \mathbb{E}_{\mathbf{z} \sim p(\mathbf{z})}\big[\log(1 - D(G(\mathbf{z})))\big]
$$

The second expectation is the same as one over $\mathbf{x} \sim p_\theta$, because $p_\theta$ is by definition the distribution of $G(\mathbf{z})$, so averaging a function of $G(\mathbf{z})$ over $\mathbf{z}$ is averaging it over generated samples. Dropping the halves doubles the objective and moves no optimum. "Value" is the game-theory word for what a player can guarantee itself, the same sense in which reinforcement learning's [[value-functions|value functions]] measure the return an agent can expect.

## The optimal discriminator

Is this game actually pushing $p_\theta$ towards $p$ in a principled way, or is it a heuristic? The answer comes from the **inner maximization**: for a fixed generator, what is the best possible discriminator, and what does the generator then face?

The generator is held fixed because that is what the inner $\max_\phi$ means: it is evaluated for each value of $\theta$ separately, and asks how good the best response to *this* generator is. With $\theta$ fixed, $p_\theta$ is just a fixed distribution, the generated half of the dataset. For a fixed generator the discriminator has an ordinary probabilistic classification problem: given $\mathbf{x}$, report how likely it is to be real. The best any classifier can do is output the **true probability**, the class posterior $P\{Y = 1 \mid \mathbf{x}\}$, since the classification log-likelihood is a proper score maximized only by the true probabilities.

:::proof The optimal discriminator is the class posterior
Write the objective as a single integral, abbreviating $a = \frac12 p(\mathbf{x})$ and $b = \frac12 p_\theta(\mathbf{x})$:

$$
\ell(\theta,\phi) = \int\left[\tfrac12 p(\mathbf{x})\ln D_\phi(\mathbf{x}) + \tfrac12 p_\theta(\mathbf{x})\ln(1-D_\phi(\mathbf{x}))\right]d\mathbf{x}
$$

The value of $D_\phi$ at one point does not affect the integrand anywhere else, so the bracket $a\ln D + b\ln(1-D)$ can be maximized over $D \in (0,1)$ separately at each $\mathbf{x}$. Setting the derivative to zero:

$$
\frac{a}{D} - \frac{b}{1-D} = 0 \implies a(1-D) = bD \implies D = \frac{a}{a+b} = \frac{p(\mathbf{x})}{p(\mathbf{x}) + p_\theta(\mathbf{x})}
$$

This stationary point is the maximum, because the bracket is **concave** in $D$: its second derivative

$$
\frac{d^2}{dD^2}\big(a\ln D + b\ln(1-D)\big) = -\frac{a}{D^2} - \frac{b}{(1-D)^2} < 0
$$

is negative everywhere on $(0,1)$, since $a$ and $b$ are densities and so non-negative, and not both zero where data or samples exist. A concave function has a single peak, so setting the derivative to zero finds it.
:::

This is exactly what Bayes' rule gives for the posterior probability that a sample is real. With equal priors and class-conditional densities $p(\mathbf{x} \mid Y=1) = p(\mathbf{x})$ and $p(\mathbf{x} \mid Y=0) = p_\theta(\mathbf{x})$:

$$
D^*(\mathbf{x}) = P\{Y=1 \mid \mathbf{x}\} = \frac{p(\mathbf{x}) \cdot \frac12}{p(\mathbf{x})\cdot\frac12 + p_\theta(\mathbf{x})\cdot\frac12} = \frac{p(\mathbf{x})}{p(\mathbf{x}) + p_\theta(\mathbf{x})}
$$

the **Bayes-optimal classifier**, and it reads sensibly. Where real data is much more likely than generated data, $D^*$ is near $1$. Where the generator already matches the data, $D^* \approx \frac12$ and the classifier is guessing.

There is a catch, and it defines GANs in practice. The optimal discriminator is written in terms of the true density $p$, which is exactly what we do not have, so it cannot be computed in closed form. That is why the discriminator is a learned network and why the game carries the inner maximization: optimizing over a family of networks is the tractable way of chasing $D^*$. It is never reached exactly, but imagining it at the optimum reveals what the generator is really driven towards.

## What the generator ends up minimizing

Suppose the discriminator has reached $D^*$. What is the generator minimizing? The answer is a **divergence**, a number measuring how different two distributions are, and two are relevant.

The [[kullback-leibler-divergence|Kullback-Leibler divergence]] is

$$
D_{\mathrm{KL}}(p \| q) = \int p(\mathbf{x})\ln\frac{p(\mathbf{x})}{q(\mathbf{x})}d\mathbf{x} = \mathbb{E}_p[\ln p(\mathbf{X}) - \ln q(\mathbf{X})] \geq 0
$$

It is **not symmetric**, since the log-ratio is averaged under the first argument alone, and the two directions punish different mistakes. $D_{\mathrm{KL}}(p\|q)$ is large wherever $p$ has mass and $q$ does not, punishing a model that fails to cover part of the data, while $D_{\mathrm{KL}}(q\|p)$ punishes a model putting mass where there is no data. It is also **unbounded**, becoming infinite the moment $q$ assigns zero probability somewhere $p$ does not. That is exactly the disjoint-support situation of high-dimensional data, and it makes a one-directional KL a poor score for indistinguishability, where a symmetric finite number is wanted that does not depend on which distribution is named first.

The **Jensen-Shannon divergence** fixes both. Rather than comparing $p$ and $q$ directly, it compares each to their average $m = \frac12(p+q)$ and averages the two directions:

$$
\mathrm{JS}(p \| q) = \frac{1}{2}D_{\mathrm{KL}}(p \| m) + \frac{1}{2}D_{\mathrm{KL}}(q \| m)
$$

Because the mixture is never zero where either is positive, each term stays finite, so JS is **bounded**, $0 \leq \mathrm{JS} \leq \ln 2$. Because the construction treats both the same way it is **symmetric**, and it is zero exactly when $p = q$.

Now substitute the optimal discriminator, along with $1 - D^*(\mathbf{x}) = \frac{p_\theta(\mathbf{x})}{p(\mathbf{x})+p_\theta(\mathbf{x})}$, into the objective:

$$
\ell(\theta) = \frac{1}{2}\int p(\mathbf{x})\ln\frac{p(\mathbf{x})}{p(\mathbf{x})+p_\theta(\mathbf{x})}d\mathbf{x} + \frac{1}{2}\int p_\theta(\mathbf{x})\ln\frac{p_\theta(\mathbf{x})}{p(\mathbf{x})+p_\theta(\mathbf{x})}d\mathbf{x}
$$

Each denominator is $p + p_\theta = 2m$. Pulling the factor of two out of each logarithm, $\ln\frac{a}{2m} = \ln\frac{a}{m} - \ln 2$, turns each integral into a KL divergence to the mixture and leaves a constant behind:

$$
\ell(\theta) = \frac{1}{2}\underbrace{\int p\ln\frac{p}{m}d\mathbf{x}}_{D_{\mathrm{KL}}(p\|m)} + \frac{1}{2}\underbrace{\int p_\theta\ln\frac{p_\theta}{m}d\mathbf{x}}_{D_{\mathrm{KL}}(p_\theta\|m)} - \ln 2 = \mathrm{JS}(p \| p_\theta) - \ln 2
$$

So against the optimal discriminator the generator minimizes the **Jensen-Shannon divergence**, the additive constant not moving the minimizer. The best it can do is reach $p_\theta = p$, where $\mathrm{JS} = 0$ and the objective hits its global optimum $\ell = -\ln 2$, exactly where the discriminator collapses to $\frac12$.

In the value-function form without the halves, everything doubles: the generator faces $C(G) = V(D^*, G) = 2\,\mathrm{JS}(p \| p_\theta) - \log 4$, with minimum $-\log 4$ at $p_\theta = p$. The constant is not a shortfall. It is the value of the game at a perfect generator, the log-score of a discriminator that answers $\frac12$ for every input, $\log\frac12 + \log\frac12 = -\log 4$.

That is the theoretical payoff. The adversarial game is not an arbitrary heuristic but a way of driving down a real, symmetric divergence between model and data, a different criterion from the maximum likelihood we started from.

:::example A discriminator as a learned prior
The adversarial idea is useful beyond generating images: a discriminator can teach a network what plausible outputs look like, from data that was never paired with its inputs. Human mesh recovery (HMR, Kanazawa et al., 2018) regresses a 3D body from a single photo. The body is described by a **parametric body model** such as SMPL, which deforms a template mesh with a few pose and shape parameters.

Images with 3D ground truth are scarce, so the regressor is trained mainly to make its body's projected joints match 2D keypoints annotated in the image. That alone is underdetermined: many bodies project onto the same keypoints, including impossible ones with bent-back knees. HMR adds a discriminator trained on a large motion-capture collection of real SMPL parameters. It learns to tell real body configurations from the regressor's outputs, and the regressor is trained to fool it. Neither dataset needs to match the other: the images have no 3D bodies and the mocap bodies have no images. The discriminator turns the unpaired 3D data into a prior over plausible bodies.
:::

## Training difficulties

The minimax formulation is elegant and notoriously hard to optimize. Three failure modes matter.

### Mode collapse

The first is not special to GANs. Any generative model can suffer **mode collapse**, capturing only some of the modes of the data distribution and ignoring the rest, trading diversity for a narrow slice it reproduces well.

In a GAN it shows up as the generator mapping many different noise vectors to the same few outputs, in the extreme producing nearly the same image whatever noise it gets. The adversarial objective permits this because a handful of very realistic outputs is enough to fool the discriminator: nothing in the objective directly rewards diversity, so a generator that has found one convincing image has little pressure to find the others.

This is the **mode-seeking** end of a spectrum. A mode-seeking model locks onto a subset of the modes and reproduces them sharply. A **mode-covering** model spreads mass across all of them, at the cost of also placing probability in the low-density gaps between, which means generating data that should not exist. GANs tend to be mode-seeking, which is why they produce sharp but not always diverse samples, in contrast to likelihood-trained models, which lean mode-covering and produce blurrier averages.

Mode collapse is the hardest of the three to cure. Architectural and training tricks help, but the most principled remedy is to change the divergence being minimized, which is the motivation for the [[wasserstein-gan|Wasserstein GAN]].

![A two-mode target distribution with a mode-seeking fit capturing one mode sharply and dropping the other, beside a mode-covering fit reaching both but placing mass in the empty valley between them.](../../../assets/generative-adversarial-networks/mode-seeking-covering.png)

### Vanishing gradients

Of the two terms in $\ell$, only the second involves the generator, so its entire job is to minimize

$$
\theta \xrightarrow{\ \min\ } \int \ln(1 - D_\phi(\mathbf{x}))\,p_\theta(\mathbf{x})\,d\mathbf{x}
$$

the expected log-probability the discriminator assigns to "generated" on the generator's own samples. The generator wants its samples called real, pushing $D_\phi \to 1$, which sends $\ln(1-D_\phi) \to -\infty$.

The trouble comes at the start of training. The generator is poor, its samples are easy to spot, and the discriminator quickly becomes almost perfect, driving $D_\phi \to 0$ on generated samples. That imbalance is the problem: near $D_\phi = 0$ the term $\ln(1-D_\phi)$ is flat, so its gradient nearly vanishes exactly when the generator most needs a signal.

The standard fix is a **non-saturating objective**. Instead of minimizing $\ln(1-D_\phi)$, the generator maximizes $\ln D_\phi$:

$$
\theta \xrightarrow{\ \max\ } \int \ln D_\phi(\mathbf{x})\,p_\theta(\mathbf{x})\,d\mathbf{x}
$$

which shares the same fixed point but gives a strong gradient precisely when $D_\phi$ is small. This is what is used in practice. It no longer minimizes the Jensen-Shannon divergence exactly, and it trains far more stably.

### Oscillation and non-convergence

Minimizing a loss by [[gradient-descent|gradient descent]] reliably decreases it. A minimax saddle point carries no such guarantee. The natural scheme alternates a descent step in $\theta$ with an ascent step in $\phi$:

$$
\theta_{t+1} = \theta_t - \eta\nabla_\theta \ell(\theta_t,\phi_t), \qquad
\phi_{t+1} = \begin{cases}\phi_t + \eta\nabla_\phi \ell(\theta_{t+1},\phi_t) & \text{(asynchronous)} \\ \phi_t + \eta\nabla_\phi \ell(\theta_t,\phi_t) & \text{(synchronous)}\end{cases}
$$

and these naive alternating updates often **fail to converge or diverge**, circling the solution rather than settling into it. The order matters because each player chases a moving target: the original algorithm alternates, taking $k$ discriminator steps (with $k = 1$ in its experiments) and then one generator step, so the generator always moves against a recently updated discriminator.

A standard stabilizer is the **extragradient method** (Korpelevich, 1977), which takes a tentative lookahead step and then uses the gradient at that lookahead point to make the real update from the original point:

$$
\textbf{Lookahead:} \quad \theta_{t+1} = \theta_t - \eta\nabla_\theta \ell(\theta_t,\phi_t), \qquad \phi_{t+1} = \phi_t + \eta\nabla_\phi \ell(\theta_t,\phi_t)
$$

$$
\textbf{Update:} \quad \theta_{t+2} = \theta_t - \eta\nabla_\theta \ell(\theta_{t+1},\phi_{t+1}), \qquad \phi_{t+2} = \phi_t + \eta\nabla_\phi \ell(\theta_{t+1},\phi_{t+1})
$$

The midpoint gradients estimate a better direction and damp the cycling. This lookahead-then-correct pattern is closely related to [[optimizers|momentum]], in particular Nesterov's accelerated gradient, which likewise evaluates the gradient at an extrapolated point. Here the extrapolation lets each player anticipate the opponent's response.
