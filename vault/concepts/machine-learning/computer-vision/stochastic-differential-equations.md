---
title: Stochastic Differential Equations
type: concept
created: 2026-08-29
updated: 2026-08-29
tags: [generative, diffusion, probability, math, theory]
status: draft
sources: ["src:99d4a91e45"]
---

# Stochastic Differential Equations

[[diffusion-models|Diffusion models]] can be formulated as learning to reverse a noising process by predicting the noise added at each step. There is an alternative and more elegant perspective, formalized in [Score-Based Generative Modeling through Stochastic Differential Equations](https://arxiv.org/abs/2011.13456) by Song et al., which connects them to physics and statistical mechanics and shows that they are learning the **score function** of the data distribution at different noise levels.

This view pays off three times over. It reveals that predicting noise and predicting the score are the same task in different parameterizations. It connects diffusion to **Langevin dynamics**, a well-studied sampling method from statistical physics that follows gradients of the log density. And it unifies discrete-time models like DDPM with continuous-time **stochastic differential equations**, giving a more general framework.

This page builds the machinery: stochastic differential equations and Brownian motion, how to simulate them, and Langevin dynamics. [[score-matching]] then uses it to learn the score from data and to reverse the process.

:::note On confidence
The author's own caveat on this material is worth keeping: this is not written from a background in physics or mathematics, so some details may be imprecise. The aim is to convey the main ideas rather than to be rigorous.
:::

![The score-based framework end to end: a forward SDE carrying data into noise, and a reverse SDE guided by the score function carrying noise back into data.|800](../../../assets/stochastic-differential-equations/sde-overview.png)

:::note Sources used
| Type | Author | Resource |
|------|--------|----------|
| Paper | Song et al. | [Score-Based Generative Modeling through Stochastic Differential Equations](https://arxiv.org/abs/2011.13456) |
| Paper | Aapo Hyvärinen | [Estimation of Non-Normalized Statistical Models by Score Matching](https://jmlr.org/papers/v6/hyvarinen05a.html) |
| Article | Yang Song | [Generative Modeling by Estimating Gradients of the Data Distribution](https://yang-song.net/blog/2021/score/) |
| Video | Outlier | [Diffusion Models From Scratch - Score-Based Generative Models Explained](https://youtu.be/B4oHJpEJBAA) |
| Video | Deepia | [Score-based Diffusion Models - Generative AI Animated](https://youtu.be/lUljxdkolK8) |
| Video | Julia Turc | [The physics behind diffusion models](https://youtu.be/R0uMcXsfo2o) |
:::

Throughout this page a capital $X_t$ denotes a random variable, following the convention of the SDE literature, while a lowercase $x$ denotes a deterministic position.

## Ito SDEs and Brownian motion

It helps to think of images as particles in a high-dimensional space, with diffusion as a stochastic process moving them around. Start with a single particle. Its motion is described by an **ordinary differential equation** in which the change in position is set by a function $f(x,t)$, the **drift function**, taking the current position and time and returning the change:

$$
dx = f(x,t)\,dt \equiv \frac{dx}{dt} = f(x,t)
$$

This is **deterministic**: the particle is acted on by clear forces such as gravity or wind pushing it in a definite direction. For a particle $x \in \mathbb{R}^d$ the drift returns a $d$-dimensional vector giving direction and speed, and is called the **drift field**.

In reality particles are also pushed around by random forces, collisions and thermal fluctuation. Modelling that needs a **stochastic differential equation**:

$$
dX = f(X,t)\,dt + g(t)\,dW_t
$$

The capital $X$ marks the position as a random variable. The drift $f(X,t)$ is still the deterministic part, and the new term $g(t)\,dW_t$ adds randomness. Here $W_t$ is **Brownian motion**, also called a Wiener process, the mathematical model of random continuous movement, and $g(t)$ is the **diffusion coefficient** setting how much noise enters at each instant.

![One-dimensional sample paths of an SDE spreading out over time, the deterministic drift setting the trend and the noise scattering the individual trajectories around it.|600](../../../assets/stochastic-differential-equations/sde-paths.png)

![A single particle undergoing Brownian motion in the plane, its path jittering continuously in random directions.|400](../../../assets/stochastic-differential-equations/brownian-motion.gif)

### From walks to integrals

To see what Brownian motion is, first look at the discrete ODE. It defines a sequence of positions $x(0), x(1), \dots, x(T)$, a **$T$-long deterministic walk**, where each position follows from the previous one plus a deterministic change:

$$
x(t+1) = x(t) + f(x(t), t)
$$

Allowing variable step sizes, partition the interval $[t_0, T]$ with steps $\Delta t_i = t_{i+1} - t_i$:

$$
t_0 < t_1 < \dots < t_n = T
$$

A **$T$-long, $n$-step deterministic walk** is then the recurrence

$$
x(t_{i+1}) = x(t_i) + f(x(t_i), t_i)\,\Delta t_i
$$

and after $n$ steps

$$
x(T) = x(t_0) + \sum_{i=0}^{n-1} f(x(t_i), t_i)\,\Delta t_i
$$

That sum is exactly a [[riemann-integral|Riemann sum]] approximating the time integral of the drift along the trajectory. Refining the partition, $n \to \infty$ with $\max_i \Delta t_i \to 0$, it converges to

$$
x(T) = x(t_0) + \int_{t_0}^{T} f(x(t),t)\,dt
$$

or in differential form, $dx = f(x,t)\,dt$.

Now add randomness. Instead of a deterministic walk, define a **$T$-long random walk**, a sequence $(W(0), W(1), \dots, W(T))$ where each step is random rather than determined. Take the increment to be standard Gaussian noise:

$$
W(t) - W(t-1) \sim \mathcal{N}(\mathbf{0}, \mathbf{I})
$$

so at each step the position changes by a random Gaussian vector. Crucially the increments are **independent**: the change at each step does not depend on the changes before it.

Generalizing to non-equidistant steps with $\Delta t_i = t_i - t_{i-1}$:

$$
W(t_i) - W(t_{i-1}) \sim \mathcal{N}(\mathbf{0}, \Delta t_i\,\mathbf{I})
$$

The covariance is now scaled by the step size, so larger steps produce larger expected displacements, which is what intuition demands. Evaluating the walk after $n$ steps:

$$
W(T) = W(t_0) + \sum_{i=1}^{n}\big(W(t_i) - W(t_{i-1})\big)
$$

Refining the partition further and further, this converges to a continuous-time process, **Brownian motion**.

Formally, a $d$-dimensional Brownian motion $(W(t))_{t \in [t_0,T]}$ is a continuous-time stochastic process with:

- **Initial condition:** $W(t_0) = 0$ almost surely.
- **Independent increments:** for $t_0 < s < t$, the increment $W(t) - W(s)$ is independent of the past $(W(u))_{u \leq s}$.
- **Gaussian increments:** for $t_0 \leq s < t$, the increment is normal with mean zero and covariance proportional to elapsed time,

$$
W(t) - W(s) \sim \mathcal{N}\big(\mathbf{0}, (t-s)\mathbf{I}\big)
$$

- **Continuous paths:** with probability one, $t \mapsto W(t)$ is continuous, so the trajectory has no jumps.

Intuitively Brownian motion is the **continuous-time limit of a Gaussian random walk**, a particle wiggling endlessly in random directions.

Given a partition, the **Riemann-Ito sum** is

$$
\sum_{i=1}^{n} g(t_{i-1})\big(W(t_i) - W(t_{i-1})\big)
$$

with each increment distributed as $\mathcal{N}(\mathbf{0}, \Delta t_i\,\mathbf{I})$. It accumulates random Gaussian kicks, weighted by $g$. Refining the partition, it converges to the **Ito integral**

$$
\int_{t_0}^{T} g(t)\,dW(t)
$$

written in differential form as

$$
dW(t) \sim \mathcal{N}(\mathbf{0}, dt\,\mathbf{I})
$$

Informally, the infinitesimal increment of Brownian motion is a tiny Gaussian kick whose variance is proportional to $dt$, and the Ito integral accumulates all of them weighted by $g(t)$.

Combining deterministic drift with the Brownian part gives the **Ito SDE** seen above, now with the understanding that the second term adds Gaussian noise at each instant:

$$
dX = f(X,t)\,dt + g(t)\,dW_t
$$

More generally $g$ could depend on state as well as time, but for diffusion models it depends on time alone.

## The Euler-Maruyama method

Having an SDE, we need to **simulate** it. Given a starting point and an interval $[0,T]$, we want the trajectory the SDE describes.

As with ODEs, SDEs usually cannot be solved analytically, so we discretize: approximate the continuous-time process by evaluating it at finitely many time points. The standard tool is the **Euler-Maruyama method**, the stochastic extension of Euler's method.

Start with Euler's method for the ODE $\frac{dx}{dt} = f(x,t)$ with $x(0) = x_0$. Discretize $[0,T]$ into $n$ equal steps of size $\Delta t = \frac{T}{n}$ and integrate both sides between consecutive points:

$$
x(t_{i+1}) - x(t_i) = \int_{t_i}^{t_{i+1}} f(x(t),t)\,dt
$$

Euler's method approximates that integral by a Riemann sum, taking $f$ at the left endpoint:

$$
\int_{t_i}^{t_{i+1}} f(x(t),t)\,dt \approx f(x(t_i),t_i)\,\Delta t
$$

which gives the discrete update, writing $x_i := x(t_i)$:

$$
x_{i+1} = x_i + f(x_i,t_i)\,\Delta t
$$

so each step adds the deterministic change scaled by the step size. Iterating from $x_0$,

$$
x_n = x_0 + \sum_{i=0}^{n-1} f(x_i,t_i)\,\Delta t
$$

and as $\Delta t \to 0$ with $T = n\Delta t$ fixed, this converges to the true solution.

The same idea extends to SDEs. In integral form:

$$
X_T = X_0 + \int_0^T f(X_t,t)\,dt + \int_0^T g(t)\,dW_t
$$

The deterministic integral is approximated by a Riemann sum as before. The stochastic one is approximated by a Riemann-Ito sum using Brownian increments, recalling that

$$
\Delta W_i := W_{t_i} - W_{t_{i-1}} \sim \mathcal{N}(\mathbf{0}, \Delta t\,\mathbf{I})
$$

Any Gaussian with mean zero and covariance $\Delta t\,\mathbf{I}$ can be rescaled to a standard normal by dividing by its standard deviation $\sqrt{\Delta t}$, so equivalently

$$
\Delta W_i = \sqrt{\Delta t}\,\boldsymbol{\epsilon}_i \qquad \boldsymbol{\epsilon}_i \sim \mathcal{N}(\mathbf{0},\mathbf{I})
$$

Putting the pieces together, the **Euler-Maruyama approximation** is

$$
X_{i+1} = X_i + f(X_i,t_i)\,\Delta t + g(t_i)\sqrt{\Delta t}\,\boldsymbol{\epsilon}_i
\qquad \boldsymbol{\epsilon}_i \sim \mathcal{N}(\mathbf{0},\mathbf{I})
$$

So it is one **deterministic Euler step** plus one **stochastic Gaussian kick**, and as $\Delta t \to 0$ the discrete process converges to the SDE solution.

The update depends only on the **current state** and a fresh Gaussian draw, so the discretized process is a [[markov-chains|Markov chain]]:

$$
\mathbb{P}(X_{i+1} \mid X_i, X_{i-1}, \dots, X_0) = \mathbb{P}(X_{i+1} \mid X_i)
$$

and the conditional distribution given the current state is Gaussian, with $g(t_i)$ setting the covariance:

$$
X_{i+1} \mid X_i \sim \mathcal{N}\big(X_i + f(X_i,t_i)\Delta t,\ g(t_i)^2\Delta t\,\mathbf{I}\big)
$$

which is exactly the kind of Gaussian noising step the [[diffusion-models#forward-diffusion-process|forward diffusion process]] uses.

## Langevin dynamics

For diffusion models, where images are particles, we want an SDE matching the forward process that carries data into Gaussian noise. That is easy, and gives the variance exploding and [[score-matching#variance-preserving-sde-and-ddpm|variance preserving]] SDEs.

The interesting question is the reverse: how to define an SDE that **denoises**, so that starting from Gaussian noise we recover data. In other words, an SDE whose particles converge to a target distribution $P^*(X)$, here the data distribution.

That problem has been studied in statistical physics under the name **Langevin dynamics**. The insight is that the drift can be chosen so that the process converges to whatever distribution we want. The **Langevin SDE** is

$$
dX_t = \frac{1}{2}\nabla_X \log P^*(X_t)\,dt + dW_t
$$

where $P^*$ is the probability density of the target. Run it long enough and the distribution of $X_t$ converges to $P^*$ whatever the starting distribution was, a state also called **equilibrium**.

The drift is half the gradient of the log density. The diffusion term is plain Brownian motion, which prevents the particle from simply collapsing into the nearest mode and lets it explore the whole distribution.

That gradient is the **score function**:

$$
s^*(X) = \nabla_X \log P^*(X)
$$

It points in the direction of increasing probability density. Evaluated at a point, it gives a vector field saying which way to move to make the sample more likely, much as the gradient of a scalar function points uphill in [[gradient-descent|optimization]]. That is precisely what denoising needs: move particles towards regions of higher density.

![A vector field over a mixture of two Gaussians, every arrow pointing towards the nearer mode, with the arrows longest where the density changes fastest.|400](../../../assets/stochastic-differential-equations/score-function.gif)

### Deriving it from the Fokker-Planck equation

The Langevin SDE can be derived from the **Fokker-Planck equation**, which describes how the density of a stochastic process evolves. For a density $q(X,t)$:

$$
\frac{\partial q(X,t)}{\partial t} = -\nabla_X \cdot \left(f(X,t)q(X,t) - \frac{1}{2}g(t)^2\nabla_X q(X,t)\right) = -\nabla_X \cdot J(X,t)
$$

where $J$ is the **probability current** or flux, so called because it describes the flow of probability mass through the space. The change in density at a point is set by the net flow of probability into or out of it, from both drift and diffusion.

The operator $\nabla_X \cdot$ is the **divergence**, which is not the gradient used above:

- $\nabla_X f(X)$ for a scalar $f: \mathbb{R}^d \to \mathbb{R}$ gives a vector pointing uphill.
- $\nabla_X \cdot v(X)$ for a vector field $v: \mathbb{R}^d \to \mathbb{R}^d$ gives a scalar measuring the net outflow from an infinitesimal neighbourhood, so the local rate at which probability mass accumulates or drains. The analogy is conservation of mass in fluid dynamics, where water cannot appear or vanish, or flow conservation at a node in a graph.

For a vector field the divergence is the sum of the partial derivatives of its components:

$$
\nabla_X \cdot J(X,t) = \sum_{i=1}^{d}\frac{\partial J_i(X,t)}{\partial x_i}
$$

Now choose the drift so that the process converges to $P^*$ at equilibrium. At equilibrium the density stops changing:

$$
\frac{\partial q(X,t)}{\partial t} = 0 \qquad \text{for all } X, t
$$

so probability mass is neither created nor destroyed anywhere, and as $t \to \infty$ we have $q(X,t) = P^*(X)$. Substituting into Fokker-Planck:

$$
\begin{align*}
0 &= -\nabla_X \cdot J(X,t) \\
&= -\nabla_X \cdot \left(f(X,t)q(X,t) - \frac{1}{2}g(t)^2\nabla_X q(X,t)\right) \\
&= -\nabla_X \cdot \left(f(X,t)P^*(X) - \frac{1}{2}g(t)^2\nabla_X P^*(X)\right)
\end{align*}
$$

A sufficient condition is that the flux vanishes pointwise, which can be solved for the drift:

$$
\begin{align*}
f(X,t)P^*(X) - \frac{1}{2}g(t)^2\nabla_X P^*(X) &= 0 \\
f(X,t) &= \frac{1}{2}\frac{g(t)^2\nabla_X P^*(X)}{P^*(X)} \\
f(X,t) &= \frac{1}{2}g(t)^2\nabla_X \log P^*(X)
\end{align*}
$$

where the last step uses $\nabla \log P^* = \frac{\nabla P^*}{P^*}$. Setting $g(t) = 1$ for simplicity gives the Langevin SDE:

$$
dX_t = \frac{1}{2}\nabla_X \log P^*(X_t)\,dt + dW_t
$$

### The unadjusted Langevin algorithm

To use this we discretize with Euler-Maruyama, giving the **unadjusted Langevin algorithm (ULA)**. Partitioning $[0,T]$ into equal steps of size $\Delta t$:

$$
\begin{align*}
X_{i+1} &= X_i + \frac{1}{2}\nabla_X \log P^*(X_i)\,\Delta t + \sqrt{\Delta t}\,\boldsymbol{\epsilon}_i \\
&= X_i + \frac{\Delta t}{2}\nabla_X \log P^*(X_i) + \sqrt{\Delta t}\,\boldsymbol{\epsilon}_i
\qquad \boldsymbol{\epsilon}_i \sim \mathcal{N}(\mathbf{0},\mathbf{I})
\end{align*}
$$

Read as a Markov chain, each step moves the current position uphill along the score, scaled by the step size, and then adds Gaussian noise so the chain can explore rather than settle:

$$
X_{i+1} \mid X_i \sim \mathcal{N}\left(X_i + \frac{\Delta t}{2}\nabla_X \log P^*(X_i),\ \Delta t\,\mathbf{I}\right)
$$

Reparameterizing the step size as $\Delta t = 2\alpha$ gives the usual form:

$$
X_{i+1} = X_i + \alpha\nabla_X \log P^*(X_i) + \sqrt{2\alpha}\,\boldsymbol{\epsilon}_i
\qquad \boldsymbol{\epsilon}_i \sim \mathcal{N}(\mathbf{0},\mathbf{I})
$$

This says that knowing the score is enough to sample from a distribution, without ever knowing its normalizing constant. What remains is learning the score from data, which is what [[score-matching]] does.
