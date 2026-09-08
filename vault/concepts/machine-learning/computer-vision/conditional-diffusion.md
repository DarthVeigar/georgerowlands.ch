---
title: Conditional Diffusion
type: concept
created: 2026-08-29
updated: 2026-08-29
tags: [generative, diffusion, attention, training]
status: draft
sources: ["src:99d4a91e45"]
---

# Conditional Diffusion

The [[diffusion-models|diffusion models]] so far are unconditional: they learn to generate samples from the data distribution with no external control. Most applications want control, whether generating images from text descriptions, from semantic layouts, or of a specified class.

There are two fundamentally different approaches, and they differ in their whole training paradigm rather than only in sampling. **Classifier guidance** trains an unconditional model and steers it with a separate classifier at sampling time. **Classifier-free guidance** trains one model that learns conditional and unconditional denoising together. Taking them in order shows where the mathematics of guidance comes from.

## Classifier guidance

Classifier guidance was introduced in [Diffusion Models Beat GANs on Image Synthesis](https://arxiv.org/abs/2105.05233) by Dhariwal and Nichol, and uses a pretrained classifier to steer an unconditional model.

Training builds two models. An unconditional diffusion model $\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)$ with the standard objective, and a classifier $p_\phi(c \mid \mathbf{x}_t, t)$ that classifies **noisy** images at any noise level, trained on samples from the forward process so it recognises classes even in heavily corrupted images.

At inference, generating a sample of class $c$ starts from noise and denoises with a modified score. The mathematics comes from Bayes' rule applied to the score function:

$$
\nabla_{\mathbf{x}_t}\log p(\mathbf{x}_t \mid c) = \nabla_{\mathbf{x}_t}\log p(\mathbf{x}_t) + \nabla_{\mathbf{x}_t}\log p(c \mid \mathbf{x}_t)
$$

The conditional score, meaning how to denoise towards class $c$, is the unconditional score plus the gradient of the log probability that the current noisy image belongs to that class. The diffusion model supplies the first term and the classifier the second.

Since the noise prediction relates to the [[score-matching#variance-preserving-sde-and-ddpm|score]] by $\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t) \approx -\sqrt{1-\bar{\alpha}_t}\,\nabla_{\mathbf{x}_t}\log p(\mathbf{x}_t)$, the classifier gradient enters as

$$
\tilde{\boldsymbol{\epsilon}}_\theta(\mathbf{x}_t,t,c) = \boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t) - w\sqrt{1-\bar{\alpha}_t}\,\nabla_{\mathbf{x}_t}\log p_\phi(c \mid \mathbf{x}_t,t)
$$

with $w \geq 1$ a **guidance scale** setting the conditioning strength. The gradient is obtained by evaluating the classifier on the current noisy image and backpropagating to its input, and it points in the direction that would make the classifier more confident about class $c$.

The full procedure:

1. Start with noise $\mathbf{x}_T \sim \mathcal{N}(\mathbf{0},\mathbf{I})$.
2. For $t = T, T-1, \dots, 1$:
   - compute the unconditional prediction $\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)$,
   - compute the classifier gradient $\nabla_{\mathbf{x}_t}\log p_\phi(c \mid \mathbf{x}_t,t)$,
   - combine them into the guided prediction $\tilde{\boldsymbol{\epsilon}}_\theta(\mathbf{x}_t,t,c)$,
   - take a DDPM or DDIM update using it.
3. Return $\mathbf{x}_0$.

Raising $w$ trades sample quality against conditioning strength: higher values match the class more strongly but can cost diversity and realism.

The limitation is the separate classifier, which has to work at every noise level, and that is not easy to train. Running both networks at each step also costs compute. Those two problems are what classifier-free guidance removes.

## Conditional training

The alternative starts by training a model that takes the conditioning directly. Given paired training data, images with labels or captions, the denoising network gains an extra input, becoming $\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t,c)$, and the objective extends accordingly:

