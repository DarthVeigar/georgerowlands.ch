---
title: K-means
type: concept
created: 2026-12-12
updated: 2026-12-13
tags: [optimization, probability]
status: draft
sources: ["src:daf8e63832"]
---

# K-means

**K-means** splits $N$ unlabelled points into $K$ groups and summarizes each group by a single point, its **centroid**: the mean of the points in the group. It is the standard first answer to **clustering**, finding groups in data that comes without labels. Stuart Lloyd devised it at Bell Labs in 1957 to compress signals (published only in 1982), and MacQueen gave it its name and studied its convergence in 1967. The same few lines of code segment images, compress them, flag anomalies and organize the features of deep networks.

The data are points $\mathbf{x}_1, \dots, \mathbf{x}_N \in \mathbb{R}^D$: pixel colours, measurements, or learned features. K-means looks for $K$ centroids $\boldsymbol{\mu}_1, \dots, \boldsymbol{\mu}_K \in \mathbb{R}^D$ and an assignment $z_i \in \{1, \dots, K\}$ of every point to one of them.

## The algorithm

K-means alternates two steps, each of which is easy given the result of the other:

1. **Initialize** the $K$ centroids, for example as $K$ data points chosen at random.
2. **Assignment step:** give every point to its nearest centroid.
3. **Update step:** move every centroid to the mean of the points assigned to it.
4. Repeat steps 2 and 3 until the assignments stop changing, or in practice until no centroid moves by more than a small tolerance $\epsilon$.

![K-means as a loop. After the centroids are initialized, the assignment step gives every point its nearest centroid and hands the assignments z to the update step, which moves every centroid to the mean of its points and hands the centroids back, until no assignment changes.|720](../../../assets/k-means/k-means-loop.webp)

In symbols, the assignment step and the update step are

$$
z_i = \arg\min_{k} \lVert \mathbf{x}_i - \boldsymbol{\mu}_k \rVert_2^2
\qquad\text{and}\qquad
\boldsymbol{\mu}_k = \frac{\sum_{i=1}^{N} r_{ik}\, \mathbf{x}_i}{\sum_{i=1}^{N} r_{ik}}, \qquad r_{ik} = \begin{cases} 1 & \text{if } z_i = k, \\ 0 & \text{otherwise.} \end{cases}
$$

The indicator $r_{ik}$ answers "does point $i$ belong to cluster $k$?", so the numerator sums the points of cluster $k$ and the denominator counts them. The two steps are often called the **E-step** and the **M-step**, after the expectation maximization algorithm of [[gaussian-mixture-models|Gaussian mixture models]]. That is no accident: K-means is a limiting case of EM, as a section below shows.

In NumPy the whole algorithm, with two ways of initializing it, is a few lines:

```notebook clustering/explore.py
cells: kmeans
```

Here is a run on 300 points drawn around three centres, from a start with two centroids in the same group. The background colours show which centroid owns each part of the plane:

```notebook clustering/explore.py
cells: kmeans_steps
```

The green and purple centroids both start in the top cluster, and the blue one in the right cluster. Green's region still reaches down over the left cluster, so the first update pulls green to the middle of those points, and after four iterations each centroid sits in the middle of its own cluster. The quantity on the right, which falls from $1587$ to $248.5$, is the loss that K-means minimizes, explained in the next section.

The regions in the background are straight-edged because of how "nearest" works. A point $\mathbf{x}$ is closer to $\boldsymbol{\mu}_j$ than to $\boldsymbol{\mu}_k$ when $\lVert \mathbf{x} - \boldsymbol{\mu}_j \rVert^2 < \lVert \mathbf{x} - \boldsymbol{\mu}_k \rVert^2$. Expanding both sides, the $\lVert \mathbf{x} \rVert^2$ terms cancel and what remains is linear in $\mathbf{x}$:

$$
2\,(\boldsymbol{\mu}_k - \boldsymbol{\mu}_j)^\top \mathbf{x} \ <\ \lVert \boldsymbol{\mu}_k \rVert^2 - \lVert \boldsymbol{\mu}_j \rVert^2
$$

