---
title: Hadamard product
type: concept
created: 2026-07-17
updated: 2026-07-18
tags: [linear-algebra, math]
status: mature
sources: ["src:9a8fd197b8"]
---

# Hadamard product

The **Hadamard product** is the operation most people think matrix multiplication is, right up until they learn matrix multiplication: line two matrices up and multiply entry by entry. It is also called the **elementwise product**, which is the more honest name, since elementwise multiplication is the entire definition.

It is defined only for two matrices of the *same* shape. For $\mathbf{A}, \mathbf{B} \in \mathbb{R}^{m \times n}$ the product is another $m \times n$ matrix $\mathbf{C} = \mathbf{A} \odot \mathbf{B}$, whose entry in row $i$, column $j$ is the product of the two entries sitting in that position:

$$
(\mathbf{A} \odot \mathbf{B})_{ij} = a_{ij}\,b_{ij},
$$

where $a_{ij}$ denotes the entry of $\mathbf{A}$ in row $i$, column $j$. Written out in full for $3 \times 3$ matrices:

$$
\mathbf{A} \odot \mathbf{B} =
\begin{bmatrix}
a_{11} & a_{12} & a_{13} \\
a_{21} & a_{22} & a_{23} \\
a_{31} & a_{32} & a_{33}
\end{bmatrix}
\odot
\begin{bmatrix}
b_{11} & b_{12} & b_{13} \\
b_{21} & b_{22} & b_{23} \\
b_{31} & b_{32} & b_{33}
\end{bmatrix}
=
\begin{bmatrix}
a_{11}b_{11} & a_{12}b_{12} & a_{13}b_{13} \\
a_{21}b_{21} & a_{22}b_{22} & a_{23}b_{23} \\
a_{31}b_{31} & a_{32}b_{32} & a_{33}b_{33}
\end{bmatrix}
$$

Note what the definition does not say: nothing is summed, and no entry of $\mathbf{A}$ ever meets an entry of $\mathbf{B}$ from a different position. That is precisely how it differs from the ordinary [[matrix-multiplication|matrix product]], whose entry $(i,j)$ is the inner sum $\sum_k a_{ik}b_{kj}$ of a whole row of $\mathbf{A}$ against a whole column of $\mathbf{B}$.

:::example A $3 \times 3$ Hadamard product
$$
\begin{bmatrix}
1 & 4 & 7 \\
2 & 3 & 8 \\
9 & 5 & 6
\end{bmatrix}
\odot
\begin{bmatrix}
6 & 5 & 8 \\
3 & 2 & 9 \\
7 & 4 & 1
\end{bmatrix}
=
\begin{bmatrix}
6 & 20 & 56 \\
6 & 6 & 72 \\
63 & 20 & 6
\end{bmatrix}
$$

Each entry of the result is the product of the two entries in the same position: $1 \cdot 6 = 6$ in the corner, $4 \cdot 5 = 20$ next to it, and so on.
:::

Beginners in NumPy often multiply two matrices by writing the following, and get exactly the example above:

```python
import numpy as np

A = np.array([[1,4,7],[2,3,8],[9,5,6]])
B = np.array([[6,5,8],[3,2,9],[7,4,1]])
A * B
```

```text
array([[ 6, 20, 56],
       [ 6,  6, 72],
       [63, 20,  6]])
```

As you might notice, this is the Hadamard product, not the matrix product. The `*` operator on arrays is `np.multiply(A, B)` under the hood, so it always multiplies entrywise. If you really want the ordinary matrix product you need the `@` operator or `np.matmul(A, B)`.

The same-shape requirement also shows up in code. Try the elementwise product on arrays of different shapes and NumPy answers with `ValueError: operands could not be broadcast together with shapes (2,2) (3,3)`. So the Hadamard product only works when $\mathbf{A}$ and $\mathbf{B}$ have the same shape, with one practical exception visible in that error message: NumPy will first try broadcasting, stretching one operand to match the shape of the other. That is a convenience of the library, not a loosening of the definition.

## Properties