$$
L_{\text{conditional}} = \mathbb{E}_{\mathbf{x},c,\boldsymbol{\epsilon},t}\left[\lVert\boldsymbol{\epsilon} - \boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t,c)\rVert_2^2\right]
$$

with $\mathbf{x} \sim q(\mathbf{x})$ from the data, $c \sim p(c \mid \mathbf{x})$ the associated conditioning such as a caption, $\boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0},\mathbf{I})$, and $t$ uniform on $\{1,\dots,T\}$. What remains is the architectural question of how $c$ enters the network, and that depends on what kind of thing $c$ is.

## Conditioning mechanisms

**Concatenation** is the simplest. Encode the conditioning into a tensor with spatial dimensions matching $\mathbf{x}_t$ and concatenate along channels before the U-Net. With $\mathbf{x}_t \in \mathbb{R}^{H \times W \times 3}$ and $c$ encoded as $c_{\text{enc}} \in \mathbb{R}^{H \times W \times d}$, the input becomes $[\mathbf{x}_t, c_{\text{enc}}] \in \mathbb{R}^{H \times W \times (3+d)}$. This works when the conditioning is **spatially aligned** with the output, as for segmentation or depth maps where each location in the condition corresponds to one in the image, because the convolutions can then combine them locally.

**Adaptive normalization** injects the conditioning through the normalization layers, predicting their scale and shift from $c$ rather than learning them as fixed parameters. For a feature map $h$:

$$
\mathrm{AdaGN}(h, c) = \gamma(c)\frac{h - \mu(h)}{\sigma(h)} + \beta(c)
$$

where $\mu(h)$ and $\sigma(h)$ are the mean and standard deviation of the feature map and $\gamma(c), \beta(c)$ come from small networks. This lets the conditioning modulate the whole network's behaviour, and it suits **global** conditioning such as class labels or the time step, which have no spatial structure.

