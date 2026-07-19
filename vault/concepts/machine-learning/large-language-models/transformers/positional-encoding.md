---
title: Positional encoding
type: concept
created: 2026-06-19
updated: 2026-07-19
tags: [transformer, attention, architecture]
status: draft
sources: ["[[attention-2017]]", "src:68f199f12a", "src:ac3682e5b7", "src:1153cfcdd0", "src:fcd7fd64b1", "src:e265b7f051"]
---

# Positional encoding

Without a positional signal, [[attention]] treats sequence positions symmetrically. The unnormalized score between two tokens is a function of their content alone,

$$
\mathrm{score}(i,j)=(\mathbf{x}_i\mathbf{W}_Q)(\mathbf{x}_j\mathbf{W}_K)^\top,
$$

with no term that depends on *where* token $i$ or token $j$ sits. Permuting the input rows therefore permutes the output rows identically: for a row permutation $\boldsymbol{\Pi}$,

$$
\mathrm{SelfAttention}(\boldsymbol{\Pi}\mathbf{X})=\boldsymbol{\Pi}\,\mathrm{SelfAttention}(\mathbf{X}).
$$

The layer has no independent notion of order. That is fatal for language: "the dog bit the man" and "the man bit the dog" contain exactly the same tokens, so an order-blind model builds the same representation for both and cannot tell the biter from the bitten. A [[transformer]] therefore injects **positional information** explicitly. Absolute schemes combine a positional vector with each token embedding before the first layer; relative schemes modify the query-key comparison inside attention ([[attention-2017]]).

## Why recurrence can count its steps

A [[recurrent-neural-networks|recurrent network]] receives position implicitly from its computation. Its state transition runs once per input token, so one state coordinate can implement the counter

$$
c_t=c_{t-1}+1, \qquad c_0=0.
$$

The repeated transition is the clock. An affine recurrent cell can implement this update directly, while a bounded tanh state can only approximate a counter over a finite useful range. Gated cells can preserve a nearly linear path. The important point is that the architecture supplies one transition per step.

An attention layer has no equivalent transition. As the permutation identity above shows, reordering inputs only reorders outputs, so identical tokens at positions 1 and 5 have no architectural label that says which is which. This is why attention cannot distinguish "2 > 1" from "1 > 2" without position information. The issue is one of [[representational-capacity|architectural capacity]], not just a failure of training: an explicit encoding is what makes the order available directly, the way recurrence gets it from the number of state transitions.

## Combining position with content

Let $\mathbf{E}\in\mathbb{R}^{n\times d_{\text{model}}}$ contain the token embeddings and let $\mathbf{P}\in\mathbb{R}^{n\times d_p}$ contain one positional vector per token. Addition uses $d_p=d_{\text{model}}$, while concatenation may choose a different positional width. There are several reasonable ways to combine them:

| Combination | Form | Tradeoff |
| --- | --- | --- |
| Addition | $\mathbf{H}^{(0)}=\mathbf{E}+\mathbf{P}$ | Preserves width and adds no mixing parameters, but requires the two inputs to have the same width. |
| Concatenation | $\mathbf{H}^{(0)}=[\mathbf{E}\;\mathbf{P}]$ | Keeps content and position in separate coordinates, but increases the width of every layer that consumes it. |
| Concatenate then project | $\mathbf{H}^{(0)}=[\mathbf{E}\;\mathbf{P}]\mathbf{W}=\mathbf{E}\mathbf{W}_e+\mathbf{P}\mathbf{W}_p$ | Returns to the model width and learns separate projections, at the cost of extra parameters. |
| Learned mixture | $\mathbf{H}^{(0)}=\mathrm{MLP}([\mathbf{E}\;\mathbf{P}])$ or a learned gate | Most flexible, but adds computation and another learned component. |

Addition usually works well because the model does not need to recover two arbitrary messages from their sum. The position vectors are fixed or jointly learned, the token embeddings are trained with them, and the first block's query, key, and value projections learn useful functions of the combined representation.

![The Transformer adds a positional-encoding vector to each token embedding before the first layer: same width, no new parameters, so every token carries both its content and its position.|560](../../../../assets/positional-encoding/position-plus-embedding.png)

## Sinusoidal encoding

The sinusoidal form looks arbitrary until you derive it from the most naive position code: the position's binary representation. Write positions $0, 1, 2, \ldots$ as bits and look at how each bit behaves as the position counts up. Bit 0 flips every step, bit 1 every 2 steps, bit 2 every 4, bit $k$ every $2^k$ steps. Binary counting is a bank of square waves whose frequencies fall off geometrically: fast waves distinguish neighbors, slow waves give the coarse location.

