---
title: Optimizers
type: concept
created: 2026-07-16
updated: 2026-07-18
tags: [optimization, training]
status: draft
sources: ["src:b0a467ca6a"]
---

# Optimizers

[[gradient-descent]] multiplies the current gradient by one fixed learning rate, and [[gradient-descent-convergence]] shows exactly what that costs: the speed is governed by the conditioning of the loss, so plain descent crawls in long narrow valleys, slows near flat or saddle-like regions, and diverges if the learning rate is too large for the steepest direction.

An **optimizer** is the rule that turns a gradient into a parameter update. Modern optimizers keep the basic instruction, reduce the loss, but use gradient history or rescaling so that one noisy or badly scaled derivative does not determine the whole step.

Most of the methods below add one or both of two ingredients. **Momentum** carries an exponentially weighted history of directions. **Preconditioning** rescales the gradient to compensate for uneven curvature: adaptive methods do this coordinate by coordinate, while Muon transforms an entire weight matrix. Adam combines momentum with coordinatewise preconditioning.

## What actually goes wrong

Most optimizer refinements respond to three recurring failures of plain descent. Two limitations appear repeatedly: **one global step size** and **reliance on only the current gradient**.

**Ill-conditioning.** On a quadratic the update decouples along the eigenvectors of the Hessian, and each direction contracts by $1-\eta\lambda_i$ per step. One step size has to serve every direction: to stop the steepest diverging we need $\eta < 2/\lambda_{\max}$, but then the flattest contracts by $1-\eta\lambda_{\min}\approx 1$ and barely moves. Picture a long narrow valley, steep across and nearly flat along its floor. Gradient descent bounces between the steep walls while creeping along the floor, and the worse the condition number $\kappa = \lambda_{\max}/\lambda_{\min}$, the worse the zigzag.

**Flat regions and saddles.** The step is proportional to the gradient, so progress is slow wherever the gradient is small, even when the loss is still high. At an exact **saddle point** the gradient is zero although the point is not a minimum: the surface curves up in some directions and down in others. In practice the larger problem is often a broad neighborhood with weak gradients or small negative curvature. Deterministic descent may leave such a region only slowly; momentum can carry motion through it, while minibatch noise can perturb the iterate away from a nearly stationary direction. Neither mechanism guarantees a fast escape.

![At a saddle the gradient along the escape direction is tiny, so plain gradient descent stalls. The noise in stochastic gradient descent knocks the iterate off the unstable direction and lets it escape.|540](../../../assets/optimizers/saddle-point.png)

**One step size for every parameter.** The same scalar $\eta$ multiplies the gradient of every parameter, yet gradient magnitudes differ enormously across parameters and layers. A rate small enough to stay stable for the largest-gradient parameter is far too small for the rest.

![The learning rate has to be chosen with care: too small crawls, too large oscillates and diverges, and the right value depends on curvature, which differs across parameters.|520](../../../assets/optimizers/learning-rate.png)

## Momentum

### Heavy ball

Momentum gives the iterate inertia, like a heavy ball rolling across the surface rather than a point that restarts from rest at every step. A rolling ball coasts through small bumps and flat stretches instead of stopping, and in a narrow valley its side-to-side motion cancels over successive steps while the steady downhill component keeps building. So it **accelerates the consistent directions and damps the oscillating ones**, which is precisely the zigzag problem stated above.

