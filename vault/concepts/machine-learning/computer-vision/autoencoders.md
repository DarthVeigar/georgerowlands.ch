---
title: Autoencoders
type: concept
created: 2026-08-29
updated: 2026-12-12
tags: [generative, embeddings, training, theory]
status: draft
sources: ["src:1bdf5336f0", "src:f8de44d159"]
---

# Autoencoders

Deep learning is good at learning meaningful representations. A neural network can be read as an encoder that extracts features composed with an estimator that predicts from them. **Autoencoders** learn those representations without labels, and the idea is deceptively simple: train a network to reconstruct its own input through a bottleneck, which forces it to find a compressed representation.

An autoencoder has two parts. An **encoder** $g_\phi: \mathbb{R}^D \to \mathbb{R}^d$ maps high-dimensional input $\mathbf{x} \in \mathbb{R}^D$ to a lower-dimensional latent representation $\mathbf{z} \in \mathbb{R}^d$ with $d \ll D$, and a **decoder** $f_\theta: \mathbb{R}^d \to \mathbb{R}^D$ tries to rebuild the input from that compressed code:

$$
\mathbf{z} = g_\phi(\mathbf{x}), \qquad \hat{\mathbf{x}} = f_\theta(\mathbf{z}) = f_\theta(g_\phi(\mathbf{x}))
$$

![An input compressed by the encoder into a narrow latent layer and expanded back out by the decoder into a reconstruction.](../../../assets/autoencoders/autoencoder.png)

Training minimizes the reconstruction error between input and reconstruction, usually mean squared error but in principle any loss suited to the data:

$$
L(\theta,\phi) = \frac{1}{n}\sum_{i=1}^{n}\lVert\mathbf{x}_i - f_\theta(g_\phi(\mathbf{x}_i))\rVert^2
$$

The bottleneck, $d \ll D$, is what does the work. It forces the encoder to keep whatever is most useful for reconstruction and discard the rest. This is close to [[principal-component-analysis|principal component analysis]], which also reduces dimensionality, except that PCA is restricted to linear projections while an autoencoder can learn non-linear ones by adding activation functions.

How close the two really are is the subject of [[linear-autoencoders]], which shows that the optimal **linear** autoencoder is exactly PCA.

## Measuring reconstruction

Making "good reconstruction" precise needs a **distortion measure**, or loss, scoring a single reconstruction:

$$
L: \mathbb{R}^D \times \mathbb{R}^D \to \mathbb{R}, \qquad (\mathbf{x}, \hat{\mathbf{x}}) \mapsto L(\mathbf{x}, \hat{\mathbf{x}})
$$

Without domain knowledge the default is the **quadratic loss**

$$
L(\mathbf{x}, \hat{\mathbf{x}}) = \frac{1}{2}\lVert\mathbf{x} - \hat{\mathbf{x}}\rVert^2
$$