![Counting in binary is a bank of square waves with geometrically spaced frequencies, and the sinusoidal encoding is its smooth counterpart.|640](../../../../assets/positional-encoding/binary-to-sinusoids.png)

Raw bits make a poor input vector, though. The code jumps discretely, and it ignores distance: positions 7 ($0111$) and 8 ($1000$) differ in every bit while 7 and 15 differ in one, so nearest neighbors can get the most distant codes. The fix keeps the multi-frequency idea and swaps each square wave for a sinusoid at a comparable frequency. Sinusoids are continuous, stay in $[-1, 1]$, give nearby positions nearby encodings, and are defined for any position, not just those that fit in the bit budget. One sinusoid per frequency is not enough, because $\sin$ alone does not identify phase uniquely within a cycle, so the encoding stores each frequency as a $(\sin, \cos)$ pair, a point on the unit circle that pins down the phase modulo one full turn.

The original Transformer turns this idea into fixed sine and cosine functions of different frequencies. For zero-based position $p$ and pair index $i\in\{0,\ldots,d_{\text{model}}/2-1\}$, let $\boldsymbol{\rho}_p\in\mathbb{R}^{d_{\text{model}}}$ be the positional vector. Its paired coordinates are

$$
\rho_{p,2i}
=
\sin\!\left(\frac{p}{b^{2i/d_{\text{model}}}}\right),
\qquad
\rho_{p,2i+1}
=
\cos\!\left(\frac{p}{b^{2i/d_{\text{model}}}}\right).
$$

The base $b$ is a hyperparameter that sets how fast the wavelengths grow; [[attention-2017]] fixed it to $b=10000$. Each dimension is a sinusoid, and their wavelengths form a geometric progression from $2\pi$ up to about $10000 \cdot 2\pi$, so low dimensions oscillate quickly and high dimensions slowly, exactly like the bits above. Because the encoding has the same width $d_{\text{model}}$ as the embedding, the two simply add.

This vector enters the network **once**, before the first block of each stack: the source embeddings receive it before encoder block 1 and the shifted target embeddings before decoder block 1, never again after later blocks. The [[residual-connections|residual stream]] then carries the signal upward. (This is a property of the sinusoidal scheme specifically, not of absolute encodings in general; RoPE below instead re-applies position inside every self-attention layer.)

Computing it makes the structure concrete:

```notebook positional-encoding/explore.ipynb
cells: pe-function, pe-worked
```

Reading the worked example row by row: position 0 encodes as alternating $(0, 1)$ pairs (every sine starts at 0, every cosine at 1), the fast pair $(d_0, d_1)$ changes visibly from token to token, and the slow pairs $(d_4, \ldots, d_7)$ barely move over five positions. They would distinguish position 5 from position 50. Over a longer stretch the frequency bank is unmistakable:

```notebook positional-encoding/explore.ipynb
cells: pe-heatmap
```

The design goal is relative position: for any fixed offset $k$, $PE_{pos+k}$ is a linear function of $PE_{pos}$, so the model can learn to attend by relative shifts (attend three positions back, or five ahead) with a single learned linear map. Because the sinusoids are defined at every real position, they may also **extrapolate** to sequences longer than those seen in training, an idea taken up again below when extending the context window.

## Learned alternatives

Position can instead be a learned embedding, one trainable vector per index. The original Transformer found learned and sinusoidal encodings produced nearly identical quality, and chose sinusoids because, being defined at every position, they might let the model handle sequences longer than those seen in training rather than being capped at a fixed table size. Many later models, including [[gpt2-2019]], nonetheless use learned positional embeddings. A learned table stores a vector only for its configured indices, so processing a longer sequence requires resizing, interpolating, or further training the table. Being mathematically defined at every position is a genuine convenience for sinusoids, but on its own it does not guarantee that the rest of the model generalizes to unseen lengths.

## Rotary position embedding

Sinusoidal encodings and learned position tables are both **absolute**: each index gets its own vector, injected once at the input, and the model must infer offsets from it. Relative schemes instead make the interaction between positions depend directly on an offset such as $i-j$. Two families do this: one adds a learned, offset-dependent bias to each query-key score, and the other encodes the offset through a structured transform of the queries and keys themselves.

![Two relative schemes. Left: add a bias that depends only on the offset i minus j, constant along each diagonal of the score matrix. Right: rotate each query and key by its position so their dot product keeps only the offset.|720](../../../../assets/positional-encoding/relative-schemes.svg)