The **heavy ball method** ([Polyak, 1964](https://doi.org/10.1016/0041-5553(64)90137-5)) adds a fraction of the previous step to the current one:

$$
\boldsymbol{\theta}_{k+1} = \boldsymbol{\theta}_k - \eta\,\nabla L(\boldsymbol{\theta}_k) + \beta\underbrace{(\boldsymbol{\theta}_k - \boldsymbol{\theta}_{k-1})}_{\text{extrapolation}},
\qquad \beta \in (0,1)
$$

Adding those two vectors bends the update away from the pure gradient direction and toward the direction the iterate was already travelling.

![The heavy-ball step is the sum of two vectors: the gradient step and the momentum term carrying over the previous step.|480](../../../assets/optimizers/heavy-ball.png)

To see the effect, suppose the gradient is roughly constant over a stretch of steps. The increments build up geometrically:

$$
\begin{aligned}
\boldsymbol{\theta}_1 - \boldsymbol{\theta}_0 &= -\eta\,\nabla L \\
\boldsymbol{\theta}_2 - \boldsymbol{\theta}_1 &= -\eta(1+\beta)\,\nabla L \\
\boldsymbol{\theta}_3 - \boldsymbol{\theta}_2 &= -\eta(1+\beta+\beta^2)\,\nabla L \\
&\ \ \vdots \\
\lim_{k\to\infty}(\boldsymbol{\theta}_k - \boldsymbol{\theta}_{k-1}) &= -\eta\sum_{i=0}^{\infty}\beta^i\,\nabla L = -\frac{\eta}{1-\beta}\nabla L
\end{aligned}
$$

So under the deliberately idealized assumption of a constant gradient, momentum amplifies the eventual step by $\tfrac{1}{1-\beta}$. At $\beta = 0.9$ the steady-state step is ten times one bare gradient step. That is not free acceleration: curvature, changing gradients, and noise alter the buildup, and $\eta$ and $\beta$ jointly determine stability. A common starting value is $\beta=0.9$, followed by tuning together with the learning rate.

### The velocity form

The same [Polyak heavy-ball method](https://doi.org/10.1016/0041-5553(64)90137-5) is commonly written with an explicit velocity $\mathbf{v}$:

$$
\begin{aligned}
\mathbf{v}_{k+1} &= \beta\,\mathbf{v}_k - \eta\,\nabla L(\boldsymbol{\theta}_k) \\
\boldsymbol{\theta}_{k+1} &= \boldsymbol{\theta}_k + \mathbf{v}_{k+1}
\end{aligned}
$$

This is not a different algorithm. Since $\mathbf{v}_{k+1} = \boldsymbol{\theta}_{k+1}-\boldsymbol{\theta}_k$ is just the step taken at iteration $k$, substituting $\mathbf{v}_k = \boldsymbol{\theta}_k - \boldsymbol{\theta}_{k-1}$ into the first line gives back the heavy-ball update exactly. For constant $\eta$ and $\beta$ the two are identical; the velocity form merely names the running step as a state we carry.

It is the more common form because it makes the key quantity explicit. With $\mathbf{v}_0=0$, unrolling the recursion gives

$$
\mathbf{v}_{k+1} = -\eta\sum_{j=0}^{k}\beta^{k-j}\,\nabla L(\boldsymbol{\theta}_j),
$$

so $\mathbf{v}$ is a negative, exponentially weighted **sum** of past gradients. The magnitudes of its coefficients add to

$$
\eta\sum_{r=0}^{k}\beta^r
=
\eta\frac{1-\beta^{k+1}}{1-\beta},
$$

which approaches $\eta/(1-\beta)$ rather than one. By contrast, a gradient EMA obeys $\mathbf{m}_{k+1}=\beta\mathbf{m}_k+(1-\beta)\nabla L(\boldsymbol{\theta}_k)$, so $\mathbf{v}_{k+1}=-\eta\mathbf{m}_{k+1}/(1-\beta)$. The two contain the same weighted history but use different scaling conventions. This distinction explains why $\beta$ changes both the memory horizon and, in the heavy-ball convention shown here, the update scale.

![On an ill-conditioned bowl the oscillating part of the weighted gradient history cancels while the consistent downhill part adds up, so momentum takes a smoother, faster path than the zigzagging gradient descent.|540](../../../assets/optimizers/momentum-path.png)

### Nesterov acceleration

**Nesterov acceleration** ([Nesterov, 1983](https://www.mathnet.ru/eng/dan46009)) changes one thing: *where* the gradient is measured. Heavy ball reads the gradient at the current point and only then adds the momentum jump, committing to that jump blindly. Nesterov takes the jump first, to a look-ahead point, and reads the gradient there:

$$
\begin{aligned}
\boldsymbol{\theta}'_{k+1} &= \boldsymbol{\theta}_k + \beta(\boldsymbol{\theta}_k - \boldsymbol{\theta}_{k-1}) \\
\boldsymbol{\theta}_{k+1} &= \boldsymbol{\theta}'_{k+1} - \eta\,\nabla L(\boldsymbol{\theta}'_{k+1})
\end{aligned}
$$

Leap-then-look versus look-then-leap. Because the gradient is read at the point momentum is carrying the iterate *toward*, it already reflects what is about to happen: if momentum is about to overshoot the minimum, the gradient at the look-ahead point points back and brakes **one step earlier** than heavy ball would feel it, correcting before the overshoot rather than after.

![Nesterov first follows the momentum jump to the look-ahead point, then takes the gradient step there. Reading the gradient after the jump lets it brake an overshoot before it happens.|480](../../../assets/optimizers/nesterov-lookahead.png)

The look-ahead gradient can correct an impending overshoot earlier, but it is not automatically better for every objective or every parameter setting. Under the assumptions used in the original analysis, Nesterov's scheduled method reaches the accelerated $O(1/k^2)$ objective-gap rate for smooth convex optimization, compared with $O(1/k)$ for ordinary gradient descent; strongly convex objectives admit an accelerated linear rate. The fixed-$\beta$ equations above are the practical look-ahead form, not the complete proof or schedule behind those guarantees.

## Adaptive methods

Momentum still uses one global step size. Adaptive methods give every parameter its own, scaled by the gradients that parameter has seen.

### AdaGrad

**AdaGrad** ([Duchi, Hazan, and Singer, 2011](https://jmlr.org/papers/v12/duchi11a.html)) shrinks each coordinate's step in proportion to how much that coordinate has already been updated. It keeps a running sum of squared partial derivatives and divides the base step by its square root:

$$
\begin{aligned}
\gamma_i^k &= \gamma_i^{k-1} + \big[\partial_iL(\boldsymbol{\theta}^k)\big]^2 \\
\eta_i^k &= \frac{\eta}{\sqrt{\gamma_i^k}+\delta} \\
\theta_i^{k+1} &= \theta_i^k - \eta_i^k\,\partial_iL(\boldsymbol{\theta}^k)
\end{aligned}
$$

with $\delta$ a small constant for numerical stability. The idea is **normalization**: $\gamma_i^k$ measures the total size of the gradients coordinate $i$ has seen, and dividing by $\sqrt{\gamma_i^k}$ cancels that scale, so every coordinate progresses at a comparable rate whether its gradients are naturally large or small. This is the direct cure for the one-step-size-for-everything problem. A useful side effect is that rare features, whose weights update only occasionally and so accumulate little, keep a large step and are not drowned out.

The trade-off is structural: $\gamma_i$ only ever **grows**, so each coordinate's effective step size decreases monotonically. That decay is useful in AdaGrad's convergence analysis and often works well for sparse features. In dense, non-stationary deep-learning problems, however, distant gradients can dominate the accumulator long after they have stopped describing the current landscape, making later updates overly conservative.

### RMSProp

**RMSProp** ([Hinton, Srivastava, and Swersky, 2012, lecture 6e](https://www.cs.toronto.edu/~hinton/coursera/lecture6/lec6.pdf)) fixes that with one change: replace the running sum with an exponential moving average, so old gradients are gradually forgotten. Unlike the other methods here, RMSProp was introduced in these lecture notes rather than a conventional paper.

:::note Exponential moving average
An **exponential moving average** (EMA) of a sequence is the running quantity

$$
m_k = \rho\,m_{k-1} + (1-\rho)\,x_k, \qquad \rho \in [0,1)
$$

Unrolling gives $m_k = (1-\rho)\sum_{j\le k}\rho^{k-j}x_j$, a weighted average whose weights decay geometrically into the past, with an effective window on the order of $\tfrac{1}{1-\rho}$ terms. A plain running sum has **no forgetting**: every past term remains at full weight. For a bounded or roughly stationary sequence, the EMA does not grow merely because more observations arrive and instead tracks the recent scale.
:::

Applying it to the squared gradients:

$$
\gamma_i^k = \rho\,\gamma_i^{k-1} + (1-\rho)\big[\partial_iL(\boldsymbol{\theta}^k)\big]^2,
\qquad
\theta_i^{k+1} = \theta_i^k - \frac{\eta}{\sqrt{\gamma_i^k}+\delta}\,\partial_iL(\boldsymbol{\theta}^k)
$$

with a typical $\rho = 0.9$. The only change from AdaGrad is the $\rho$ in front of $\gamma_i^{k-1}$, turning an unbounded sum into a forgetting average. Now $\gamma_i^k$ estimates the *current* typical squared gradient rather than the all-time total, so the per-parameter step tracks the present scale and stays responsive instead of decaying to zero just because many steps have passed.

:::warning This is not weight decay
Weight decay shrinks the *parameters* toward zero. RMSProp only rescales the *step* using the magnitude of recent gradients. The two are unrelated despite both involving a shrinking quantity, a confusion that returns with AdamW below.
:::

### Adam

**Adam** ([Kingma and Ba, 2014](https://arxiv.org/abs/1412.6980)), Adaptive Moment Estimation, combines a normalized first-moment EMA with an RMSProp-like second-moment EMA. Using $d_i^k$ for the current partial derivative, the complete update is

$$
\begin{aligned}
d_i^k &= \partial_iL(\boldsymbol{\theta}^k) \\
m_i^k &= \beta_1m_i^{k-1} + (1-\beta_1)d_i^k \\
v_i^k &= \beta_2v_i^{k-1} + (1-\beta_2)(d_i^k)^2 \\
\hat m_i^k &= \frac{m_i^k}{1-\beta_1^k},
&\hat v_i^k &= \frac{v_i^k}{1-\beta_2^k} \\
\theta_i^{k+1} &= \theta_i^k - \eta\frac{\hat m_i^k}{\sqrt{\hat v_i^k}+\varepsilon}.
\end{aligned}
$$

The sign of the first moment decides the direction, while the square root of the second moment normalizes each coordinate by its recent gradient scale. After the moments have adapted, multiplying one coordinate's gradients by a constant changes both numerator and denominator by roughly that constant, so their ratio changes little. This approximate scale invariance is useful, but it is not exact: $\varepsilon$, transients, and the chosen decay rates still matter.

A useful heuristic is to read $\hat m_i/\sqrt{\hat v_i}$ as **signed consistency divided by recent scale**, not as a calibrated statistical confidence. When a coordinate's gradients repeatedly point the same way, the numerator remains large relative to the denominator. When their signs fluctuate, the first moment cancels while the squared-gradient moment remains positive, so the update shrinks. Common defaults are $\beta_1=0.9$, $\beta_2=0.999$, $\varepsilon=10^{-8}$, and $\eta=10^{-3}$, but the learning rate and schedule still require tuning.

:::note Bias correction
If a stationary gradient process has mean $\mu$, a zero-initialized EMA has expectation $(1-\beta^k)\mu$ after $k$ steps. Dividing by $1-\beta^k$ removes that known initialization bias; the hatted moments in the update above apply this correction separately to $m$ and $v$. The factors approach one as history accumulates. Because Adam corrects both the numerator and denominator, bias correction should be understood as restoring the moment estimates, not simply as boosting every early update.
:::

![By rescaling each coordinate by its own recent gradient magnitude, RMSProp and Adam take comparable steps in the steep and flat directions and head almost straight to the minimum, where plain gradient descent zigzags.|540](../../../assets/optimizers/adaptive-path.png)

### AdamW

**AdamW** ([Loshchilov and Hutter, 2017](https://arxiv.org/abs/1711.05101)) decouples weight decay from the gradient update. The two things it separates are easy to confuse, so state them plainly:

- **$L_2$ regularization** adds a penalty $\tfrac{\lambda}{2}\lVert\boldsymbol{\theta}\rVert^2$ to the loss. Its gradient is $\lambda\boldsymbol{\theta}$, so it enters the optimizer as an extra term *on the gradient*, and then flows through the moment estimates and the $1/\sqrt{v_i}$ scaling like any other gradient.
- **Weight decay** shrinks each weight directly, $\theta_i \leftarrow \theta_i - \eta\lambda\theta_i$, applied separately from the gradient step.

For plain SGD these are equivalent after matching their coefficients. For Adam they are **not**, and the reason is worth seeing. Folding the penalty into the gradient sends $\lambda\theta_i$ through both moment estimators and the $1/\sqrt{v_i}$ preconditioner, so the effective shrinkage of a coordinate depends on its gradient history. AdamW instead makes the shrinkage an explicit, uniform fraction of the current parameter.

AdamW keeps the adaptive step on the plain gradient and applies the decay directly:

$$
\theta_i^{k+1} = \theta_i^k - \eta\,\frac{\hat m_i^k}{\sqrt{\hat v_i^k}+\varepsilon} - \eta\lambda\,\theta_i^k
$$

so every weight is shrunk by the same fraction $\eta\lambda$ each step regardless of gradient scale. That decoupling is the whole algorithmic difference between Adam and AdamW. It makes the decay strength interpretable independently of Adam's diagonal preconditioner; any generalization improvement remains task- and tuning-dependent.

### Muon

Momentum and Adam treat every weight as an independent scalar. They never use the fact that a layer's weights form a **matrix**, and that the gradient of a weight matrix has structure of its own.

For many neural-network weight matrices, the gradient and its momentum can be highly anisotropic: a few singular directions carry much more magnitude than the rest. This is uneven scaling *inside a single matrix*. An elementwise method sees the entries but not the singular directions of the matrix they form.

**Muon** ([Jordan et al., 2024](https://kellerjordan.github.io/posts/muon/); [scaling paper, 2025](https://arxiv.org/abs/2502.16982)), MomentUm Orthogonalized by Newton-Schulz, attacks this for two-dimensional parameters. It keeps an ordinary momentum buffer of the gradient matrix, but orthogonalizes it before stepping. Writing the reduced SVD of the momentum matrix as $\mathbf{M} = \mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^\top$, the orthogonalized update is

$$
\mathbf{O} = \mathbf{U}\mathbf{V}^\top,
$$

which keeps the left and right singular vectors of $\mathbf{M}$ but replaces each nonzero singular value by one. The result is the polar factor and, in Frobenius norm, a nearest semi-orthogonal matrix. It therefore prevents a few large singular values from dominating the update. Interpreting this as amplifying useful "rare directions" is a motivation for Muon, not a proven explanation of why it works.

An SVD every step would be too expensive, so Muon approximates $\mathbf{U}\mathbf{V}^\top$ with a fixed handful of Newton-Schulz iterations. It first scales the momentum by its Frobenius norm, $\mathbf{X}_0 = \mathbf{M}/\lVert\mathbf{M}\rVert_F$, so the initial singular values lie in $[0,1]$, then iterates the quintic polynomial

$$
\mathbf{X}_{j+1} = a\,\mathbf{X}_j + b\,(\mathbf{X}_j\mathbf{X}_j^\top)\mathbf{X}_j + c\,(\mathbf{X}_j\mathbf{X}_j^\top)^2\mathbf{X}_j
$$

The tuned coefficients $(a,b,c) = (3.4445, -4.7750, 2.0315)$ deliberately trade exact convergence for speed: five iterations rapidly lift small singular values and leave them in a band around one, rather than making every value exactly one. Because the computation uses only matrix multiplications, it maps well to GPUs. The full schematic update is

$$
\mathbf{M}_k = \beta\,\mathbf{M}_{k-1} + \mathbf{G}_k,
\qquad
\mathbf{O}_k = \mathrm{NewtonSchulz}(\mathbf{M}_k),
\qquad
\boldsymbol{\theta}_k = \boldsymbol{\theta}_{k-1} - \eta\,\mathbf{O}_k
$$

The original recommendation applies Muon to two-dimensional hidden-layer weight matrices. Scalar and vector parameters, embeddings, and output heads are trained with AdamW; convolutional kernels can be flattened to matrices. Muon is therefore normally part of a mixed optimizer setup rather than a replacement for AdamW on every parameter.

The 2024 release first drew attention through nanoGPT speedrun results. The 2025 scaling paper added weight decay and shape-aware update rescaling, then reported better compute efficiency than a tuned AdamW baseline while training the Moonlight model family. Those are strong empirical results for the studied workloads, not a guarantee that Muon wins on every architecture, scale, or training stage.

## Choosing one

![The same starting point under four optimizers. Each ingredient, momentum and then adaptivity, makes the path to the minimum more direct.|560](../../../assets/optimizers/comparison.png)

Put them on the same ill-conditioned bowl and the story is legible: gradient descent zigzags, momentum and Nesterov smooth the path, and diagonal adaptive methods reduce the mismatch between steep and flat coordinates. That picture is intuition, not a universal ranking; stochastic objectives, schedules, regularization, and model structure can change the outcome.

There is no single best optimizer. AdamW is a practical general-purpose baseline because it handles every parameter shape and has mature implementations. Muon is a specialized alternative for hidden matrices and should normally be compared against a well-tuned AdamW baseline on the target workload. Whatever the method, the learning-rate schedule, batch size, regularization, and numerical precision can matter as much as the optimizer name.

## Further resources

- [Optimization for Deep Learning (Momentum, RMSProp, AdaGrad, Adam)](https://www.youtube.com/watch?v=NE88eqLngkg)
- [Who's Adam and What's He Optimizing? A Deep Dive into Optimizers](https://www.youtube.com/watch?v=MD2fYip6QsQ)
- [The Algorithm that Helps Machines Learn (AdamW)](https://www.youtube.com/watch?v=1_nujVNUsto)
- [This Simple Optimizer Is Revolutionizing How We Train AI (Muon)](https://www.youtube.com/watch?v=bO5nvE289ec)
