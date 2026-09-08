---
title: Wasserstein GAN
type: concept
created: 2026-08-29
updated: 2026-08-29
tags: [generative, training, optimization, theory]
status: draft
sources: ["src:a57317c40c"]
---

# Wasserstein GAN

[[generative-adversarial-networks|Standard GANs]] work, and training is unstable, mode collapse is common, and the loss curve says almost nothing about progress. It is tempting to blame the architecture. The deeper culprit is the **divergence** being minimized, the Jensen-Shannon divergence itself.

## Why Jensen-Shannon fails on disjoint supports

A minimal example exposes the flaw. Let $Z \sim U[0,1]$ and take two distributions supported on parallel vertical segments in the plane,

$$
p = \text{distribution of }(0, Z), \qquad p_\theta = \text{distribution of }(\theta, Z)
$$

so $p$ sits on the line $x = 0$ and $p_\theta$ on $x = \theta$. For any $\theta \neq 0$ the supports are **disjoint**.

![Two vertical lines of sampled points, one at zero and one at theta, with no overlap between them.](../../../assets/wasserstein-gan/parallel-lines.png)

Their mixture $m = \frac12(p + p_\theta)$ equals $\frac12 p$ on the support of $p$ and $\frac12 p_\theta$ on the support of $p_\theta$, so each KL term is

$$
D_{\mathrm{KL}}(p \| m) = \int p(\mathbf{x})\ln\frac{p(\mathbf{x})}{\frac12 p(\mathbf{x})}d\mathbf{x} = \ln 2, \qquad D_{\mathrm{KL}}(p_\theta \| m) = \ln 2
$$

and therefore

$$
\mathrm{JS}(p \| p_\theta) = \frac12\ln 2 + \frac12\ln 2 = \ln 2 \qquad \text{for every } \theta \neq 0
$$

The Jensen-Shannon divergence is **constant** in $\theta$. It jumps from $0$ at $\theta = 0$ to its maximum the instant the lines separate, and stays there. Its gradient is zero almost everywhere, so gradient descent on the generator gets no signal about which direction closes the gap.

This is not a quirk of the example. Whenever model and data live on low-dimensional manifolds that barely overlap, which is the generic situation in high dimensions, Jensen-Shannon saturates and the generator's gradient vanishes.

## The Wasserstein distance

The fix is a divergence that knows **how far apart** the distributions are, not merely whether they overlap. The **Wasserstein distance**, also called the earth-mover distance, does exactly that.

Picture $p$ as a pile of earth and $p_\theta$ as a hole to fill. A **transport plan** $\gamma(\mathbf{x},\mathbf{y})$ says how much mass to move from each point of $p$ to each point of $p_\theta$, and the Wasserstein distance is the cost of the cheapest plan:

$$
W(p, p_\theta) = \inf_{\gamma \in \Pi(p,p_\theta)}\mathbb{E}_{(\mathbf{x},\mathbf{y}) \sim \gamma}\lVert\mathbf{x}-\mathbf{y}\rVert
$$

where $\Pi(p,p_\theta)$ is the set of joint distributions with marginals $p$ and $p_\theta$. The marginal constraint is what makes $\gamma$ a valid plan: all the mass of $p$ must move, and it must end up distributed as $p_\theta$. The distance is the minimum average distance travelled.

On the parallel lines the cheapest plan slides each point straight across, a horizontal distance $|\theta|$:

$$
W(p, p_\theta) = |\theta|
$$

![A sub-optimal plan moving mass along crossing diagonal paths, beside the optimal plan sliding every point straight across at horizontal cost theta.](../../../assets/wasserstein-gan/transport-plans.png)

Side by side, the difference is the whole motivation. Jensen-Shannon is a flat step with no usable slope. Wasserstein is the smooth V-shape $|\theta|$, whose gradient points straight at the optimum from anywhere. **Wasserstein gives a loss landscape that gradient descent can actually work on, even when the supports are disjoint.**

![The Jensen-Shannon divergence flat at log two for every non-zero theta, beside the Wasserstein distance forming a V whose slope always points back to the optimum.](../../../assets/wasserstein-gan/js-vs-wasserstein.png)

