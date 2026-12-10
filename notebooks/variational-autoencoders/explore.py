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

    def image_mosaic(images, n_rows):
        """Tile n images of shape (h, w) (or (1, h, w)) into one array."""
        images = np.asarray(images).reshape(len(images), *np.shape(images)[-2:])
        n, h, w = images.shape
        n_cols = n // n_rows
        return images.reshape(n_rows, n_cols, h, w).transpose(0, 2, 1, 3).reshape(n_rows * h, n_cols * w)

    def latent_grid(extent=2.5, steps=12):
        """2-D codes on a steps x steps grid over [-extent, extent]^2, top row = largest z2."""
        values = np.linspace(-extent, extent, steps)
        z1, z2 = np.meshgrid(values, values[::-1])
        return np.stack([z1.ravel(), z2.ravel()], axis=1).astype(np.float32)

    def _scatter(ax, codes, colours, title, cmap, label=None, lim=None):
        points = ax.scatter(codes[:, 0], codes[:, 1], c=colours, cmap=cmap, s=4, alpha=0.7)
        ax.set(xlabel="$z_1$", ylabel="$z_2$", aspect="equal")
        ax.set_title(title, fontsize=10)
        if lim:
            ax.set(xlim=(-lim, lim), ylim=(-lim, lim))
        if label:
            ax.figure.colorbar(points, ax=ax, label=label, shrink=0.8)

    def plot_blob_latent(codes, centres, decoded_grid):
        """Toy latent space: codes coloured by the true blob x and y, and the decoded grid."""
        fig, axes = plt.subplots(1, 3, figsize=(7.6, 2.6))
        _scatter(axes[0], codes, centres[:, 0], "coloured by blob x", "viridis", label="x")
        _scatter(axes[1], codes, centres[:, 1], "coloured by blob y", "viridis", label="y")
        axes[2].imshow(image_mosaic(decoded_grid, n_rows=int(len(decoded_grid) ** 0.5)), cmap="gray")
        axes[2].set_title("decoded on a grid over $z$")
        axes[2].axis("off")
        fig.tight_layout()
        return _done(fig)

    def plot_mnist_latent(codes, labels, decoded_grid, extent):
        """MNIST latent space: test codes coloured by digit, next to the decoded grid."""
        fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.5))
        _scatter(axes[0], codes, labels, "test digits, coloured by class", "tab10", label="digit", lim=3.5)
        axes[1].imshow(image_mosaic(decoded_grid, n_rows=int(len(decoded_grid) ** 0.5)), cmap="gray")
        axes[1].set_title(f"decoded on a grid over $[-{extent}, {extent}]^2$")
        axes[1].axis("off")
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
        axes[0].set(xlabel=r"$\beta$", ylabel="KL per dimension (nats)", title="which dimensions carry information")
        axes[0].legend(ncols=2, fontsize=8, loc="upper right")
        reconstruction = [final_losses[b][0] for b in betas]
        kl = [final_losses[b][1] for b in betas]
        axes[1].plot(kl, reconstruction, marker="o", color="tab:purple")
        for b, x, y in zip(betas, kl, reconstruction):
            axes[1].annotate(rf"$\beta$={b:g}", (x, y), textcoords="offset points", xytext=(5, 4), fontsize=8)
        axes[1].set(xlabel="KL (nats)", ylabel="reconstruction (BCE)", title="compress more, reconstruct worse")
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

    def plot_traversal(traversal, kl_per_dim, title):
        """One row per latent dimension: that coordinate swept, the others held at 0."""
        n_dims, n_steps = traversal.shape[:2]
        fig = plt.figure(figsize=(7.6, 3.3))
        grid = fig.add_gridspec(n_dims, n_steps + 4, wspace=0.08, hspace=0.08, top=0.8)
        ax_kl = fig.add_subplot(grid[:, :3])
        ax_kl.barh([f"$z_{d + 1}$" for d in range(n_dims)][::-1], kl_per_dim[::-1], color="tab:purple")
        ax_kl.set(xlim=(0, 3.5), xlabel="KL (nats)")
        ax_kl.set_title("KL per dimension", fontsize=9)
        for d in range(n_dims):
            for s in range(n_steps):
                ax = fig.add_subplot(grid[d, s + 4])
                ax.imshow(traversal[d, s], cmap="gray", vmin=0, vmax=1)
                _bare(ax)
                if d == 0 and s == n_steps // 2:
                    ax.set_title("each dimension swept from -2.5 to 2.5", fontsize=9)
        fig.suptitle(title, fontsize=10)
        return _done(fig)

    return (
        latent_grid,
        plot_beta_sweep,
        plot_blob_latent,
        plot_latent_explorer,
        plot_mnist_latent,
        plot_traversal,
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
            return 1 / (1 + np.exp(-(h @ weight.T + bias)))

        return decode

    return (numpy_decoder,)


@app.cell
def blob_dataset(np, show_images):
    def make_blobs(n, size=16, width=1.5, seed=0):
        """n images of one Gaussian blob each, centred at a uniformly random (x, y)."""
        rng = np.random.default_rng(seed)
        centres = rng.uniform(2.5, size - 3.5, size=(n, 2))
        pixels = np.arange(size)
        dx = pixels[None, None, :] - centres[:, 0, None, None]
        dy = pixels[None, :, None] - centres[:, 1, None, None]
        images = np.exp(-(dx**2 + dy**2) / (2 * width**2))
        return images[:, None].astype(np.float32), centres

    blob_images, blob_centres = make_blobs(20_000)
    show_images([blob_images[:10]])
    return blob_centres, blob_images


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
def train_vae(F, torch, vae_loss):
    def train_vae(model, loader, epochs, beta=1.0, lr=1e-3):
        """Train with AdamW. Returns each epoch's mean reconstruction and KL per example."""
        optimizer = torch.optim.AdamW(model.parameters(), lr=lr)
        history = []
        for epoch in range(epochs):
            model.train()
            totals = torch.zeros(2)
            for x, y in loader:
                c = F.one_hot(y, model.num_classes).float() if model.num_classes else None
                optimizer.zero_grad()
                x_recon, mu, logvar = model(x, c)
                loss, reconstruction, kl = vae_loss(x_recon, x, mu, logvar, beta)
                loss.backward()
                optimizer.step()
                totals += torch.tensor([reconstruction.item(), kl.item()])
            history.append((totals / len(loader.dataset)).tolist())
        return history

    return (train_vae,)


@app.function
def print_history(history, every=5):
    for epoch, (reconstruction, kl) in enumerate(history, start=1):
        if epoch == 1 or epoch % every == 0:
            print(f"epoch {epoch:2d}   reconstruction {reconstruction:7.2f}   KL {kl:5.2f}")


@app.cell
def blob_training(
    DataLoader,
    TensorDataset,
    VAE,
    blob_images,
    cache,
    torch,
    train_vae,
):
    # the toy has no classes: the loader yields dummy labels that are never used
    blob_loader = DataLoader(
        TensorDataset(torch.from_numpy(blob_images), torch.zeros(len(blob_images), dtype=torch.long)),
        batch_size=128,
        shuffle=True,
    )
    with cache("blob_vae"):
        torch.manual_seed(0)
        blob_vae = VAE(image_shape=(1, 16, 16), hidden_dim=256, latent_dim=2)
        blob_history = train_vae(blob_vae, blob_loader, epochs=15)
    print_history(blob_history)
    return blob_loader, blob_vae


@app.cell
def blob_latent(
    blob_centres,
    blob_images,
    blob_vae,
    latent_grid,
    plot_blob_latent,
    torch,
):
    blob_vae.eval()
    with torch.no_grad():
        # encode 3000 blobs to their means, and decode a regular grid of codes
        blob_mu, _ = blob_vae.encoder(torch.from_numpy(blob_images[:3000]))
        blob_grid = blob_vae.decoder(torch.from_numpy(latent_grid(steps=10)))
    plot_blob_latent(blob_mu.numpy(), blob_centres[:3000], blob_grid.numpy())


@app.cell
def mnist_data(DataLoader, TensorDataset, datasets, mo):
    _root = mo.notebook_dir() / "data"
    _train = datasets.MNIST(_root, train=True, download=True)
    _test = datasets.MNIST(_root, train=False, download=True)
    # pixel intensities in [0, 1], shape (n, 1, 28, 28)
    mnist_x, mnist_y = _train.data.float().div(255).unsqueeze(1), _train.targets
    mnist_test_x, mnist_test_y = _test.data.float().div(255).unsqueeze(1), _test.targets
    mnist_loader = DataLoader(TensorDataset(mnist_x, mnist_y), batch_size=64, shuffle=True)
    return mnist_loader, mnist_test_x, mnist_test_y


@app.cell
def mnist_training(VAE, cache, mnist_loader, torch, train_vae):
    with cache("mnist_vae"):
        torch.manual_seed(0)
        # a 2-D latent space, so that it can be drawn
        mnist_vae = VAE(image_shape=(1, 28, 28), hidden_dim=512, latent_dim=2)
        mnist_history = train_vae(mnist_vae, mnist_loader, epochs=20)
    print_history(mnist_history)
    return (mnist_vae,)


@app.cell
def mnist_samples(mnist_test_x, mnist_vae, show_images, torch):
    mnist_vae.eval()
    torch.manual_seed(0)
    with torch.no_grad():
        originals = mnist_test_x[:10]
        # reconstruction: decode the encoder's mean, no sampling
        reconstructions = mnist_vae.decoder(mnist_vae.encoder(originals)[0])
        # generation: decode codes drawn from the prior N(0, I)
        samples = mnist_vae.decoder(torch.randn(10, mnist_vae.latent_dim))
    show_images([originals, reconstructions, samples], row_labels=["input", "recon.", "sample"])


@app.cell
def mnist_latent(
    latent_grid,
    mnist_test_x,
    mnist_test_y,
    mnist_vae,
    plot_mnist_latent,
    torch,
):
    with torch.no_grad():
        mnist_mu, _ = mnist_vae.encoder(mnist_test_x[:5000])
        mnist_grid = mnist_vae.decoder(torch.from_numpy(latent_grid(extent=2.5, steps=15)))
    plot_mnist_latent(mnist_mu.numpy(), mnist_test_y[:5000], mnist_grid.numpy(), extent=2.5)
    return (mnist_mu,)


@app.cell
def cvae_training(VAE, cache, mnist_loader, torch, train_vae):
    with cache("mnist_cvae"):
        torch.manual_seed(0)
        mnist_cvae = VAE(image_shape=(1, 28, 28), hidden_dim=512, latent_dim=2, num_classes=10)
        cvae_history = train_vae(mnist_cvae, mnist_loader, epochs=20)
    print_history(cvae_history)
    return (mnist_cvae,)


@app.cell
def cvae_samples(F, mnist_cvae, show_images, torch):
    mnist_cvae.eval()
    torch.manual_seed(0)
    with torch.no_grad():
        # eight codes from the prior; each row decodes all eight with one label c
        style_codes = torch.randn(8, mnist_cvae.latent_dim)
        rows = [
            mnist_cvae.decoder(style_codes, F.one_hot(torch.full((8,), digit), 10).float())
            for digit in range(10)
        ]
    show_images(rows, row_labels=[f"c = {digit}" for digit in range(10)], size=0.75)


@app.cell
def beta_sweep(
    VAE,
    blob_images,
    blob_loader,
    cache,
    plot_beta_sweep,
    torch,
    train_vae,
):
    betas = [0.1, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0]
    with cache("blob_beta_sweep"):
        beta_models, beta_histories = {}, {}
        for beta in betas:
            torch.manual_seed(0)
            # four latent dimensions, but only two true factors (the blob's x and y)
            beta_models[beta] = VAE(image_shape=(1, 16, 16), hidden_dim=256, latent_dim=4)
            beta_histories[beta] = train_vae(beta_models[beta], blob_loader, epochs=15, beta=beta)

    # the KL of each latent dimension, averaged over the data: near 0 means unused
    beta_kl_per_dim, beta_mu = {}, {}
    with torch.no_grad():
        for beta, model in beta_models.items():
            mu, logvar = model.encoder(torch.from_numpy(blob_images[:3000]))
            beta_kl_per_dim[beta] = (-0.5 * (1 + logvar - mu.pow(2) - logvar.exp())).mean(0).numpy()
            beta_mu[beta] = mu.numpy()
    plot_beta_sweep(betas, beta_kl_per_dim, {b: h[-1] for b, h in beta_histories.items()})
    return beta_histories, beta_kl_per_dim, beta_models, beta_mu, betas


@app.cell
def export_web_assets(
    beta_histories,
    beta_kl_per_dim,
    beta_models,
    beta_mu,
    betas,
    blob_centres,
    mnist_cvae,
    mnist_mu,
    mnist_test_y,
    mnist_vae,
    mo,
    np,
):
    # Everything the browser cells need, as float16 to keep the download small.
    def _decoder_weights(model, prefix):
        return {
            f"{prefix}.{name}": tensor.detach().numpy().astype(np.float16)
            for name, tensor in model.decoder.state_dict().items()
        }

    _assets = {
        **_decoder_weights(mnist_vae, "mnist.decoder"),
        "mnist.mu": mnist_mu[:2000].numpy().astype(np.float16),
        "mnist.labels": mnist_test_y[:2000].numpy().astype(np.uint8),
        **_decoder_weights(mnist_cvae, "cvae.decoder"),
        "beta.values": np.array(betas, dtype=np.float32),
        "beta.centres": blob_centres[:2000].astype(np.float16),
    }
    for _i, _beta in enumerate(betas):
        _assets.update(_decoder_weights(beta_models[_beta], f"beta{_i}.decoder"))
        _assets[f"beta{_i}.kl_per_dim"] = beta_kl_per_dim[_beta].astype(np.float32)
        _assets[f"beta{_i}.mu"] = beta_mu[_beta][:2000].astype(np.float16)
        _assets[f"beta{_i}.final_loss"] = np.array(beta_histories[_beta][-1], dtype=np.float32)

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
            return {key: archive[key].astype(np.float32) for key in archive.files}

    web = await load_web_assets()
    return (web,)


@app.cell
def mnist_controls(mo):
    latent_z1 = mo.ui.slider(-3, 3, step=0.1, value=-0.5, label="z₁", show_value=True)
    latent_z2 = mo.ui.slider(-3, 3, step=0.1, value=0.8, label="z₂", show_value=True)
    return latent_z1, latent_z2


@app.cell
def mnist_explorer(
    latent_z1,
    latent_z2,
    mo,
    np,
    numpy_decoder,
    plot_latent_explorer,
    web,
):
    decode = numpy_decoder(web, "mnist.decoder")
    z = np.array([[latent_z1.value, latent_z2.value]], dtype=np.float32)
    _figure = plot_latent_explorer(web["mnist.mu"], web["mnist.labels"], z, decode(z))
    mo.vstack([mo.hstack([latent_z1, latent_z2], justify="start", gap=2), _figure])
    return


@app.cell
def cvae_controls(mo):
    style_z1 = mo.ui.slider(-3, 3, step=0.1, value=0.0, label="z₁", show_value=True)
    style_z2 = mo.ui.slider(-3, 3, step=0.1, value=0.0, label="z₂", show_value=True)
    return style_z1, style_z2


@app.cell
def cvae_explorer(mo, np, numpy_decoder, show_images, style_z1, style_z2, web):
    decode_conditional = numpy_decoder(web, "cvae.decoder")
    # one style code z, decoded with each of the ten one-hot labels c
    style = np.repeat(np.array([[style_z1.value, style_z2.value]], dtype=np.float32), 10, axis=0)
    labels = np.eye(10, dtype=np.float32)
    digits = decode_conditional(style, labels).reshape(10, 28, 28)
    mo.vstack([mo.hstack([style_z1, style_z2], justify="start", gap=2), show_images([digits])])
    return


@app.cell
def beta_controls(mo, web):
    beta_choice = mo.ui.slider(
        steps=[float(b) for b in web["beta.values"]], value=4.0, label="β", show_value=True
    )
    return (beta_choice,)


@app.cell
def beta_explorer(beta_choice, mo, np, numpy_decoder, plot_traversal, web):
    i = [float(b) for b in web["beta.values"]].index(beta_choice.value)
    decode_beta = numpy_decoder(web, f"beta{i}.decoder")
    # latent traversal: sweep one coordinate from -2.5 to 2.5, hold the others at 0
    sweep = np.linspace(-2.5, 2.5, 9, dtype=np.float32)
    codes = np.zeros((4, len(sweep), 4), dtype=np.float32)
    for dim in range(4):
        codes[dim, :, dim] = sweep
    traversal = decode_beta(codes.reshape(-1, 4)).reshape(4, len(sweep), 16, 16)

    reconstruction, kl = web[f"beta{i}.final_loss"]
    title = f"β = {beta_choice.value:g}:   reconstruction {reconstruction:.1f},   KL {kl:.2f} nats"
    mo.vstack([beta_choice, plot_traversal(traversal, web[f"beta{i}.kl_per_dim"], title)])


if __name__ == "__main__":
    app.run()
