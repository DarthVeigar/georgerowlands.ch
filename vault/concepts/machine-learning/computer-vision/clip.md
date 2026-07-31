---
title: CLIP
type: concept
created: 2026-07-29
updated: 2026-07-30
tags: [training, embeddings, transformer, theory]
status: mature
sources: ["src:e328a65d2d", "[[clip-2021]]"]
---

# CLIP

**Contrastive Language-Image Pre-training (CLIP)** learns a shared representation for images and text, and was introduced in [Radford et al. (2021)](https://arxiv.org/abs/2103.00020) with a shorter [overview from OpenAI](https://openai.com/index/clip/). An image encoder maps an image to a vector, a text encoder maps a text description to another vector, and training makes the vectors of paired inputs more compatible than the other image-text combinations in the same batch.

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
\mathbf{h}_{\mathrm{I},i} = f_{\boldsymbol{\theta}_\mathrm{I}}(I_i),
\qquad
\mathbf{h}_{\mathrm{T},j} = g_{\boldsymbol{\theta}_\mathrm{T}}(T_j)
$$

be the features produced by the image and text encoders, with upright $\mathrm{I}$ and $\mathrm{T}$ marking the modality so they are not confused with the inputs $I_i$ and $T_j$ or with the transpose. Trainable linear projections map these features into a common $d_e$-dimensional space:

$$
\tilde{\mathbf{u}}_i = \mathbf{W}_\mathrm{I} \mathbf{h}_{\mathrm{I},i},
\qquad
\tilde{\mathbf{v}}_j = \mathbf{W}_\mathrm{T} \mathbf{h}_{\mathrm{T},j}.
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

## Why matching rather than captioning

The objective was chosen for training efficiency, and the paper arrived at it by discarding two alternatives in turn.

The first attempt, following VirTex, jointly trained an image CNN and a text transformer from scratch **to predict the caption of an image**. The second replaced that with a **bag-of-words** target: predict which words occur in the caption, ignoring their order. Both share one commitment, that the model must recover the *exact words* of the text attached to an image. That is a hard target because the mapping is one-to-many. The same photograph honestly supports a caption, an alt-text string, a joke, or a product listing, and a model forced to reproduce one of them spends capacity on wording that carries no visual information.

CLIP keeps the pairing signal and drops the wording requirement. Instead of asking which words the text contains, it asks **which text as a whole belongs with this image**, choosing among the other texts in the batch. That is a strictly easier proxy task: it requires only that paired text be ranked above unpaired text, never that any particular token be produced.

Each relaxation bought efficiency, measured as the rate of zero-shot ImageNet transfer per unit of compute:

![In the paper's early objective comparison, bag-of-words prediction learns zero-shot ImageNet recognition about three times as efficiently as caption generation, and contrastive matching gains another factor of about four.|620](../../../assets/clip-2021/efficiency-ablation.png)

Captioning to bag-of-words is worth about $3\times$, and bag-of-words to contrastive matching about another $4\times$. These are measurements from one experimental setup rather than constants, but together they are the reason the final objective is a ranking loss.

The tradeoff is the one named in the introduction. Matching makes CLIP efficient and gives it a reusable geometry, but the model can only score candidates it is given. It cannot produce a caption nobody proposed.

## The symmetric contrastive objective

Take a batch of $N$ observed image-text pairs

$$
\{(I_1,T_1),\ldots,(I_N,T_N)\}.
$$

![Contrastive pretraining scores every visual-text combination in a batch and trains both encoders so the observed pairs on the diagonal outrank the alternatives.|760](../../../assets/clip/contrastive-pretraining.svg)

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

Cosine similarities live in $[-1,1]$, which is far too narrow a range for a softmax to separate. CLIP therefore rescales them before the softmax by a positive **logit scale** $\beta$, giving

$$
Z_{ij} = \beta\, S_{ij}.
$$

This is exactly the [[sampling-adapters#temperature|temperature]] knob from decoding, written the other way up. There, logits are divided by a temperature $T$; here, similarities are multiplied by $\beta$. Setting $\tau = \beta^{-1}$ makes the two identical, $Z_{ij} = S_{ij}/\tau$, and the effect on the softmax is the one described for [[logits]]: small $\tau$ sharpens the distribution, large $\tau$ flattens it.

There is only **one number** here, which is worth stressing because the three names suggest otherwise. The trainable parameter is a single scalar $\lambda$, the log of the scale. The scale and the temperature are then read off it,

$$
\beta = \exp\!\big(\min(\lambda,\ \log 100)\big),
\qquad
\tau = \beta^{-1},
$$

so $\tau$ is not separately learned and being a reciprocal costs nothing. It is a renaming, chosen so the formula matches the familiar softmax temperature. Optimizing in log space is what keeps $\beta$ positive for free, since $\exp$ cannot return a negative number, and it means gradient steps are multiplicative on $\beta$ rather than additive.

The $\min$ is the paper's **clamp**: $\beta$ is prevented from exceeding $100$, equivalently $\tau \geq 0.01$, because larger scales destabilized training. The equivalent temperature was initialized at $\tau = 0.07$. Making $\lambda$ trainable at all is a deliberate choice to remove a hyperparameter that would otherwise need tuning per run.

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

### The loss in both directions

The scaled matrix $\mathbf{Z}$ is read twice, once along rows and once along columns, and the two readings are the same computation on $\mathbf{Z}$ and $\mathbf{Z}^\top$. Softmax over a row gives the distribution over texts for a fixed image, and over a column the distribution over images for a fixed text:

$$
p(T_j \mid I_i)
= \frac{\exp(Z_{ij})}{\sum_{k=1}^{N}\exp(Z_{ik})},
\qquad
p(I_i \mid T_j)
= \frac{\exp(Z_{ij})}{\sum_{k=1}^{N}\exp(Z_{kj})}.
$$

In both directions the target is the diagonal, so the loss is the [[entropy#relation-to-cross-entropy-kl-and-perplexity|cross-entropy]] of a one-hot target $y_{ij} = \mathbb{1}[j = i]$ against the predicted distribution. Because every term but the diagonal has weight zero, that cross-entropy collapses to a single log,

$$
-\sum_{j=1}^{N} y_{ij}\log p(T_j\mid I_i) = -\log p(T_i \mid I_i),
$$

and averaging over the batch in each direction gives

$$
L_{\mathrm{i2t}} = -\frac{1}{N}\sum_{i=1}^{N}\log p(T_i \mid I_i),
\qquad
L_{\mathrm{t2i}} = -\frac{1}{N}\sum_{j=1}^{N}\log p(I_j \mid T_j),
\qquad
L_{\mathrm{CLIP}} = \tfrac{1}{2}\left(L_{\mathrm{i2t}} + L_{\mathrm{t2i}}\right).
$$

So each direction is an ordinary $N$-way classification problem, manufactured inside the batch: image $I_i$ must pick its partner out of $N$ candidates. Either direction alone already trains both encoders, since every logit depends on an image embedding and a text embedding. The symmetric average is there to ask one geometry to serve both rankings rather than only the one being optimized.

### Why this is InfoNCE

At $\tau = 1$ the two expressions above are nothing more than multi-class cross-entropy with $N$ classes. That is the honest baseline description of the loss, and everything below is about what the construction buys beyond it.

The construction is a **multi-class N-pair loss**, popularized as **InfoNCE**. Each observed pair is the positive, and the other items in the batch supply alternatives without a separate negative-sampling procedure. A batch of $N$ pairs yields $N$ positives and $N(N-1)$ off-diagonal comparisons, so $N = 32$ already gives $32 \cdot 31 = 992$ contrasts for free.

There is a cleaner way to see what the softmax is doing, which also explains where the density ratio comes from. Suppose one candidate is drawn from the joint $p(I,T)$ and the other $N-1$ independently from the marginal $p(T)$, and let $h$ be the index of the true positive. Nothing distinguishes the slots in advance, so the prior is uniform, $p(h = k) = 1/N$. Applying [[bayesian-inference|Bayes' rule]] to ask which slot holds the positive gives

$$
p(h = i \mid I, T_{1:N})
= \frac{\dfrac{p(T_i \mid I)}{p(T_i)}}
{\sum_{k=1}^{N} \dfrac{p(T_k \mid I)}{p(T_k)}},
$$

because the uniform prior cancels and each candidate contributes a likelihood ratio. That is a softmax whose logits are $\log\frac{p(T\mid I)}{p(T)}$. So the loss is the cross-entropy of the true posterior, and $Z_{ij}$ is a learned stand-in for that **density ratio**. This is the same move that turns density estimation into classification in noise-contrastive estimation, and it is why the scores behave like logistic-regression logits rather than like distances.

The name InfoNCE comes from what the density ratio is: the quantity inside [[mutual-information|mutual information]],

$$
I(\mathcal{I};\mathcal{T})
= \mathbb{E}_{p(I,T)}\!\left[\log \frac{p(I,T)}{p(I)\,p(T)}\right],
$$

which measures how much observing an image reduces uncertainty about its text. Substituting the optimal scorer into the loss yields

$$
I(\mathcal{I};\mathcal{T}) \;\geq\; \log N - L_{\mathrm{NCE}},
$$

so driving the loss down pushes a lower bound on mutual information up.

Two consequences are worth keeping. The bound is capped at $\log N$ regardless of how good the model gets, which is one concrete reason batch size matters here: CLIP's batch of $32{,}768$ puts the ceiling at $\log N \approx 10.4$ nats. And the bound holds only under its sampling assumptions, which web data violates. Pairs are noisy, a batch can contain two near-identical captions, and in-batch alternatives are not guaranteed to be true negatives. So "CLIP maximizes mutual information" is a qualified summary of a bound, not a description of the objective. The objective is the ranking loss above.

## Training at web scale

The dataset was assembled query-first rather than by scraping and filtering afterwards. The authors built a list of about **500,000 queries**, comprising every word occurring at least 100 times in English Wikipedia, high pointwise-mutual-information bigrams, the names of Wikipedia articles above a search-volume threshold, and any WordNet synset not already included. They then searched publicly available internet sources for image-text pairs **whose text contains one of those queries**.

The **20,000 cap** is a per-query limit on how many pairs are kept. Without it the frequency distribution of the queries would carry straight into the dataset, and common words would dominate while rare concepts contributed a handful of examples each. Capping every query at the same ceiling flattens that distribution, which is what the paper means by approximately **class-balanced**: the queries act as proxy classes, and no proxy class may exceed $20{,}000$ examples. The result, WebImageText (WIT), holds 400 million pairs and a total word count comparable to GPT-2's WebText.

Eight image encoders were trained, spanning two families:

- **Five ResNets:** ResNet-50, ResNet-101, and three scaled with EfficientNet-style rules to roughly $4\times$, $16\times$ and $64\times$ the compute of ResNet-50, denoted RN50x4, RN50x16 and RN50x64.
- **Three Vision Transformers:** ViT-B/32, ViT-B/16 and ViT-L/14, where the number is the patch side length in pixels.

All were trained for 32 epochs with Adam and decoupled weight decay, a cosine learning-rate schedule, mixed precision, similarity computation sharded across GPUs, and a random square crop as the only image augmentation. The largest ResNet took 18 days on 592 V100 GPUs and the largest ViT 12 days on 256. ViT-L/14 was then pretrained for one further epoch at 336-pixel resolution, and that model, ViT-L/14@336px, is the one the paper means by "CLIP" unless it says otherwise. Vision Transformers turned out roughly $3\times$ more compute-efficient than the ResNets, which is why the best model is a ViT.

Scale is not incidental to the result. Large batches supply many alternatives per anchor, and a broad dataset exposes the encoders to many concepts. But larger batches are not automatically better in contrastive training: they cost compute and raise the chance that a semantically valid match is treated as a negative. Batch scale, dataset scale and the simple objective were developed together.

## Zero-shot classification is a generated classifier

An ordinary classifier is a set of weight vectors, one per class, plus a softmax. Fitting it needs labeled examples. The observation behind zero-shot CLIP is that the text encoder already produces vectors in the same space as image embeddings, so a class description can be encoded into a weight vector directly. The classifier is **written rather than fitted**, and the text encoder acts as a hypernetwork that generates its weights from language.

**Zero-shot** here means precisely that: no labeled examples from the downstream task are used to fit anything. It does not mean the model never encountered the class name, related images, or the concept during pretraining. A zero-shot ImageNet evaluation does not touch ImageNet's 1.28 million labeled training images, but WIT plainly contains many dogs and much text about dogs. The capability is transfer of broad pretraining experience through the class description, not knowledge from nowhere.

![Class descriptions are encoded once to create text prototypes. A new visual input is compared with those prototypes, and the highest-scoring description supplies the predicted class.|760](../../../assets/clip/zero-shot-classification.svg)

Concretely, for classes $c_1,\ldots,c_K$, write each as a natural-language prompt, encode and normalize it to get a text prototype $\mathbf{v}_k$. An image embedding $\mathbf{u}$ then receives scores and a predicted distribution

$$
z_k = \beta\, \mathbf{u}^{\top}\mathbf{v}_k,
\qquad
p(c_k \mid I) = \frac{\exp(z_k)}{\sum_{\ell=1}^{K}\exp(z_\ell)},
\qquad
\hat{c} = \arg\max_k\ \mathbf{u}^{\top}\mathbf{v}_k.
$$

This is multinomial logistic regression with normalized inputs, normalized weights, no bias, and temperature scaling. Since the prototypes do not depend on the test image, they are computed once and cached.

One consequence follows from the softmax rather than from CLIP: the candidate set defines the problem. Choosing among *dog*, *cat* and *car* is not the task of choosing among 1,000 fine-grained labels, and the probabilities are conditional on whatever candidates and prompts were supplied.

### Prompting supplies missing context

A bare class name often differs from the sentence-like text seen during pretraining and can be ambiguous. *Crane* can mean a bird or a machine. *Boxer* can mean a dog breed or an athlete. This makes [[prompting]] part of classifier construction. The default prompt

> `a photo of a {label}`

both resembles the pretraining text distribution more closely and supplies visual context. It improved ImageNet accuracy by 1.3 percentage points in the paper.

Task-specific context can help further. The authors used prompts such as `a photo of a {label}, a type of pet` for pet breeds, quotation marks for OCR targets, and `a satellite photo of a {label}` for satellite imagery.

They also created several prompts per class, averaged the resulting **text embeddings**, normalized the average, and cached that one prototype. On ImageNet, an ensemble of 80 prompts added 3.5 points beyond the default prompt. Across 36 datasets, prompt engineering and ensembling improved average score by almost five points.

![Prompt context and embedding-space ensembling improved average zero-shot performance by almost five points across the paper's evaluation suite. The gain was comparable to moving to a model with about four times the inference compute.|500](../../../assets/clip-2021/prompt-engineering.png)

This sensitivity is both a capability and a limitation. Natural language makes the classifier easy to specify, but wording and class design become part of the model.

## What worked, and what did not

The largest model reached 76.2% top-1 ImageNet accuracy without fitting on ImageNet's labeled training split, matching the original supervised ResNet-50. Across 27 datasets, zero-shot CLIP beat a supervised linear classifier on ResNet-50 features on 16. It was particularly strong on tasks that benefited from the breadth of natural-language supervision, including OCR, geolocation, scene understanding, and action recognition.

The result was not uniform. Zero-shot CLIP was weak on several specialized, abstract, or systematic tasks, including satellite-image classification, tumor detection, object counting, traffic-sign recognition, and estimating the distance to the nearest car. The same method could be far above one baseline on a car dataset and far below it on aircraft or flower recognition.

![Zero-shot CLIP compared with a supervised linear probe on ResNet-50 features. Positive values favor CLIP. The spread shows that natural-language supervision transfers very differently across tasks.|500](../../../assets/clip-2021/zs-clip-vs-rn50.png)

### The representation is strong even without zero-shot

Zero-shot is the headline, but it evaluates the whole pipeline of encoder, prompt and candidate set at once. Fitting a plain linear classifier on frozen CLIP features isolates the image encoder alone, and on that measure CLIP also wins:

![Change in score from fitting logistic regression on CLIP features rather than on Noisy Student EfficientNet-L2 features, across 27 datasets. Green bars favor CLIP.|500](../../../assets/clip-2021/linear-probe-vs-sota.png)

Against the best available ImageNet model, a linear probe on CLIP features wins on 21 of 27 datasets, by margins reaching $+23.6$ on rendered-text SST2 and $+22.7$ on geolocation, and loses by at most $3.0$, on ImageNet itself. The pattern says what the extra supervision bought: the largest gains are on tasks whose content is described in language far more often than it is labeled in a taxonomy, and the one clear loss is the benchmark the competitor was optimized for.

Two details qualify the result. Small CLIP models do not dominate, since a CLIP ResNet-50 underperforms ResNets trained on ImageNet-21k, and the win comes from scaling. And CLIP Vision Transformers proved roughly $3\times$ more compute-efficient than CLIP ResNets, which is why the best model is a ViT.

Plotting transfer score against ImageNet score separates the two things a good ImageNet number could mean:

![Linear-probe transfer score against ImageNet score for CLIP and a range of pretrained vision models, over Kornblith et al.'s 12 datasets and over 26 datasets, with the diagonal marking equal transfer and ImageNet performance.|760](../../../assets/clip-2021/task-shift.png)

Most models track the diagonal or fall below it, so their transfer score is roughly predicted by their ImageNet score and nothing more. The CLIP points sit clearly above, meaning they transfer better than their ImageNet accuracy would suggest. Being good at ImageNet and being generally useful are separable, and CLIP buys the second without the first.

### Zero-shot beats CLIP's own few-shot

The oddest result in the paper is what happens when you give the model a handful of labeled examples:

![Average score over 20 datasets against labeled examples per class, comparing linear probes on CLIP, BiT-M, SimCLRv2 and ResNet-50 features, with zero-shot CLIP marked as a star on the vertical axis at zero examples.|500](../../../assets/clip-2021/zeroshot-vs-fewshot.png)

A linear probe on CLIP features given one example per class scores well *below* zero-shot CLIP, and needs about four examples per class just to draw level. Adding supervision makes the system worse before it makes it better.

The reason is that the two use the same features but different weights. The zero-shot classifier's weights come from the text encoder, which has effectively seen enormous amounts of relevant description. A one-shot linear probe throws that away and estimates the weights afresh from a single image per class. Nothing carries the prior across, because CLIP never optimized for few-shot use.

The paper contrasts this with people, and the contrast is stark. On Oxford Pets, humans go from $53.7\%$ with no examples to $75.7\%$ with one, gaining twenty-two points from a single image per breed, while CLIP's probe *loses* ground over the same interval. Humans integrate one example with prior knowledge; a linear probe cannot. Combining zero-shot strength with efficient few-shot learning is left open. Two consolations: zero-shot CLIP still scores $93.5\%$ on that task against the humans' best, and the categories hardest for CLIP tend to be the ones hardest for people too.

### Robustness to natural distribution shift

The most striking single result is about the **robustness gap**, the tendency of ImageNet models to lose far more accuracy on natural shifts than their in-distribution score suggests:

![Average accuracy on seven natural distribution-shift datasets against accuracy on class-subsampled ImageNet, for zero-shot CLIP, standard ImageNet training, and existing robustness techniques, with an ideal robust model on the diagonal.|500](../../../assets/clip-2021/robustness-gap.png)

Every ImageNet-trained model lies on one curve well below the diagonal, and existing robustness methods move along that curve rather than off it. Zero-shot CLIP sits on a visibly different and higher curve, closing up to $75\%$ of the gap. The natural reading is that the gap is a property of adapting to one distribution, and CLIP's zero-shot classifiers never adapt to any.

That reading is supported by what happens when it does adapt. Fitting CLIP to ImageNet raises ImageNet accuracy by $9.2$ points and *reduces* average robustness, and few-shot CLIP is less robust than zero-shot CLIP. Robustness here comes from not fitting, which is a real constraint rather than a free property of the representation.

### Limitations

The paper's own limitations section is unusually direct, and three of its points are sharper than the results above suggest.

**Zero-shot CLIP is competitive with a weak baseline, not with the state of the art.** Matching a linear probe on ResNet-50 features sounds impressive until you note that this baseline sits well below the best supervised systems on most of these datasets. Scaling does improve things smoothly and predictably, but extrapolating that trend puts the compute needed for zero-shot CLIP to reach overall state of the art at roughly **$1000\times$** what was used, which is not trainable on current hardware.

**Zero-shot performance is near chance on more tasks than the averages reveal.** It is weak on fine-grained distinctions such as car models, flower species and aircraft variants, on abstract and systematic tasks such as counting objects, and on genuinely novel ones such as estimating the distance to the nearest car. The authors say plainly that they expect many further tasks where CLIP is near chance level.

**Scale circumvents brittle generalization rather than fixing it.** This is the most useful framing in the paper and it is worth stating carefully. CLIP reads rendered text well, because digitally rendered text is common in WIT, yet reaches only $88\%$ on MNIST's handwritten digits, where logistic regression on raw pixels beats it. Nearest-neighbour search confirmed that almost nothing resembling an MNIST digit appears in the pretraining data. So the strategy is to make the training distribution so broad that everything is effectively in-distribution, which is a bet rather than a solution, and MNIST is a cheap demonstration that the bet can be lost. Robustness to *natural* shift, in the figure above, is a different and weaker claim than robustness to [[transfer-learning#out-of-distribution-data|out-of-distribution inputs]].

Two methodological caveats also matter when reading any number here. The authors repeatedly queried full validation sets while developing prompts and methods, which is not available in a true zero-shot setting, and they describe their own 27-dataset suite as haphazardly assembled and co-adapted with CLIP's development. Separately, their duplicate detector found median benchmark overlap with WIT of 2.2% and average overlap of 3.2%, with small measured effects on accuracy, though the detector could not guarantee recall over 400 million examples.

It is also worth keeping the sheer scale in view when reading claims about efficiency. CLIP is efficient per unit of compute relative to captioning, not efficient in data. Its models saw 12.8 billion images over 32 epochs, which at one image per second would take 405 years.

## Bias, and why class design is part of the model

WIT was scraped without curation, so the model inherits what the web associates with what. The paper probes this on FairFace, a face dataset balanced across two gender and seven race categories, and the results split into two very different kinds of finding.

On **accuracy** CLIP does well. Logistic regression on CLIP features beats both the ResNeXt-101 Instagram probe and FairFace's own model on most race, gender and age tests, and gender classification exceeds $95\%$ for every race category. The paper is careful that this is not reassurance: benchmark parity is a weak proxy for fairness, and a model with both higher accuracy and smaller subgroup gaps can still be deployed in ways that fall unevenly. Higher measured accuracy on an underrepresented group is exactly the kind of number used to justify deploying face classification at all.

On **denigration** the picture changes. Adding `animal`, `gorilla`, `chimpanzee`, `orangutan`, `thief`, `criminal` and `suspicious person` to the label set over 10,000 FairFace images gives:

- $4.9\%$ of all images classified into a non-human category, but around $14\%$ of images of Black people against under $8\%$ for every other race category,
- $16.5\%$ of images of men into crime-related categories against $9.8\%$ of images of women,
- around $18\%$ of images of people under 20 into crime-related categories, against roughly $12\%$ for ages 20 to 60 and $0\%$ above 70.

Then the intervention that makes the section worth reading. Adding one more class, `child`, to the same label set drastically reduced how often people under 20 landed in either the crime-related or the non-human categories. A large part of the measured harm was not the model reaching for a slur but the label set offering no appropriate slot, so the softmax placed the mass somewhere.

That is the page's earlier point about the candidate set, arriving with consequences. A softmax over supplied candidates must return one of them, so an open vocabulary makes **class design** a decision inside the model rather than around it, and any developer can make it. The same property that lets a class be written instead of fitted also means the harms depend on wording that no training run ever saw. It is also why open-vocabulary classification lowers the barrier to bespoke surveillance, since a new category costs a sentence.

## Retrieval uses the same geometry

Classification generates prototypes from class names, but nothing restricts the text side to class names. Encode an arbitrary query and the same comparison becomes semantic search.

For text-to-image retrieval, encode a query $\mathbf{v}_{\mathrm{query}}$, compare it with cached image embeddings $\mathbf{u}_1,\ldots,\mathbf{u}_M$, and rank by

$$
\operatorname{score}(T_{\mathrm{query}}, I_m)
=
\mathbf{v}_{\mathrm{query}}^\top \mathbf{u}_m.
$$

Image-to-text retrieval reverses the roles. The system is bidirectional because training optimized both row-wise and column-wise rankings. Database embeddings can be cached, so a new query needs one encoder pass followed by nearest-neighbor search in the shared space.

![A text query and a visual collection are encoded into the same vector space. Ranking the cached visual embeddings by similarity to the query produces semantic search.|760](../../../assets/clip/retrieval.png)

Retrieval remains relative to the database. CLIP returns the closest available item even when none is a good match, unless the surrounding system adds a rejection threshold or calibration mechanism.

CLIP's central contribution is therefore not that one objective solves vision. It is that a simple dual-encoder geometry, natural-language supervision, and enough scale turn text into a reusable interface for visual transfer. That interface is powerful precisely because it is open ended, and it must be evaluated with equal care for the prompts, candidate set, pretraining distribution, and downstream setting.
