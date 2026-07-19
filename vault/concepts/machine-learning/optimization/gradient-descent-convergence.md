---
title: Gradient descent convergence
type: concept
created: 2026-07-16
updated: 2026-07-16
tags: [optimization, training, math, theory]
status: draft
sources: ["src:bfa6742977"]
---

# Gradient descent convergence

[[gradient-descent]] says to step against the gradient. It does not say whether the walk arrives anywhere, how fast, or what governs the speed. Those questions have sharp answers, and the answers turn out to be the reason [[optimizers]] exist: nearly every practical optimizer is a response to the single obstacle this page identifies.

The obstacle has a name, the **condition number**, and it is worth watching for as the argument builds.

## The local quadratic model

For a general non-convex loss there is little to say globally. Near a minimum there is a great deal to say, and that is the part that decides the last stretch of training.

Any smooth loss looks like a quadratic bowl close to a minimum $\boldsymbol{\theta}^*$, for the same reason any smooth one-dimensional function looks like a parabola near its bottom. A second-order Taylor expansion says it precisely:

$$
L(\boldsymbol{\theta}) \approx L(\boldsymbol{\theta}^*) + \nabla L(\boldsymbol{\theta}^*)^\top(\boldsymbol{\theta}-\boldsymbol{\theta}^*) + \tfrac12(\boldsymbol{\theta}-\boldsymbol{\theta}^*)^\top\mathbf{H}\,(\boldsymbol{\theta}-\boldsymbol{\theta}^*)
$$

The gradient vanishes at a minimum, so the linear term drops out and what is left is the quadratic term, built from the **Hessian** $\mathbf{H} = \nabla^2L(\boldsymbol{\theta}^*)$, the matrix of second derivatives measuring curvature. Understanding gradient descent on a quadratic therefore tells us how it behaves near *any* minimum, so study

$$
L(\boldsymbol{\theta}) = \tfrac12\boldsymbol{\theta}^\top\mathbf{H}\boldsymbol{\theta} - \mathbf{b}^\top\boldsymbol{\theta}, \qquad \mathbf{H} \succ 0
$$

where $\mathbf{H}$ is the symmetric positive definite curvature matrix and $\mathbf{b}$ a linear tilt. The gradient is $\nabla L(\boldsymbol{\theta}) = \mathbf{H}\boldsymbol{\theta} - \mathbf{b}$, zero at $\boldsymbol{\theta}^* = \mathbf{H}^{-1}\mathbf{b}$.

:::example A concrete 2D quadratic
Take $\mathbf{H} = \begin{bmatrix} 10 & 0 \\ 0 & 1\end{bmatrix}$ and $\mathbf{b} = \mathbf{0}$, so $L(\boldsymbol{\theta}) = 5\theta_1^2 + \tfrac12\theta_2^2$ and $\nabla L = (10\theta_1,\ \theta_2)$.

The contours are ellipses, ten times steeper along $\theta_1$ than along $\theta_2$. The two diagonal entries of $\mathbf{H}$ are exactly the curvatures along the two axes. A non-zero $\mathbf{b}$, say $(10, 2)$, would only slide the minimum to $\boldsymbol{\theta}^* = \mathbf{H}^{-1}\mathbf{b} = (1,2)$ without changing the shape.

That factor of ten between the steep and flat directions is the whole problem, as the next two sections show.
:::

## Decoupling the coordinates

The quadratic still mixes coordinates through the off-diagonal entries of $\mathbf{H}$, which geometrically means the elliptical contours sit tilted with respect to the parameter axes. The fix is to stop using the parameter axes and use the bowl's own axes: the eigenvectors of $\mathbf{H}$, with the eigenvalues giving the curvature along each.

Since $\mathbf{H}$ is symmetric, the spectral theorem diagonalizes it as $\mathbf{H} = \mathbf{U}\boldsymbol{\Lambda}\mathbf{U}^\top$ with $\mathbf{U}^\top\mathbf{U} = \mathbf{I}$ and $\boldsymbol{\Lambda} = \mathrm{diag}(\lambda_1,\dots,\lambda_d)$. Change to rotated coordinates $\boldsymbol{\nu} = \mathbf{U}^\top\boldsymbol{\theta}$ and write $\mathbf{q} = \mathbf{U}^\top\mathbf{b}$. Substituting and using $\mathbf{U}^\top\mathbf{H}\mathbf{U} = \boldsymbol{\Lambda}$,

