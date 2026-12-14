---
title: Mean shift
type: concept
created: 2026-12-12
updated: 2026-12-12
tags: [probability, optimization]
status: draft
sources: ["src:daf8e63832"]
---

# Mean shift

**Mean shift** clusters data by finding the peaks of its density. It estimates the density from the points themselves, lets every point climb uphill to a peak, and calls the points that reach the same peak a cluster. The number of clusters is an outcome rather than an input. [[k-means|K-means]] needs $K$ in advance, while mean shift has a single hyperparameter, the **bandwidth** $h$, which sets how smooth the estimated density is. Fukunaga and Hostetler introduced it in 1975, and Comaniciu and Meer made it a standard tool for image segmentation in 2002.

Mean shift is **non-parametric**: it fits no model with a fixed number of parameters, and the data itself, all of it, is the model. Its density estimate comes first.

## Kernel density estimation

A histogram estimates a density by counting points in bins, and its result depends on where the bin edges fall. **Kernel density estimation** (KDE) removes the edges. It places a small bump, the **kernel** $K$, on every data point $\mathbf{x}_1, \dots, \mathbf{x}_N \in \mathbb{R}^D$ and averages the bumps:

$$
\hat{p}(\mathbf{x}) = \frac{1}{N} \sum_{i=1}^{N} \frac{1}{h^D}\, K\!\left(\frac{\mathbf{x} - \mathbf{x}_i}{h}\right)
$$

The bandwidth $h$ scales every bump's width, and the factor $1/h^D$ keeps its area at one when it is stretched. The usual kernel is the standard Gaussian $K(\mathbf{u}) = (2\pi)^{-D/2} \exp(-\lVert \mathbf{u} \rVert^2 / 2)$. With it, the estimate is an average of $N$ Gaussians, one centred on each data point, all with covariance $h^2 \mathbf{I}$:

$$
\hat{p}(\mathbf{x}) = \frac{1}{N} \sum_{i=1}^{N} \frac{1}{(2\pi h^2)^{D/2}} \exp\!\left(-\frac{\lVert \mathbf{x} - \mathbf{x}_i \rVert^2}{2h^2}\right) = \frac{1}{N} \sum_{i=1}^{N} \mathcal{N}(\mathbf{x};\ \mathbf{x}_i, h^2 \mathbf{I})
$$

:::proof A kernel density estimate is a valid density
A function is a probability density when it is non-negative and integrates to one. Suppose the kernel has both properties: $K(\mathbf{u}) \geq 0$ and $\int K(\mathbf{u})\, d\mathbf{u} = 1$. Then every term of the estimate is non-negative, and so is their average. For the integral, substitute $\mathbf{u} = (\mathbf{x} - \mathbf{x}_i)/h$ in each term. Then $d\mathbf{x} = h^D\, d\mathbf{u}$, which cancels the factor $1/h^D$:

$$
\int \frac{1}{h^D}\, K\!\left(\frac{\mathbf{x} - \mathbf{x}_i}{h}\right) d\mathbf{x} = \int K(\mathbf{u})\, d\mathbf{u} = 1
$$

Each term is a density, and an average of densities is a density.
:::

The Gaussian is not the only choice. The **Epanechnikov kernel** $K(\mathbf{u}) \propto 1 - \lVert \mathbf{u} \rVert^2$ for $\lVert \mathbf{u} \rVert \leq 1$ (zero outside) has the smallest mean squared error of all kernels in the classical analysis. The **flat kernel**, constant on the unit ball, makes the estimate a count of the points within distance $h$. Kernels with bounded support are faster, because only nearby points contribute.

The bandwidth matters far more than the kernel. Here are three estimates from the same $60$ samples, drawn from a mixture of two Gaussians whose true density is dashed:

```notebook clustering/explore.py
cells: kde, kde_bandwidths
```

With $h = 0.1$ the bumps are narrower than the gaps between samples, and the estimate has a peak at nearly every point. With $h = 1.5$ the bumps are wider than the gap between the two groups, and the two peaks merge into one. At $h = 0.4$ the estimate follows the true density. A small $h$ gives an estimate with little bias and high variance, and a large $h$ the reverse, which is the [[bias-variance-tradeoff]] with $h$ as the dial.

A kernel density estimate is a [[gaussian-mixture-models|Gaussian mixture]] with one component per data point. The components' means are fixed at the data, they share the covariance $h^2 \mathbf{I}$, and their weights are all $1/N$. A fitted Gaussian mixture is the parametric opposite: a few components, each with its mean, covariance and weight learned by EM.

## Climbing the density

The peaks of $\hat{p}$, its **modes**, are where its gradient vanishes. With the Gaussian kernel, differentiating each term brings down a factor $(\mathbf{x}_i - \mathbf{x})/h^2$. Write $w_i(\mathbf{x}) = \mathcal{N}(\mathbf{x}; \mathbf{x}_i, h^2 \mathbf{I})$ for the weight of data point $i$ seen from $\mathbf{x}$:

$$
\nabla \hat{p}(\mathbf{x}) = \frac{1}{N h^2} \sum_{i=1}^{N} w_i(\mathbf{x})\,(\mathbf{x}_i - \mathbf{x})
= \frac{1}{N h^2} \left(\sum_{i=1}^{N} w_i(\mathbf{x})\right) \bigl(\mathbf{m}(\mathbf{x}) - \mathbf{x}\bigr)
$$

The second form pulls out the total weight and leaves

$$
\mathbf{m}(\mathbf{x}) = \frac{\sum_{i=1}^{N} w_i(\mathbf{x})\, \mathbf{x}_i}{\sum_{i=1}^{N} w_i(\mathbf{x})}
$$

the **weighted mean** of the data around $\mathbf{x}$, where nearby points count most. The difference $\mathbf{m}(\mathbf{x}) - \mathbf{x}$ is the **mean shift vector**, and since the total weight is positive, it points in the direction of the gradient. Moving $\mathbf{x}$ to $\mathbf{m}(\mathbf{x})$ is therefore a step of [[gradient-descent|gradient ascent]] on the density. Its step size is not a hyperparameter. Since $\frac{1}{N}\sum_i w_i(\mathbf{x}) = \hat{p}(\mathbf{x})$, the step $\mathbf{x} \leftarrow \mathbf{m}(\mathbf{x})$ equals $\mathbf{x} + \eta\, \nabla \hat{p}(\mathbf{x})$ with

$$
\eta = \frac{h^2}{\hat{p}(\mathbf{x})}
$$

The steps are large where the density is low and shrink as a point nears a peak, where they would otherwise overshoot. Comaniciu and Meer proved that the density increases at every step, for the Gaussian kernel and others like it.

The update has the same shape as EM for a mixture. Treat the KDE as the mixture of $N$ Gaussians described above, and $w_i(\mathbf{x}) / \sum_j w_j(\mathbf{x})$ is the responsibility of component $i$ for the point $\mathbf{x}$. The new position is the responsibility-weighted mean, just as in the M-step of EM. Carreira-Perpiñán (2007) made this exact: Gaussian mean shift is an EM algorithm.

## The algorithm

Mean shift runs this climb from every data point:

1. Start a copy of every data point.
2. Move every copy to the weighted mean $\mathbf{m}$ of the data around it. The data points themselves stay where they are, since they define the density.
3. Repeat until no copy moves.
4. Merge the copies that ended at the same place, up to a small tolerance, into one mode. Each data point belongs to the cluster of the mode its copy reached.

```notebook clustering/explore.py
cells: mean_shift
```

Here are the paths of all 300 points from the K-means page, at three bandwidths:

```notebook clustering/explore.py
cells: mean_shift_paths
```

With $h = 1$ the density has three peaks and mean shift finds the three groups without being told how many there are. With $h = 0.4$ it also gives an isolated point on the right a cluster of its own: at that bandwidth no other point is close enough to pull it away. That is often the desired behaviour, since an outlier does not drag a cluster centre towards itself as it would in K-means. With $h = 2.5$ the density is a single hill, and everything ends in one cluster. A larger bandwidth gives a smoother density, and a smoother density has fewer peaks, so it generally gives fewer clusters.

The clusters of mean shift are the **basins of attraction** of the peaks, the sets of points whose climbs end at the same mode. Unlike the Voronoi cells of K-means, a basin need not be convex, so mean shift can find clusters of any shape that the density separates.

### The cost

Each step of each copy sums over all $N$ data points, so one iteration costs $\mathcal{O}(N^2 D)$, against $\mathcal{O}(NKD)$ for K-means. That is the bottleneck. A kernel with bounded support helps, together with a spatial index that finds the points within distance $h$ without scanning the rest. So does running the climb from only a sample of starting points, or from the centres of a grid of bins. The image segmentation below finds its modes from $1{,}500$ sampled pixel colours, and then gives every pixel the mode closest to its colour:

```notebook clustering/explore.py
cells: mean_shift_image
```

At $h = 0.06$ the colour density has $8$ peaks: the segmentation separates two shades of the background and splits the face into several tones. At $h = 0.1$, four peaks remain, close to the $K = 4$ segmentation by K-means on the same image. Here, though, the number of segments came from the bandwidth. Comaniciu and Meer segment in a joint space of position and colour, with a separate bandwidth for each, so that a segment must be similar in colour and connected in the image.

### Compared with K-means

| | K-means | Mean shift |
| --- | --- | --- |
| Input | the number of clusters $K$ | the bandwidth $h$ |
| Clusters | Voronoi cells, always convex | basins of attraction of density peaks, any shape |
| Outliers | pull their centroid towards them | form small clusters of their own |
| Cost per iteration | $\mathcal{O}(NKD)$ | $\mathcal{O}(N^2 D)$ |
| Result | depends on the initialization | deterministic for a given $h$ |

The single global bandwidth is mean shift's own weakness. A dense region needs a small $h$ to resolve its structure, and a sparse region needs a large one to avoid splitting into noise, so one $h$ for the whole space is a compromise. Variants that adapt the bandwidth to the local density of the data exist for that reason.
