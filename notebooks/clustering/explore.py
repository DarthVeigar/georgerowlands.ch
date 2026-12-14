import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def intro(mo):
    mo.md(r"""
    # Clustering

    K-means, Gaussian mixtures and mean shift, each written in a few lines of NumPy and run
    on toy data and on one photograph. Named cells are embedded into the wiki's k-means,
    gaussian-mixture-models and mean-shift pages. SciPy takes over the parts that are not the
    point (log-sum-exp, Gaussian log-densities, merging nearby points) and checks the NumPy
    versions against its own K-means and kernel density estimate. The cells that run live in
    the browser (marimo islands) use only NumPy and matplotlib, on the image that
    `export_image` writes to `public/`.
    """)


@app.cell
def imports():
    import io
    import sys

    import marimo as mo
    import matplotlib.pyplot as plt
    import numpy as np

    return io, mo, np, plt, sys


@app.cell
def scipy_imports():
    # kept out of `imports`, so the live cells in the browser need not load SciPy
    from scipy.cluster.hierarchy import fcluster, linkage
    from scipy.cluster.vq import kmeans2, vq
    from scipy.special import logsumexp, softmax
    from scipy.stats import gaussian_kde, multivariate_normal, norm

    return fcluster, gaussian_kde, kmeans2, linkage, logsumexp, multivariate_normal, norm, softmax, vq