$$
L(\mathbf{U}\boldsymbol{\nu})
= \tfrac12\boldsymbol{\nu}^\top\boldsymbol{\Lambda}\boldsymbol{\nu} - \mathbf{q}^\top\boldsymbol{\nu}
= \sum_{i=1}^{d}\left(\frac{\lambda_i}{2}\nu_i^2 - q_i\nu_i\right)
$$

The cross terms are gone, because $\boldsymbol{\Lambda}$ is diagonal. The loss has separated into a sum of independent one-dimensional parabolas, one per eigenvalue. And because gradient descent is rotation-equivariant, in these coordinates each $\nu_i$ evolves entirely on its own, driven only by its own curvature $\lambda_i$.

That is what makes the quadratic tractable: the behaviour of the whole algorithm in $d$ dimensions is just the behaviour of $d$ decoupled scalar problems.

## Step size and conditioning

So take a single coordinate, $L_i(\nu_i) = \tfrac{\lambda_i}{2}\nu_i^2 - q_i\nu_i$, with minimum at $\nu_i^* = q_i/\lambda_i$. Measure progress by how far the current value sits above the minimum,

$$
\tilde{L}_i(\nu_i) = L_i(\nu_i) - L_i(\nu_i^*) = \frac{1}{2\lambda_i}\left(\lambda_i\nu_i - q_i\right)^2 \ \ge\ 0 .
$$

A gradient step on this coordinate is $\nu_i^+ = \nu_i - \eta(\lambda_i\nu_i - q_i)$. Substituting and factoring shows something clean: each step multiplies the shifted loss by a constant.

$$
\tilde{L}_i(\nu_i^+)
= \frac{1}{2\lambda_i}\Big((1-\lambda_i\eta)(\lambda_i\nu_i - q_i)\Big)^2
= (1-\lambda_i\eta)^2\,\tilde{L}_i(\nu_i)
$$

That factor $(1-\lambda_i\eta)^2$ is the **contraction rate**. The coordinate makes progress only when it is below one, that is when $|1-\lambda_i\eta| < 1$, which means

$$
0 < \eta < \frac{2}{\lambda_i}.
$$

Here is the problem in one line. **That has to hold for every coordinate at once, but the coordinates have different curvatures.** To stop the steepest direction diverging we need $\eta < 2/\lambda_{\max}$; but then the flattest direction contracts by $1 - \eta\lambda_{\min} \approx 1$ and barely moves at all. One global step size cannot suit both.

The best compromise balances the two worst coordinates. Minimizing the worst contraction $\max_i(1-\eta\lambda_i)^2$ over $\eta$ gives

$$
\eta^* = \frac{2}{\lambda_{\max}+\lambda_{\min}},
\qquad
\rho = \left(\frac{\lambda_{\max}-\lambda_{\min}}{\lambda_{\max}+\lambda_{\min}}\right)^2 = \left(\frac{\kappa-1}{\kappa+1}\right)^2,
\qquad
\kappa \coloneqq \frac{\lambda_{\max}}{\lambda_{\min}}
$$

where $\rho$ is the rate of the slowest coordinate. The quantity $\kappa$ is the **condition number** of $\mathbf{H}$: the ratio of largest to smallest eigenvalue, equivalently of the steepest to the flattest curvature of the bowl. It is the payoff of the whole analysis, a single number that sets the speed.

- $\kappa = 1$: the bowl is perfectly round, $\rho = 0$, and gradient descent lands on the minimum in **one step**, because one step size is exactly right for every direction at once.
- $\kappa \gg 1$: the bowl is a long narrow valley, $\rho \to 1$, and convergence crawls. The iterate overshoots across the steep direction and inches along the flat one, zigzagging across the valley instead of running down its floor.

![Gradient descent zigzagging across the steep walls of an elliptical valley. The step size is capped by the steep direction, so progress along the flat floor is slow.|520](../../../assets/gradient-descent-convergence/condition-number-zigzag.png)

