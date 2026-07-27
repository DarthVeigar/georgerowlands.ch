---
title: Induction heads
type: concept
created: 2026-07-27
updated: 2026-07-27
tags: [transformer, attention, theory]
status: draft
sources: ["[[attention]]", "[[multi-head-attention]]"]
---

# Induction heads

Most of what is known about [[attention]] comes from watching trained models. The opposite exercise is more instructive than it sounds: fix a behaviour you want, then write down $\mathbf{W}_Q$ and $\mathbf{W}_K$ by hand that produce it. Doing this a few times turns the attention score from an opaque learned quantity into something with legible parts, and it ends at the **induction head**, a two-layer circuit that copies from context and is the smallest honest example of in-context learning.

Throughout, a head scores query position $i$ against key position $j$ by

$$
\langle \mathbf{q}_i, \mathbf{k}_j\rangle = \langle \mathbf{W}_Q\mathbf{x}_i,\ \mathbf{W}_K\mathbf{x}_j\rangle ,
$$

and attends where that score is largest. Designing a head means choosing the two matrices so the maximum lands where it should. Nothing here is trained, and nothing here needs to be: these are existence proofs about what one or two layers *can* do, in the same spirit as the [[rnn-expressiveness|constructions for recurrent networks]].

## Warm-up: a head that finds one word

Suppose the input is $\mathbf{X} \in \mathbb{R}^{T\times D}$ with unit-norm rows, one of the tokens is *cat* with embedding $\mathbf{e}_{\mathrm{cat}}$, and every row satisfies $\langle \mathbf{x}_i, \mathbf{1}\rangle > 0$. Build a head whose score is maximal exactly at the position holding *cat*.

:::example Attending to "cat" with two rank-one matrices
Take

$$
\mathbf{W}_Q = \mathbf{1}\mathbf{1}^{\top},
\qquad
\mathbf{W}_K = \mathbf{e}_{\mathrm{cat}}\mathbf{1}^{\top},
$$

with $\mathbf{1}$ the all-ones vector. Then

$$
\mathbf{q}_i = \mathbf{W}_Q\mathbf{x}_i = \langle \mathbf{x}_i, \mathbf{1}\rangle\,\mathbf{1},
\qquad
\mathbf{k}_j = \mathbf{W}_K\mathbf{x}_j = \langle \mathbf{x}_j, \mathbf{e}_{\mathrm{cat}}\rangle\,\mathbf{1},
$$

so both are multiples of $\mathbf{1}$, and the score collapses to a product of two scalars times $\langle\mathbf{1},\mathbf{1}\rangle = D$:

$$
\langle \mathbf{q}_i, \mathbf{k}_j\rangle = D\,\langle \mathbf{x}_i, \mathbf{1}\rangle\,\langle \mathbf{x}_j, \mathbf{e}_{\mathrm{cat}}\rangle .
$$

For a fixed query $i$ the first two factors are constants, and the assumption $\langle\mathbf{x}_i,\mathbf{1}\rangle>0$ makes them positive, so maximizing over $j$ means maximizing $\langle \mathbf{x}_j, \mathbf{e}_{\mathrm{cat}}\rangle$. Cauchy-Schwarz bounds that by $\lVert\mathbf{x}_j\rVert\,\lVert\mathbf{e}_{\mathrm{cat}}\rVert = 1$, with equality exactly when $\mathbf{x}_j = \mathbf{e}_{\mathrm{cat}}$. The head attends to *cat*.
:::

Two things to take from the warm-up. The head is **content-addressed and position-blind**: it finds *cat* wherever it sits, which is what makes attention a lookup rather than a fixed wiring. And the query played no real role, since $\mathbf{W}_Q$ ignored what $\mathbf{x}_i$ actually said. A head that only ever retrieves one fixed thing is not yet interesting. The rest of the page makes both halves do work.

## Reading content and position separately

The constructions below assume the residual stream is organized into orthogonal subspaces, which is roughly what trained models do and exactly what makes hand-design possible. Suppose

