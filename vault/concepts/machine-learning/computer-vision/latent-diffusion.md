---
title: Latent Diffusion
type: concept
created: 2026-08-29
updated: 2026-12-13
tags: [generative, diffusion, architecture, training]
status: draft
sources: ["src:99d4a91e45", "src:46ede043a8"]
---

# Latent Diffusion

Nothing in the [[diffusion-models|diffusion framework]] specifies the architecture of the denoising model. The only requirement is that input and output dimensionality match the data, so for images the model must take an image and return one of the same size. This page covers what fills that slot, and then the change of space that made high-resolution generation practical.

## Backbones

### U-Net

The original choice is the **U-Net**, proposed for biomedical image segmentation in [U-Net: Convolutional Networks for Biomedical Image Segmentation](https://arxiv.org/abs/1505.04597). It is a convolutional network with an encoder-decoder structure and skip connections between corresponding layers of the two paths.

The encoder is a series of convolutional and max-pooling layers that progressively downsample the input, reducing spatial information while increasing feature information. The decoder is a series of upsampling and convolutional layers rebuilding the image at its original size. As in ResNet, [[residual-connections|skip connections]] wire encoder feature maps directly to the decoder at matching resolutions, so the decoder can use both the high-level semantics from deep in the encoder and the low-level spatial detail from early layers, which improves reconstruction and helps with [[vanishing-gradients|vanishing gradients]].

![The U-shaped architecture: a contracting convolutional path, an expanding upsampling path, and horizontal skip connections joining them at each resolution.](../../../assets/latent-diffusion/u-net.png)

Two additions make it usable for diffusion rather than segmentation. The network must know **which time step** it is denoising, which is supplied by a sinusoidal embedding of $t$ injected through the normalization layers, and it carries **attention** blocks at several resolutions. Both are covered under [[conditional-diffusion#conditioning-mechanisms|conditioning mechanisms]], since the same machinery carries the conditioning signal.

## Latent diffusion models

The diffusion models discussed so far operate in pixel space, denoising at full resolution with every pixel a separate dimension. A $512 \times 512$ RGB image gives $d = 512 \times 512 \times 3 = 786{,}432$.

Working at that size is expensive twice over. Every denoising step pushes the whole high-dimensional representation through the network, at a cost scaling with resolution, and storing activations and gradients for tensors that large limits both batch size and achievable resolution.

[Latent Diffusion Models](https://arxiv.org/abs/2112.10752), introduced by Rombach et al. in 2022, apply diffusion in a compressed latent space instead. This is the architecture behind Stable Diffusion and most modern text-to-image models. The insight is that natural images are highly redundant and compress well without losing anything perceptually important, so diffusion in the compressed space is far cheaper at similar quality.

![An encoder compressing an image into a small latent grid, the diffusion process running entirely inside that grid, and a decoder expanding the result back to pixels.](../../../assets/latent-diffusion/latent-diffusion.png)

### The pretrained autoencoder

The foundation is a pretrained [[autoencoders|autoencoder]], specifically a [[variational-autoencoders|variational autoencoder]] trained with a perceptual loss that keeps visually important detail and discards the rest.

The VAE has an encoder $\mathcal{E}$ mapping an image $\mathbf{x} \in \mathbb{R}^{H \times W \times 3}$ to a latent $\mathbf{z} = \mathcal{E}(\mathbf{x}) \in \mathbb{R}^{h \times w \times c}$, and a decoder $\mathcal{D}$ reconstructing $\tilde{\mathbf{x}} = \mathcal{D}(\mathbf{z})$. Spatial dimensions shrink by the **downsampling factor** $f = \frac{H}{h} = \frac{W}{w}$, commonly $4$, $8$ or $16$, taking a $512 \times 512$ image to $128 \times 128$, $64 \times 64$ or $32 \times 32$.

The compression ratio follows from the downsampling factor and the channel count. At $f = 8$ with $c = 4$ channels, a $512 \times 512 \times 3 = 786{,}432$-dimensional image becomes $64 \times 64 \times 4 = 16{,}384$ dimensions, a ratio of

$$
\frac{786{,}432}{16{,}384} = 48
$$

so the latent space has 48 times fewer dimensions than pixel space, with matching reductions in compute and memory.

A standard VAE maximizes the [[variational-autoencoders#the-elbo-objective|ELBO]]

$$
L(\theta,\phi;\mathbf{x}) = \mathbb{E}_{\mathbf{z} \sim q_\phi(\mathbf{z} \mid \mathbf{x})}[\log p_\theta(\mathbf{x} \mid \mathbf{z})] - D_{\mathrm{KL}}\big(q_\phi(\mathbf{z} \mid \mathbf{x})\ \|\ p(\mathbf{z})\big)
$$

whose first term is reconstruction and second term pulls the encoder distribution towards the prior $p(\mathbf{z}) = \mathcal{N}(\mathbf{0},\mathbf{I})$. Under a Gaussian likelihood the reconstruction term is proportional to negative mean squared error.

For latent diffusion the VAE is trained with a modified objective using perceptual rather than pixel-wise losses:

$$
L_{\text{VAE}} = L_{\text{rec}}\big(\mathbf{x}, \mathcal{D}(\mathcal{E}(\mathbf{x}))\big) + L_{\text{reg}}\big(\mathcal{E}(\mathbf{x})\big)
$$

The reconstruction term combines three pieces:

$$
L_{\text{rec}} = \lVert\mathbf{x} - \mathcal{D}(\mathcal{E}(\mathbf{x}))\rVert_1 + L_{\text{perceptual}} + L_{\text{adv}}
$$

The first is an $L_1$ pixel loss giving basic accuracy. The **perceptual loss** measures reconstruction quality in feature space rather than pixel space, by extracting features from intermediate layers of a pretrained network for both the original and the reconstruction and comparing them:

$$
L_{\text{perceptual}} = \sum_{l}\lVert f_l(\mathbf{x}) - f_l(\mathcal{D}(\mathcal{E}(\mathbf{x})))\rVert_2^2
$$

where $f_l$ are the features at layer $l$. This asks reconstructions to match in high-level semantic content rather than pixel values. The **adversarial loss** adds a discriminator, in the manner of a [[generative-adversarial-networks|GAN]], pushing reconstructions onto the manifold of realistic images.

The regularization term is a KL penalty,

$$
L_{\text{reg}} = D_{\mathrm{KL}}\big(q_\phi(\mathbf{z} \mid \mathbf{x})\ \|\ p(\mathbf{z})\big)
$$

but weighted far more weakly than in a standard VAE. The aim is a compressed representation that keeps perceptual detail while staying regular enough for the diffusion model to work in, so reconstruction quality is prioritized over strict adherence to the Gaussian prior.

Once trained, the encoder and decoder are **frozen** and used only to move between pixel and latent space.

### Diffusion in latent space

With the VAE fixed, diffusion runs entirely in the compressed space. Images are encoded once to latents $\mathbf{z}_i = \mathcal{E}(\mathbf{x}_i)$, and a diffusion model is trained to denoise those instead of the images.

The forward process adds noise on the same schedule as before:

$$
q(\mathbf{z}_t \mid \mathbf{z}_0) = \mathcal{N}\big(\mathbf{z}_t;\ \sqrt{\bar{\alpha}_t}\mathbf{z}_0,\ (1-\bar{\alpha}_t)\mathbf{I}\big)
$$

identical to the pixel-space formulation except that the variables are latents in $\mathbb{R}^{h \times w \times c}$ rather than images in $\mathbb{R}^{H \times W \times 3}$.

The reverse process learns to predict the noise as before, with $\boldsymbol{\epsilon}_\theta(\mathbf{z}_t,t)$ taking the noisy latent and the step and returning an estimate. The objective is the same simplified denoising loss:

$$
L_{\text{LDM}} = \mathbb{E}_{\mathbf{z} \sim \mathcal{E}(\mathbf{x}),\ \boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0},\mathbf{I}),\ t}\left[\lVert\boldsymbol{\epsilon} - \boldsymbol{\epsilon}_\theta(\mathbf{z}_t,t)\rVert_2^2\right]
$$

with $\mathbf{z}_t = \sqrt{\bar{\alpha}_t}\mathbf{z} + \sqrt{1-\bar{\alpha}_t}\boldsymbol{\epsilon}$. Nothing about the objective changed, only the space it acts on.

The denoising network is a U-Net adapted to the latent dimensions, processing inputs of shape $h \times w \times c$ rather than $H \times W \times 3$, since the latent space is spatially smaller but has more channels. The time step is embedded with sinusoidal position encodings and injected through adaptive group normalization, letting the network adjust to the noise level.

### Sampling

Generation has three steps.

1. Sample pure Gaussian noise in latent space, $\mathbf{z}_T \sim \mathcal{N}(\mathbf{0},\mathbf{I})$ with $\mathbf{z}_T \in \mathbb{R}^{h \times w \times c}$.
2. Apply the learned reverse process to denoise it. Using the [[denoising-diffusion-implicit-models|DDIM]] scheme for speed:

   $$
   \mathbf{z}_{t-1} = \sqrt{\bar{\alpha}_{t-1}}\underbrace{\frac{\mathbf{z}_t - \sqrt{1-\bar{\alpha}_t}\,\boldsymbol{\epsilon}_\theta(\mathbf{z}_t,t)}{\sqrt{\bar{\alpha}_t}}}_{\text{predicted } \mathbf{z}_0} + \sqrt{1-\bar{\alpha}_{t-1}}\,\boldsymbol{\epsilon}_\theta(\mathbf{z}_t,t)
   $$

   applied for $t = T, T-1, \dots, 1$ to reach the clean latent $\mathbf{z}_0$.
3. Decode back to pixels, $\mathbf{x} = \mathcal{D}(\mathbf{z}_0)$.

The decoder is deterministic and runs once at the end, so its cost is negligible beside the iterative denoising. All the expensive work happens in the compressed space, which is where the speedup comes from.