Ill-conditioning is the central obstacle, and it is exactly what [[optimizers]] are built to work around: they reshape the effective geometry so that a large $\kappa$ hurts less.

## Smoothness

The quadratic analysis assumed an exact second-order model. For a general loss we need a condition that keeps the gradient informative across a whole neighbourhood, so a step of fixed size cannot overshoot into territory where the gradient it was based on is meaningless.

:::note Lipschitz continuity
A function $f$ is **$\beta$-Lipschitz continuous** if it never changes faster than a fixed rate $\beta$:

$$
\lVert f(\mathbf{x}) - f(\mathbf{y})\rVert \le \beta\,\lVert\mathbf{x}-\mathbf{y}\rVert \qquad \forall\,\mathbf{x},\mathbf{y}
$$

In one dimension this bounds the slope everywhere by $\beta$. Geometrically, from any point on the graph the function must stay inside a cone of slopes $\pm L$, so it cannot jump or kink arbitrarily sharply. The smaller $\beta$, the more slowly the function may vary.

![Left, a beta-Lipschitz function stays within the cone of slopes plus or minus beta at every point. Right, a function whose slope is unbounded is not Lipschitz.|500](../../../assets/gradient-descent-convergence/lipschitz-continuity.png)
:::

A loss is **$\beta$-smooth** when its *gradient* is $\beta$-Lipschitz:

$$
\lVert\nabla L(\boldsymbol{\theta}) - \nabla L(\boldsymbol{\theta}')\rVert \le \beta\,\lVert\boldsymbol{\theta}-\boldsymbol{\theta}'\rVert
$$

Note what is being bounded. Not the loss, the *gradient*: the slope is not allowed to change too fast. For a twice-differentiable loss this is the same as capping the Hessian, $\nabla^2L(\boldsymbol{\theta}) \preceq \beta\mathbf{I}$, so $\beta$ bounds the largest curvature anywhere on the surface. Because $L$ limits how fast the gradient can change, a step based on the current gradient stays trustworthy for a distance of order $1/\beta$, which is why $\eta = 1/\beta$ turns out to be the safe choice.

Geometrically, $\beta$-smoothness means the loss never curves upward faster than a parabola of curvature $\beta$: from any point the graph stays below its own tangent plane with such a parabola added on top. Writing that out gives the **descent lemma**, a ceiling on the loss after a step:

$$
L(\boldsymbol{\theta}') - L(\boldsymbol{\theta}) \le \langle\nabla L(\boldsymbol{\theta}),\ \boldsymbol{\theta}'-\boldsymbol{\theta}\rangle + \frac{\beta}{2}\lVert\boldsymbol{\theta}'-\boldsymbol{\theta}\rVert^2
$$

Put the gradient step $\boldsymbol{\theta}' = \boldsymbol{\theta} - \eta\nabla L(\boldsymbol{\theta})$ into it and this becomes

$$
L(\boldsymbol{\theta}') - L(\boldsymbol{\theta}) \le -\eta\left(1 - \frac{\beta\eta}{2}\right)\lVert\nabla L(\boldsymbol{\theta})\rVert^2 .
$$

The right side is negative as long as $\eta < 2/\beta$, and $\eta = 1/\beta$ maximizes the guaranteed drop, giving

$$
L(\boldsymbol{\theta}') - L(\boldsymbol{\theta}) \le -\frac{1}{2\beta}\lVert\nabla L(\boldsymbol{\theta})\rVert^2 .
$$

Every step lowers the loss by at least an amount proportional to the squared gradient norm, so the loss decreases monotonically. Both results below are built on this one inequality. They differ only in what extra assumption they add to turn "a guaranteed small step" into "a guarantee about where we end up".

### Reaching a critical point

What does repeatedly decreasing the loss buy? On a non-convex landscape we cannot promise the global minimum, but we can promise a **critical point**, somewhere the gradient is nearly zero. Call $\boldsymbol{\theta}$ an $\varepsilon$-critical point if $\lVert\nabla L(\boldsymbol{\theta})\rVert \le \varepsilon$.

The reason one must turn up is a pure accounting argument: each step removes loss in proportion to its squared gradient, the total removed can never exceed the initial gap above the minimum, so the gradients cannot all stay large forever.

:::proof Gradient descent finds an epsilon-critical point in O(1/epsilon^2) steps
Sum the descent lemma over the first $k$ steps. With $C \coloneqq L(\boldsymbol{\theta}_0) - L^* \ge 0$, and using $L(\boldsymbol{\theta}_k) \ge L^*$,

$$
-C \le L(\boldsymbol{\theta}_k) - L(\boldsymbol{\theta}_0) \le -\frac{1}{2\beta}\sum_{r=0}^{k-1}\lVert\nabla L(\boldsymbol{\theta}_r)\rVert^2
$$

Rearranging bounds the average squared gradient norm,

$$
\frac{1}{k}\sum_{r=0}^{k-1}\lVert\nabla L(\boldsymbol{\theta}_r)\rVert^2 \le \frac{2\beta C}{k},
$$

and the smallest term is no larger than the average, so for at least one iterate,

$$
\lVert\nabla L(\boldsymbol{\theta}')\rVert^2 \le \frac{2\beta C}{k} \le \varepsilon^2
\quad\Longleftrightarrow\quad
k \ge \frac{2\beta C}{\varepsilon^2}.
$$
:::

So smoothness alone reaches an $\varepsilon$-critical point in $O(\varepsilon^{-2})$ steps. The catch is that a critical point is only somewhere the gradient is small. It need not be a minimum, it could be a saddle, and the bound says nothing at all about how good the loss is there. To promise the minimum *value* we need something connecting the gradient back to the suboptimality.

## The Polyak-Lojasiewicz condition

:::note Polyak-Lojasiewicz condition
A differentiable $L$ obeys the **PL condition** with parameter $\mu > 0$ if

$$
\tfrac12\lVert\nabla L(\boldsymbol{\theta})\rVert^2 \ge \mu\left(L(\boldsymbol{\theta}) - L^*\right) \qquad \forall\,\boldsymbol{\theta}
$$

In words: the gradient is not allowed to go flat while we are still far above the minimum. Wherever the loss is large the gradient must be large too, so a method that follows the gradient cannot stall above the minimum.
:::

That is exactly the missing link. Smoothness drove the gradient small; PL turns a small gradient into a small suboptimality, so a near-critical point is now guaranteed near-optimal too. It upgrades $O(\varepsilon^{-2})$ into geometric convergence to the actual minimum value.

:::proof beta-smooth and mu-PL gives geometric convergence
Gradient descent with $\eta = 1/\beta$ satisfies

$$
L(\boldsymbol{\theta}_k) - L^* \le \left(1-\frac{\mu}{L}\right)^k\left(L(\boldsymbol{\theta}_0) - L^*\right)
$$

The proof just combines the two ingredients already in hand. The descent lemma at $\eta = 1/\beta$ gives

$$
L(\boldsymbol{\theta}_{k+1}) - L(\boldsymbol{\theta}_k) \le -\frac{1}{2\beta}\lVert\nabla L(\boldsymbol{\theta}_k)\rVert^2,
$$

and PL rewrites that gradient norm as suboptimality,

$$
-\lVert\nabla L(\boldsymbol{\theta}_k)\rVert^2 \le -2\mu\left(L(\boldsymbol{\theta}_k)-L^*\right).
$$

Combining and subtracting $L^*$ from both sides gives a one-step contraction,

$$
L(\boldsymbol{\theta}_{k+1}) - L^* \le \left(1-\frac{\mu}{L}\right)\left(L(\boldsymbol{\theta}_k)-L^*\right),
$$

and induction finishes it.
:::

The contraction factor $1-\mu/\beta$ lies in $[0,1)$ since $\mu \le \beta$, so every step removes a fixed *fraction* of the remaining gap and the suboptimality shrinks exponentially. Notice $\mu/\beta$ reappearing: it is $1/\kappa$, the condition number again, now controlling how fast the gap closes.

![The curve 4x^2 satisfies the PL condition, its gradient growing in step with the suboptimality. The curve x^4 does not, its gradient vanishing too quickly near the minimum.|500](../../../assets/gradient-descent-convergence/pl-condition.png)

For an illustration, $f(x) = 4x^2$ satisfies PL with $\mu = 8$, while $f(x) = x^4$ fails it at $x = 0$: its gradient flattens out faster than the suboptimality does near the minimum, so progress stalls exactly where we need it not to.

## Strong convexity

A well-known way to guarantee PL is strong convexity.

:::note Strong convexity
A differentiable $L$ is **$\mu$-strongly convex** if

$$
L(\boldsymbol{\theta}') \ge L(\boldsymbol{\theta}) + \langle\nabla L(\boldsymbol{\theta}),\ \boldsymbol{\theta}'-\boldsymbol{\theta}\rangle + \frac{\mu}{2}\lVert\boldsymbol{\theta}'-\boldsymbol{\theta}\rVert^2 \qquad \forall\,\boldsymbol{\theta}',\boldsymbol{\theta}
$$

This is the first-order convexity condition with a quadratic cushion of curvature $\mu$ added underneath, so the function sits above not merely its tangent but a parabola resting on that tangent. Setting $\mu = 0$ recovers ordinary convexity. For a twice-differentiable $L$, strong convexity and smoothness together sandwich the Hessian:

$$
0 \prec \mu\mathbf{I} \preceq \nabla^2L(\boldsymbol{\theta}) \preceq \beta\mathbf{I} \qquad \forall\,\boldsymbol{\theta}
$$
:::

![Strong convexity means a parabola of curvature mu can be slid under the graph at every point, touching tangentially. The function lies above each such parabola, not merely above each tangent line.|500](../../../assets/gradient-descent-convergence/strong-convexity.png)

Strong convexity is the exact mirror of smoothness. Smoothness slides a parabola of curvature $\beta$ over the graph as a ceiling; strong convexity slides one of curvature $\mu$ under it as a floor. Together they trap the loss between two parabolas at every point, and their ratio is $\kappa = \beta/\mu$: the same condition number that set the speed on the quadratic, now measuring the room between the tightest floor and the loosest ceiling.

:::proof Strong convexity implies PL with the same mu
Minimize both sides of the strong convexity inequality over $\boldsymbol{\theta}'$. The left side minimized is $L^* - L(\boldsymbol{\theta})$. The right side is a quadratic in $\boldsymbol{\theta}'$, minimized at $\boldsymbol{\theta}' = \boldsymbol{\theta} - \tfrac{1}{\mu}\nabla L(\boldsymbol{\theta})$:

$$
L^* - L(\boldsymbol{\theta})
\ \ge\
\min_{\boldsymbol{\theta}'}\left\{\langle\nabla L(\boldsymbol{\theta}),\ \boldsymbol{\theta}'-\boldsymbol{\theta}\rangle + \frac{\mu}{2}\lVert\boldsymbol{\theta}'-\boldsymbol{\theta}\rVert^2\right\}
= -\frac{1}{2\mu}\lVert\nabla L(\boldsymbol{\theta})\rVert^2
$$

Rearranging is exactly the PL condition.
:::

So every strongly convex function is PL, and gradient descent converges geometrically on it. PL is strictly weaker: it does not even require convexity, which is what makes it the more useful tool for analysing deep networks.

## What this means for deep networks

None of these conditions hold globally for a real network. Its loss is non-convex, and in high dimensions the critical points it is littered with are mostly saddle points and plateaus rather than bad local minima. Plain gradient descent crawls near a saddle, since the gradient there is small even though the point is not a minimum; the noise in [[gradient-descent#stochastic-gradient-descent|stochastic gradient descent]] is what knocks the iterate off the unstable directions and lets it escape.

What the theory gives is a local picture. Smoothness and PL or strong convexity typically hold over a region around a good minimum, which is enough to guarantee fast local convergence once descent gets close, while saying nothing about how good that minimum is.

The recurring obstacle throughout, on the quadratic and beyond, is the conditioning $\kappa = \beta/\mu$: the spread between steepest and flattest curvature. The closer to one, the faster. [[optimizers]] takes precisely this as its starting point.
