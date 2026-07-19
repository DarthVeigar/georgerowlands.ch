---
title: Residual connections
type: concept
created: 2026-06-19
updated: 2026-07-18
tags: [architecture, training, transformer]
status: draft
sources: ["[[attention-2017]]", "src:ac3682e5b7"]
---

# Residual connections

A **residual connection** adds a sublayer's input back to its computed update. If $F(\mathbf{x})$ is the sublayer, the residual form is

$$
\mathbf{y}=\mathbf{x}+F(\mathbf{x}).
$$

The sublayer can now focus on the change that should be made. Setting that change near zero leaves an approximate identity mapping, so adding depth does not force every block to rewrite the whole representation.

## Why it helps gradients

Differentiating the residual update gives

$$
\frac{\partial\mathbf{y}}{\partial\mathbf{x}}
=
\mathbf{I}+\mathbf{J}_F(\mathbf{x}),
$$

where $\mathbf{J}_F$ is the Jacobian of the sublayer. The identity term gives the backward signal a direct route through the block instead of requiring every contribution to pass only through $\mathbf{J}_F$. Across many blocks, these shorter routes make optimization much better behaved and help deep networks learn near-identity refinements.

A residual connection does not guarantee stable gradients. The full Jacobian can still amplify, shrink, or cancel directions, and normalization placement changes whether the identity route remains completely clean. Its benefit is a strong architectural path for information and gradients, not immunity to poor scaling.

## In a Transformer block

The original [[transformer]] ([[attention-2017]]) uses **post-norm**. Each attention or feed-forward sublayer is followed by the residual addition and then [[layer-normalization]]:

$$
\mathbf{h}^{(\ell+1)}
=
\mathrm{LayerNorm}\!\left(
\mathbf{h}^{(\ell)}+F_\ell(\mathbf{h}^{(\ell)})
\right).
$$

![The original Transformer applies a residual addition and then layer normalization around each encoder sublayer.|440](../../../../assets/residual-connections/residual-layernorm.png)

Many later language models use **pre-norm**:

$$
\mathbf{h}^{(\ell+1)}
=
\mathbf{h}^{(\ell)}
+
F_\ell\!\left(\mathrm{LayerNorm}(\mathbf{h}^{(\ell)})\right).
$$

Here the additive route from $\mathbf{h}^{(\ell)}$ to $\mathbf{h}^{(\ell+1)}$ is an exact identity. Repeating these updates creates the **residual stream**, the model-width state that carries and accumulates information through the stack. Every update must have the same width $d_{\text{model}}$ so the addition is defined. Deep models such as [[gpt2-2019]] also scale residual-branch initialization with depth to keep the accumulated updates controlled at the start of training.