**Rotary position embedding** (RoPE) is the second kind. It injects position by rotating each query and key through an angle determined by its absolute position; the rotation phases are absolute, but their dot product depends only on the relative offset between the query and key. This is the precise sense in which RoPE gives [[attention]] relative positional information.

RoPE was introduced in [RoFormer](https://arxiv.org/abs/2104.09864). Unlike the sinusoidal encoding above, it does not add a position vector to the residual stream; it modifies queries and keys inside each self-attention layer that uses it.

Two video walkthroughs give strong visual intuition for RoPE: Jia-Bin Huang's [visual derivation](https://www.youtube.com/watch?v=SMBkImDWOyQ), which builds it up from permutation equivariance and relative rotations, and Outlier's [implementation walkthrough](https://www.youtube.com/watch?v=V8r__fXx7tU), which focuses on the 2D grouping and the frequency parameters.

### From a head vector to rotation planes

Let one attention head have width $d_h$. RoPE does not have to touch all of it. Choose an even **rotary width** $d_r\leq d_h$: these are the coordinates that get rotated, split into $d_r/2$ adjacent pairs. Full RoPE takes $d_r=d_h$ and rotates everything; partial RoPE takes $d_r<d_h$ and leaves the remaining $d_h-d_r$ coordinates **unchanged** — not zeroed, but passed through with no rotation at all. Those pass-through coordinates keep their content values and carry no positional phase, so they act like a small position-invariant channel running alongside the rotated one. Rotating fewer coordinates preserves more raw content similarity between tokens; rotating more makes the score more sensitive to how far apart they are.

Assign pair $i\in\{0,\ldots,d_r/2-1\}$ the angular frequency

$$
\omega_i=b^{-2i/d_r},
$$

where $b>1$ is the frequency base, commonly $10000$ (some implementations call this parameter `theta`). At token position $p$ the pair receives the phase $\phi_{p,i}=p\,\omega_i$, measured in radians, so position $p=0$ leaves every pair unrotated. Each pair is then rotated in its own plane by

$$
\mathbf{R}(\phi)=
\begin{bmatrix}
\cos\phi & -\sin\phi\\
\sin\phi & \cos\phi
\end{bmatrix}.
$$

If $\mathbf{q}_p^{(i)},\mathbf{k}_p^{(i)}\in\mathbb{R}^2$ are pair $i$ of the query and key at position $p$, RoPE produces

$$
\widetilde{\mathbf{q}}_p^{(i)}=\mathbf{R}(\phi_{p,i})\mathbf{q}_p^{(i)}, \qquad
\widetilde{\mathbf{k}}_p^{(i)}=\mathbf{R}(\phi_{p,i})\mathbf{k}_p^{(i)}.
$$

Written for the whole rotary block of the head at once, this is a single $d_r\times d_r$ rotation, but a highly structured one. It is **block diagonal**: a direct sum of the independent $2\times2$ planar rotations, each turning at its own frequency,

$$
\widetilde{\mathbf{q}}_p=
\begin{bmatrix}
\mathbf{R}(p\omega_0) & & \\
& \ddots & \\
& & \mathbf{R}(p\omega_{d_r/2-1})
\end{bmatrix}\mathbf{q}_p .
$$

The zeros off the diagonal mean the pairs never interact. RoPE is therefore $d_r/2$ small rotations applied in parallel rather than one dense high-dimensional rotation, and under partial RoPE the untouched coordinates sit outside this block as an identity. Keeping the blocks separate is exactly what lets each frequency play its own role.

The frequencies span a geometric range, and that spread is the whole point. Pair $i=0$ always turns at $\omega_0=1$ radian per token regardless of $b$; higher $i$ turns more slowly, with wavelength

$$
\lambda_i=\frac{2\pi}{\omega_i}=2\pi\,b^{2i/d_r}
$$

tokens. High-frequency pairs (small $i$) accumulate phase quickly as the offset grows, so they can resolve sharp local patterns such as attending to the previous token; low-frequency pairs (large $i$) barely move across long offsets, so their query-key interaction stays stable over distance. Increasing $d_r$ adds planes and samples this logarithmic frequency range more densely, while increasing $b$ stretches its slow end and leaves $\omega_0=1$ fixed. Neither parameter by itself specifies a context window: the model still has to learn to use the phases it actually encounters.

![Each RoPE coordinate pair rotates at its own fixed frequency, fast for the low-index pairs and slow for the high-index ones; the range of speeds is what lets one head read both nearby and distant offsets.|640](../../../../assets/positional-encoding/rope-frequencies.gif)

This division of labor has empirical support but is not forced by the formula. In a mechanistic study of Gemma 7B, [Barbero et al.](https://arxiv.org/abs/2410.06205) found the model used the highest RoPE frequencies for robust positional attention patterns and generally preferred the lowest frequencies for semantic information. The result describes the roles one model learned rather than proving that every RoPE model divides labor identically.

Adjacent-coordinate pairing is a storage convention rather than a mathematical requirement. Pairing the first half of the vector with the second half is equivalent up to a fixed permutation of coordinates; the query and key implementations must simply use the same pairing.

### Why the score becomes relative

Take query position $m$ and key position $n$. Within one coordinate pair,

$$
\begin{aligned}
(\widetilde{\mathbf{q}}_m^{(i)})^\top\widetilde{\mathbf{k}}_n^{(i)}
&=(\mathbf{q}_m^{(i)})^\top\mathbf{R}(m\omega_i)^\top\mathbf{R}(n\omega_i)\mathbf{k}_n^{(i)}\\
&=(\mathbf{q}_m^{(i)})^\top\mathbf{R}((n-m)\omega_i)\mathbf{k}_n^{(i)}.
\end{aligned}
$$

Two facts about rotation matrices collapse the two absolute phases into the offset. First, a rotation is [[orthogonality|orthogonal]], so its transpose is its inverse and equals the rotation by the negated angle,

$$
\mathbf{R}(\theta)^\top=\mathbf{R}(\theta)^{-1}=\mathbf{R}(-\theta).
$$

Second, rotations compose by adding angles, $\mathbf{R}(\alpha)\mathbf{R}(\beta)=\mathbf{R}(\alpha+\beta)$. Together these give $\mathbf{R}(m\omega_i)^\top\mathbf{R}(n\omega_i)=\mathbf{R}(-m\omega_i)\mathbf{R}(n\omega_i)=\mathbf{R}((n-m)\omega_i)$: the two absolute phases cancel and only the offset $n-m$ survives. Orthogonality is also why the operation is safe. A rotation preserves norms and [[inner-product|inner products]], so applying it to $\mathbf{q}$ and $\mathbf{k}$ changes *where* they point without distorting their lengths or the geometry of the score. Summing over all pairs gives the full query-key score, and shifting both tokens by the same amount leaves every relative phase unchanged.

RoPE normally rotates queries and keys, not values. Position changes where a query reads; the selected value content does not need the same rotation.

![One coordinate pair, shown at positions (m, n) and again at (m+s, n+s). Shifting both tokens by the same amount rotates each vector further, but the angle between them stays the same, so the dot product is unchanged.|620](../../../../assets/positional-encoding/relative-rotation.svg)

### Why two-dimensional blocks are canonical

RoPE wants a position transform $\mathbf{T}(p)$ that preserves norms and turns two absolute positions into one relative offset. The useful algebra is

$$
\mathbf{T}(p+s)=\mathbf{T}(p)\mathbf{T}(s), \qquad
\mathbf{T}(p)^\top\mathbf{T}(s)=\mathbf{T}(s-p).
$$

The first identity says that position shifts add. The second then follows because an orthogonal transform satisfies $\mathbf{T}(p)^\top=\mathbf{T}(-p)$. A 2D rotation is the smallest smooth, nontrivial real transform with exactly these properties:

$$
\mathbf{R}(\alpha)^\top\mathbf{R}(\beta)=\mathbf{R}(\beta-\alpha).
$$

One real dimension cannot carry a continuously varying orthogonal phase. Its only norm-preserving choices are multiplication by $+1$ or $-1$, which at most encode a parity-like flip. Two dimensions add the unit circle, so position can advance through a smooth angle while preserving vector length.

Three dimensions do not add a new kind of one-parameter rotation. A 3D rotation about a fixed axis becomes, in coordinates aligned with that axis,

$$
\mathbf{T}_3(p)=
\begin{bmatrix}
\mathbf{R}(p\omega) & \mathbf{0}\\
\mathbf{0}^\top & 1
\end{bmatrix}.
$$

It is one 2D rotating plane plus one unchanged direction. Letting the axis vary with position does not automatically preserve the shift law. Rotations about different 3D axes generally do not commute, so their composition cannot usually be reduced to one transform of the summed offset.

The same statement holds in higher dimensions. If the position variable is extended from integer to real values, a continuous orthogonal family satisfying the shift law has the form $\mathbf{T}(p)=\exp(p\mathbf{A})$ for a skew-symmetric generator $\mathbf{A}^\top=-\mathbf{A}$. Within the even $d_r$-dimensional rotary subspace, an orthogonal change of basis puts every such generator into the form

$$
\mathbf{U}^\top\mathbf{A}\mathbf{U}
=
\operatorname{diag}\!\left(
\omega_0\mathbf{J},
\ldots,
\omega_{d_r/2-1}\mathbf{J}
\right),
\qquad
\mathbf{J}=
\begin{bmatrix}
0 & -1\\
1 & 0
\end{bmatrix}.
$$

Coordinates outside the chosen rotary subspace may remain unchanged, which corresponds to zero blocks in the full generator.

Exponentiating each $\omega_i\mathbf{J}$ produces $\mathbf{R}(p\omega_i)$, recovering exactly the block-diagonal construction from earlier. Independent 2D blocks are therefore not just a convenient choice but the canonical building blocks of real, norm-preserving one-parameter position transforms. A fixed 3D block is valid but redundant for this purpose, and a learned dense higher-dimensional transform adds parameters and computation without being required for the relative-offset identity.

### Implementation without dense matrices

Implementations never construct a $d_r\times d_r$ block matrix. For one pair $(x_0,x_1)$ with precomputed $c=\cos(p\omega_i)$ and $s=\sin(p\omega_i)$, the rotation is simply

$$
(x_0,x_1)\mapsto(x_0c-x_1s,\ x_0s+x_1c).
$$

Stacking every pair of the head into one vector turns the whole rotation into two elementwise ([[hadamard-product|Hadamard]]) products, which is how RoPE is actually coded:

$$
\begin{bmatrix}\tilde x_0\\ \tilde x_1\\ \tilde x_2\\ \tilde x_3\\ \vdots\end{bmatrix}
=
\begin{bmatrix}x_0\\ x_1\\ x_2\\ x_3\\ \vdots\end{bmatrix}\odot
\begin{bmatrix}\cos\phi_0\\ \cos\phi_0\\ \cos\phi_1\\ \cos\phi_1\\ \vdots\end{bmatrix}
+
\begin{bmatrix}-x_1\\ x_0\\ -x_3\\ x_2\\ \vdots\end{bmatrix}\odot
\begin{bmatrix}\sin\phi_0\\ \sin\phi_0\\ \sin\phi_1\\ \sin\phi_1\\ \vdots\end{bmatrix}.
$$

The first term scales each coordinate by its cosine; the second adds the sine term built from a pair-swapped, sign-flipped copy of the vector (the $-x_1, x_0, -x_3, x_2, \ldots$ pattern). That is exactly the subtraction and addition of the $2\times2$ rotation written out for the whole vector at once. All coordinate pairs and sequence positions run in parallel, and the sine and cosine tables are computed once and reused during [[kv-cache|prefill and decoding]].

### Extending the context window

Suppose a model trained with positions up to $L_{\text{train}}$ must process a target window $L_{\text{target}}>L_{\text{train}}$. Direct extrapolation exposes it to relative phases and attention patterns absent during training.

**Position interpolation** maps the longer index range back into the trained range:

$$
p'=p\frac{L_{\text{train}}}{L_{\text{target}}}.
$$

Since every RoPE angle is $p\omega_i$, this is equivalent to replacing every frequency with

$$
\omega_i'=\omega_i\frac{L_{\text{train}}}{L_{\text{target}}}.
$$

The method slows all rotations uniformly. It avoids unseen maximum phases, but it also compresses nearby positions and can weaken high-frequency local patterns. [Chen et al.](https://arxiv.org/abs/2306.15595) introduced this approach with short fine-tuning for extending pretrained RoPE models.

Frequency-aware schemes instead rescale different pairs by different amounts. They can leave high frequencies closer to their trained values for local positional behavior while slowing low frequencies more strongly for long-distance interactions. Names such as *NTK-aware scaling* refer to particular schedules for this nonuniform change, not to a new attention operation.

Context extension remains an empirical model change, not a consequence of merely evaluating the RoPE formula at larger $p$. A [controlled comparison](https://arxiv.org/abs/2409.12181) found that exact-attention fine-tuning methods were generally effective within their extension range, while extrapolation beyond that range remained difficult.

:::warning A defined phase is not a validated context window
The formula accepts positions beyond training, but the model has learned only from a finite range of phases, offsets, and sequence lengths. Frequency rescaling, fine-tuning, and evaluation are separate requirements from mathematical definability.
:::