:::note Why Wasserstein is a usable loss
**Theorem (Arjovsky et al., 2017).** If the generator $G_\theta$ is continuous in $\theta$, then $W(p, p_\theta)$ is continuous in $\theta$. If $G_\theta$ is locally Lipschitz, which any ordinary feedforward network is, then $W(p,p_\theta)$ is continuous everywhere and **differentiable almost everywhere**, so gradients exist to optimize it.

The Wasserstein distance is also **weaker** than Jensen-Shannon, in the sense that convergence in JS implies convergence in $W$ but not the reverse. A weaker topology makes it easier for $p_\theta$ to converge to $p$.
:::

## Kantorovich-Rubinstein duality

The infimum over transport plans is intractable, searching a huge space of joint distributions. **Kantorovich-Rubinstein duality** rewrites the same quantity as a maximization over functions:

$$
W(p, p_\theta) = \sup_{\lVert f\rVert_L \leq 1}\ \mathbb{E}_{\mathbf{x} \sim p}[f(\mathbf{x})] - \mathbb{E}_{\mathbf{x} \sim p_\theta}[f(\mathbf{x})]
$$

Here $\lVert f\rVert_L \leq 1$ means $f$ is **1-Lipschitz**, $|f(\mathbf{x}) - f(\mathbf{y})| \leq \lVert\mathbf{x}-\mathbf{y}\rVert$ for all inputs.

Instead of searching for a transport plan we search for a **potential function** that is large on real data and small on generated data, constrained not to change too fast. The harder it is to find an $f$ achieving a big gap, the closer the two distributions are. Without the Lipschitz constraint the supremum would be infinite whenever the supports differ at all, since $f$ could be scaled up without limit; the constraint is what turns the gap into a distance.

:::proof Sketch of Kantorovich-Rubinstein duality
The primal is a linear program in the plan $\gamma$:

$$
W(p,p_\theta) = \inf_{\gamma \geq 0}\int\gamma(\mathbf{x},\mathbf{y})\lVert\mathbf{x}-\mathbf{y}\rVert\,d\mathbf{x}\,d\mathbf{y}
\quad\text{s.t.}\quad
\int\gamma\,d\mathbf{y} = p(\mathbf{x}),\ \int\gamma\,d\mathbf{x} = p_\theta(\mathbf{y})
$$

Introduce Lagrange multipliers $f(\mathbf{x})$ and $g(\mathbf{y})$ for the two marginal constraints:

$$
\inf_{\gamma \geq 0}\sup_{f,g}\int\gamma\lVert\mathbf{x}-\mathbf{y}\rVert\,d\mathbf{x}\,d\mathbf{y} + \int f(\mathbf{x})\Big(p(\mathbf{x}) - \int\gamma\,d\mathbf{y}\Big)d\mathbf{x} + \int g(\mathbf{y})\Big(p_\theta(\mathbf{y}) - \int\gamma\,d\mathbf{x}\Big)d\mathbf{y}
$$

Grouping the $\gamma$ terms and swapping the infimum and supremum by strong duality:

$$
\sup_{f,g}\ \mathbb{E}_{\mathbf{x} \sim p}[f(\mathbf{x})] + \mathbb{E}_{\mathbf{y} \sim p_\theta}[g(\mathbf{y})] + \inf_{\gamma \geq 0}\int\big[\lVert\mathbf{x}-\mathbf{y}\rVert - f(\mathbf{x}) - g(\mathbf{y})\big]\gamma\,d\mathbf{x}\,d\mathbf{y}
$$

The inner infimum over $\gamma \geq 0$ is $0$ if the bracket is non-negative everywhere and $-\infty$ otherwise, so keeping the objective finite turns it into the constraint $f(\mathbf{x}) + g(\mathbf{y}) \leq \lVert\mathbf{x}-\mathbf{y}\rVert$. Setting $\mathbf{x} = \mathbf{y}$ forces $g(\mathbf{x}) \leq -f(\mathbf{x})$, and the optimum takes $g = -f$. The constraint then reads $f(\mathbf{x}) - f(\mathbf{y}) \leq \lVert\mathbf{x}-\mathbf{y}\rVert$, which is exactly 1-Lipschitz, and substituting $g = -f$ recovers the dual.
:::