@app.cell
def plot_helpers(np, plt):
    # Plotting only (NumPy + matplotlib), so these also run in the browser. Figures are about
    # 7.5 inches wide: marimo shows 100 px per inch, which is the width of the page's column.
    from matplotlib.colors import to_rgb

    # the vault's categorical palette (manim/theme.py SERIES) and its light partners
    SERIES = ["#8b5cf6", "#1f77b4", "#2ca02c", "#ff7f0e", "#d62728", "#17becf", "#8c564b", "#e377c2"]
    SOFT = ["#c4b5fd", "#aec7e8", "#98df8a", "#ffbb78", "#ff9896", "#9edae5", "#c49c94", "#f7b6d2"]
    SERIES_RGB = np.array([to_rgb(c) for c in SERIES])
    SOFT_RGB = np.array([to_rgb(c) for c in SOFT])

    def _done(fig):
        # marimo shows the figure a cell returns; Jupyter also draws every figure still open
        # when a cell ends, which would show it twice there
        plt.close(fig)
        return fig

    def _bare(ax):
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)

    def _grid(X, steps=300, pad=0.6):
        """A grid of points covering the data, and the extent for imshow."""
        lo, hi = X.min(0) - pad, X.max(0) + pad
        xs, ys = np.linspace(lo[0], hi[0], steps), np.linspace(lo[1], hi[1], steps)
        gx, gy = np.meshgrid(xs, ys)
        return np.column_stack([gx.ravel(), gy.ravel()]), (lo[0], hi[0], lo[1], hi[1]), (steps, steps)

    def _nearest(points, centres):
        return ((points[:, None, :] - centres[None, :, :]) ** 2).sum(-1).argmin(1)

    def _regions(ax, labels, extent, shape, alpha=1.0):
        ax.imshow(SOFT_RGB[labels % len(SOFT)].reshape(*shape, 3), extent=extent, origin="lower",
                  aspect="auto", alpha=alpha, interpolation="nearest")

    def _points(ax, X, labels, size=9):
        ax.scatter(X[:, 0], X[:, 1], c=SERIES_RGB[labels % len(SERIES)], s=size, linewidths=0)

    def _centroids(ax, mu, size=110):
        ax.scatter(mu[:, 0], mu[:, 1], marker="X", s=size, c=SERIES_RGB[np.arange(len(mu)) % len(SERIES)],
                   edgecolors="black", linewidths=1.2, zorder=3)

    def plot_kmeans_steps(X, history, shown):
        """The assignments and centroids at the iterations `shown`, each over the Voronoi regions
        of its centroids, then the loss L at every iteration."""
        fig, axes = plt.subplots(1, len(shown) + 1, figsize=(7.5, 2.1),
                                 gridspec_kw={"width_ratios": [1] * len(shown) + [1.25]})
        grid, extent, shape = _grid(X)
        for ax, t in zip(axes, shown):
            mu, z, loss = history[t]
            _regions(ax, _nearest(grid, mu), extent, shape)
            _points(ax, X, z, size=5)
            _centroids(ax, mu, size=70)
            ax.set_title(f"iteration {t + 1}, $L$ = {loss:.0f}", fontsize=8)
            _bare(ax)
        losses = [loss for _, _, loss in history]
        ax = axes[-1]
        ax.plot(np.arange(1, len(losses) + 1), losses, marker="o", ms=3, color=SERIES[0])
        ax.set_xlabel("iteration", fontsize=8)
        ax.set_ylabel("$L$", fontsize=8)
        ax.tick_params(labelsize=7)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout(pad=0.4)
        return _done(fig)

    def plot_restarts(X, runs, random_losses, plusplus_losses):
        """Three final clusterings with their loss L, and the L that each initialization reached in
        every one of its runs."""
        fig, axes = plt.subplots(1, 4, figsize=(7.5, 2.0), gridspec_kw={"width_ratios": [1, 1, 1, 1.35]})
        grid, extent, shape = _grid(X)
        for ax, (mu, z, loss) in zip(axes, runs):
            _regions(ax, _nearest(grid, mu), extent, shape)
            _points(ax, X, z, size=4)
            _centroids(ax, mu, size=55)
            ax.set_title(f"$L$ = {loss:.0f}", fontsize=8)
            _bare(ax)
        ax = axes[-1]
        bins = np.linspace(min(random_losses.min(), plusplus_losses.min()) - 5, max(random_losses.max(), plusplus_losses.max()) + 5, 30)
        ax.hist(random_losses, bins=bins, color=SERIES[1], alpha=0.75, label="random points")
        ax.hist(plusplus_losses, bins=bins, color=SERIES[0], alpha=0.75, label="k-means++")
        ax.set_xlabel("final $L$", fontsize=8)
        ax.set_ylabel("runs", fontsize=8)
        ax.tick_params(labelsize=7)
        ax.legend(fontsize=7, frameon=False)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout(pad=0.4)
        return _done(fig)

    def plot_elbow(Ks, losses, chosen):
        fig, ax = plt.subplots(figsize=(3.6, 2.2))
        ax.plot(Ks, losses, marker="o", ms=4, color=SERIES[0])
        ax.axvline(chosen, color="#83838a", lw=0.8, ls="--")
        ax.set_xlabel("number of clusters $K$", fontsize=8)
        ax.set_ylabel("best $L$ of 10 runs", fontsize=8)
        ax.set_xticks(Ks)
        ax.tick_params(labelsize=7)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout(pad=0.4)
        return _done(fig)

    def compression_ratio(n_pixels, K):
        """24 bits per pixel before, against an index of ceil(log2 K) bits per pixel plus a
        palette of K colours at 24 bits each."""
        bits = int(np.ceil(np.log2(K))) if K > 1 else 0
        return 24 * n_pixels / (n_pixels * bits + 24 * K), bits

    def plot_quantized(image, quantized):
        """The image, then its colour quantizations, each titled with its size."""
        fig, axes = plt.subplots(1, len(quantized) + 1, figsize=(7.5, 2.0))
        h, w, _ = image.shape
        axes[0].imshow(image)
        axes[0].set_title("original, 24 bits/pixel", fontsize=8)
        for ax, (K, palette, labels) in zip(axes[1:], quantized):
            ratio, bits = compression_ratio(h * w, K)
            ax.imshow(palette[labels].reshape(h, w, 3))
            ax.set_title(f"$K$ = {K}, {bits} bit{'s' * (bits != 1)}/pixel, {ratio:.1f}×", fontsize=8)
        for ax in axes:
            _bare(ax)
        fig.tight_layout(pad=0.3)
        return _done(fig)

    def plot_segments(image, segmentations):
        """The image, then label maps, each pixel coloured by its cluster."""
        fig, axes = plt.subplots(1, len(segmentations) + 1, figsize=(7.5, 2.4))
        h, w, _ = image.shape
        axes[0].imshow(image)
        axes[0].set_title("original", fontsize=8)
        for ax, (title, labels) in zip(axes[1:], segmentations):
            ax.imshow(SERIES_RGB[labels % len(SERIES)].reshape(h, w, 3))
            ax.set_title(title, fontsize=8)
        for ax in axes:
            _bare(ax)
        fig.tight_layout(pad=0.3)
        return _done(fig)

    def plot_hardening(X, mu, sigmas, responsibilities):
        """Soft assignments drawn as a blend of the cluster colours, one panel per sigma."""
        fig, axes = plt.subplots(1, len(sigmas), figsize=(7.5, 2.4))
        grid, extent, shape = _grid(X)
        for ax, sigma in zip(axes, sigmas):
            gamma = responsibilities(grid, mu, sigma)
            ax.imshow((gamma @ SOFT_RGB[: len(mu)]).reshape(*shape, 3), extent=extent, origin="lower",
                      aspect="auto", interpolation="nearest")
            point_gamma = responsibilities(X, mu, sigma)
            ax.scatter(X[:, 0], X[:, 1], c=np.clip(point_gamma @ SERIES_RGB[: len(mu)], 0, 1), s=5, linewidths=0)
            _centroids(ax, mu, size=60)
            ax.set_title(f"$\\sigma$ = {sigma}", fontsize=9)
            _bare(ax)
        fig.tight_layout(pad=0.4)
        return _done(fig)

    def _ellipse(ax, mean, cov, colour):
        # the 2-standard-deviation contour of a Gaussian
        values, vectors = np.linalg.eigh(cov)
        angle = np.linspace(0, 2 * np.pi, 100)
        circle = np.column_stack([np.cos(angle), np.sin(angle)]) * 2 * np.sqrt(values)
        ax.plot(*(mean + circle @ vectors.T).T, color=colour, lw=1.6)

    def plot_kmeans_vs_gmm(X, kmeans_result, gmm_result):
        fig, axes = plt.subplots(1, 2, figsize=(7.5, 2.6))
        grid, extent, shape = _grid(X)
        mu, z = kmeans_result
        _regions(axes[0], _nearest(grid, mu), extent, shape)
        _points(axes[0], X, z, size=5)
        _centroids(axes[0], mu)
        axes[0].set_title("k-means", fontsize=9)
        pi, means, covs, gamma = gmm_result
        _points(axes[1], X, gamma.argmax(1), size=5)
        for k in range(len(pi)):
            _ellipse(axes[1], means[k], covs[k], SERIES[k])
        _centroids(axes[1], means)
        axes[1].set_xlim(extent[:2])
        axes[1].set_ylim(extent[2:])
        axes[1].set_title("Gaussian mixture, started from k-means", fontsize=9)
        for ax in axes:
            _bare(ax)
        fig.tight_layout(pad=0.4)
        return _done(fig)

    def plot_kde(samples, xs, bandwidths, density, truth):
        fig, axes = plt.subplots(1, len(bandwidths), figsize=(7.5, 1.9), sharey=True)
        for ax, h in zip(axes, bandwidths):
            ax.plot(xs, truth, color="#83838a", lw=1, ls="--")
            ax.plot(xs, density(xs[:, None], samples[:, None], h), color=SERIES[0], lw=1.6)
            ax.plot(samples, np.full_like(samples, -0.015), "|", color=SERIES[1], ms=6)
            ax.set_title(f"$h$ = {h}", fontsize=9)
            ax.set_yticks([])
            ax.tick_params(labelsize=7)
            ax.spines[["top", "right", "left"]].set_visible(False)
        fig.tight_layout(pad=0.4)
        return _done(fig)

    def plot_mean_shift(X, runs):
        """For each bandwidth: every point's path up the density, coloured by the mode it ends at."""
        fig, axes = plt.subplots(1, len(runs), figsize=(7.5, 2.5))
        for ax, (h, paths, modes, labels) in zip(axes, runs):
            for i in range(len(X)):
                ax.plot(paths[:, i, 0], paths[:, i, 1], color=SOFT[labels[i] % len(SOFT)], lw=0.6)
            _points(ax, X, labels, size=5)
            _centroids(ax, modes, size=60)
            ax.set_title(f"$h$ = {h}: {len(modes)} cluster{'s' * (len(modes) != 1)}", fontsize=9)
            _bare(ax)
        fig.tight_layout(pad=0.4)
        return _done(fig)

    return (
        compression_ratio,
        plot_elbow,
        plot_hardening,
        plot_kde,
        plot_kmeans_steps,
        plot_kmeans_vs_gmm,
        plot_mean_shift,
        plot_quantized,
        plot_restarts,
        plot_segments,
    )