**Cross-attention** is the most flexible, and it is the standard for text-to-image. Introduced for this purpose in the [[latent-diffusion|latent diffusion]] paper, it encodes the conditioning into a sequence of embeddings and has the denoising network attend to them with [[attention#cross-attention|cross-attention]] layers from the [[transformer|Transformer]].

For text, a pretrained text encoder converts the prompt into embeddings. [[clip|CLIP]] is a popular choice, having been trained on image-text pairs to produce a joint embedding space where related images and text sit close together, so its text representations already capture visual concepts. Only the text encoder is used.

Given a prompt like "a photo of a cat sitting on a couch", it is tokenized and passed through the encoder to give contextualized embeddings $c = \{c_1, \dots, c_n\} \in \mathbb{R}^{n \times d_c}$, one per token. Each captures the meaning and contextual role of its token: the embedding for "cat" encodes the animal, the one for "sitting" the action.

Because the encoder uses self-attention over the whole sequence, each embedding is informed by its context, so the same word differs by context, as "bank" does between "river bank" and "money bank". The encoder is normally **frozen** during diffusion training, reusing what it learned in pretraining without the cost of fine-tuning a large model. CLIP is common, and T5 or BERT also work.

To wire this into the U-Net, cross-attention layers are inserted at several resolutions so the image features attend to the text. Given feature maps $h \in \mathbb{R}^{h \times w \times d_h}$, flatten them to a sequence in $\mathbb{R}^{(hw) \times d_h}$ and attend against the text embeddings, taking queries from the image and keys and values from the text:

$$
Q = h\mathbf{W}_Q \in \mathbb{R}^{(hw) \times d_k}, \qquad K = c\mathbf{W}_K \in \mathbb{R}^{n \times d_k}, \qquad V = c\mathbf{W}_V \in \mathbb{R}^{n \times d_v}
$$

with learnable projections $\mathbf{W}_Q \in \mathbb{R}^{d_h \times d_k}$, $\mathbf{W}_K \in \mathbb{R}^{d_c \times d_k}$ and $\mathbf{W}_V \in \mathbb{R}^{d_c \times d_v}$. The output is

$$
\mathrm{Attention}(Q,K,V) = \mathrm{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}\right)V \in \mathbb{R}^{(hw) \times d_v}
$$

The attention matrix has shape $(hw) \times n$, so entry $(i,j)$ says how much spatial position $i$ attends to token $j$. Different regions of the image can therefore focus on different parts of the prompt: generating "a red ball next to a blue cube", the region making the ball attends to "red" and "ball" while the region making the cube attends to "blue" and "cube".

These layers sit inside the U-Net's residual blocks at every resolution, in both the downsampling and upsampling paths. A typical block runs:

1. residual convolutional layers with adaptive group normalization, carrying the time embedding,
2. spatial self-attention, letting positions exchange information,
3. cross-attention to the text embeddings, carrying the conditioning.

The pattern repeats at each scale, mirroring the [[transformer#encoder-and-decoder-stacks|Transformer decoder]], which likewise interleaves self-attention and cross-attention. Applying it at multiple resolutions lets the conditioning shape both coarse structure, the global composition at low resolution, and fine detail at high resolution.

## Classifier-free guidance

Conditional models can match their conditioning, but they struggle with the trade-off between fidelity to the condition and diversity. [Classifier-free guidance](https://arxiv.org/abs/2207.12598), by Ho and Salimans, controls that trade-off without any separate classifier.

The idea is to train **one** model that operates both conditionally and unconditionally. During training the conditioning is randomly dropped with probability $p_{\text{uncond}}$, typically 10 to 20 percent, by replacing $c$ with a null token. When dropped the model learns $p(\mathbf{x})$, and when present it learns $p(\mathbf{x} \mid c)$:

$$
L_{\text{CFG}} = \mathbb{E}_{\mathbf{x},c,\boldsymbol{\epsilon},t}\left[\lVert\boldsymbol{\epsilon} - \boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t,c')\rVert_2^2\right]
$$

where $c' = \emptyset$ with probability $p_{\text{uncond}}$ and $c' = c$ otherwise. One set of parameters serves both cases.

At inference, both predictions are computed and combined. The intuition: denoising a noisy image under the condition "a red car", the unconditional prediction $\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t,\emptyset)$ says what to remove given no requirements, heading towards any plausible object, while the conditional prediction says what to remove to reach a red car specifically.

Their difference,

$$
\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t,c) - \boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t,\emptyset)
$$

is the direction in noise space running from "any object" towards "red car". Starting from the unconditional prediction and adding a scaled copy of that difference controls how hard the result is pushed towards the condition:

$$
\tilde{\boldsymbol{\epsilon}}_\theta(\mathbf{x}_t,t,c) = \boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t,\emptyset) + w\big(\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t,c) - \boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t,\emptyset)\big)
$$

or equivalently as a weighted combination:

$$
\tilde{\boldsymbol{\epsilon}}_\theta(\mathbf{x}_t,t,c) = (1-w)\,\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t,\emptyset) + w\,\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t,c)
$$

At $w = 1$ this is exactly the conditional prediction. At $w > 1$ the difference from the unconditional baseline is amplified, pushing harder towards the condition than the conditional model would on its own.

Higher scales match the conditioning more faithfully at the cost of diversity, sometimes producing oversaturated or less realistic images. Lower scales give more diverse and often more realistic samples with weaker adherence. In practice $w = 7$ to $w = 15$ is common for text-to-image, the best value depending on model and application.

The justification is the same score decomposition as for classifier guidance:

$$
\nabla_{\mathbf{x}}\log p(\mathbf{x} \mid c) = \nabla_{\mathbf{x}}\log p(\mathbf{x}) + \nabla_{\mathbf{x}}\log p(c \mid \mathbf{x})
$$

The unconditional prediction approximates the unconditional score, and the difference between the two predictions approximates the classifier gradient $\nabla_{\mathbf{x}}\log p(c \mid \mathbf{x})$ without any classifier existing. The guidance scale then acts as a temperature sharpening the conditional distribution.

This is now the standard approach. It needs no extra network, uses one model for guided and unguided generation, and exposes a single hyperparameter for conditioning strength, which is why Stable Diffusion and most text-to-image models depend on it.