The dual function replaces the discriminator, and the change of name to **critic** marks a change of role. A GAN discriminator is a classifier ending in a sigmoid, outputting a probability and answering "is this real?". A WGAN critic has no sigmoid, outputs an unbounded real-valued score estimating the dual objective, and answers "how much more real-looking is this?". The generator is trained to push its samples towards higher critic scores, which by duality is precisely the direction lowering the Wasserstein distance.

## Enforcing the Lipschitz constraint

The dual is valid only when $f$ is 1-Lipschitz, so the critic has to be constrained. Two approaches.

**Weight clipping**, the original WGAN of 2017. After every critic update, clamp each weight into a box:

$$
w \leftarrow \mathrm{clip}(w, -c, c) \qquad (c = 0.01)
$$

If all weights live in a bounded box the network is $K$-Lipschitz for some $K$. This is crude, and the authors themselves called it "a clearly terrible way to enforce a Lipschitz constraint". Too large a $c$ leaves the constraint loose and training slow, too small a $c$ makes the gradients vanish.

**Gradient penalty**, WGAN-GP by Gulrajani et al., 2017. A 1-Lipschitz function has gradient norm at most one everywhere, so instead of clipping, add a soft penalty pushing the critic's gradient norm towards one:

$$
L = \mathbb{E}_p[f(\mathbf{x})] - \mathbb{E}_{p_\theta}[f(\mathbf{x})] + \lambda\,\mathbb{E}_{\hat{\mathbf{x}} \sim P_{\hat{\mathbf{x}}}}\left[\big(\lVert\nabla_{\hat{\mathbf{x}}}f(\hat{\mathbf{x}})\rVert_2 - 1\big)^2\right]
$$

The penalty is evaluated at points sampled along the straight lines between real and generated samples, where the constraint matters most. This is the standard modern choice.

## Why this fixes GAN training

The Wasserstein formulation **inverts** the central paradox of standard GANs. In a vanilla GAN a too-good discriminator saturates, its gradient flattens, and the generator stops learning, so training becomes a delicate act of keeping the discriminator deliberately weak. In a WGAN, because $W$ is differentiable almost everywhere, the **better** the critic the **more reliable** the gradient it hands the generator.

So we want the critic well trained, running roughly five critic steps per generator step to keep it near optimal, optimized with RMSProp rather than Adam, whose momentum interacts badly with the rapidly shifting adversarial objective. The balancing act is gone.

Three concrete benefits follow, each tied to a result above.

1. **No vanishing gradients.** A Lipschitz-constrained critic cannot saturate, so its gradient stays informative everywhere, unlike a classifier flattening to $0$ or $1$.
2. **Informative loss.** A near-optimal critic's value estimates the Wasserstein distance, so the loss curve correlates with sample quality. The vanilla GAN loss does not.
3. **Less mode collapse.** Under Jensen-Shannon, dropping a mode is a local minimum: the missing mode costs nothing, because there is no overlap to reward. Under Wasserstein a dropped mode shows up as transport cost, and the critic exposes that gap as a gradient pushing the generator outward to cover it.

![A generator with one component pinned to the left mode and one free to move. Under Jensen-Shannon an empty valley forms a barrier the generator cannot descend, while under Wasserstein the loss decreases monotonically towards the missing mode.](../../../assets/wasserstein-gan/mode-collapse.png)

## Where GANs stand

Today [[diffusion-models|diffusion models]] dominate sample quality and training stability, and they have largely taken over high-end image generation. GANs have not vanished. They remain valuable wherever fast single-step sampling matters, since a GAN produces an image in one forward pass while diffusion needs many.

The two families have also converged. Adversarial objectives now appear inside diffusion-distillation and consistency-style models, used to make diffusion sampling fast. The lesson is not that GANs lost, but that the field absorbed their ideas.