@app.cell
def toy_data(np):
    def gaussian_blobs(centres, spreads, n, seed):
        """n points around each centre; a spread is a standard deviation or a covariance."""
        rng = np.random.default_rng(seed)
        points, labels = [], []
        for k, (centre, spread) in enumerate(zip(centres, spreads)):
            cov = np.eye(2) * spread**2 if np.isscalar(spread) else np.asarray(spread)
            points.append(rng.multivariate_normal(centre, cov, size=n))
            labels.append(np.full(n, k))
        return np.concatenate(points), np.concatenate(labels)

    blobs, _ = gaussian_blobs([(-2, 0), (2, 0.5), (0, 3)], [0.7, 0.8, 0.6], 100, seed=1)
    six_blobs, _ = gaussian_blobs([(x, y) for y in (0, 3.2) for x in (0, 3.2, 6.4)], [0.55] * 6, 50, seed=2)
    bars, _ = gaussian_blobs([(0, 0), (0, 2.2)], [[[4, 0], [0, 0.12]]] * 2, 150, seed=3)
    return bars, blobs, gaussian_blobs, six_blobs


@app.cell
def kmeans(np):
    def squared_distances(X, mu):
        """(N, K): the squared distance from every point to every centroid."""
        return ((X[:, None, :] - mu[None, :, :]) ** 2).sum(-1)

    def init_centroids(X, K, rng, init="random"):
        if init == "random":
            # K distinct data points, chosen uniformly
            return X[rng.choice(len(X), K, replace=False)].astype(float)
        # k-means++: each further centroid is a data point drawn with probability
        # proportional to its squared distance from the nearest centroid chosen so far
        mu = X[rng.integers(len(X))][None].astype(float)
        for _ in range(K - 1):
            d2 = squared_distances(X, mu).min(1)
            mu = np.vstack([mu, X[rng.choice(len(X), p=d2 / d2.sum())]])
        return mu

    def kmeans(X, K, seed=0, init="random", max_iters=100):
        """Lloyd's algorithm. Returns the history: the centroids, the assignments and the
        loss L at every iteration, the last entry being the result."""
        rng = np.random.default_rng(seed)
        mu = init_centroids(X, K, rng, init)
        history = []
        for _ in range(max_iters):
            # E-step: assign every point to its nearest centroid
            d2 = squared_distances(X, mu)
            z = d2.argmin(1)
            loss = d2[np.arange(len(X)), z].sum()
            history.append((mu.copy(), z, loss))
            # M-step: move every centroid to the mean of the points assigned to it
            new_mu = mu.copy()
            for k in range(K):
                members = X[z == k]
                if len(members) > 0:
                    new_mu[k] = members.mean(0)
                else:
                    # an empty cluster has no mean: restart it at the worst-fitted point
                    new_mu[k] = X[d2[np.arange(len(X)), z].argmax()]
            if np.allclose(new_mu, mu):
                break
            mu = new_mu
        return history

    return init_centroids, kmeans, squared_distances