The boundary between two clusters is therefore a line (a hyperplane in $D$ dimensions), the perpendicular bisector of the two centroids. Each cluster's region is an intersection of half-spaces, a convex polygon called a **Voronoi cell**. This is the shape restriction behind most of K-means' failures: a cluster can never wrap around another, and the clusters it finds are always convex pieces of space.

## What K-means minimizes

The two steps decrease a single number, the **distortion** or **within-cluster sum of squares** (WCSS):

$$
L(\mathbf{z}, \boldsymbol{\mu}) = \sum_{i=1}^{N} \sum_{k=1}^{K} r_{ik}\, \lVert \mathbf{x}_i - \boldsymbol{\mu}_k \rVert_2^2
$$

It is the total squared distance from every point to the centroid that represents it. K-means minimizes it by **coordinate descent**, holding one block of variables fixed and minimizing exactly over the other:

- **The assignment step minimizes $L$ over $\mathbf{z}$ with the centroids fixed.** The loss is a sum of one term per point, and each point's term is smallest when $r_{ik} = 1$ for its nearest centroid.
- **The update step minimizes $L$ over $\boldsymbol{\mu}$ with the assignments fixed.** Now the loss separates over clusters, and the part that depends on $\boldsymbol{\mu}_k$ is a convex quadratic, minimized where its gradient is zero.

Setting that gradient to zero gives exactly the mean:

$$
\frac{\partial L}{\partial \boldsymbol{\mu}_k} = -2 \sum_{i=1}^{N} r_{ik}\,(\mathbf{x}_i - \boldsymbol{\mu}_k) = \mathbf{0}
\quad\Longrightarrow\quad
\boldsymbol{\mu}_k = \frac{\sum_{i} r_{ik}\,\mathbf{x}_i}{\sum_{i} r_{ik}}
$$

The mean is the point that minimizes the total squared distance to a set of points, and that is why K-means uses means and squared Euclidean distance together.

:::proof K-means stops after finitely many iterations
Write $L_t$ for the loss after the $t$-th update step. At that moment the centroids are the means of the current partition $P_t$ of the points into clusters, so $L_t$ is determined by $P_t$ alone.

Suppose the next assignment step changes the partition. Break ties in favour of the current cluster, so a point only moves if some other centroid is strictly closer. Then the assignment step strictly lowers the loss, and the update step that follows cannot raise it:

$$
L_{t+1} \ \leq\ L(P_{t+1}, \boldsymbol{\mu}^{(t)}) \ <\ L(P_t, \boldsymbol{\mu}^{(t)}) \ =\ L_t
$$

So $L_t$ strictly decreases for as long as the partition changes, and no partition can come back, since it would bring back its own value of $L$. There are at most $K^N$ partitions, so the partition must stop changing after finitely many iterations, and then the centroids stop moving too.
:::

The proof gives convergence, but not to the best answer. Every iteration only moves downhill, so K-means stops at a **local minimum** of $L$: no single reassignment or centroid move helps, but a better clustering may exist elsewhere. Finding the global minimum is NP-hard in general (see [[np-completeness]]), so no efficient algorithm is expected to solve it exactly.

Each iteration costs $\mathcal{O}(NKD)$. The assignment step dominates, since it computes all $NK$ distances in $D$ dimensions, while the update step only sums each point into one mean, which costs $\mathcal{O}(ND)$. Most runs settle within a few dozen iterations. Inputs that need exponentially many iterations exist, but they are artificial.

## Initialization and restarts

Where K-means ends up depends on where it starts. The next figure clusters six well-separated groups with $K = 6$, 200 times, each time from six data points chosen at random:

```notebook clustering/explore.py
cells: local_optima
```

The run on the left found the obvious answer, with $L = 176$. The other two got stuck. In each of them one centroid sits between two groups and covers both, while another group is split between two centroids. Neither centroid can escape on its own. Moving the shared centroid into one of its groups would leave the other group's points far from everything, and the two centroids in the split group each own half of it, so neither has a reason to leave. Started from random points, only $62\%$ of the 200 runs reached $L = 176$.