- **content** lives on four orthonormal vectors $\mathbf{u}^{\mathrm{cont}}_0,\dots,\mathbf{u}^{\mathrm{cont}}_3$,
- **position** lives on eight more, in sine-cosine pairs, with $\langle \mathbf{x}_i, \mathbf{u}^{\cos}_m\rangle = \lambda_m\cos(\alpha_m i)$ and $\langle \mathbf{x}_i, \mathbf{u}^{\sin}_m\rangle = \lambda_m\sin(\alpha_m i)$.

That is exactly the [[positional-encoding|sinusoidal positional encoding]], and writing it this way is what makes the next trick available.

**Matching content.** To score two tokens by how similar their content is, project both sides onto the content basis. Stacking those four vectors as rows,

$$
\mathbf{W}_Q = \mathbf{W}_K = \begin{pmatrix}\mathbf{u}^{\mathrm{cont}}_0\\ \mathbf{u}^{\mathrm{cont}}_1\\ \mathbf{u}^{\mathrm{cont}}_2\\ \mathbf{u}^{\mathrm{cont}}_3\end{pmatrix}
\qquad\Longrightarrow\qquad
\langle\mathbf{q}_i,\mathbf{k}_j\rangle = \sum_{m=0}^{3}\langle \mathbf{x}_i, \mathbf{u}^{\mathrm{cont}}_m\rangle\,\langle \mathbf{x}_j, \mathbf{u}^{\mathrm{cont}}_m\rangle .
$$

The score is the inner product of the two content vectors, so it is largest for the token most like the current one. Projecting onto the *positional* rows instead gives a head maximized at $j=i$, by the same argument applied to the position vectors.

:::note The rotation trick
Pair each $(\cos, \sin)$ coordinate and read it as a point in the plane. Position $n$ sits at $\lambda_0(\cos\alpha_0 n, \sin\alpha_0 n)$, and position $n-1$ sits at

$$
\lambda_0\big(\cos(\alpha_0 n - \alpha_0),\ \sin(\alpha_0 n - \alpha_0)\big) = \lambda_0\,\mathbf{R}_{-\alpha_0}\big(\cos\alpha_0 n,\ \sin\alpha_0 n\big),
$$

the same point **rotated by $-\alpha_0$**. So a fixed rotation baked into $\mathbf{W}_Q$ shifts which position the head prefers. Composing one $2\times 2$ rotation per frequency with the positional projection,

$$
\mathbf{W}_Q = \begin{pmatrix}\cos\alpha_0 & \sin\alpha_0 & & \\ -\sin\alpha_0 & \cos\alpha_0 & & \\ & & \cos\alpha_1 & \sin\alpha_1 \\ & & -\sin\alpha_1 & \cos\alpha_1\end{pmatrix}
\begin{pmatrix}\mathbf{u}^{\cos}_0\\ \mathbf{u}^{\sin}_0\\ \mathbf{u}^{\cos}_1\\ \mathbf{u}^{\sin}_1\end{pmatrix},
\qquad \mathbf{W}_K = \begin{pmatrix}\mathbf{u}^{\cos}_0\\ \mathbf{u}^{\sin}_0\\ \mathbf{u}^{\cos}_1\\ \mathbf{u}^{\sin}_1\end{pmatrix}
$$

gives a **previous-token head**, maximal at $j = i-1$. Rotating the other way gives a next-token head. This is the same algebra that makes [[positional-encoding|rotary embeddings]] work, and it is why relative offsets are cheap for a sinusoidal scheme and awkward for a learned lookup table.
:::

## The induction head

Now the target behaviour. Given the prefix $A\,B\,A$, predict $B$. Nothing about $A$ or $B$ is known in advance, and neither may have appeared in training in this role. The model must notice that $A$ occurred before, look at what came *after* it, and copy that. Two layers suffice, and each does one half.

![For the prefix A B A, the first layer matches the final A to the earlier A and records its position. The second layer shifts that address forward to the following B, copies B, and predicts it as the next token.|700](../../../../assets/induction-heads/two-layer-induction.svg)

**Layer 1: find where this token appeared before, and record it.** The head needs to match content, as above, but must avoid the trivial answer of attending to the current position, which is the best content match of all. Combine the two projections, using content to attract and position to repel:

$$
\mathbf{W}_K = \begin{pmatrix}\mathbf{u}^{\mathrm{cont}}_{0:3}\\[2pt] \mathbf{u}^{\cos}_0\\ \mathbf{u}^{\sin}_0\\ \mathbf{u}^{\cos}_1\\ \mathbf{u}^{\sin}_1\end{pmatrix},
\qquad
\mathbf{W}_Q = \begin{pmatrix}\mathbf{u}^{\mathrm{cont}}_{0:3}\\[2pt] -\beta\,\mathbf{u}^{\cos}_0\\ -\beta\,\mathbf{u}^{\sin}_0\\ -\beta\,\mathbf{u}^{\cos}_1\\ -\beta\,\mathbf{u}^{\sin}_1\end{pmatrix}.
$$

The first four rows contribute the content match. The last four contribute the *negated* positional match, which is largest at $j=i$ and therefore subtracts most from the current position. The scalar $\beta$ tunes the two against each other: large enough to overrule the self-match, small enough not to swamp the content signal.

Having found that position, the head must carry it forward. Set the value and output matrices to read the full positional embedding out of the attended token and write it into a fresh subspace $\mathbf{v}_0,\dots,\mathbf{v}_7$, chosen orthogonal to both the content and positional bases so nothing is overwritten:

$$
\mathbf{W}_V = \begin{pmatrix}\mathbf{u}^{\cos}_0\\ \mathbf{u}^{\sin}_0\\ \vdots\\ \mathbf{u}^{\sin}_3\end{pmatrix},
\qquad
\mathbf{W}_O = \begin{pmatrix}\mathbf{v}_0^{\top} & \mathbf{v}_1^{\top} & \cdots & \mathbf{v}_7^{\top}\end{pmatrix}.
$$

After layer 1, position $i$ carries, in the $\mathbf{v}$ subspace, *the position of the previous occurrence of its own token*.

**Layer 2: attend to whatever followed it.** This is the previous-token head run backwards, with the query built from the $\mathbf{v}$ subspace rather than from the position of $i$ itself:

$$
\mathbf{W}_Q = \begin{pmatrix}\cos\alpha_0 & -\sin\alpha_0 & & \\ \sin\alpha_0 & \cos\alpha_0 & & \\ & & \cos\alpha_1 & -\sin\alpha_1 \\ & & \sin\alpha_1 & \cos\alpha_1\end{pmatrix}
\begin{pmatrix}\mathbf{v}_0\\ \mathbf{v}_1\\ \mathbf{v}_2\\ \mathbf{v}_3\end{pmatrix},
\qquad
\mathbf{W}_K = \begin{pmatrix}\mathbf{u}^{\cos}_0\\ \mathbf{u}^{\sin}_0\\ \mathbf{u}^{\cos}_1\\ \mathbf{u}^{\sin}_1\end{pmatrix}.
$$

The query says "the position recorded in my $\mathbf{v}$ slots, rotated forward by one", the key says "my own position", and the two match at exactly the successor of the earlier occurrence. On $A\,B\,A$ the final position attends to the $B$, and copying it out predicts $B$.

:::note What the circuit demonstrates
The behaviour is **general over the tokens**, not memorized for particular ones. The matrices contain no $A$ and no $B$: they implement "find a repeat, copy its continuation" for any pair. That is why induction heads are read as a mechanism for **in-context learning**, the ability to pick up a pattern from the prompt itself rather than from the weights.

Note also what each layer contributes and why one layer cannot. A single head can match content or match position, and even combine them additively, but it cannot use the *result* of a lookup as the query for a second lookup. Composing two heads through the residual stream is exactly what buys the indirection, and it is the smallest instance of the general point that depth in a transformer buys sequential steps of reasoning where width buys parallel ones.
:::

## What hand-design is and is not evidence for

These constructions prove existence, not necessity. They say a two-layer attention-only transformer *can* implement copy-from-context, so the observed behaviour needs no exotic explanation. They do not say a trained model implements it this way, though empirically the pattern is common enough that heads matching this description are found in real models by [ablation and attention-pattern analysis](https://transformer-circuits.pub/2021/framework/index.html).

The same caveat applies as everywhere in [[representational-capacity]]: capacity is not learnability. What the constructions genuinely settle is that a mechanism exists at this depth, which turns "how could it possibly do that" into the sharper question of whether gradient descent finds it.
