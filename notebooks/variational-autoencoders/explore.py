import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def intro(mo):
    mo.md(r"""
    # Variational autoencoders

    A VAE, a conditional VAE and a $\beta$-VAE built from small MLPs: first on a toy
    dataset whose two generating factors are known, then on MNIST. Named cells are
    embedded into the wiki's variational-autoencoders page. The cells that use only NumPy
    and matplotlib also run live in the browser there (marimo islands), on the trained
    weights that `export_web_assets` writes to `public/`.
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
def torch_imports(mo):
    import contextlib

    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    from torch.utils.data import DataLoader, TensorDataset
    from torchvision import datasets

    # marimo keeps the trained models between runs (mo.persistent_cache); anywhere else,
    # such as Jupyter or Colab, the training cells simply train
    cache = mo.persistent_cache if mo.app_meta().mode else lambda name: contextlib.nullcontext()
    return DataLoader, F, TensorDataset, cache, datasets, nn, torch


@app.cell
def plot_helpers(np, plt):
    # Plotting only (NumPy + matplotlib), so these also run in the browser. Figures are about
    # 7.5 inches wide: marimo shows 100 px per inch, which is the width of the page's column.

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

    def show_images(rows, row_labels=(), size=0.72):
        """A grid of grayscale images, one sequence of (h, w) images per row."""
        n_cols = max(len(row) for row in rows)
        fig, axes = plt.subplots(len(rows), n_cols, figsize=(n_cols * size, len(rows) * size), squeeze=False)
        for i, row in enumerate(rows):
            for j, ax in enumerate(axes[i]):
                _bare(ax)
                if j < len(row):
                    ax.imshow(np.asarray(row[j]).squeeze(), cmap="gray", vmin=0, vmax=1)
            if i < len(row_labels):
                axes[i, 0].set_ylabel(row_labels[i], rotation=0, ha="right", va="center", fontsize=9)
        fig.tight_layout(pad=0.3)
        return _done(fig)

    def image_mosaic(images, n_rows, gap=0):
        """Tile n images of shape (h, w) (or (1, h, w)) into one array, `gap` pixels apart."""
        images = np.asarray(images).reshape(len(images), *np.shape(images)[-2:])
        if gap:  # NaN pixels, which matplotlib leaves blank
            images = np.pad(images, ((0, 0), (0, gap), (0, gap)), constant_values=np.nan)
        n, h, w = images.shape
        n_cols = n // n_rows
        mosaic = images.reshape(n_rows, n_cols, h, w).transpose(0, 2, 1, 3).reshape(n_rows * h, n_cols * w)
        return mosaic[: -gap or None, : -gap or None]

    def latent_grid(extent=2.5, steps=12):
        """2-D codes on a steps x steps grid over [-extent, extent]^2, top row = largest z2."""
        values = np.linspace(-extent, extent, steps)
        z1, z2 = np.meshgrid(values, values[::-1])
        return np.stack([z1.ravel(), z2.ravel()], axis=1).astype(np.float32)

    def _scatter(ax, codes, colours, title, cmap, label=None, lim=None):
        codes = np.asarray(codes)
        points = ax.scatter(codes[:, 0], codes[:, 1], c=np.asarray(colours), cmap=cmap, s=4, alpha=0.7)
        ax.set(xlabel="$z_1$", ylabel="$z_2$", aspect="equal")
        ax.set_title(title, fontsize=10)
        if lim:
            ax.set(xlim=(-lim, lim), ylim=(-lim, lim))
        if label:
            ax.figure.colorbar(points, ax=ax, label=label, shrink=0.8)

    def _decoded_grid(ax, images, extent, title, gap=0, labels=("$z_1$", "$z_2$")):
        """Images decoded on a square grid of codes over [-extent, extent]^2, each drawn where
        its code is."""
        n = int(round(len(images) ** 0.5))
        half = extent / (n - 1)  # half the step between codes, so a tile is centred on its code
        box = (-extent - half, extent + half, -extent - half, extent + half)
        ax.imshow(image_mosaic(images, n, gap), cmap="gray", vmin=0, vmax=1, extent=box)
        ax.set(xlabel=labels[0], ylabel=labels[1])
        ax.set_title(title, fontsize=10)

    def _grid_lines(ax, points):
        """Points of a square grid, given row by row, joined along its rows and its columns."""
        n = int(round(len(points) ** 0.5))
        grid = np.asarray(points).reshape(n, n, 2)
        for i in range(n):
            ax.plot(*grid[i].T, color="tab:blue", lw=1, label="same $y$" if i == 0 else None)
            ax.plot(*grid[:, i].T, color="tab:orange", lw=1, label="same $x$" if i == 0 else None)
        ax.plot(*grid[0, 0], "o", color="black", ms=4)  # the first blob, to tell the corners apart

    def plot_latent(codes, decoded, extent, labels=None, positions=None, dims=(0, 1)):
        """A latent space: where the encoder puts some inputs (their codes), next to a square grid
        of codes over [-extent, extent]^2, decoded. Inputs made at a grid of `positions` are drawn
        as that grid, with the positions themselves on the left; inputs with `labels`, as points
        coloured by label. `dims` are the two latent dimensions drawn, 0-based."""
        names = [f"$z_{d + 1}$" for d in dims]
        if positions is not None:
            fig, axes = plt.subplots(1, 3, figsize=(7.6, 2.9))
            size = np.shape(decoded)[-1]
            _grid_lines(axes[0], positions)
            axes[0].set(xlim=(0, size), ylim=(size, 0), aspect="equal", xlabel="$x$", ylabel="$y$")
            axes[0].set_title("inputs on a grid of positions", fontsize=10)
            axes[0].legend(fontsize=7, ncols=2, loc="lower center", frameon=False, handlelength=1.2)
            ax_codes, ax_decoded = axes[1:]
            _grid_lines(ax_codes, codes)
        else:
            fig, (ax_codes, ax_decoded) = plt.subplots(1, 2, figsize=(7.6, 3.5))
            _scatter(ax_codes, codes, labels, None, "tab10", label="label")
        _decoded_grid(ax_decoded, decoded, extent, "decoded on a grid of codes", gap=2, labels=names)
        # the same square of latent space as the decoded grid, so the two panels line up
        ax_codes.set(aspect="equal", xlim=ax_decoded.get_xlim(), ylim=ax_decoded.get_ylim(),
                     xlabel=names[0], ylabel=names[1])
        ax_codes.set_title("where the encoder puts them", fontsize=10)
        fig.tight_layout()
        return _done(fig)

    def plot_decoded_grid(images, extent, title):
        """Images decoded on a grid of codes, each drawn where its code is."""
        fig, ax = plt.subplots(figsize=(4.2, 4.3))
        _decoded_grid(ax, images, extent, title)
        fig.tight_layout()
        return _done(fig)

    def plot_losses(history):
        """The two terms of the loss per epoch, side by side: on the training data, and on the
        held-out validation data."""
        fig, axes = plt.subplots(1, 2, figsize=(7.6, 2.6))
        for split, style in (("train", "-"), ("validation", "--")):
            values = np.asarray(history[split])
            epochs = np.arange(1, len(values) + 1)
            name = "training" if split == "train" else "validation"
            if len(values):
                axes[0].plot(epochs, values[:, 0], style, color="tab:blue", label=name)
                axes[1].plot(epochs, values[:, 1], style, color="tab:purple", label=name)
        axes[0].set(xlabel="epoch")
        axes[0].set_title("reconstruction (BCE) per image", fontsize=10)
        axes[1].set(xlabel="epoch")
        axes[1].set_title("KL per image", fontsize=10)
        for ax in axes:
            ax.xaxis.set_major_locator(plt.MaxNLocator(integer=True))
            ax.legend(fontsize=8, frameon=False)
        fig.tight_layout()
        return _done(fig)

    def plot_beta_sweep(betas, kl_per_dim, final_losses):
        """Per-dimension KL for each beta, and the reconstruction-versus-KL trade-off."""
        fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.0))
        n_dims = len(kl_per_dim[betas[0]])
        width = 0.8 / n_dims
        for d in range(n_dims):
            heights = [kl_per_dim[b][d] for b in betas]
            axes[0].bar(np.arange(len(betas)) + (d - (n_dims - 1) / 2) * width, heights, width, label=f"$z_{d + 1}$")
        axes[0].set_xticks(range(len(betas)), [f"{b:g}" for b in betas])
        axes[0].set(xlabel=r"$\beta$", ylabel="KL per dimension", title="which dimensions carry information")
        axes[0].legend(ncols=2, fontsize=8, loc="upper right")
        reconstruction = [final_losses[b][0] for b in betas]
        kl = [final_losses[b][1] for b in betas]
        axes[1].plot(kl, reconstruction, marker="o", color="tab:purple")
        low, high = min(reconstruction), max(reconstruction)
        # where the curve is steep the labels go beside it; where it is flat, under it, on two
        # alternating levels so that neighbours do not run into each other
        flat = sorted((x, y, b) for b, x, y in zip(betas, kl, reconstruction) if y < low + 0.15 * (high - low))
        for b, x, y in zip(betas, kl, reconstruction):
            if (x, y, b) in flat:
                offset, ha, va = (0, -9 - 11 * (flat.index((x, y, b)) % 2)), "center", "top"
            else:
                offset, ha, va = (7, 0), "left", "center"
            axes[1].annotate(rf"$\beta$={b:g}", (x, y), textcoords="offset points", xytext=offset,
                             ha=ha, va=va, fontsize=8)
        axes[1].set(xlim=(-0.6, max(kl) + 0.9), ylim=(low - 0.32 * (high - low), high + 0.08 * (high - low)))
        axes[1].set(xlabel="KL", ylabel="reconstruction (BCE)", title="compress more, reconstruct worse")
        fig.tight_layout()
        return _done(fig)

    def plot_latent_explorer(codes, labels, z, image):
        """Encoded test digits with the chosen code z marked, next to decoder(z)."""
        fig, (ax_latent, ax_image) = plt.subplots(1, 2, figsize=(7.4, 3.6), width_ratios=[1.25, 1])
        _scatter(ax_latent, codes, labels, "encoded test digits", "tab10", lim=3.5)
        ax_latent.scatter(*np.asarray(z).T, marker="+", s=300, linewidths=2.5, color="black")
        ax_image.imshow(image.reshape(28, 28), cmap="gray", vmin=0, vmax=1)
        ax_image.set_title(f"decoder($z$) at $z$ = ({z[0][0]:.1f}, {z[0][1]:.1f})")
        ax_image.axis("off")
        fig.tight_layout()
        return _done(fig)

    return (
        latent_grid,
        plot_beta_sweep,
        plot_decoded_grid,
        plot_latent,
        plot_latent_explorer,
        plot_losses,
        show_images,
    )


@app.cell
def numpy_decoder(np):
    def numpy_decoder(weights, prefix):
        """A trained decoder MLP as plain NumPy matrix products (this runs in the browser)."""
        layers = [
            (weights[f"{prefix}.{name}.weight"], weights[f"{prefix}.{name}.bias"])
            for name in ("input_layer", "hidden_layer", "output_layer")
        ]

        def decode(z, c=None):
            h = z if c is None else np.concatenate([z, c], axis=1)
            for weight, bias in layers[:-1]:
                h = np.maximum(h @ weight.T + bias, 0)
            weight, bias = layers[-1]
            return 0.5 * (1 + np.tanh((h @ weight.T + bias) / 2))  # the sigmoid, without overflow

        return decode

    return (numpy_decoder,)


@app.cell
def blob_dataset(np, show_images):
    def draw_blobs(centres, size=16, width=1.5):
        """A 16 x 16 image of one Gaussian blob for each centre (x, y)."""
        y, x = np.indices((size, size))  # the row and column of every pixel
        images = np.stack(
            [np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * width**2)) for cx, cy in centres]
        )
        return images.reshape(len(centres), 1, size, size).astype(np.float32)  # one channel, as MNIST

    # blobs at uniformly random positions: 20,000 to train on, 2,000 held out
    rng = np.random.default_rng(0)
    blob_centres = rng.uniform(2.5, 12.5, size=(20_000, 2))
    blob_images = draw_blobs(blob_centres)
    blob_held_out = draw_blobs(rng.uniform(2.5, 12.5, size=(2_000, 2)))
    show_images([blob_images[:10]])
    return blob_centres, blob_held_out, blob_images, draw_blobs


@app.cell
def vae_model(F, nn, torch):
    class Encoder(nn.Module):
        def __init__(self, input_dim, hidden_dim, latent_dim):
            super().__init__()
            self.input_layer = nn.Linear(input_dim, hidden_dim)
            self.hidden_layer = nn.Linear(hidden_dim, hidden_dim // 2)
            self.output_mean = nn.Linear(hidden_dim // 2, latent_dim)
            self.output_logvar = nn.Linear(hidden_dim // 2, latent_dim)

        def forward(self, x, c=None):
            x = torch.flatten(x, start_dim=1)
            if c is not None:
                x = torch.cat([x, c], dim=1)
            x = F.relu(self.input_layer(x))
            x = F.relu(self.hidden_layer(x))
            # mean and log-variance of the diagonal Gaussian q(z | x)
            return self.output_mean(x), self.output_logvar(x)


    class Decoder(nn.Module):
        def __init__(self, latent_dim, hidden_dim, image_shape):
            super().__init__()
            self.image_shape = image_shape
            self.input_layer = nn.Linear(latent_dim, hidden_dim)
            self.hidden_layer = nn.Linear(hidden_dim, hidden_dim // 2)
            self.output_layer = nn.Linear(hidden_dim // 2, image_shape.numel())

        def forward(self, z, c=None):
            if c is not None:
                z = torch.cat([z, c], dim=1)
            z = F.relu(self.input_layer(z))
            z = F.relu(self.hidden_layer(z))
            # sigmoid: each pixel is the mean of a Bernoulli, in [0, 1]
            return torch.sigmoid(self.output_layer(z)).reshape(-1, *self.image_shape)


    class VAE(nn.Module):
        """An MLP VAE. With num_classes > 0 it is a conditional VAE: the one-hot
        label c is appended to the input of both the encoder and the decoder."""

        def __init__(self, image_shape, hidden_dim, latent_dim, num_classes=0):
            super().__init__()
            image_shape = torch.Size(image_shape)
            self.latent_dim = latent_dim
            self.num_classes = num_classes
            self.encoder = Encoder(image_shape.numel() + num_classes, hidden_dim, latent_dim)
            self.decoder = Decoder(latent_dim + num_classes, hidden_dim, image_shape)

        def reparameterize(self, mu, logvar):
            # z = mu + sigma * eps: the randomness lives in eps ~ N(0, I)
            std = torch.exp(0.5 * logvar)
            return mu + std * torch.randn_like(std)

        def forward(self, x, c=None):
            mu, logvar = self.encoder(x, c)
            z = self.reparameterize(mu, logvar)
            return self.decoder(z, c), mu, logvar

        # the operations of a trained model; they need no gradients
        @torch.no_grad()
        def encode(self, x, c=None):
            """The mean of q(z | x), a deterministic code for each input."""
            return self.encoder(torch.as_tensor(x), c)[0]

        @torch.no_grad()
        def decode(self, z, c=None):
            """The decoder's image for each code."""
            return self.decoder(torch.as_tensor(z), c)

        def reconstruct(self, x, c=None):
            return self.decode(self.encode(x, c), c)

        def sample(self, n, c=None):
            """n new images: codes drawn from the prior N(0, I), decoded."""
            return self.decode(torch.randn(n, self.latent_dim), c)

    return (VAE,)


@app.cell
def vae_loss(F, torch):
    def vae_loss(x_recon, x, mu, logvar, beta=1.0):
        """The negative ELBO summed over the batch: reconstruction + beta * KL."""
        # Bernoulli likelihood per pixel: -log p(x | z) is the binary cross-entropy
        reconstruction = F.binary_cross_entropy(x_recon, x, reduction="sum")
        # closed-form KL( N(mu, sigma^2) || N(0, I) )
        kl = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
        return reconstruction + beta * kl, reconstruction, kl

    return (vae_loss,)


@app.cell
def loss_history(F, torch, vae_loss):
    class LossHistory:
        """The mean reconstruction and KL per example of each epoch, on the training data and,
        if one is given, on a held-out validation dataset."""

        def __init__(self, model, beta, validation=None):
            self.model, self.beta, self.validation = model, beta, validation
            self.losses = {"train": [], "validation": []}
            self.totals, self.count = torch.zeros(2), 0

        def add(self, reconstruction, kl, n):
            """The summed loss terms of a batch of n examples."""
            self.totals += torch.tensor([reconstruction.item(), kl.item()])
            self.count += n

        def end_epoch(self):
            self.losses["train"].append((self.totals / self.count).tolist())
            self.totals, self.count = torch.zeros(2), 0
            if self.validation is not None:
                self.losses["validation"].append(self.evaluate(*self.validation.tensors))

        # its own random numbers (for z), so that evaluating leaves the training run unchanged
        @torch.random.fork_rng()
        @torch.no_grad()
        def evaluate(self, x, y):
            model = self.model
            c = F.one_hot(y, model.num_classes).float() if model.num_classes else None
            x_recon, mu, logvar = model(x, c)
            _, reconstruction, kl = vae_loss(x_recon, x, mu, logvar, self.beta)
            return [reconstruction.item() / len(x), kl.item() / len(x)]

    return (LossHistory,)


@app.cell
def train_vae(F, LossHistory, torch, vae_loss):
    def train_vae(model, loader, epochs, beta=1.0, lr=1e-3, validation=None):
        """Train with AdamW. Returns the mean reconstruction and KL per example of each epoch,
        on the training data and on the held-out `validation` dataset, if one is given."""
        optimizer = torch.optim.AdamW(model.parameters(), lr=lr)
        history = LossHistory(model, beta, validation)
        for epoch in range(epochs):
            for x, y in loader:
                c = F.one_hot(y, model.num_classes).float() if model.num_classes else None
                optimizer.zero_grad()
                x_recon, mu, logvar = model(x, c)
                loss, reconstruction, kl = vae_loss(x_recon, x, mu, logvar, beta)
                loss.backward()
                optimizer.step()
                history.add(reconstruction, kl, len(x))
            history.end_epoch()
        return history.losses

    return (train_vae,)


@app.cell
def result_figures(
    F,
    latent_grid,
    np,
    plot_beta_sweep,
    plot_latent,
    show_images,
    torch,
):
    # The figures of the result cells, made from trained models (PyTorch).

    # blobs on a regular grid of positions (x, y), row by row
    blob_positions = np.array([(x, y) for y in np.linspace(3, 12, 8) for x in np.linspace(3, 12, 8)])

    def show_latent(model, images, labels=None, positions=None, extent=3, steps=9):
        """Where the encoder puts the images, next to a grid of codes, decoded: the images as
        points coloured by their labels, or, if they were made at a grid of positions, as that
        grid (see plot_latent)."""
        decoded = model.decode(latent_grid(extent, steps))
        return plot_latent(model.encode(images), decoded, extent, labels=labels, positions=positions)

    def show_cvae_samples(model, n_styles=8):
        """Style codes z from the prior, each decoded with every label c: one row per digit."""
        torch.manual_seed(0)
        styles = torch.randn(n_styles, model.latent_dim)
        rows = [
            model.decode(styles, F.one_hot(torch.full((n_styles,), digit), 10).float())
            for digit in range(10)
        ]
        return show_images(rows, row_labels=[f"c = {digit}" for digit in range(10)], size=0.75)

    @torch.no_grad()
    def kl_per_dimension(model, images):
        """The KL of each latent dimension, averaged over the first 3,000 images: near 0 means
        unused."""
        mu, logvar = model.encoder(torch.as_tensor(images[:3000]))
        return (-0.5 * (1 + logvar - mu.pow(2) - logvar.exp())).mean(0).numpy()

    def show_beta_sweep(models, histories, images):
        """The KL of each dimension for each beta, and the final loss terms."""
        kl_per_dim = {beta: kl_per_dimension(model, images) for beta, model in models.items()}
        final_losses = {beta: history["train"][-1] for beta, history in histories.items()}
        return plot_beta_sweep(list(models), kl_per_dim, final_losses)

    return (
        blob_positions,
        kl_per_dimension,
        show_beta_sweep,
        show_cvae_samples,
        show_latent,
    )


@app.cell
def blob_training(
    DataLoader,
    TensorDataset,
    VAE,
    blob_held_out,
    blob_images,
    cache,
    torch,
    train_vae,
):
    # the toy has no classes: its datasets carry dummy labels that are never used
    def _labelled(images):
        return TensorDataset(torch.from_numpy(images), torch.zeros(len(images), dtype=torch.long))

    blob_loader = DataLoader(_labelled(blob_images), batch_size=128, shuffle=True)
    blob_validation = _labelled(blob_held_out)
    with cache("blob_vae"):
        torch.manual_seed(0)
        blob_vae = VAE(image_shape=(1, 16, 16), hidden_dim=256, latent_dim=2)
        blob_history = train_vae(blob_vae, blob_loader, epochs=15, validation=blob_validation)
    return blob_history, blob_loader, blob_vae


@app.cell
def blob_losses(blob_history, plot_losses):
    plot_losses(blob_history)


@app.cell
def blob_latent(blob_positions, blob_vae, draw_blobs, show_latent):
    show_latent(blob_vae, draw_blobs(blob_positions), positions=blob_positions)


@app.cell
def mnist_data(DataLoader, TensorDataset, datasets, mo):
    _root = mo.notebook_dir() / "data"
    _train = datasets.MNIST(_root, train=True, download=True)
    _test = datasets.MNIST(_root, train=False, download=True)
    # pixel intensities in [0, 1], shape (n, 1, 28, 28)
    mnist_x, mnist_y = _train.data.float().div(255).unsqueeze(1), _train.targets
    mnist_test_x, mnist_test_y = _test.data.float().div(255).unsqueeze(1), _test.targets
    mnist_loader = DataLoader(TensorDataset(mnist_x, mnist_y), batch_size=64, shuffle=True)
    mnist_test = TensorDataset(mnist_test_x, mnist_test_y)
    return mnist_loader, mnist_test, mnist_test_x, mnist_test_y


@app.cell
def mnist_training(VAE, cache, mnist_loader, mnist_test, torch, train_vae):
    with cache("mnist_vae"):
        torch.manual_seed(0)
        # a 2-D latent space, so that it can be drawn
        mnist_vae = VAE(image_shape=(1, 28, 28), hidden_dim=512, latent_dim=2)
        mnist_history = train_vae(mnist_vae, mnist_loader, epochs=20, validation=mnist_test)
    return mnist_history, mnist_vae


@app.cell
def mnist_losses(mnist_history, plot_losses):
    plot_losses(mnist_history)


@app.cell
def mnist_samples(mnist_test_x, mnist_vae, show_images, torch):
    torch.manual_seed(0)
    originals = mnist_test_x[:10]
    show_images(
        [originals, mnist_vae.reconstruct(originals), mnist_vae.sample(10)],
        row_labels=["input", "recon.", "sample"],
    )


@app.cell
def mnist_latent(mnist_test_x, mnist_test_y, mnist_vae, show_latent):
    show_latent(mnist_vae, mnist_test_x[:5000], labels=mnist_test_y[:5000])


@app.cell
def cvae_training(VAE, cache, mnist_loader, torch, train_vae):
    with cache("mnist_cvae"):
        torch.manual_seed(0)
        mnist_cvae = VAE(image_shape=(1, 28, 28), hidden_dim=512, latent_dim=2, num_classes=10)
        train_vae(mnist_cvae, mnist_loader, epochs=20)
    return (mnist_cvae,)


@app.cell
def cvae_samples(mnist_cvae, show_cvae_samples):
    show_cvae_samples(mnist_cvae)


@app.cell
def beta_training(VAE, blob_loader, cache, torch, train_vae):
    betas = [0.1, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0]
    with cache("blob_beta_sweep"):
        beta_models, beta_histories = {}, {}
        for beta in betas:
            torch.manual_seed(0)
            # four latent dimensions, but only two true factors (the blob's x and y)
            beta_models[beta] = VAE(image_shape=(1, 16, 16), hidden_dim=256, latent_dim=4)
            beta_histories[beta] = train_vae(beta_models[beta], blob_loader, epochs=15, beta=beta)
    return beta_histories, beta_models, betas


@app.cell
def beta_sweep(beta_histories, beta_models, blob_images, show_beta_sweep):
    show_beta_sweep(beta_models, beta_histories, blob_images)


@app.cell
def export_web_assets(
    beta_models,
    betas,
    blob_images,
    blob_positions,
    draw_blobs,
    kl_per_dimension,
    latent_grid,
    mnist_cvae,
    mnist_test_x,
    mnist_test_y,
    mnist_vae,
    mo,
    np,
    numpy_decoder,
    torch,
):
    # Everything the browser cells need, as float16 to keep the download small.
    def _decoder_weights(model, prefix):
        return {
            f"{prefix}.{name}": tensor.detach().numpy().astype(np.float16)
            for name, tensor in model.decoder.state_dict().items()
        }

    _assets = {
        **_decoder_weights(mnist_vae, "mnist.decoder"),
        "mnist.mu": mnist_vae.encode(mnist_test_x[:2000]).numpy().astype(np.float16),
        "mnist.labels": mnist_test_y[:2000].numpy().astype(np.uint8),
        **_decoder_weights(mnist_cvae, "cvae.decoder"),
        "beta.values": np.array(betas),
        "beta.positions": blob_positions.astype(np.float16),
    }
    for _i, _beta in enumerate(betas):
        _model = beta_models[_beta]
        _assets.update(_decoder_weights(_model, f"beta{_i}.decoder"))
        # the blobs on the grid of positions, encoded; and how much each dimension is used
        _assets[f"beta{_i}.codes"] = _model.encode(draw_blobs(blob_positions)).numpy().astype(np.float16)
        _assets[f"beta{_i}.kl_per_dim"] = kl_per_dimension(_model, blob_images).astype(np.float16)

    # the live cells decode with numpy_decoder: it must give what the PyTorch decoder gives
    _z, _c = latent_grid(3, 3), np.eye(10, dtype=np.float32)[:9]
    for _model, _name, _labels in ((mnist_vae, "mnist", None), (mnist_cvae, "cvae", _c)):
        _expected = _model.decode(_z, None if _labels is None else torch.from_numpy(_labels))
        _got = numpy_decoder(_assets, f"{_name}.decoder")(_z, _labels)
        assert np.allclose(_got, _expected.reshape(len(_z), -1), atol=1e-2), _name

    _public = mo.notebook_dir() / "public"
    _public.mkdir(exist_ok=True)
    np.savez_compressed(_public / "vae-web.npz", **_assets)


@app.cell
async def web_assets(io, mo, np, sys):
    async def load_web_assets(name="vae-web.npz"):
        """The arrays saved by export_web_assets: read from public/ when run locally,
        fetched from the site when the cell runs in the browser."""
        if sys.platform == "emscripten":
            import js
            from pyodide.http import pyfetch

            response = await pyfetch(f"{js.location.origin}/notebooks/variational-autoencoders/{name}")
            source = io.BytesIO(await response.bytes())
        else:
            source = mo.notebook_dir() / "public" / name
        with np.load(source) as archive:
            arrays = {key: archive[key] for key in archive.files}
        # float16 only shrinks the download; compute in float32, and leave other arrays exact
        return {key: a.astype(np.float32) if a.dtype == np.float16 else a for key, a in arrays.items()}

    web = await load_web_assets()
    return (web,)


@app.cell
def web_figures(
    latent_grid,
    mo,
    np,
    numpy_decoder,
    plot_decoded_grid,
    plot_latent,
    plot_latent_explorer,
    show_images,
    web,
):
    # The figures of the live cells, made from the exported arrays with NumPy only, so that they
    # also run in the browser. Each takes the sliders it depends on and shows them above the
    # figure. In the Jupyter version the sliders are plain numbers (their starting values), and
    # only the figure is shown.
    decode_mnist = numpy_decoder(web, "mnist.decoder")
    decode_cvae = numpy_decoder(web, "cvae.decoder")
    beta_values = [float(b) for b in web["beta.values"]]

    def _value(control):
        return getattr(control, "value", control)

    def _under(controls, figure):
        controls = [c for c in controls if hasattr(c, "value")]
        return mo.vstack([mo.hstack(controls, justify="start", gap=2), figure]) if controls else figure

    def show_mnist_code(z1, z2):
        """The encoded test digits with the code z = (z1, z2) marked, next to decoder(z)."""
        z = np.array([[_value(z1), _value(z2)]], dtype=np.float32)
        figure = plot_latent_explorer(web["mnist.mu"], web["mnist.labels"], z, decode_mnist(z))
        return _under([z1, z2], figure)

    def show_cvae_style(z1, z2):
        """One style code z = (z1, z2), decoded with each of the ten one-hot labels c."""
        styles = np.repeat(np.array([[_value(z1), _value(z2)]], dtype=np.float32), 10, axis=0)
        digits = decode_cvae(styles, np.eye(10, dtype=np.float32)).reshape(10, 28, 28)
        return _under([z1, z2], show_images([digits]))

    def show_cvae_digit(digit):
        """One label c = digit, decoded at every style code z on a grid."""
        styles = latent_grid(extent=2.5, steps=9)
        one_hot = np.zeros((len(styles), 10), dtype=np.float32)
        one_hot[:, _value(digit)] = 1
        digits = decode_cvae(styles, one_hot).reshape(-1, 28, 28)
        return _under([digit], plot_decoded_grid(digits, extent=2.5, title=f"c = {_value(digit)}"))

    def show_beta_latent(beta, extent=3, steps=9):
        """The toy VAE's latent figure for the beta-VAE trained with this beta, drawn in the two
        of its four dimensions that carry the most information (the largest KL)."""
        i = beta_values.index(_value(beta))
        dims = np.sort(np.argsort(web[f"beta{i}.kl_per_dim"])[-2:])
        codes = np.zeros((steps * steps, 4), dtype=np.float32)  # a grid in those two, others 0
        codes[:, dims] = latent_grid(extent, steps)
        decoded = numpy_decoder(web, f"beta{i}.decoder")(codes).reshape(-1, 16, 16)
        position_codes = web[f"beta{i}.codes"][:, dims]  # the blobs on the grid of positions
        figure = plot_latent(
            position_codes, decoded, extent, positions=web["beta.positions"], dims=dims
        )
        return _under([beta], figure)

    return show_beta_latent, show_cvae_digit, show_cvae_style, show_mnist_code


@app.cell
def mnist_controls(mo):
    latent_z1 = mo.ui.slider(-3, 3, step=0.1, value=-0.5, label="z₁", show_value=True)
    latent_z2 = mo.ui.slider(-3, 3, step=0.1, value=0.8, label="z₂", show_value=True)
    return latent_z1, latent_z2


@app.cell
def mnist_explorer(latent_z1, latent_z2, show_mnist_code):
    show_mnist_code(latent_z1, latent_z2)
    return


@app.cell
def cvae_controls(mo):
    style_z1 = mo.ui.slider(-3, 3, step=0.1, value=0.0, label="z₁", show_value=True)
    style_z2 = mo.ui.slider(-3, 3, step=0.1, value=0.0, label="z₂", show_value=True)
    return style_z1, style_z2


@app.cell
def cvae_explorer(show_cvae_style, style_z1, style_z2):
    show_cvae_style(style_z1, style_z2)
    return


@app.cell
def cvae_digit_controls(mo):
    chosen_digit = mo.ui.slider(0, 9, step=1, value=3, label="c", show_value=True)
    return (chosen_digit,)


@app.cell
def cvae_digit_explorer(chosen_digit, show_cvae_digit):
    show_cvae_digit(chosen_digit)
    return


@app.cell
def beta_controls(mo, web):
    beta_choice = mo.ui.slider(
        steps=[float(b) for b in web["beta.values"]], value=4.0, label="β", show_value=True
    )
    return (beta_choice,)


@app.cell
def beta_explorer(beta_choice, show_beta_latent):
    show_beta_latent(beta_choice)
    return

if __name__ == "__main__":
    app.run()