Two fixes are standard, and they combine:

- **Restarts:** run K-means several times from different starts and keep the result with the lowest $L$. This is cheap and safe, since $L$ is the quantity being minimized and can be compared directly.
- **k-means++** (Arthur and Vassilvitskii, 2007) spreads the initial centroids out. It picks the first centroid uniformly from the data. Each further centroid is a data point drawn with probability proportional to $d(\mathbf{x}_i)^2$, its squared distance to the nearest centroid chosen so far. Points in a group that already has a centroid are unlikely picks, so every group tends to get its own. Here it reached the best clustering in $84\%$ of runs, and it comes with a guarantee: the expected loss of its starting point alone is within a factor $\mathcal{O}(\log K)$ of the optimum.

A practical snag is the **empty cluster**. If no point is nearest to some centroid, the update step divides by zero. The implementation above restarts such a centroid at the point that is currently fitted worst, the one farthest from its centroid. That point's term in $L$ then drops to zero, so the loss still decreases. Dropping the cluster is the other common choice.

## Choosing K

The loss cannot choose $K$ by itself, because more clusters always fit better. The best loss with $K + 1$ centroids is never above the best with $K$: adding a centroid on top of any data point can only shorten distances. With $K = N$ every point is its own centroid and $L = 0$. Plotting the best loss against $K$ and looking for the **elbow**, the point after which extra clusters stop paying off, is the usual heuristic:

```notebook clustering/explore.py
cells: elbow
```

For the six groups the loss falls steeply from $2892$ at $K = 1$ to $176$ at $K = 6$, and then only to $161$, $147$ and $137$. Beyond six, a new centroid only splits a group that was already well summarized. Real data rarely shows such a clean elbow, and there is no universal answer. The options are:

- **Let the task fix $K$.** Colour quantization below needs a palette of a given size, and a segmentation into "object" and "background" needs $K = 2$.
- **Score each $K$ by a criterion that does not always improve with $K$.** The silhouette score compares each point's distance to its own cluster with its distance to the next nearest. A probabilistic model can penalize its parameter count with an information criterion such as BIC, by fitting a [[gaussian-mixture-models|Gaussian mixture]] for each $K$.
- **Avoid choosing $K$ at all,** with a method such as [[mean-shift]] that finds the number of clusters itself, at the price of a different hyperparameter.

## Other distances

Squared Euclidean distance and the mean belong together, as the derivation above showed. Changing the distance changes the best centre, and each choice gives a known algorithm with the same two steps:

| Distance from point to centre | Best centre of a cluster | Algorithm |
| --- | --- | --- |
| squared Euclidean $\lVert \mathbf{x} - \boldsymbol{\mu} \rVert_2^2$ | the mean | K-means |
| Manhattan $\lVert \mathbf{x} - \boldsymbol{\mu} \rVert_1$ | the coordinate-wise median | K-medians, which an outlier pulls less |
| any dissimilarity between points | the member with the smallest total dissimilarity | K-medoids, which needs no vector mean (strings, graphs) |
| cosine distance between unit vectors | the normalized mean | spherical K-means, common for text and embeddings |
| Mahalanobis, with a covariance per cluster | mean and covariance | the Gaussian mixture model, below |

## What K-means is used for

### Image segmentation

To segment an image, each pixel becomes a data point. The simplest features are its colour, a point in RGB space, so K-means groups pixels of similar colour. Appending each pixel's position $(x, y)$, scaled to the same range, makes the clusters spatially compact as well:

```notebook clustering/explore.py
cells: segmentation
```

With colour alone, the clusters are colour groups wherever they lie in the image. The dark jacket, the hat and the dark parts of the flag share one cluster, and the white stars share another with the face and collar. Adding position makes pixels that are far apart unlikely to share a cluster, whatever their colour. The jacket now has a cluster of its own in the lower half. The flag, the hat and the background above the shoulders form one region in the upper left.