Every entry of a Hadamard product is an independent scalar product, so the operation inherits the algebra of scalar multiplication wholesale. For $\mathbf{A}, \mathbf{B}, \mathbf{C} \in \mathbb{R}^{m \times n}$:

- **Commutative:** $\mathbf{A} \odot \mathbf{B} = \mathbf{B} \odot \mathbf{A}$, since entry $(i,j)$ of either side is $a_{ij}b_{ij}$.
- **Associative:** $(\mathbf{A} \odot \mathbf{B}) \odot \mathbf{C} = \mathbf{A} \odot (\mathbf{B} \odot \mathbf{C})$, both sides having entries $a_{ij}b_{ij}c_{ij}$.
- **Distributive over addition:** $\mathbf{A} \odot (\mathbf{B} + \mathbf{C}) = \mathbf{A} \odot \mathbf{B} + \mathbf{A} \odot \mathbf{C}$, from the scalar law $a_{ij}(b_{ij} + c_{ij}) = a_{ij}b_{ij} + a_{ij}c_{ij}$ applied entry by entry.

Each identity is proved by writing out a single entry and appealing to the corresponding scalar law, and that is the whole reason they hold: with no interaction between entries, there is nothing that could break them.

The commutativity deserves a second look, because the ordinary matrix product does not have it: $\mathbf{A}\mathbf{B} \neq \mathbf{B}\mathbf{A}$ in general. The contrast is diagnostic. Swapping the operands of $\mathbf{A}\mathbf{B}$ changes which row meets which column, so the sums change. Swapping the operands of $\mathbf{A} \odot \mathbf{B}$ only reorders the two scalar factors inside each entry, and scalar multiplication does not care about order. Whatever algebraic trouble a matrix computation runs into, it will not come from an elementwise step.

Two small facts fall out of the entrywise picture. The all-ones matrix is the identity element, $\mathbf{A} \odot \mathbf{1} = \mathbf{A}$, and for vectors the [[inner-product|dot product]] is a Hadamard product followed by a sum over the entries, $\mathbf{x}^\top\mathbf{y} = \sum_i x_i y_i$.

## Where it shows up in ML

The elementwise product is how networks gate and mask. A **gate** is a vector $\mathbf{g} \in [0,1]^n$ of multipliers applied entrywise to another vector, $\mathbf{g} \odot \mathbf{h}$: entries of $\mathbf{g}$ near one pass their entry of $\mathbf{h}$ through, entries near zero block it. The [[long-short-term-memory|LSTM]] is built from three such gates, each a sigmoid output multiplied $\odot$-wise onto the cell state or a candidate update, and dropout is the same move with a random $\{0,1\}$ mask in place of a learned gate.

The same operation sits at the centre of the backward pass. Propagating an error signal back through a layer multiplies it entrywise by the activation derivative, which [[backpropagation]] writes as

$$
\boldsymbol{\delta}_{\mathbf{a}} = \boldsymbol{\delta} \odot \phi'(\mathbf{a}),
$$

where $\mathbf{a} = \mathbf{W}\mathbf{z} + \mathbf{b}$ is the layer's pre-activation, $\phi$ the activation function, and $\boldsymbol{\delta}$ the error signal at the layer's output. The factor $\phi'(\mathbf{a})$ is a gate in the sense above: for $\mathrm{ReLU}$ it is $1$ where the pre-activation was positive and $0$ elsewhere, so the backward pass reuses the routing decisions the forward pass already made.

Worth landing, because it makes two pictures one: multiplying a vector by a diagonal matrix *is* a Hadamard product, $\mathrm{diag}(\boldsymbol{\chi})\,\mathbf{v} = \boldsymbol{\chi} \odot \mathbf{v}$. The Jacobian of a componentwise activation is exactly the diagonal matrix $\mathrm{diag}(\phi'(\mathbf{a}))$, so the vector-Jacobian step in the [[backpropagation#the-layer-jacobian|backpropagation recurrence]] and the $\odot$ in the equation above are the same computation. The gate picture and the Jacobian picture describe one thing.
