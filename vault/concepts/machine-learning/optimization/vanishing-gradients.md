---
title: Vanishing and exploding gradients
type: concept
created: 2026-07-16
updated: 2026-07-19
tags: [optimization, training, architecture]
status: mature
sources: ["src:e513b3b742"]
---

# Vanishing and exploding gradients

[[backpropagation]] moves an output error toward earlier activations by repeated vector-Jacobian products. If $\boldsymbol{\delta}_k = \partial L/\partial \mathbf{h}_k$ is the error signal at layer $k$, then

$$
\boldsymbol{\delta}_k
=
\mathbf{J}_{k+1}^{\top}\mathbf{J}_{k+2}^{\top}\cdots\mathbf{J}_{L}^{\top}
\boldsymbol{\delta}_L,
\qquad
\mathbf{J}_{\ell}=\frac{\partial \mathbf{h}_{\ell}}{\partial \mathbf{h}_{\ell-1}}.
$$

The chain rule is working correctly here. The optimization problem comes from the geometry of a long product: it can repeatedly contract the current error direction until the gradient reaching an early layer is effectively zero. That is the **vanishing-gradient problem**. Repeated expansion produces an **exploding gradient** instead. Floating-point underflow and overflow can make either failure more severe, but gradients become useless long before arithmetic necessarily reaches zero or infinity.

The parameter gradient exposes why this prevents learning. For a layer with pre-activation $\mathbf{a}_k=\mathbf{W}_k\mathbf{h}_{k-1}+\mathbf{b}_k$,

$$
\frac{\partial L}{\partial \mathbf{W}_k}
=
\boldsymbol{\delta}_{\mathbf{a}_k}\mathbf{h}_{k-1}^{\top}.
$$

If the error signal $\boldsymbol{\delta}_{\mathbf{a}_k}$ has vanished, the optimizer sees an almost-zero update for that layer even when its representation is still poor. [[automatic-differentiation|Automatic differentiation]] cannot repair this. It faithfully returns the tiny derivative defined by the computation graph.

## The mechanism: gains multiply, log-gains add

To see why the product decays or blows up, first bound a single factor. The **operator norm** (spectral norm) $\lVert\mathbf{J}\rVert_2$ is the largest factor by which $\mathbf{J}$ can stretch any vector,

$$
\lVert\mathbf{J}\rVert_2
=
\max_{\mathbf{v}\neq\mathbf{0}}
\frac{\lVert\mathbf{J}\mathbf{v}\rVert_2}{\lVert\mathbf{v}\rVert_2},
$$

which equals the largest singular value of $\mathbf{J}$. By that definition it bounds one vector-Jacobian product,

$$
\lVert\mathbf{J}_{\ell}^{\top}\boldsymbol{\delta}\rVert_2
\le
\lVert\mathbf{J}_{\ell}^{\top}\rVert_2\,\lVert\boldsymbol{\delta}\rVert_2
=
\lVert\mathbf{J}_{\ell}\rVert_2\,\lVert\boldsymbol{\delta}\rVert_2,
$$

using that a matrix and its transpose share singular values. Chaining that inequality once per factor is exactly **submultiplicativity**, $\lVert\mathbf{A}\mathbf{B}\rVert_2\le\lVert\mathbf{A}\rVert_2\lVert\mathbf{B}\rVert_2$, and the whole product inherits the product of norms:

$$
\lVert\boldsymbol{\delta}_k\rVert_2
\le
\left(\prod_{\ell=k+1}^{L}\lVert\mathbf{J}_{\ell}\rVert_2\right)
\lVert\boldsymbol{\delta}_L\rVert_2.
$$

If every factor has norm below some $\rho<1$, the signal is bounded above by $\rho^{\,L-k}\lVert\boldsymbol{\delta}_L\rVert_2$. This bound explains the risk but not the realized gradient: the operator norm is a worst case over all directions, so it only says that *some* direction can expand by that much. Backpropagation carries one particular direction, so a sharper diagnostic follows the gain along the direction it actually uses. Because $\boldsymbol{\delta}_{\ell-1}=\mathbf{J}_{\ell}^{\top}\boldsymbol{\delta}_{\ell}$ on this chain, define the per-layer gain