The limits show up quickly, and they explain why segmentation moved on to other methods:

- **The clusters carry no meaning.** K-means groups colours, not objects. With $K = 2$ it can remove a plain background, but only if foreground and background differ in colour, and nothing says which of the two clusters is the foreground.
- **Neighbouring pixels are independent.** A pixel's cluster depends only on its own features, so noise produces speckled regions. Models that reward neighbouring pixels for sharing a label, and deep networks trained with labelled masks, address both problems.
- **$K$ must be chosen,** and the right value differs from image to image.

:::example Cracks in a painting
Kazimir Malevich's *Black Square* (1915) has cracked with age, and the cracks show the paint underneath. Clustering the pixel colours of a photograph of it with $K = 3$, one cluster takes the black paint and one the white surround, and the third collects the cracks, so that cluster alone is a map of the damage. K-means was never told what a crack is. The cracks simply have a colour of their own.

The same idea gives a general recipe for **anomaly detection**. Fit K-means to normal data. A new point that lies far from every centroid, $\min_k \lVert \mathbf{x} - \boldsymbol{\mu}_k \rVert$ above a threshold, does not resemble anything seen before, and a very small cluster often collects the rare cases.
:::

### Compression by colour quantization

K-means was invented for compression, and colour quantization shows why it fits that job. Each pixel is stored as $24$ bits ($8$ for each of red, green and blue). Replace every pixel by its centroid, and the image needs only a **palette** of $K$ colours plus, for every pixel, the index of its palette entry. That index needs $\lceil \log_2 K \rceil$ bits, so the **compression ratio** for an image of $N$ pixels is

$$
\frac{24\,N}{N \lceil \log_2 K \rceil + 24\,K}
$$

The loss $L$ now has a direct meaning: it is the total squared error of the compressed image, the sum over pixels of how far the stored colour is from the true one. K-means finds the palette with the smallest such error, among those reachable from its start. This is **vector quantization**, and the centroids form the **codebook**.

```notebook clustering/explore.py
cells: colour_quantization
```

Two colours keep only light and dark. Four already separate the background, skin and uniform, and sixteen are hard to tell from the original at this size, for a sixth of the storage.

:::example How much does a 15-colour palette save?
A palette of $K = 15$ colours needs $\lceil \log_2 15 \rceil = 4$ bits per pixel, the same as $16$ colours would, so the sixteenth code is wasted. For the $150 \times 128$ image above, $N = 19{,}200$, and the ratio is

$$
\frac{24 \cdot 19{,}200}{19{,}200 \cdot 4 + 24 \cdot 15} = \frac{460{,}800}{77{,}160} \approx 5.97
$$

The palette costs only $360$ bits. For any large image the ratio approaches $24 / 4 = 6$, whatever the palette size between $9$ and $16$.
:::

Choose the palette size yourself below. This cell runs K-means in your browser, so a large $K$ takes a moment:

```notebook clustering/explore.py
cells: palette_explorer
setup: imports, plot_helpers, kmeans, web_assets, web_figures, palette_controls
interactive
```

### Clustering learned features

K-means is only as good as the space it clusters in. On raw colours its clusters are colours. On the features of a trained network, clusters can correspond to objects and parts, because the network has already placed semantically similar pixels near each other. Xu et al. (2023) show that running K-means on the internal features of a text-to-image [[diffusion-models|diffusion model]] already groups the pixels of an image into object-like regions. That observation motivated using such features for open-vocabulary segmentation, where the model must segment categories it was never trained on. The same pattern recurs throughout deep learning: a network supplies the representation, and K-means supplies the grouping.

## K-means as a limit of the Gaussian mixture

K-means gives every point to exactly one cluster, and every cluster the same round shape. A [[gaussian-mixture-models|Gaussian mixture model]] (GMM) relaxes both. Each point gets a probability of belonging to each cluster, its **responsibility** $\gamma_{ik}$. Each cluster is a Gaussian with its own mean, covariance and weight $\pi_k$, the fraction of the data it accounts for. The mixture is fitted by EM, whose E-step computes the responsibilities and whose M-step recomputes every component as a weighted mean and covariance.

