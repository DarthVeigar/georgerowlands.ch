---
title: CLIP
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, embeddings, transformer, theory]
status: mature
sources: ["src:e328a65d2d", "[[clip-2021]]"]
---

# CLIP

**Contrastive Language-Image Pre-training (CLIP)** learns a shared representation for images and text. An image encoder maps an image to a vector, a text encoder maps a text description to another vector, and training makes the vectors of paired inputs more compatible than the other image-text combinations in the same batch.

This produces an unusually flexible visual model. The text encoder can turn a class description such as *a photo of a dog* into a classifier weight, so the image encoder is not restricted to one fixed list of labels. This is a form of [[transfer-learning|transfer learning]] with no fitted task-specific head. The same geometry also supports text-to-image and image-to-text retrieval.

CLIP is not an image captioner. It compares images with candidate text but does not decode an image into a new sentence.

![A conceptual view of CLIP's shared embedding space. Text and visual inputs are encoded as vectors, then nearby candidates are retrieved by similarity. The examples illustrate the mechanism rather than one continuous query.|900](../../../assets/clip/vector-space.png)

## Why pair images with natural language?

A conventional supervised image classifier is trained against a predetermined label set. Its final layer may distinguish 1,000 ImageNet categories, but adding a new category normally requires labeled examples and another fitted classifier. Natural language can describe far more concepts than one fixed taxonomy can enumerate, including objects, actions, scenes, styles, relationships, and written text inside images.

The abundance of image-text pairs on the web also changes how supervision can be collected. An alt-text string, title, or nearby description is noisy, but it is already attached to an image. CLIP calls this **natural-language supervision**. The paper deliberately avoids insisting that it is purely supervised, self-supervised, or weakly supervised because all three terms had been used for closely related methods. The essential fact is that the observed pairing supplies the training signal without a separately assigned class id.

The two encoders cannot simply be trained independently and then compared. Their coordinate systems are arbitrary. Even if an independently trained image encoder and text encoder both represent the idea of a car, nothing requires the car features to occupy the same direction or even to have the same dimension. Joint training supplies paired anchors and learns projections that make the two coordinate systems comparable.

This is a cross-modal instance of [[representation-learning#reuse-and-alignment|representation alignment]]. It does not make every property of an image and sentence identical. It learns the geometry needed by the pairing objective.

## Two encoders, one coordinate system

For an image $I_i$ and a text sequence $T_j$, let

$$
\mathbf{h}^{I}_i = f_{\boldsymbol{\theta}_I}(I_i),
\qquad
\mathbf{h}^{T}_j = g_{\boldsymbol{\theta}_T}(T_j)
$$

be the features produced by the image and text encoders. Trainable linear projections map these features into a common $d_e$-dimensional space:

$$
\tilde{\mathbf{u}}_i = \mathbf{W}_I \mathbf{h}^{I}_i,
\qquad
\tilde{\mathbf{v}}_j = \mathbf{W}_T \mathbf{h}^{T}_j.
$$

CLIP then [[inner-product#normalization|normalizes]] both vectors:

$$
\mathbf{u}_i =
\frac{\tilde{\mathbf{u}}_i}
{\lVert \tilde{\mathbf{u}}_i \rVert_2},
\qquad
\mathbf{v}_j =
\frac{\tilde{\mathbf{v}}_j}
{\lVert \tilde{\mathbf{v}}_j \rVert_2}.
$$

Every final embedding therefore lies on the unit hypersphere. Its dot product with an embedding from the other modality is exactly their cosine similarity:

$$
s_{ij}
= \mathbf{u}_i^\top \mathbf{v}_j
= \cos(\mathbf{u}_i,\mathbf{v}_j)
\in [-1,1].
$$

Normalization removes vector magnitude as a way to inflate compatibility. The model must organize directions in the shared space instead.

### Image encoder

The original work trained five modified ResNets and three Vision Transformers. The modified ResNet uses the ResNet-D stem, antialiased blur pooling, and an attention-pooling layer in place of ordinary global average pooling. Its query is conditioned on the global average-pooled feature. The Vision Transformer splits an image into patches, embeds them as a sequence, and processes them with a [[transformer]]. CLIP adds an extra layer normalization before the ViT transformer and changes the initialization slightly.

These architectures are alternatives, not two stages of one model. A particular CLIP model has one image encoder.

### Text encoder

The base text encoder in the paper is a 12-layer, width-512 Transformer with eight [[attention]] heads and about 63 million parameters. It reads lower-cased [[byte-pair-encoding|BPE]] tokens from a vocabulary of 49,152, with sequences capped at 76 tokens and bracketed by start-of-sequence and end-of-sequence tokens.

The highest-layer activation at the end-of-sequence token becomes the text feature. It is layer-normalized and linearly projected into the shared space. The text transformer uses causal, masked self-attention. The paper retained this mask so the encoder could potentially be initialized from a language model or trained with an auxiliary language-modeling objective. Those possibilities were left for future work, so the causal mask should not be read as evidence that CLIP itself generates text.

Both encoders in the original experiments were trained from scratch. The authors also deliberately used linear projections rather than the nonlinear projection heads common in image-only contrastive learning. They observed no training-efficiency difference between the two choices in their setup.

## The symmetric contrastive objective

Take a batch of $N$ observed image-text pairs

$$
\{(I_1,T_1),\ldots,(I_N,T_N)\}.
$$

![Contrastive pretraining scores every visual-text combination in a batch and trains both encoders so the observed pairs on the diagonal outrank the alternatives.|760](../../../assets/clip/contrastive-pretraining.svg)

This adaptation follows Figure 1 of [[clip-2021|the paper]] and the [official OpenAI overview](https://openai.com/index/clip/).

After encoding and normalization, [[matrix-multiplication]] computes every cross-modal similarity at once:

$$
\mathbf{S} = \mathbf{U}\mathbf{V}^{\top},
\qquad
S_{ij} = \mathbf{u}_i^\top \mathbf{v}_j,
$$

where row $i$ is image $I_i$ and column $j$ is text $T_j$. The diagonal contains the observed pairs. The other $N-1$ texts are alternatives for each image, and the other $N-1$ images are alternatives for each text.

![A batch similarity matrix with paired visual and text examples on the diagonal. The highlighted diagonal records the observed pairings, while every other cell is an in-batch alternative.|560](../../../assets/clip/similarity-matrix.png)

The objective does not require every off-diagonal similarity to be zero or negative. It requires each paired score to outrank the alternatives in its row and column. This matters because an off-diagonal pair can still be semantically compatible. Two photographs of dogs may have different captions in the batch, but neither image-caption combination is a genuine semantic contradiction.

### Logit scale and temperature

Cosine similarities occupy the small interval $[-1,1]$. CLIP multiplies them by a learned positive logit scale

$$
\alpha = \exp(a) = \frac{1}{\tau}
$$

to form

$$
Z_{ij}
= \alpha S_{ij}
= \frac{\mathbf{u}_i^\top \mathbf{v}_j}{\tau}.
$$

The exponential parameterization keeps the scale positive. The paper initialized the equivalent temperature at $\tau=0.07$ and optimized the log scale directly. It clipped $\alpha$ to at most $100$, equivalent to $\tau \geq 0.01$, because larger scales caused training instability.

:::example How temperature changes the candidate distribution
Suppose one image has cosine similarities

$$
[0.8,\ 0.3,\ 0.1]
$$

with the candidate texts *dog*, *cat*, and *car*. At $\tau=1$, softmax gives approximately

$$
[0.475,\ 0.288,\ 0.236].
$$

At the paper's initial $\tau=0.07$, the logits are approximately

$$
[11.43,\ 4.29,\ 1.43],
$$

and the probabilities become approximately

$$
[0.9992,\ 0.0008,\ 0.0000].
$$

A smaller temperature amplifies score differences and lowers the entropy of the distribution. It also makes a mistaken ranking more costly. The scale therefore changes both confidence and gradient magnitudes, which is why allowing it to grow without a bound can destabilize training.
:::

### Image-to-text loss

For each image $I_i$, apply a softmax across row $i$:

$$
p(T_j \mid I_i)
=
\frac{\exp(Z_{ij})}
{\sum_{k=1}^{N}\exp(Z_{ik})}.
$$

The paired text $T_i$ is the target, so the row-wise [[entropy#relation-to-cross-entropy-kl-and-perplexity|cross-entropy]] is

$$
L_{\mathrm{i2t}}
=
-\frac{1}{N}
\sum_{i=1}^{N}
\log p(T_i \mid I_i)
=
-\frac{1}{N}
\sum_{i=1}^{N}
\log
\frac{\exp(Z_{ii})}
{\sum_{k=1}^{N}\exp(Z_{ik})}.
$$

This is an $N$-way classification problem created inside the batch. Image $I_i$ must identify its paired text among the $N$ candidates. More explicitly, the target distribution is the one-hot vector $y_{ij} = \mathbb{1}[j=i]$. Its cross-entropy with the predicted row is

$$
-\sum_{j=1}^{N}
y_{ij} \log p(T_j \mid I_i)
=
-\log p(T_i \mid I_i),
$$

because every term except the diagonal target has weight zero.

### Text-to-image loss

The same similarity matrix is read by columns. For text $T_j$,

$$
p(I_i \mid T_j)
=
\frac{\exp(Z_{ij})}
{\sum_{k=1}^{N}\exp(Z_{kj})},
$$

and

$$
L_{\mathrm{t2i}}
=
-\frac{1}{N}
\sum_{j=1}^{N}
\log p(I_j \mid T_j)
=
-\frac{1}{N}
\sum_{j=1}^{N}
\log
\frac{\exp(Z_{jj})}
{\sum_{k=1}^{N}\exp(Z_{kj})}.
$$

The final loss averages the two retrieval directions:

$$
L_{\mathrm{CLIP}}
=
\frac{1}{2}
\left(
L_{\mathrm{i2t}} + L_{\mathrm{t2i}}
\right).
$$

Either directional loss already backpropagates through both encoders because every logit depends on an image and a text embedding. The symmetric average is useful because it asks the same geometry to work for both image-to-text and text-to-image ranking.

### In-batch alternatives and mutual information

This objective has the form of a multi-class N-pair loss, commonly called **InfoNCE**. Each observed pair is positive and the other items in the batch provide alternatives without a separate negative-sampling procedure. A batch contains $N$ observed pairs and $N(N-1)$ off-diagonal matrix entries. For example, $N=32$ gives 32 observed pairs and $32 \cdot 31 = 992$ off-diagonal comparisons.

Under the standard InfoNCE sampling assumptions, where positive pairs are sampled from the joint distribution and alternatives are sampled from the product of marginals, the one-direction expected loss gives the lower bound

$$
I(I;T) \geq \log N - L_{\mathrm{NCE}}.
$$

This connects the loss to [[mutual-information|mutual information]], but “CLIP maximizes mutual information” is only a qualified summary. Web pairs are noisy, batches can contain duplicate or semantically overlapping descriptions, and the in-batch alternatives are not guaranteed to be true negatives. The practical objective is the explicit ranking loss above. The bound explains one aspect of it under additional sampling assumptions.

## Why matching instead of caption generation?

An apparently natural alternative is to train the text model to generate an image caption. The CLIP authors tried this first, but exact generation spent substantial computation predicting word order and wording that were not necessary for broad visual transfer.

In their efficiency study, replacing a captioning language model with bag-of-words text prediction made zero-shot ImageNet learning about three times more efficient. Replacing bag-of-words prediction with contrastive image-text matching produced another roughly fourfold efficiency gain. These are empirical comparisons in that experiment, not universal constants, but they explain the paper's choice of a simple pair-matching objective.

![In the paper's early objective comparison, bag-of-words prediction learns zero-shot ImageNet recognition about three times as efficiently as caption generation, and contrastive matching gains another factor of about four.|620](../../../assets/clip-2021/efficiency-ablation.png)

The tradeoff is important. Matching makes CLIP efficient and gives it a useful shared geometry, but the model can only score supplied candidates. It cannot produce a caption that was not proposed.

## Training at web scale

The paper constructed WebImageText (WIT), a private dataset of 400 million image-text pairs from publicly available internet sources. Its collection used about 500,000 text queries, including common Wikipedia words, high-PMI bigrams, popular article names, and WordNet synsets. Results were capped at 20,000 pairs per query to make the collection approximately class-balanced.

The eight reported image encoders were trained for 32 epochs with:

- a batch size of 32,768,
- Adam with decoupled weight decay,
- a cosine learning-rate schedule,
- mixed precision and distributed similarity computation,
- only a random square crop as image augmentation.

The largest ResNet took 18 days on 592 V100 GPUs. The largest ViT took 12 days on 256 V100 GPUs. This scale matters to the result. Large batches provide many alternatives per anchor, and the broad dataset exposes the encoders to many visual concepts and natural-language descriptions.

Larger batches are not automatically better in every contrastive system. They are computationally expensive, and they increase the chance that semantically valid alternatives are treated as negatives. In CLIP, batch scale, dataset scale, and the simple objective were developed together.

## Zero-shot classification is a generated classifier

![Class descriptions are encoded once to create text prototypes. A new visual input is compared with those prototypes, and the highest-scoring description supplies the predicted class.|760](../../../assets/clip/zero-shot-classification.svg)

This is the zero-shot half of the same official approach diagram.

Suppose a downstream task has classes $c_1,\ldots,c_K$. Turn every class into one or more natural-language prompts, encode them, and normalize the resulting vectors. If class $c_k$ has text prototype $\mathbf{v}_k$, an image embedding $\mathbf{u}$ receives the score

$$
z_k = \alpha \mathbf{u}^{\top}\mathbf{v}_k.
$$

The predicted distribution is

$$
p(c_k \mid I)
=
\frac{\exp(z_k)}
{\sum_{\ell=1}^{K}\exp(z_\ell)},
$$

and the predicted class is

$$
\hat{c}
=
\arg\max_k
\mathbf{u}^{\top}\mathbf{v}_k.
$$

This is a multinomial logistic-regression classifier with normalized inputs, normalized weights, no bias, and temperature scaling. The image encoder supplies the features. The text encoder acts as a hypernetwork that generates the classifier weights from language. Since the class embeddings do not depend on the test image, they can be computed once and cached.

### What zero-shot means here

**Zero-shot** means that no labeled examples from the downstream task are used to fit a task-specific classifier. It does not mean that the model had never encountered the class name, related images, or the underlying concept in its 400 million pretraining pairs.

For example, a zero-shot ImageNet evaluation does not train on ImageNet's 1.28 million labeled training images. It is still plausible that WIT contains many dogs and many texts about dogs. The capability comes from transferring that broad pretraining experience through the class description.

The candidate set also defines the problem. Asking CLIP to choose between *dog*, *cat*, and *car* is not the same task as asking it to choose among 1,000 fine-grained labels. The resulting softmax probabilities are conditional on the candidates and prompts supplied.

### Prompting supplies missing context

A bare class name often differs from the sentence-like text seen during pretraining and can be ambiguous. *Crane* can mean a bird or a machine. *Boxer* can mean a dog breed or an athlete. This makes [[prompting]] part of classifier construction. The default prompt

> `a photo of a {label}`

both resembles the pretraining text distribution more closely and supplies visual context. It improved ImageNet accuracy by 1.3 percentage points in the paper.

Task-specific context can help further. The authors used prompts such as `a photo of a {label}, a type of pet` for pet breeds, quotation marks for OCR targets, and `a satellite photo of a {label}` for satellite imagery.

They also created several prompts per class, averaged the resulting **text embeddings**, normalized the average, and cached that one prototype. On ImageNet, an ensemble of 80 prompts added 3.5 points beyond the default prompt. Across 36 datasets, prompt engineering and ensembling improved average score by almost five points.

![Prompt context and embedding-space ensembling improved average zero-shot performance by almost five points across the paper's evaluation suite. The gain was comparable to moving to a model with about four times the inference compute.|500](../../../assets/clip-2021/prompt-engineering.png)

This sensitivity is both a capability and a limitation. Natural language makes the classifier easy to specify, but wording and class design become part of the model.

## Retrieval uses the same geometry

For text-to-image retrieval, encode a query $\mathbf{v}_{\mathrm{query}}$, compare it with cached image embeddings $\mathbf{u}_1,\ldots,\mathbf{u}_M$, and rank by

$$
\operatorname{score}(T_{\mathrm{query}}, I_m)
=
\mathbf{v}_{\mathrm{query}}^\top \mathbf{u}_m.
$$

Image-to-text retrieval reverses the roles. The system is bidirectional because training optimized both row-wise and column-wise rankings. Database embeddings can be cached, so a new query needs one encoder pass followed by nearest-neighbor search in the shared space.

![A text query and a visual collection are encoded into the same vector space. Ranking the cached visual embeddings by similarity to the query produces semantic search.|760](../../../assets/clip/retrieval.png)

Retrieval remains relative to the database. CLIP returns the closest available item even when none is a good match, unless the surrounding system adds a rejection threshold or calibration mechanism.

## What worked, and what did not

The largest model reached 76.2% top-1 ImageNet accuracy without fitting on ImageNet's labeled training split, matching the original supervised ResNet-50. Across 27 datasets, zero-shot CLIP beat a supervised linear classifier on ResNet-50 features on 16. It was particularly strong on tasks that benefited from the breadth of natural-language supervision, including OCR, geolocation, scene understanding, and action recognition.

The result was not uniform. Zero-shot CLIP was weak on several specialized, abstract, or systematic tasks, including satellite-image classification, tumor detection, object counting, traffic-sign recognition, and estimating the distance to the nearest car. The same method could be far above one baseline on a car dataset and far below it on aircraft or flower recognition.

![Zero-shot CLIP compared with a supervised linear probe on ResNet-50 features. Positive values favor CLIP. The spread shows that natural-language supervision transfers very differently across tasks.|500](../../../assets/clip-2021/zs-clip-vs-rn50.png)

Several boundaries matter when interpreting CLIP:

- **Not fully supervised performance:** on average, zero-shot CLIP roughly matched a four-shot linear probe on the same CLIP representation, but it usually remained 10 to 25 points below a fully supervised linear probe.
- **Natural shifts are not arbitrary OOD robustness:** zero-shot CLIP reduced the robustness gap on several natural ImageNet shifts, yet it still failed on truly [[transfer-learning#out-of-distribution-data|out-of-distribution inputs]]. On MNIST, a logistic regression model on raw pixels outperformed zero-shot CLIP.
- **Validation influenced development:** although evaluation was called zero-shot, the authors repeatedly queried full validation sets while developing prompts and methods. The selected benchmark collection was therefore partly co-adapted to CLIP.
- **Pretraining overlap cannot be ruled out completely:** the paper's detector found median benchmark overlap of 2.2% and average overlap of 3.2%, with small estimated accuracy effects. The detector could not guarantee recall over 400 million examples.
- **Web data imports social bias:** WIT was unfiltered and uncurated. The paper found harmful associations whose rates changed with the candidate labels and wording. Open-vocabulary class construction can also lower the barrier to bespoke surveillance uses.

CLIP's central contribution is therefore not that one objective solves vision. It is that a simple dual-encoder geometry, natural-language supervision, and enough scale turn text into a reusable interface for visual transfer. That interface is powerful precisely because it is open ended, and it must be evaluated with equal care for the prompts, candidate set, pretraining distribution, and downstream setting.