$$
q_{\ell}
=
\frac{\lVert\mathbf{J}_{\ell}^{\top}\boldsymbol{\delta}_{\ell}\rVert_2}
{\lVert\boldsymbol{\delta}_{\ell}\rVert_2}.
$$

Then $q_{\ell}=\lVert\boldsymbol{\delta}_{\ell-1}\rVert_2/\lVert\boldsymbol{\delta}_{\ell}\rVert_2$: it is simply the factor by which crossing layer $\ell$ rescales the *length* of the backward error vector, below one when the layer shrinks the gradient and above one when it amplifies it. Whenever the denominator is nonzero, those ratios telescope:

$$
\lVert\boldsymbol{\delta}_k\rVert_2
=
\lVert\boldsymbol{\delta}_L\rVert_2
\prod_{\ell=k+1}^{L}q_{\ell},
\qquad
\log\frac{\lVert\boldsymbol{\delta}_k\rVert_2}{\lVert\boldsymbol{\delta}_L\rVert_2}
=
\sum_{\ell=k+1}^{L}\log q_{\ell}.
$$

That logarithmic view is the whole phenomenon in one line. An average $\log q_{\ell}<0$ produces exponential decay with path length. An average above zero produces exponential growth. Even mild gains compound: $0.8^{30}\approx 1.2\times10^{-3}$, whereas $1.2^{30}\approx237$.

:::note Spotting it during training
Exploding gradients are loud: a loss spike, `inf`, or `NaN`. Vanishing is quiet and looks like an ordinary plateau, so it pays to measure directly. Because log-gains add, a useful signal is the **per-layer gradient norm** $\lVert\nabla_{\mathbf{W}_{\ell}}L\rVert_2$: a steady drop of many orders of magnitude toward the input is far stronger evidence than one small global norm. Compare layers of different widths and parameter scales with care, and also inspect activation-gradient norms $\lVert\boldsymbol{\delta}_{\ell}\rVert_2$. For a sequence model, plot them against temporal distance from the loss, which separates a long-range credit-assignment failure from a uniformly small gradient. Common causes include sigmoid or $\tanh$ units on their saturated tails and ReLU units with zero derivatives.
:::

## Why hidden sigmoid layers vanish

The logistic sigmoid is the cleanest concrete example:

$$
\sigma(z)=\frac{1}{1+e^{-z}},
\qquad
\sigma'(z)
=
\sigma(z)\bigl(1-\sigma(z)\bigr).
$$

Because $\sigma(z)\in(0,1)$, its derivative satisfies

$$
0<\sigma'(z)\le\frac14,
$$

with equality only at $z=0$. On either flat tail the unit is **saturated** and $\sigma'(z)$ approaches zero. The left panel below makes the mismatch visible: the activation spans almost the full interval $[0,1]$, while its derivative is never larger than $0.25$. The right panel shows what repeated local gains do: it plots the running product $q^n$ for several constant per-step gains $q$, the one-dimensional version of the layer gain $q_{\ell}$ above, here with a unit weight so $q=\sigma'$.