@app.cell
def blob_run(blobs, kmeans):
    # a start with two centroids in the same cluster, so the steps have something to fix
    blob_history = kmeans(blobs, K=3, seed=7)
    return (blob_history,)


@app.cell
def kmeans_check(blob_history, blobs, kmeans2, np):
    # SciPy's K-means, started from the same centroids, must reach the same clustering
    _start, _ = blob_history[0][:2]
    _mu, _z, _ = blob_history[-1]
    _scipy_mu, _scipy_z = kmeans2(blobs, _start, minit="matrix", iter=len(blob_history) + 5)
    assert np.allclose(_mu, _scipy_mu) and (_z == _scipy_z).all()
    print(f"matches scipy.cluster.vq.kmeans2: centroids differ by at most {np.abs(_mu - _scipy_mu).max():.1e}")
    return


@app.cell
def kmeans_steps(blob_history, blobs, plot_kmeans_steps):
    plot_kmeans_steps(blobs, blob_history, shown=[0, 1, len(blob_history) - 1])
    return


@app.cell
def restart_runs(kmeans, np, six_blobs):
    _random = [kmeans(six_blobs, K=6, seed=s)[-1] for s in range(200)]
    _plusplus = [kmeans(six_blobs, K=6, seed=s, init="k-means++")[-1] for s in range(200)]
    random_losses = np.array([loss for _, _, loss in _random])
    plusplus_losses = np.array([loss for _, _, loss in _plusplus])
    # the best result and two distinct worse ones
    _order = np.argsort(random_losses)
    _distinct = [_order[0]]
    for _i in _order[::-1]:
        if all(abs(random_losses[_i] - random_losses[_j]) > 5 for _j in _distinct):
            _distinct.append(_i)
        if len(_distinct) == 3:
            break
    restart_examples = [_random[i] for i in _distinct]
    best_L = random_losses.min()
    print(f"best L: {best_L:.1f}")
    print(f"random points reach it in {np.mean(random_losses < best_L + 1):.0%} of 200 runs")
    print(f"k-means++ reaches it in {np.mean(plusplus_losses < best_L + 1):.0%} of 200 runs")
    return plusplus_losses, random_losses, restart_examples