which is a convenient choice rather than the only one. For binary data the log loss, or [[entropy#relation-to-cross-entropy-kl-and-perplexity|cross entropy]], is more natural.

A loss scores one example, and what matters is the average, the **risk**. Averaging needs a distribution, so assume the data is drawn independently from some fixed but unknown $p$, written $\mathbf{x} \sim p$.

The reconstruction of a point is $\hat{\mathbf{x}} = f_\theta(g_\phi(\mathbf{x}))$, and the composition $f_\theta \circ g_\phi$ is the **reconstruction map**. Ideally it would be the identity, but that is impossible through a bottleneck of dimension $d < D$ unless the data happens to lie exactly on a $d$-dimensional subspace.

What we would like to minimize is the **expected risk**, also called the population or true risk:

$$
R = \mathbb{E}_{\mathbf{x} \sim p}\big[L(\mathbf{x}, f_\theta(g_\phi(\mathbf{x})))\big]
$$

which cannot be evaluated, since $p$ is unknown. What can be minimized is the **empirical risk**, the average over the sample actually held:

$$
R_{\text{emp}} = \mathbb{E}_{\mathbf{x} \sim S}\big[L(\mathbf{x}, f_\theta(g_\phi(\mathbf{x})))\big] = \frac{1}{n}\sum_{i=1}^{n}L\big(\mathbf{x}_i, f_\theta(g_\phi(\mathbf{x}_i))\big)
$$

where $\mathbb{E}_{\mathbf{x} \sim S}$ averages over $S = \{\mathbf{x}_1, \dots, \mathbf{x}_n\}$. The empirical risk is a Monte Carlo estimate of the expected risk, converging to it as $n$ grows.

## Non-linear autoencoders

Everything on [[linear-autoencoders]] uses linear maps, and it ends with a complete answer: the optimum is the projection onto the principal subspace. A **non-linear autoencoder** lets $g_\phi$ and $f_\theta$ be non-linear, typically neural network layers with non-linear activations.

Since the non-linear functions include the linear ones, a non-linear autoencoder can always match and usually beat the best linear one. It can bend the latent subspace into a curved manifold, capturing structure no flat projection can.

The catch is optimization. Linear autoencoders are solved globally by the PCA theorem, while non-linear ones are trained by [[gradient-descent|gradient descent]] with no global guarantee, so a poorly optimized non-linear autoencoder can end up worse than the linear optimum.

:::note From autoencoders to matrix factorization
The linear autoencoder learns a one-sided rank-$d$ map, reconstructing every point through the projection $\mathbf{P} = \mathbf{V}\mathbf{W}$. A closely related model frees both sides and factors the whole data matrix as $\mathbf{A} \approx \mathbf{U}\mathbf{V}^\top$ at rank $k$.

When the matrix is fully observed this is solved by the truncated [[singular-value-decomposition|SVD]], the same eigenvector and singular value machinery in another guise. When it is only partially observed it becomes matrix completion, the basis of recommender systems, where the rank constraint is exactly what allows the missing entries to be filled in.
:::

## What makes a good representation

Before going further it is worth asking what makes a representation good. Three properties matter.

- **Informative.** The original input should be reconstructible from the representation with high fidelity. A representation that discards too much is useless downstream, so this is what guarantees the code captures the essential structure.
- **Disentangled.** Each component should correspond to a distinct, interpretable feature. For face images, separate dimensions might independently control age, gender or expression, which makes the representation interpretable and easy to manipulate.
- **Robust.** Small perturbations of the input should not change the representation drastically, and small changes in the representation should produce smooth, meaningful changes in the output. This matters for generalization and stops the model memorizing noise.

Traditional autoencoders are built to be informative, since that is what the reconstruction objective asks for. They struggle with the other two. The latent space of a standard autoencoder can be irregular and discontinuous, which makes generating new samples or interpolating between points unreliable: different regions may correspond to very different data, and some regions to no valid data at all.

An extra loss term can also build a property in directly, when the task says which regularity the code should have.

:::example A latent space that is smooth in time
LEMO (Zhang et al., 2021) cleans up noisy 3D human motion captured with a single depth camera, using what it learned from high-quality motion capture. A body pose is represented by $N$ markers on the body surface. The velocities of all markers at one frame form a vector of $3N$ numbers, and stacking them over $T$ frames gives a $3N \times T$ array, which a convolutional autoencoder treats like an image.

The training loss adds a smoothness term on the latent sequence to the reconstruction error:

$$
L = L_{\mathrm{rec}} + L_{\mathrm{smooth}}, \qquad L_{\mathrm{smooth}} = \sum_{t=1}^{T-2}\lVert\mathbf{z}_{t+1} - \mathbf{z}_t\rVert^2
$$

where $\mathbf{z}_t$ is the latent code at time step $t$. Trained on clean motion capture, the codes of natural motion change slowly over time. For a noisy capture, the motion is optimized until its latent sequence is smooth as well, which removes the jitter while keeping the movement natural. The autoencoder has become a **motion prior**, a model of which motions are plausible.
:::

That gap is what [[variational-autoencoders|variational autoencoders]] set out to close.

## The infomax principle

One classical approach to informativeness is the **infomax principle**, introduced by Linsker in 1988, which says to maximize the [[mutual-information|mutual information]] $I(X;Z)$ between the input and the learned representation.

Mutual information measures how much knowing one variable says about another, defined as the reduction in uncertainty about $X$ once $Z$ is observed:

$$
I(X;Z) = H[X] - H[X \mid Z]
$$

with $H[X]$ the [[entropy]] of $X$ and $H[X \mid Z]$ the conditional entropy remaining after observing $Z$.

Let $\mathcal{H} = \{\mathrm{enc}_\theta: \mathcal{X} \to \mathcal{Z} \mid \theta \in \Theta\}$ be a parameterized family of encoders. Given a random variable $X$ with range in $\mathcal{X}$ and a conditional density $p(\mathbf{x} \mid \mathbf{z})$, infomax says the best encoder is

$$
\arg\max_\theta I\big(X;\ \mathrm{enc}_\theta(X)\big)
$$

To work with this, write the mutual information in terms of densities:

$$
I(X;Z) = \mathbb{E}_{p(\mathbf{x},\mathbf{z})}\left[\log\frac{p(\mathbf{x},\mathbf{z})}{p(\mathbf{x})p(\mathbf{z})}\right] = \mathbb{E}_{p(\mathbf{x},\mathbf{z})}[\log p(\mathbf{x} \mid \mathbf{z})] - \mathbb{E}_{p(\mathbf{x})}[\log p(\mathbf{x})]
$$

using $p(\mathbf{x},\mathbf{z}) = p(\mathbf{x} \mid \mathbf{z})p(\mathbf{z})$. So mutual information measures how far the conditional differs from the marginal.

For a finite sample the quantity is approximated through the **variational characterization of mutual information**, which gives a lower bound for any conditional $q(\mathbf{x} \mid \mathbf{z})$:

$$
I(X;Z) \geq \mathbb{E}_{p(\mathbf{x},\mathbf{z})}[\log q(\mathbf{x} \mid \mathbf{z})] - \mathbb{E}_{p(\mathbf{x})}[\log p(\mathbf{x})]
$$

with equality when $q(\mathbf{x} \mid \mathbf{z}) = p(\mathbf{x} \mid \mathbf{z})$, the supremum over all $q$ achieving it. Maximizing over the encoder parameters therefore maximizes a lower bound on the mutual information, and since the second term does not involve the encoder, only the first matters:

$$
I\big(X;\ \mathrm{enc}_\theta(X)\big) \approx \sum_{i \leq n}\mathbb{E}_{Z \mid \mathbf{x}_i}\big[\log p(\mathbf{x}_i \mid Z)\big]
$$

which asks the encoder to preserve as much information about the input as it can.

Infomax alone is not enough. It guarantees informativeness by construction and says nothing about disentanglement or robustness. Worse, if $\mathcal{X}$ and $\mathcal{Z}$ are both rich enough, the mutual information can be maximized trivially by any bijection between them, which copies the input into the latent space without learning any structure at all. Something must constrain the representation as well as fill it, and that is the role the prior plays in a [[variational-autoencoders|variational autoencoder]].