![The sigmoid and its derivative, followed by the magnitude of a repeated scalar Jacobian product. Even the sigmoid's best possible unit-weight gain, q = 0.25, falls below one millionth after ten factors. Gains slightly below or above one decay or grow exponentially.|760](../../../assets/vanishing-gradients/activation-derivatives.png)

For a componentwise activation layer, define the preactivation $\mathbf{a}_{\ell}$ and activation $\mathbf{h}_{\ell}$ by

$$
\mathbf{a}_{\ell}=\mathbf{W}_{\ell}\mathbf{h}_{\ell-1}+\mathbf{b}_{\ell},
\qquad
\mathbf{h}_{\ell}=\phi(\mathbf{a}_{\ell}),
$$

the Jacobian is

$$
\mathbf{J}_{\ell}=\mathbf{D}_{\ell}\mathbf{W}_{\ell},
\qquad
\mathbf{D}_{\ell}=\operatorname{diag}\!\bigl(\phi'(\mathbf{a}_{\ell})\bigr).
$$

For sigmoid hidden units,

$$
\lVert\mathbf{J}_{\ell}\rVert_2
\le
\lVert\mathbf{D}_{\ell}\rVert_2\lVert\mathbf{W}_{\ell}\rVert_2
\le
\frac14\lVert\mathbf{W}_{\ell}\rVert_2.
$$

This corrects two common shortcuts. First, the derivative and the weight matrix must be considered **together**. A weight spectral norm of $1.5$ does not imply explosion in a sigmoid layer. The bound on the whole layer is then only $0.375$. Second, making $\lVert\mathbf{W}_{\ell}\rVert_2=4$ merely raises the upper bound to one. Saturated units have derivatives far below $0.25$, and different singular directions still behave differently.

:::example Ten hidden sigmoid layers
With unit scalar weights, the arithmetic becomes stark:

| Pre-activation $z$ | $\sigma'(z)$ | Ten repeated derivative factors |
|---:|---:|---:|
| $0$ | $0.250000$ | $9.54\times10^{-7}$ |
| $1$ | $0.196612$ | $8.63\times10^{-8}$ |
| $2$ | $0.104994$ | $1.63\times10^{-10}$ |
| $4$ | $0.017663$ | $2.96\times10^{-18}$ |
:::

The same distinction applies to other activations. The derivative of $\tanh$ can reach one at zero, but it also vanishes on its saturated tails. ReLU has derivative one on its active side, avoiding a built-in fractional multiplier there, but derivative zero on its inactive side. It removes sigmoid's systematic contraction. It does **not** guarantee that the full Jacobian preserves gradients, and permanently inactive units create the separate dead-ReLU problem.

## Across depth and across time

In a feedforward stack, every layer contributes a different $\mathbf{D}_{\ell}\mathbf{W}_{\ell}$. In a vanilla [[recurrent-neural-networks|recurrent neural network]],

$$
\mathbf{h}_t
=
\phi(\mathbf{W}_h\mathbf{h}_{t-1}+\mathbf{W}_x\mathbf{x}_t+\mathbf{b}),
\qquad
\frac{\partial\mathbf{h}_t}{\partial\mathbf{h}_{t-1}}
=
\mathbf{D}_t\mathbf{W}_h.
$$

Backpropagation through time therefore contains the ordered product

$$
\frac{\partial\mathbf{h}_t}{\partial\mathbf{h}_k}
=
(\mathbf{D}_t\mathbf{W}_h)
(\mathbf{D}_{t-1}\mathbf{W}_h)\cdots
(\mathbf{D}_{k+1}\mathbf{W}_h).
$$

The recurrent matrix is shared, but the activation derivative $\mathbf{D}_s$ changes with the state at every step. The product is therefore **not generally a pure power** $\mathbf{W}_h^{t-k}$. Sharing still matters: the same singular structure is encountered repeatedly, so a consistent contraction or expansion can reinforce itself over a long temporal gap. This is the difficulty analyzed by [Bengio, Simard, and Frasconi (1994)](https://doi.org/10.1109/72.279181).

Explosion must likewise be stated in terms of the effective factors. If the realized gain is $q=1.5$ for twenty successive steps, the signal grows by $1.5^{20}\approx3325$. A weight norm of $1.5$ alone does not establish that result because $\mathbf{D}_s$, direction changes, and cancellations also participate.

## Creating healthier gradient paths

The remedies do not all do the same thing. Initialization and normalization try to keep ordinary Jacobians well scaled. Activations remove avoidable contraction. Residual and gated architectures create short or additive paths that do not have to traverse every learned transformation.

### Activations

Replacing hidden sigmoid units with **ReLU**-like activations removes the universal $1/4$ derivative ceiling. Where $\sigma'$ never exceeds $0.25$ and decays to zero on both tails, $\operatorname{ReLU}(z)=\max(0,z)$ has derivative exactly $1$ wherever the unit is active, so its factor $\mathbf{D}_{\ell}$ contributes no systematic contraction. The same repeated-product plot that doomed the sigmoid now stays flat on the active side:

![Left: ReLU and its derivative, with the sigmoid derivative overlaid for comparison; ReLU' reaches 1 on the active side while σ' never exceeds 0.25. Right: the repeated scalar Jacobian product. A well-scaled ReLU active-side gain q = 1 keeps the product flat, while the sigmoid gains (best case 0.25, and 0.105 at z = 2) collapse within a handful of factors. ReLU's inactive side has derivative 0, which zeros the gradient outright.|760](../../../assets/vanishing-gradients/relu-derivatives.png)

The caveat is the flat left panel: on the inactive side the derivative is $0$, so a unit driven permanently negative passes *no* gradient at all, the separate **dead-ReLU** problem. ReLU removes the built-in fractional multiplier. It does not by itself control $\lVert\mathbf{W}_{\ell}\rVert_2$, which still sets whether the active-side gain lands near $1$.

### Initialization

Even with a good activation, the *scale* of the weights decides whether a signal survives a deep stack, and the argument is the forward-pass twin of the log-gain view above. Send a centered signal through one linear layer $\mathbf{a}=\mathbf{W}\mathbf{h}$ with $\operatorname{fan}_{\mathrm{in}}$ inputs. If the weights are centered, drawn independently with variance $\operatorname{Var}(W_{ij})$, and independent of similarly distributed input coordinates, each output component is a sum of $\operatorname{fan}_{\mathrm{in}}$ uncorrelated terms, so the variances add:

$$
\operatorname{Var}(a_i)
\approx
\operatorname{fan}_{\mathrm{in}}\cdot\operatorname{Var}(W_{ij})\cdot\operatorname{Var}(h_j).
$$

Under the same approximation at each equally shaped linear layer, the factor $\operatorname{fan}_{\mathrm{in}}\cdot\operatorname{Var}(W_{ij})$ multiplies the signal variance once per layer. A factor consistently below or above one therefore produces exponential decay or growth with depth. Setting it to one gives weight variance $1/\operatorname{fan}_{\mathrm{in}}$. Nonlinear activations change this factor, which is why their initialization rules differ.

The backward pass wants the same balance with $\operatorname{fan}_{\mathrm{out}}$, because propagating a gradient back through $\mathbf{W}^{\top}$ multiplies its variance by $\operatorname{fan}_{\mathrm{out}}\cdot\operatorname{Var}(W_{ij})$. The two demands, $1/\operatorname{fan}_{\mathrm{in}}$ forward and $1/\operatorname{fan}_{\mathrm{out}}$ backward, agree only when the widths match, so **Xavier** (Glorot) initialization splits the difference,

$$
\operatorname{Var}(W_{ij})=\frac{2}{\operatorname{fan}_{\mathrm{in}}+\operatorname{fan}_{\mathrm{out}}},
$$

derived for roughly linear or $\tanh$ units by [Glorot and Bengio (2010)](https://proceedings.mlr.press/v9/glorot10a). **He** initialization corrects this for ReLU: because ReLU zeros about half its inputs under the symmetric initialization assumptions, it roughly halves the forward second moment, so doubling the weight variance to $2/\operatorname{fan}_{\mathrm{in}}$ restores the balance ([He et al., 2015](https://arxiv.org/abs/1502.01852)).

These schemes only set the *expected* scale at initialization. They control average forward and backward variance, not every singular value of every realized Jacobian, and they say nothing about how the weights drift once training starts. Orthogonal initialization of $\mathbf{W}_h$ goes further, starting every singular value at exactly one, but the state-dependent $\mathbf{D}_t$ can still contract the full recurrent Jacobian after training begins.

### Residual connections

A [[residual-connections|residual block]] adds its input back around the learned branch,

$$
\mathbf{y}=\mathbf{x}+F(\mathbf{x}),
\qquad
\frac{\partial\mathbf{y}}{\partial\mathbf{x}}
=
\mathbf{I}+\mathbf{J}_F.
$$

That single identity term is the whole idea, but its effect only shows once blocks are stacked. Backpropagating through blocks $k+1,\dots,L$ multiplies the per-block factors, with later-block Jacobians on the left. It helps to multiply out a small case first. Writing $\mathbf{J}_{\ell}$ for $\mathbf{J}_{F_{\ell}}$ and taking three stacked blocks:

$$
\begin{aligned}
\frac{\partial\mathbf{h}_{k+3}}{\partial\mathbf{h}_k}
&= (\mathbf{I}+\mathbf{J}_{3})(\mathbf{I}+\mathbf{J}_{2})(\mathbf{I}+\mathbf{J}_{1}) \\
&= (\mathbf{I}+\mathbf{J}_{3})\bigl(\mathbf{I}+\mathbf{J}_{1}+\mathbf{J}_{2}+\mathbf{J}_{2}\mathbf{J}_{1}\bigr) \\
&= \mathbf{I}
\;+\; \underbrace{\mathbf{J}_{1}+\mathbf{J}_{2}+\mathbf{J}_{3}}_{\text{one branch}}
\;+\; \underbrace{\mathbf{J}_{2}\mathbf{J}_{1}+\mathbf{J}_{3}\mathbf{J}_{1}+\mathbf{J}_{3}\mathbf{J}_{2}}_{\text{two branches}}
\;+\; \underbrace{\mathbf{J}_{3}\mathbf{J}_{2}\mathbf{J}_{1}}_{\text{all three}} .
\end{aligned}
$$

Every bracket contributes both its $\mathbf{I}$ and its $\mathbf{J}$, so multiplying out generates exactly the cross terms: one route per subset of branches, each an ordered product of the chosen $\mathbf{J}$'s, with order preserved because these matrices do not commute. For $L-k$ blocks the pattern is identical, a sum over all $2^{\,L-k}$ subsets:

$$
\frac{\partial\mathbf{h}_L}{\partial\mathbf{h}_k}
=
\prod_{\ell=k+1}^{L}\bigl(\mathbf{I}+\mathbf{J}_{F_{\ell}}\bigr)
=
\underbrace{\mathbf{I}}_{\text{skip all}}
+\sum_{\ell}\mathbf{J}_{F_{\ell}}
+\sum_{\ell<\ell'}\mathbf{J}_{F_{\ell'}}\mathbf{J}_{F_{\ell}}
+\cdots+
\underbrace{\mathbf{J}_{F_L}\cdots\mathbf{J}_{F_{k+1}}}_{\text{through every branch}}.
$$

Each term is a route that passes through the branches it names and skips the rest. A plain chain has only the last, longest term, so its gradient must survive the full product. A residual stack adds all the shorter routes, and in particular the lone $\mathbf{I}$: a direct wire from $\mathbf{h}_L$ back to $\mathbf{h}_k$ that touches no learned transformation. Even if every deep branch product has vanished, that identity route delivers the gradient undiminished, which is the idea behind [deep residual learning](https://arxiv.org/abs/1512.03385).

![In a plain chain the backward signal has one route that crosses every Jacobian. In a residual stack the product of (I + J_F) factors expands into many routes, including a lone identity route that skips every learned branch and reaches the input undiminished.|720](../../../assets/vanishing-gradients/residual-path.svg)

The identity term is a route, not an unconditional guarantee. If $\mathbf{J}_F\approx-\mathbf{I}$ a branch can cancel the skip, and large branch Jacobians can still explode. Residual scaling, normalization placement, and initialization are what keep the learned branch small enough for the identity route to stay useful.

### Normalization

Normalization keeps activation scales from drifting, which reduces sigmoid or $\tanh$ saturation and makes optimization less sensitive to parameter scale. [[layer-normalization]] is especially common in sequence models. It is not itself an identity path: its own Jacobian $\mathbf{J}_{\mathrm{LN}}$ joins the backward product, and *where* it sits around a residual branch decides whether the clean identity route survives.

A **pre-norm** block normalizes inside the branch,

$$
\mathbf{y}=\mathbf{x}+F(\operatorname{LN}(\mathbf{x})),
\qquad
\frac{\partial\mathbf{y}}{\partial\mathbf{x}}
=
\mathbf{I}+\mathbf{J}_F\mathbf{J}_{\mathrm{LN}},
$$

so the identity term is untouched: stacked over $L$ blocks, $\prod_{\ell}(\mathbf{I}+\mathbf{J}_{F_{\ell}}\mathbf{J}_{\mathrm{LN}_{\ell}})$ still expands to a lone $\mathbf{I}$ that skips everything. A **post-norm** block normalizes the sum,

$$
\mathbf{y}=\operatorname{LN}(\mathbf{x}+F(\mathbf{x})),
\qquad
\frac{\partial\mathbf{y}}{\partial\mathbf{x}}
=
\mathbf{J}_{\mathrm{LN}}(\mathbf{I}+\mathbf{J}_F),
$$

which factors a $\mathbf{J}_{\mathrm{LN}}$ onto *every* route through the block. Stacked, the product is $\prod_{\ell}\mathbf{J}_{\mathrm{LN}_{\ell}}(\mathbf{I}+\mathbf{J}_{F_{\ell}})$, and there is no longer a pure identity wire, because a normalization Jacobian sits even on the skip. This is one reason pre-norm layouts are attractive in very deep Transformer stacks.

### Gated memory

An [[long-short-term-memory|LSTM]] cell carries an additive state

$$
\mathbf{C}_t
=
\mathbf{f}_t\odot\mathbf{C}_{t-1}
+
\mathbf{i}_t\odot\tilde{\mathbf{C}}_t.
$$

Holding the gate values fixed isolates the direct state path:

$$
\left.\frac{\partial\mathbf{C}_t}{\partial\mathbf{C}_{t-1}}\right|_{\text{direct}}
=
\operatorname{diag}(\mathbf{f}_t),
\qquad
\left.\frac{\partial\mathbf{C}_t}{\partial\mathbf{C}_k}\right|_{\text{direct}}
=
\operatorname{diag}(\mathbf{f}_t)
\operatorname{diag}(\mathbf{f}_{t-1})\cdots
\operatorname{diag}(\mathbf{f}_{k+1}).
$$

This is the same additive-route trick as a residual skip, one step more flexible. Where a residual block hard-wires the identity $\mathbf{I}$, the cell scales its direct route by a *learned* diagonal $\operatorname{diag}(\mathbf{f}_s)$ at each step. With the forget gates near one the product stays near the identity, and the gradient rides the conveyor back many steps, with no $\mathbf{W}_h$ and no $\tanh'$ anywhere in the direct factor.

![The cell state runs along a conveyor. Each step multiplies it by a forget gate and adds new content. The direct backward path is the product of forget-gate diagonals, with no recurrent weight matrix or activation derivative, so near-one gates carry the gradient back many steps.|640](../../../assets/vanishing-gradients/gated-path.svg)

The full derivative also contains indirect routes because the gates depend on previous hidden states. The important architectural change is that one direct route is controlled by learned forget gates rather than being forced through a recurrent weight matrix and saturating activation at every step. This was the central motivation of [Hochreiter and Schmidhuber's LSTM](https://direct.mit.edu/neco/article/9/8/1735/6109/Long-Short-Term-Memory).

For a constant scalar forget value $f\in(0,1)$, the retained direct-path gradient after $n$ steps is $f^n$. Its half-life is

$$
n_{1/2}=\frac{\log(1/2)}{\log f}.
$$

![Direct-path gradient retention for three constant forget-gate values. Moving the gate from 0.99 to 0.999 increases the half-life from about 69 to 693 steps, showing how a learned near-one gate selects a memory timescale.|620](../../../assets/vanishing-gradients/forget-gate-retention.png)

Gating does not make every RNN gradient safe. Forget gates below one still decay, and other paths through the cell can vanish or explode. Gate saturation also has two different effects: a forget gate saturated near one preserves the direct cell-state gradient, while the sigmoid derivative $f(1-f)$ is then small and can weaken the gradient into the gate's own parameters. What gating supplies is a controllable near-identity state route that a vanilla recurrent step lacks.

## What training controls can and cannot fix

Architecture is not the only intervention, but each training control has a narrower job:

- **Gradient clipping** caps an excessively large gradient before the optimizer step and is effective against explosions. It does not reconstruct a signal that already vanished. The computed comparison on [[recurrent-neural-networks#vanishing-and-exploding-gradients|the RNN page]] shows both the raw and applied norms.
- **Truncated backpropagation through time** limits memory and the number of Jacobians crossed. It may contain explosions, but it handles long-range gradients by setting them to zero at chunk boundaries, not by preserving them.
- **Adaptive [[optimizers]]** can enlarge updates relative to a parameter's recent gradient scale, but they cannot infer a useful direction from an exactly zero derivative. Optimizer state may soften poor scaling. It does not replace a missing gradient path.
- **Loss scaling and higher numerical precision** help when a representable gradient is lost to finite-precision underflow. They do not change the mathematical Jacobian product itself.

The practical goal is not to make every local derivative exactly one. It is to keep realized log-gains from drifting consistently positive or negative and to provide short, additive, or gated routes for important dependencies. Healthy training comes from the combination: sensible activation and initialization, controlled activation scale, residual or gated architecture, and clipping when the remaining failure is explosion rather than vanishing.