@app.cell
def local_optima(plot_restarts, plusplus_losses, random_losses, restart_examples, six_blobs):
    plot_restarts(six_blobs, restart_examples, random_losses, plusplus_losses)
    return


@app.cell
def elbow(kmeans, plot_elbow, six_blobs):
    _Ks = list(range(1, 11))
    _best = [min(kmeans(six_blobs, K, seed=s, init="k-means++")[-1][2] for s in range(10)) for K in _Ks]
    plot_elbow(_Ks, _best, chosen=6)
    return


@app.cell
def export_image(mo, np, plt):
    # A public-domain photograph that ships with matplotlib, shrunk by averaging 4 x 4 blocks
    # of pixels, saved for the cells that run in the browser
    import matplotlib.cbook

    with matplotlib.cbook.get_sample_data("grace_hopper.jpg") as _file:
        _full = plt.imread(_file, format="jpg").astype(float)
    _h, _w = (s // 4 * 4 for s in _full.shape[:2])
    _small = _full[:_h, :_w].reshape(_h // 4, 4, _w // 4, 4, 3).mean((1, 3))
    _public = mo.notebook_dir() / "public"
    _public.mkdir(exist_ok=True)
    np.savez_compressed(_public / "image.npz", image=_small.round().astype(np.uint8))
    return


@app.cell
async def web_assets(io, mo, np, sys):
    async def load_image(name="image.npz"):
        """The image saved by export_image, as floats in [0, 1]: read from public/ when run
        locally, fetched from the site when the cell runs in the browser."""
        if sys.platform == "emscripten":
            import js
            from pyodide.http import pyfetch

            response = await pyfetch(f"{js.location.origin}/notebooks/clustering/{name}")
            source = io.BytesIO(await response.bytes())
        else:
            source = mo.notebook_dir() / "public" / name
        with np.load(source) as archive:
            return archive["image"].astype(float) / 255

    image = await load_image()
    pixels = image.reshape(-1, 3)
    return image, pixels


@app.cell
def quantize_runs(kmeans, pixels):
    # each pixel is a point in RGB space; its colour is replaced by its centroid's
    quantized = []
    for _K in (2, 4, 8, 16):
        _mu, _z, _ = kmeans(pixels, _K, seed=0, init="k-means++")[-1]
        quantized.append((_K, _mu, _z))
    return (quantized,)


@app.cell
def colour_quantization(image, plot_quantized, quantized):
    plot_quantized(image, quantized)
    return


@app.cell
def segment_runs(image, kmeans, np, pixels):
    # colour alone, then colour together with position (both scaled to [0, 1])
    _h, _w, _ = image.shape
    _ys, _xs = np.mgrid[0:_h, 0:_w]
    _position = np.column_stack([_xs.ravel() / _w, _ys.ravel() / _h])
    segmentations = []
    for _title, _features in (
        ("colour, $K$ = 4", pixels),
        ("colour and position, $K$ = 4", np.hstack([pixels, 0.8 * _position])),
    ):
        segmentations.append((_title, kmeans(_features, 4, seed=0, init="k-means++")[-1][1]))
    return (segmentations,)


@app.cell
def segmentation(image, plot_segments, segmentations):
    plot_segments(image, segmentations)
    return


@app.cell
def soft_assignments(softmax, squared_distances):
    def responsibilities(X, mu, sigma):
        """A mixture of K Gaussians with equal weights and the same covariance sigma^2 I:
        the posterior of every component is a softmax of -||x - mu_k||^2 / (2 sigma^2)."""
        return softmax(-squared_distances(X, mu) / (2 * sigma**2), axis=1)

    return (responsibilities,)


@app.cell
def soft_to_hard(blob_history, blobs, plot_hardening, responsibilities):
    plot_hardening(blobs, blob_history[-1][0], sigmas=(2.0, 0.8, 0.2), responsibilities=responsibilities)
    return


@app.cell
def gmm_em(kmeans, logsumexp, multivariate_normal, np):
    def gmm_em(X, K, seed=0, iters=200, ridge=1e-6):
        """EM for a Gaussian mixture, started from a k-means clustering."""
        N, D = X.shape
        mu, z, _ = kmeans(X, K, seed=seed, init="k-means++")[-1]
        pi = np.bincount(z, minlength=K) / N
        cov = np.array([np.cov(X[z == k].T) + ridge * np.eye(D) for k in range(K)])
        for _ in range(iters):
            # E-step: log pi_k + log N(x_i; mu_k, Sigma_k), normalized over k in log space
            log_p = np.column_stack([np.log(pi[k]) + multivariate_normal(mu[k], cov[k]).logpdf(X) for k in range(K)])
            gamma = np.exp(log_p - logsumexp(log_p, axis=1, keepdims=True))
            # M-step: weighted counts, means and covariances
            Nk = gamma.sum(0)
            pi = Nk / N
            mu = (gamma.T @ X) / Nk[:, None]
            for k in range(K):
                centred = X - mu[k]
                cov[k] = (gamma[:, k, None] * centred).T @ centred / Nk[k] + ridge * np.eye(D)
        return pi, mu, cov, gamma

    return (gmm_em,)


@app.cell
def kmeans_vs_gmm(bars, gmm_em, kmeans, plot_kmeans_vs_gmm):
    _mu, _z, _ = kmeans(bars, 2, seed=0, init="k-means++")[-1]
    plot_kmeans_vs_gmm(bars, (_mu, _z), gmm_em(bars, 2))
    return


@app.cell
def kde(np, squared_distances):
    def kde(X_query, samples, h):
        """Kernel density estimate with a Gaussian kernel of bandwidth h: the average of N
        Gaussians with covariance h^2 I, one centred on each sample."""
        D = samples.shape[1]
        kernels = np.exp(-squared_distances(X_query, samples) / (2 * h**2))
        return kernels.mean(1) / (2 * np.pi * h**2) ** (D / 2)

    return (kde,)


@app.cell
def kde_bandwidths(kde, norm, np, plot_kde):
    # 60 samples from a mixture of two Gaussians, and the density they came from
    _rng = np.random.default_rng(5)
    kde_samples = np.concatenate([_rng.normal(-1.5, 0.5, 40), _rng.normal(1.5, 0.8, 20)])
    _xs = np.linspace(-4, 5, 400)
    _truth = (40 * norm.pdf(_xs, -1.5, 0.5) + 20 * norm.pdf(_xs, 1.5, 0.8)) / 60
    plot_kde(kde_samples, _xs, (0.1, 0.4, 1.5), kde, _truth)
    return (kde_samples,)


@app.cell
def kde_check(gaussian_kde, kde, kde_samples, np):
    # SciPy's estimate scales its kernel by the data's standard deviation, so a bandwidth h
    # is the factor h / std there
    _xs = np.linspace(-4, 5, 400)
    for _h in (0.1, 0.4, 1.5):
        _scipy = gaussian_kde(kde_samples, bw_method=_h / kde_samples.std(ddof=1))(_xs)
        assert np.allclose(kde(_xs[:, None], kde_samples[:, None], _h), _scipy)
    print("matches scipy.stats.gaussian_kde at h = 0.1, 0.4 and 1.5")
    return


@app.cell
def mean_shift(fcluster, linkage, np, squared_distances):
    def mean_shift(X, h, iters=200, tol=1e-6):
        """Move a copy of every point to the kernel-weighted mean of the data around it until
        nothing moves, then merge the copies that ended up at the same mode."""
        points = X.astype(float).copy()
        path = [points.copy()]
        for _ in range(iters):
            weights = np.exp(-squared_distances(points, X) / (2 * h**2))  # (N, N)
            shifted = weights @ X / weights.sum(1, keepdims=True)
            moved = np.abs(shifted - points).max()
            points = shifted
            path.append(points.copy())
            if moved < tol:
                break
        # merge: copies joined by a chain of gaps shorter than h / 2 reached the same mode
        labels = fcluster(linkage(points, "single"), h / 2, criterion="distance") - 1
        modes = np.array([points[labels == j].mean(0) for j in range(labels.max() + 1)])
        return modes, labels, np.array(path)

    return (mean_shift,)


@app.cell
def mean_shift_paths(blobs, mean_shift, plot_mean_shift):
    _runs = []
    for _h in (0.4, 1.0, 2.5):
        _modes, _labels, _path = mean_shift(blobs, _h)
        _runs.append((_h, _path, _modes, _labels))
    plot_mean_shift(blobs, _runs)
    return


@app.cell
def mean_shift_image(image, mean_shift, np, pixels, plot_segments, vq):
    # mean shift costs N^2 per step, so find the modes from 1,500 sampled pixels and give
    # every pixel the mode nearest to its colour
    _sample = pixels[np.random.default_rng(0).choice(len(pixels), 1500, replace=False)]
    _maps = []
    for _h in (0.06, 0.1):
        _modes, _, _ = mean_shift(_sample, _h)
        # vq gives every pixel the index of its nearest mode (and the distance to it)
        _maps.append((f"mean shift, $h$ = {_h}: {len(_modes)} clusters", vq(pixels, _modes)[0]))
    plot_segments(image, _maps)
    return


@app.cell
def web_figures(compression_ratio, kmeans, mo, plt):
    # The figure of the live cell. It takes the slider and shows it above the figure; in the
    # Jupyter version the slider is a plain number (its starting value), and only the figure
    # is shown.
    def _value(control):
        return getattr(control, "value", control)

    def show_palette(image, colours):
        """The image next to its colour quantization with K colours, K the slider's value."""
        K = int(_value(colours))
        h, w, _ = image.shape
        # at most 30 iterations, so a large K stays quick in the browser
        mu, z, _ = kmeans(image.reshape(-1, 3), K, seed=0, init="k-means++", max_iters=30)[-1]
        ratio, bits = compression_ratio(h * w, K)
        fig, axes = plt.subplots(1, 3, figsize=(7.5, 2.9), gridspec_kw={"width_ratios": [1, 1, 0.9]})
        axes[0].imshow(image)
        axes[0].set_title("original, 24 bits/pixel", fontsize=8)
        axes[1].imshow(mu[z].reshape(h, w, 3))
        axes[1].set_title(f"$K$ = {K}: {bits} bit{'s' * (bits != 1)}/pixel, {ratio:.1f}× smaller", fontsize=8)
        counts = [(z == k).sum() for k in range(K)]
        order = sorted(range(K), key=lambda k: -counts[k])
        axes[2].barh(range(K), [counts[k] for k in order], color=[mu[k] for k in order], edgecolor="#83838a", lw=0.4)
        axes[2].invert_yaxis()
        axes[2].set_title("the palette, by pixel count", fontsize=8)
        axes[2].set_yticks([])
        axes[2].tick_params(labelsize=7)
        axes[2].spines[["top", "right"]].set_visible(False)
        for ax in axes[:2]:
            ax.set_xticks([])
            ax.set_yticks([])
        fig.tight_layout(pad=0.4)
        plt.close(fig)
        if hasattr(colours, "value"):
            return mo.vstack([mo.hstack([colours], justify="start"), fig])
        return fig

    return (show_palette,)


@app.cell
def palette_controls(mo):
    palette_size = mo.ui.slider(1, 32, step=1, value=6, label="K", show_value=True)
    return (palette_size,)


@app.cell
def palette_explorer(image, palette_size, show_palette):
    show_palette(image, palette_size)
    return


if __name__ == "__main__":
    app.run()