K-means is the special case of this model with three restrictions:

- every component has the same weight, $\pi_k = 1/K$,
- every component has the same spherical covariance $\sigma^2 \mathbf{I}$,
- $\sigma \to 0$.

Under the first two, the normalizing constants $(2\pi\sigma^2)^{-D/2}$ are the same for every component and cancel. With $d_{ik} = \lVert \mathbf{x}_i - \boldsymbol{\mu}_k \rVert^2$, the responsibilities become a softmax of negative squared distances:

$$
\gamma_{ik} = \frac{\exp\!\left(-d_{ik} / 2\sigma^2\right)}{\sum_{j=1}^{K} \exp\!\left(-d_{ij} / 2\sigma^2\right)}
= \frac{1}{\sum_{j=1}^{K} \exp\!\left(-(d_{ij} - d_{ik}) / 2\sigma^2\right)}
$$

Now let $\sigma \to 0$. If $k$ is the nearest centroid, every difference $d_{ij} - d_{ik}$ with $j \neq k$ is positive, so each of those terms vanishes and $\gamma_{ik} \to 1$. If $k$ is not the nearest, the term for the nearest centroid has $d_{ij} - d_{ik} < 0$ and blows up, so $\gamma_{ik} \to 0$. The soft responsibilities become the hard indicators $r_{ik}$. The M-step for the means is then the plain mean of the assigned points, and the weights and covariances are fixed, so EM has turned into K-means. In the same limit, the part of the EM objective that depends on the means is $-\frac{1}{2\sigma^2} \sum_{i,k} r_{ik}\, d_{ik}$ plus a constant, so maximizing the likelihood means minimizing $L$.

The figure fixes the three centroids found above and colours the plane by the responsibilities, blending the three cluster colours in proportion:

```notebook clustering/explore.py
cells: soft_to_hard
```

At $\sigma = 2$ the Gaussians are wider than the gaps between clusters, and every point is shared. At $\sigma = 0.8$ each cluster's core is certain, and only points near a boundary are split. At $\sigma = 0.2$ the transition is only a few pixels wide, and the regions are the Voronoi cells of K-means.

### What the extra freedom buys

The restrictions are where K-means fails. Its clusters are spheres of equal size, cut apart by straight bisectors. On two long, parallel clusters, it cuts both in half:

```notebook clustering/explore.py
cells: kmeans_vs_gmm
```

The left/right split is not an unlucky local minimum. Its loss is $L = 879$, while the correct top/bottom split has $L = 1257$, because the clusters are long: their points lie far from their own means along the length of the cluster. K-means' objective itself prefers the wrong answer. The mixture, started from that very split, learns a covariance per component, stretches its Gaussians along the clusters and recovers them.

The mixture pays for this in several ways, and the comparison runs both ways:

| | K-means | Gaussian mixture |
| --- | --- | --- |
| Assignment | hard: one cluster per point | soft: responsibilities $\gamma_{ik}$ |
| Cluster shape | equal spheres, convex Voronoi cells | an ellipse per component, with its own size and weight |
| Parameters | $KD$ | $KD$ means, $K D(D+1)/2$ covariance entries and $K - 1$ weights |
| Objective | distortion $L$, minimized | log-likelihood $\ell$, maximized |
| Cost per iteration | $\mathcal{O}(NKD)$ | $\mathcal{O}(NKD^2)$, plus $\mathcal{O}(KD^3)$ to factor the covariances |
| Output | a partition | a density $p(\mathbf{x})$ and calibrated memberships |
| Typical failure | elongated or unequal clusters | singular covariances, more local optima, needs more data |

Both are fitted by alternating the same two steps, both converge only to a local optimum, and both depend on their initialization. That is why EM for a mixture is usually started from a K-means solution, as in the figure. The density is what the mixture adds beyond better shapes: a point where $p(\mathbf{x})$ is low is explained poorly by every component, which makes the mixture a principled anomaly detector.
