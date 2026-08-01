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

**Contrastive Language-Image Pre-training (CLIP)** learns a shared representation for images and text, and was introduced in [Radford et al. (2021)](https://arxiv.org/abs/2103.00020) with a shorter [overview from OpenAI](https://openai.com/index/clip/). An image encoder maps an image to a vector, a text encoder maps a text description to another vector, and training pulls the vectors of paired inputs closer together than the other image-text combinations in the same batch.

This produces an unusually flexible visual model, and the reason is worth stating early. A linear classifier scores a feature vector by taking one dot product per class, against one **weight vector** per class, and predicting whichever scores highest. Ordinarily those weight vectors are fitted from labeled examples. But CLIP's two encoders write into the *same* space, so the vector the text encoder produces for *a photo of a dog* is already the right shape and lives in the right coordinate system to serve as the dog class's weight vector. A class can therefore be specified by describing it rather than by collecting examples of it, which is why the image encoder is not tied to one fixed list of labels. This is a form of [[transfer-learning|transfer learning]] with no fitted task-specific head, and the same geometry supports text-to-image and image-to-text retrieval.

However, it is worth being clear about what pairing text with images does not give. Because both encoders read text and the model is trained on captions, it is natural to expect it to produce them, but CLIP only ever *compares* an image against text it is given. It scores candidates and never decodes an image into a new sentence.

![A conceptual view of CLIP's shared embedding space. Text and visual inputs are encoded as vectors, then nearby candidates are retrieved by similarity. The examples illustrate the mechanism rather than one continuous query.|900](../../../assets/clip/vector-space.png)

## Why pair images with natural language?

A conventional supervised image classifier is trained against a predetermined label set. Its final layer may distinguish 1,000 ImageNet categories, but adding a new category normally requires labeled examples and another fitted classifier or fine-tuning the existing one. Natural language can describe far more concepts than one fixed taxonomy of categories can enumerate, including actions, relationships, scene or style descriptions and written text inside images.

The abundance of image-text pairs on the web also changes how supervision can be collected. An alt-text string, title, or nearby description is noisy, but it is already attached to an image. CLIP calls this **natural-language supervision**. The paper deliberately avoids insisting that it is purely supervised, self-supervised, or weakly supervised because all three terms had been used for closely related methods. The essential fact is that the observed pairing supplies the training signal without a separately assigned class id.

The two encoders cannot naively be trained independently and then expect the representation to have any meaningful relationship. Their coordinate systems are arbitrary. Even if an independently trained image encoder and text encoder both represent the idea of a car, nothing requires the car features to occupy the same direction or even to have the same dimension. Intuitively, there would be nothing wrong if the entire image space were rotated relative to the text space, but then the dot product between an image and its caption would be no larger than the dot product with any other caption. The encoders must be trained together so that the geometry of one space is compatible with the other.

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

These could equally be nonlinear projections, and image-only contrastive methods generally use a small MLP head here. The authors tried both and measured no difference in training efficiency, so they kept the linear map and speculated that nonlinear heads are co-adapted to details of image-only self-supervision. CLIP then [[inner-product#normalization|normalizes]] both vectors:

$$
\mathbf{u}_i =
\frac{\tilde{\mathbf{u}}_i}
{\lVert \tilde{\mathbf{u}}_i \rVert_2},
\qquad
\mathbf{v}_j =
\frac{\tilde{\mathbf{v}}_j}
{\lVert \tilde{\mathbf{v}}_j \rVert_2}.
$$

Every final embedding therefore lies on the unit hypersphere. The dot product between the different-modality embeddings is then simply the cosine similarity, which is a natural measure of compatibility between two directions in the shared space and is bounded in $[-1,1]$:

$$
s_{ij}
= \mathbf{u}_i^\top \mathbf{v}_j
= \cos(\mathbf{u}_i,\mathbf{v}_j)
\in [-1,1].
$$

By normalizing the embeddings, the model is forced to learn a geometry rather than relying on the scale of the vectors to separate pairs from non-pairs.

### Image encoder

Five modified ResNets and three Vision Transformers were trained, as alternatives rather than stages, so a given CLIP model has exactly one image encoder.

The ResNets take the ResNet-D stem and antialiased blur pooling, and replace global average pooling with **attention pooling**. Ordinary average pooling collapses the final spatial feature map by weighting every position equally. Attention pooling instead runs a single layer of multi-head QKV [[attention]] over those positions, where the average-pooled vector supplies the **query** and the spatial positions supply keys and values. The image's own summary therefore asks which positions matter, and the pooled output is a weighted combination rather than a flat mean.

The Vision Transformers follow the standard design of splitting an image into patches and running the patch sequence through a [[transformer]]. The one change is an extra [[layer-normalization|layer normalization]] applied to the combined patch and position embeddings, meaning to the input sequence before the first block rather than anywhere inside the stack, plus a slightly different initialization.

### Text encoder

The text encoder is a Transformer with 12 layers, eight attention heads and width 512, about 63 million parameters. It reads lower-cased [[byte-pair-encoding|BPE]] tokens from a vocabulary of 49,152, with sequences capped at 76 tokens and bracketed by start-of-sequence and end-of-sequence tokens.

The highest-layer activation at the end-of-sequence token becomes the text feature, which is layer-normalized and linearly projected into the shared space. The text transformer uses causal, masked self-attention. The paper retained this mask so the encoder could potentially be initialized from a language model or trained with an auxiliary language-modeling objective. Those possibilities were left for future work, so using bidirectional attention like in [[bert]] would have been equally valid.

Scaling worked differently on the two sides. The ResNets grew in width, depth and resolution together, while the text encoder was scaled only in width and never in depth, because performance turned out to be relatively insensitive to text-encoder capacity.

## Why matching rather than captioning

The objective was chosen for how quickly it learns, and the paper arrived at it by discarding two alternatives in turn.

The first attempt jointly trained an image CNN and a text transformer from scratch **to predict the caption of an image**. The second replaced that with a **bag-of-words** target: predict which words occur in the caption, ignoring their order. Both share one commitment, that the model must recover the *exact words* of the text attached to an image. That is a hard target because the mapping is one-to-many. The same photograph honestly supports a caption, an alt-text string, a joke, or a product listing, and a model forced to reproduce one of them spends capacity on wording that carries no visual information.

CLIP keeps the pairing signal and drops the wording requirement. Instead of asking which words the text contains, it asks **which text as a whole belongs with this image**, choosing among the other texts in the batch. That is a strictly easier proxy task: it requires only that paired text be ranked above unpaired text, never that any particular token be produced.

The comparison plots zero-shot ImageNet accuracy against the number of training images processed, so it measures how fast each objective learns rather than anything about inference cost. Accuracy is measured by the procedure described later on this page: embed the 1,000 ImageNet class names as candidate texts, score the image against all of them, and take the highest.

![In the paper's early objective comparison, bag-of-words prediction learns zero-shot ImageNet recognition about three times as fast as caption generation, and contrastive matching gains another factor of about four.|620](../../../assets/clip-2021/efficiency-ablation.png)

Reaching a given accuracy takes captioning roughly $3\times$ as many training images as bag-of-words, and bag-of-words roughly $4\times$ as many as contrastive matching. These are measurements from one experimental setup rather than constants, but together they are why the final objective is a ranking loss.

The tradeoff is the one named in the introduction. Matching learns quickly and yields a reusable geometry, but the model can only score candidates it is given. It cannot produce a caption nobody proposed.

## The symmetric contrastive objective

Instead of predicting the caption or its words, the objective asks the ranking question directly. Take a batch of $N$ observed image-text pairs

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

Turning a row of $\mathbf{S}$ into a distribution over candidate texts needs a softmax, and here the bounded range of cosine similarity becomes a problem: values confined to $[-1,1]$ produce a nearly flat distribution no matter how well the model separates pairs. So the similarities are first multiplied by a positive **logit scale** $\beta$,

$$
Z_{ij} = \beta\, S_{ij},
$$

and $\mathbf{Z}$ is then read twice, once along rows and once along columns, which are the same computation applied to $\mathbf{Z}$ and $\mathbf{Z}^\top$:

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

Now that the loss is written down, one property of it is worth noticing. It never asks an off-diagonal similarity to be zero or negative, only for each paired score to beat the alternatives in its row and column. That matters because an off-diagonal pair can be perfectly reasonable. Two photographs of dogs may carry different captions in the same batch, and neither crossed combination is a semantic contradiction, so a loss demanding they be pushed apart would be fighting the data.

### The learned temperature

The scale $\beta$ is not a fixed hyperparameter. It is the same knob as the [[sampling-adapters#temperature|temperature]] used in decoding, written the other way up: there, logits are divided by a temperature, and here similarities are multiplied by $\beta$. Setting $\tau = \beta^{-1}$ makes the two identical, $Z_{ij} = S_{ij}/\tau$, with the effect on the softmax described under [[logits]], where small $\tau$ sharpens the distribution and large $\tau$ flattens it.

There is only one number here, which is worth stressing because the three names suggest otherwise. The trainable parameter is a single scalar $\lambda$, the log of the scale, and the other two are read off it:

$$
\beta = \exp\!\big(\min(\lambda,\ \log 100)\big),
\qquad
\tau = \beta^{-1}.
$$

So $\tau$ is never separately learned and being a reciprocal costs nothing. It is a renaming chosen so the formula matches the familiar softmax temperature. Optimizing in log space keeps $\beta$ positive for free, since $\exp$ cannot return a negative number, and makes gradient steps multiplicative on $\beta$ rather than additive. The $\min$ is the paper's **clamp**, preventing $\beta$ from exceeding $100$, equivalently $\tau \geq 0.01$, because larger scales destabilized training. The equivalent temperature was initialized at $\tau = 0.07$, and making $\lambda$ trainable at all removes a hyperparameter that would otherwise need tuning per run.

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

### Why this is InfoNCE

At $\tau = 1$ the loss above is nothing more than multi-class cross-entropy with $N$ classes. That is the honest baseline description, and what follows is about what the batch construction buys beyond it.

That construction is a **multi-class N-pair loss**, popularized as **InfoNCE**. Each observed pair is the positive and the other items in the batch supply the alternatives, so no separate negative-sampling procedure is needed. A batch of $N$ pairs yields $N$ positives and $N(N-1)$ off-diagonal comparisons, so $N = 32$ already gives $992$ contrasts for free. The paper offers a neat way to see the scale of this: each training step is a freshly generated classification problem with one example per class and as many classes as the batch has pairs.

There is also a cleaner way to see what the softmax is doing, which explains where the loss gets its name. Suppose one candidate is drawn from the joint $p(I,T)$ and the other $N-1$ independently from the marginal $p(T)$, and let $h$ be the index of the true positive. Nothing distinguishes the slots in advance, so the prior is uniform, $p(h = k) = 1/N$. Applying [[bayesian-inference|Bayes' rule]] to ask which slot holds the positive gives

$$
p(h = i \mid I, T_{1:N})
= \frac{\dfrac{p(T_i \mid I)}{p(T_i)}}
{\sum_{k=1}^{N} \dfrac{p(T_k \mid I)}{p(T_k)}},
$$

because the uniform prior cancels and each candidate contributes a likelihood ratio. That is a softmax whose logits are $\log\frac{p(T\mid I)}{p(T)}$. So the loss is the cross-entropy of the true posterior, and $Z_{ij}$ is a learned stand-in for that **density ratio**. This is the same move that turns density estimation into classification in noise-contrastive estimation, and it is why the scores behave like logistic-regression logits rather than like distances.

The name InfoNCE comes from what that density ratio is: the quantity inside [[mutual-information|mutual information]],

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

The dataset was assembled query-first rather than by scraping and filtering afterwards. The authors built a list of about **500,000 queries**, comprising every word occurring at least 100 times in English Wikipedia, high pointwise-mutual-information bigrams, the names of Wikipedia articles above a search-volume threshold, and any WordNet synset not already included. They then searched publicly available internet sources for image-text pairs whose text contains one of those queries, keeping at most $20{,}000$ pairs per query.

That per-query cap is what makes the collection approximately **class-balanced**. Without it the frequency distribution of the queries would carry straight into the dataset, so common words would dominate while rare concepts contributed a handful of examples each. Capping every query at the same ceiling flattens that distribution, with the queries acting as proxy classes that no single concept may exceed. The result, WebImageText (WIT), holds 400 million pairs and a total word count comparable to GPT-2's WebText.

Because WIT is unfiltered and uncurated, the model inherits whatever the web associates with what. The paper devotes a substantial section to probing this, measuring accuracy and denigration harms across race, gender and age on FairFace, and finding among other things that the label set a developer chooses materially changes which harms appear. It is worth reading directly rather than summarizing.

Eight image encoders were trained, spanning two families:

- **Five ResNets:** ResNet-50, ResNet-101, and three scaled with EfficientNet-style rules to roughly $4\times$, $16\times$ and $64\times$ the compute of ResNet-50, denoted RN50x4, RN50x16 and RN50x64.
- **Three Vision Transformers:** ViT-B/32, ViT-B/16 and ViT-L/14, where the number is the patch side length in pixels.

Both encoders were trained from scratch in every case, with no ImageNet initialization on the image side and no pretrained language model on the text side. All models ran for 32 epochs with Adam and decoupled weight decay, a cosine learning-rate schedule, mixed precision, similarity computation sharded across GPUs, and a random square crop as the only image augmentation. The batch size was $32{,}768$. The largest ResNet took 18 days on 592 V100 GPUs and the largest ViT 12 days on 256. ViT-L/14 was then pretrained for one further epoch at 336-pixel resolution, and that model, ViT-L/14@336px, is the one the paper means by "CLIP" unless it says otherwise.

That batch size is not incidental. It sets how many alternatives each anchor is ranked against, and through $\log N$ it caps the mutual-information bound above. But larger is not automatically better in contrastive training, since batches cost compute and a bigger one raises the chance that a semantically valid match is drawn in as a negative. Batch scale, dataset scale and the simple objective were developed together.

## Zero-shot classification is a generated classifier

Return to the weight vectors from the opening. A linear classifier over $K$ classes holds $K$ weight vectors, scores a feature by its dot product with each, and takes the largest. Ordinarily those vectors are fitted from labeled examples. In CLIP they are produced by the text encoder instead, one per class description, and no fitting happens at all.

That is what **zero-shot** means here, and it is worth being precise because the word promises more than it delivers. It means no labeled examples from the downstream task are used to fit anything. It does not mean the model never encountered the class name, related images, or the concept during pretraining. A zero-shot ImageNet evaluation does not touch ImageNet's 1.28 million labeled training images, but WIT plainly contains many dogs and much text about dogs. The capability is transfer of broad pretraining experience through the class description, not knowledge from nowhere.

![Class descriptions are encoded once and reused as classifier weights. A new visual input is compared with them, and the highest-scoring description supplies the predicted class.|760](../../../assets/clip/zero-shot-classification.svg)

Concretely, for classes $c_1,\ldots,c_K$, write each class as a natural-language prompt, encode and normalize it to obtain $\mathbf{v}_k$. An image embedding $\mathbf{u}$ then receives

$$
z_k = \beta\, \mathbf{u}^{\top}\mathbf{v}_k,
\qquad
p(c_k \mid I) = \frac{\exp(z_k)}{\sum_{\ell=1}^{K}\exp(z_\ell)},
\qquad
\hat{c} = \arg\max_k\ \mathbf{u}^{\top}\mathbf{v}_k.
$$

This is multinomial logistic regression with normalized inputs, normalized weights, no bias, and temperature scaling. Since the $\mathbf{v}_k$ do not depend on the test image, they are computed once and cached, so generating the classifier costs one text-encoder pass per class for the whole dataset.

One consequence follows from the softmax rather than from CLIP: the candidate set defines the problem. Choosing among *dog*, *cat* and *car* is not the task of choosing among 1,000 fine-grained labels, and the probabilities are conditional on whatever candidates were supplied. Because a softmax must return one of its candidates, deciding what the classes are becomes a decision inside the model rather than around it, and any developer can make it.

### What to write in the prompt

Writing "each class as a natural-language prompt" hides a choice that turns out to matter. A bare class name differs from the sentence-like text seen during pretraining and can be ambiguous. *Crane* can mean a bird or a machine. *Boxer* can mean a dog breed or an athlete. This makes [[prompting]] part of classifier construction. The default

> `a photo of a {label}`

both resembles the pretraining text distribution and supplies visual context, and it improved ImageNet accuracy by 1.3 percentage points. Task-specific context helps further, such as `a photo of a {label}, a type of pet` for pet breeds, quotation marks for OCR targets, and `a satellite photo of a {label}` for satellite imagery.

Several prompts per class can also be combined. Encoding each, averaging the resulting **text embeddings**, normalizing the average and caching that gives one weight vector per class as before. On ImageNet an ensemble of 80 prompts added 3.5 points beyond the default prompt, and across 36 datasets prompt engineering and ensembling improved average score by almost five points.

![Prompt context and embedding-space ensembling improved average zero-shot performance by almost five points across the paper's evaluation suite. The gain was comparable to moving to a model with about four times the inference compute.|500](../../../assets/clip-2021/prompt-engineering.png)

This sensitivity is both a capability and a limitation. Natural language makes the classifier easy to specify, but wording and class design become part of the model.

## What worked, and what did not

The largest model reached 76.2% top-1 ImageNet accuracy without fitting on ImageNet's labeled training split, matching the original supervised ResNet-50. Across 27 datasets, zero-shot CLIP beat a supervised linear classifier on ResNet-50 features on 16. It was particularly strong on tasks that benefited from the breadth of natural-language supervision, including OCR, geolocation, scene understanding, and action recognition.

The result was not uniform. Zero-shot CLIP was weak on several specialized, abstract, or systematic tasks, including satellite-image classification, tumor detection, object counting, traffic-sign recognition, and estimating the distance to the nearest car. The same method could be far above one baseline on a car dataset and far below it on aircraft or flower recognition.

![Zero-shot CLIP compared with a supervised linear probe on ResNet-50 features. Positive values favor CLIP. The spread shows that natural-language supervision transfers very differently across tasks.|500](../../../assets/clip-2021/zs-clip-vs-rn50.png)

### The representation is strong without the text side

Every result so far exercises the whole pipeline at once, since a zero-shot score depends on the image encoder, the prompt wording and the candidate set together. A **linear probe** separates them. Freeze the image encoder, discard the text encoder entirely, and fit an ordinary logistic regression on the frozen image features using that dataset's labeled training split. Nothing is generated from language, and the only thing being measured is whether the image features are good ones.

![Change in score from fitting logistic regression on CLIP features rather than on Noisy Student EfficientNet-L2 features, across 27 datasets. Green bars favor CLIP.|500](../../../assets/clip-2021/linear-probe-vs-sota.png)

Measured that way against the best available ImageNet model, CLIP features win on 21 of 27 datasets, reaching $+23.6$ on rendered-text SST2 and $+22.7$ on geolocation, and lose by at most $3.0$, on ImageNet itself. The ordering says what the extra supervision bought: the big wins are on content that gets described in language far more often than it gets labeled in a taxonomy, and the one clear loss is the benchmark the competitor was built for.

Two things this does not show. It does not show that CLIP wins at every size, since a CLIP ResNet-50 underperforms ResNets trained on ImageNet-21k and the advantage arrives with scale. And it does not compare architectures, though separately the ViTs proved about $3\times$ more compute-efficient than the ResNets, which is why the best model is a ViT.

Plotting each model's transfer score against its ImageNet score separates two things a strong ImageNet number could mean:

![Linear-probe transfer score on the vertical axis against ImageNet score on the horizontal, for CLIP and a range of pretrained vision models, over Kornblith et al.'s 12 datasets and over 26 datasets, with a diagonal marking equal transfer and ImageNet performance.|760](../../../assets/clip-2021/task-shift.png)

Most models sit on or below the diagonal, so their transfer score is roughly what their ImageNet score already predicts. The CLIP points sit clearly above it, transferring better than their ImageNet accuracy would suggest. Being good at ImageNet and being generally useful come apart, and CLIP buys the second without the first.

### Zero-shot beats CLIP's own few-shot

Few-shot here does not mean examples placed in a prompt, as it would for a language model. CLIP has no mechanism for reading examples at inference time. It means fitting a linear probe on a small number of *labeled training examples* per class, which is extra training rather than extra context.

![Average score over 20 datasets against labeled examples per class, comparing linear probes on CLIP, BiT-M, SimCLRv2 and ResNet-50 features, with zero-shot CLIP marked as a star on the vertical axis at zero examples.|500](../../../assets/clip-2021/zeroshot-vs-fewshot.png)

Given one labeled example per class, a linear probe on CLIP features scores well *below* zero-shot CLIP, and needs about four per class just to draw level. Adding supervision makes the system worse before it makes it better.

The reason is that the two use the same features but obtain their weights differently. The zero-shot classifier's weights come from the text encoder, which has absorbed enormous amounts of relevant description during pretraining. A one-shot probe discards that and re-estimates the same weights from a single image per class. Nothing carries the prior across, because CLIP never optimized for this setting.

The contrast with people is stark. On Oxford Pets, humans go from $53.7\%$ with no examples to $75.7\%$ with one, gaining twenty-two points from a single image per breed, while CLIP's probe loses ground over the same interval. Humans integrate one example with prior knowledge and a linear probe cannot. Combining zero-shot strength with efficient few-shot learning is left open. Two consolations: zero-shot CLIP still scores $93.5\%$ on that task, above every human setting measured, and the categories hardest for CLIP tend to be the ones hardest for people too.

### Robustness to natural distribution shift

A **natural distribution shift** keeps the task and the classes fixed but changes how the images were produced: sketches and art instead of photographs, adversarially filtered photographs, images collected years later by a different pipeline. The paper evaluates on seven such ImageNet variants. The known problem is that ImageNet models lose far more accuracy across them than their ImageNet score suggests, a shortfall called the **robustness gap**.

![Average accuracy on seven natural distribution-shift datasets against accuracy on class-subsampled ImageNet, for zero-shot CLIP, standard ImageNet training, and existing robustness techniques, with an ideal robust model on the diagonal.|500](../../../assets/clip-2021/robustness-gap.png)

Every ImageNet-trained model lies on a single curve well below the diagonal, and existing robustness techniques move along that curve rather than off it. Zero-shot CLIP sits on a separate, higher curve and closes up to $75\%$ of the gap. The authors read the gap as a consequence of adapting to one distribution, which zero-shot classifiers never do.

Two observations support that reading and constrain it. Fitting CLIP to ImageNet raises ImageNet accuracy by $9.2$ points and reduces average robustness, and few-shot CLIP is less robust than zero-shot CLIP, so the robustness comes from not fitting rather than from the representation alone. And the claim is specifically about *natural* shifts of a familiar distribution. On genuinely [[transfer-learning#out-of-distribution-data|out-of-distribution]] inputs CLIP remains brittle: it reaches only $88\%$ on MNIST, where logistic regression on raw pixels beats it, and nearest-neighbour search found almost nothing resembling a handwritten digit anywhere in WIT.

## Retrieval uses the same geometry

Zero-shot classification generates weight vectors from class names, but nothing restricts the text side to class names. Encode an arbitrary query and the same comparison becomes semantic search.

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
