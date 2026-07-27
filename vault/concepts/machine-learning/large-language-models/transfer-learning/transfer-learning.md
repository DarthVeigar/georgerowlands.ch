---
title: Transfer learning
type: concept
created: 2026-07-08
updated: 2026-07-27
tags: [training, transformer, architecture]
status: draft
sources: ["src:d44d17cb61", "src:7be2edb99d", "src:e99b21bf44", "src:077c26b3cb", "src:da59f9489c"]
---

# Transfer learning

**Transfer learning** reuses knowledge gained in one setting to solve a different but related setting. The source setting has abundant data or a strong pretrained model. The target setting is the one we actually care about, often with less labeled data, a shifted input distribution, or a different output space.

The reason this matters is not just convenience. A model trained only on a carefully collected dataset often breaks when it meets the real world: new users, accents, genres, sensors, languages, lighting conditions, or tasks. Transfer learning is the attempt to carry over what is stable across those changes and relearn only what is specific to the target.

## Source and target

A useful formal split is **domain** versus **task**. A domain is the input side,

$$
\mathcal{D} = \{\mathcal{X}, P(X)\},
$$

where $\mathcal{X}$ is the feature space and $P(X)$ is the marginal input distribution. A task is the output side,

$$
\mathcal{T} = \{\mathcal{Y}, P(Y \mid X)\},
$$

where $\mathcal{Y}$ is the label or output space and $P(Y \mid X)$ is the mapping the model must learn. Transfer learning tries to learn the target mapping $P(Y_T \mid X_T)$ using information from a source domain $\mathcal{D}_S$ and source task $\mathcal{T}_S$, where either the domain or the task differs from the target.

That split is better than asking whether two datasets merely look similar. It tells you what has changed:

| What changes? | Meaning | Example |
| --- | --- | --- |
| $\mathcal{X}_S \neq \mathcal{X}_T$ | Different feature spaces | English documents to German documents. |
| $P(X_S) \neq P(X_T)$ | Same feature space, different input distribution | News text to social media, simulation to reality. |
| $\mathcal{Y}_S \neq \mathcal{Y}_T$ | Different labels or outputs | ImageNet classes to medical categories. |
| $P(Y_S \mid X_S) \neq P(Y_T \mid X_T)$ | Different decision rule or class balance | Same sentiment labels, but a different review domain or user group. |

The second row is **domain adaptation**. The first row is often **cross-lingual adaptation** in NLP. In practice the rows combine, because a new application often shifts both the input distribution and the target labels.

## What transfers

The clean mental model is **proxy-task pretraining learns a representation that the target task can reuse**.

In vision, ImageNet classification became useful because solving it forces a convolutional network to learn general structure of natural images. Early layers learn edges, color contrasts, and textures. Middle layers learn motifs and parts. Later layers become more class-specific. For a new vision task, you discard the ImageNet classifier head, keep the backbone as a representation extractor, and train a new head for the target labels. If you have enough target data, you also finetune part or all of the backbone with a smaller learning rate.

![Transfer learning in vision: a convolutional backbone trained to classify the large ImageNet dataset is reused for a small medical imaging task, keeping its learned features and swapping the source head for a new target head.|720](../../../../assets/transfer-learning/source-target-transfer.jpeg)

The source labels are not the thing being transferred. The useful object is the internal representation: a hierarchy of features that makes many target tasks easier. In language, the same role is played by representations learned from [[language-modeling|language modeling]], translation, masked-token prediction, or text infilling. A good pretraining task is a proxy problem whose solution requires structure that many later tasks also need.

[[representation-learning]] reveals a complementary pattern. Transfer can reuse one encoder across several tasks, or it can train several encoders to map different input types into one shared space. Bilingual [[word-embeddings|word embeddings]] align two languages through known translation pairs. Image-text models align pictures with word vectors. Once paired anchors line up the spaces, nearby unseen words or image classes can also align, which makes zero-shot transfer possible.

## Ways to transfer

Transfer does not require updating the pretrained weights. The defining question is whether pretraining makes the target task easier than learning it from a random initialization. That leaves four common ways to adapt a language model, ordered by how much task-specific state they learn.

- **[[prompting]].** Add an instruction or demonstrations to the runtime context without training or changing the weights. The only task-specific state is the prompt text.
- **Feature extraction.** Freeze the pretrained weights and train a new head or task model on their representations. Each task stores that smaller model rather than a copy of the backbone.
- **[[parameter-efficient-finetuning|Parameter-efficient finetuning]].** Learn a small parameter subset, inserted module, prefix, or low-rank update while keeping most or all of the backbone frozen. Each task stores only its small adapter.
- **Full finetuning.** Update all pretrained weights and usually add a new head. This gives the target task the most freedom, but each task needs a complete model checkpoint.

These are alternatives, not a quality ladder. Prompting is immediate and leaves the model untouched, but it spends context and cannot guarantee compliance. Feature extraction is cheap and stable when target data is scarce. PEFT lets the representation adapt while keeping one shared backbone. Full finetuning offers the most freedom, but costs the most memory and is easiest to overfit.

The split recurs throughout this track. [[contextualized-word-embeddings|ELMo and CoVe]] are used mainly as frozen features, while [[bert]] and early [[gpt|GPT]] models are usually finetuned. BERT can also be used as a [[bert#bert-as-a-feature-extractor|frozen feature extractor]], which makes the distinction especially clear. For the largest models, [[adapter-tuning|adapter tuning]] inserts small trainable bottlenecks into the frozen network, while [[low-rank-adaptation|LoRA]] learns low-rank weight updates that can be folded into the weights at inference.

## Domain adaptation

Domain adaptation handles the case where the task is recognizably the same but the inputs come from a different distribution. A part-of-speech tagger trained on Wall Street Journal text can stumble on tweets. A speech recognizer trained on standard accents can fail on children or non-standard accents. A robot policy trained in simulation can fail on real camera images and real physics.

The target is not a brand-new concept of the task. The problem is that $P(X)$ shifted. The model has learned patterns tied to the source domain, so it needs either target-domain examples, a representation that ignores domain-specific noise, or an explicit adaptation method.

Two important approaches are:

- **Domain-invariant representations.** Learn features that keep the information needed for the task but hide whether an example came from the source or target domain. This often uses unlabeled target-domain data, which is much easier to obtain than target labels.
- **Domain confusion.** Add a domain classifier that tries to predict whether an example is source or target, then reverse its gradient into the representation layers. The task head learns to solve the task, while the backbone is pushed to make the two domains hard to distinguish.

Sim-to-real learning is the most concrete version. Simulation gives cheap labels and safe exploration, but the target distribution is the physical world. Transfer works only if the representation or policy survives the gap between rendered worlds and real sensors.

## Transfer learning with language models

In NLP the pretraining task of choice is **language modeling**: predict tokens from their context. It needs no human labels, only raw text. A model trained to fit a broad distribution of text has to learn syntax, lexical semantics, facts, discourse patterns, and common task formats along the way, and that knowledge transfers to downstream NLP tasks.

The payoff is data efficiency. Supervised NLP systems used to need large labeled datasets for each task. Starting from a pretrained language model, a few thousand examples can be enough because the model no longer has to learn language from scratch, only how to apply what it already knows to the target.

By 2018 the field had settled on the recipe that defines this track: pretrain a language model on a general corpus, then finetune the **whole** model into a strong classifier for a target task, reusing all of its learned parameters rather than only its embeddings. Careful adaptation, smaller learning rates for the lower layers and gradual unfreezing, protects the pretrained knowledge while the model specializes. [[contextualized-word-embeddings|ELMo]] had already shown that a pretrained network supplies reusable contextual features. Finetuning the whole model added the other half, and the [[bert|encoder]] and [[gpt|decoder]] families that followed inherited both.

The [[transformer]] is what made this practical at scale. It is not always better than a [[recurrent-neural-networks|recurrent network]] on its own, but it pretrains and finetunes far better, which is why it became the standard backbone for large pretrained language models.

## Three architectural families

Any part of the Transformer can be pretrained as a language model, giving three families, each better suited to different tasks:

| Family | What is pretrained | Objective | Example |
| --- | --- | --- | --- |
| Encoder | bidirectional encoder | masked language modeling | [[bert]] |
| Decoder | causal decoder | next-token prediction | [[gpt]] |
| Encoder-decoder | full seq2seq | text infilling | T5, BART |

Encoders read the whole sequence at once and are strong at understanding tasks such as classification, tagging, and span extraction. Decoders generate left to right and are strong at generation. Encoder-decoders keep the [[transformer|sequence-to-sequence]] shape and suit tasks framed as mapping one text to another.

### Text-to-text: T5

The encoder-decoder family is exemplified by **T5** (Text-to-Text Transfer Transformer). Its trick is to cast every NLP task as text in, text out: translation, classification, similarity scoring, and summarization all become "read a string, write a string", distinguished only by a task prefix (`"translate English to German: ..."`, `"cola sentence: ..."`). One model and one training objective then cover them all.

T5 is pretrained with a **text infilling** (span corruption) objective: mask out spans of contiguous tokens, replace each with a single **sentinel** token added to the vocabulary, and train the model to generate the missing spans. It generalizes [[bert#pretraining-objectives|masked language modeling]] from single tokens to variable-length spans.

![T5 text infilling: contiguous spans are replaced by sentinel tokens (`<X>`, `<Y>`) in the input, and the decoder is trained to produce the spans they stand for.](../../../../assets/transfer-learning/t5-text-infilling.png)

T5 mixes two kinds of pretraining data. Self-supervised text-infilling examples come from the **C4** corpus (Colossal Clean Crawled Corpus), about 750 GB of English text filtered from Common Crawl. Supervised datasets for GLUE, SuperGLUE, translation, summarization, and question answering are converted to the same text-to-text form with task prefixes. A prefix can then select a task at inference, while ordinary task-specific finetuning can specialize the model further. The largest reported model has 11B parameters.

### Denoising whole sequences: BART

**BART** keeps the same encoder-decoder shape but trains as a denoising autoencoder. It corrupts a document, gives the damaged version to the bidirectional encoder, and asks the causal decoder to reconstruct the complete original document. This differs from T5 in what the decoder emits: T5 generates only the removed spans, while BART reconstructs every original token.

BART tests several corruption functions. Token masking replaces individual tokens, token deletion removes them without leaving a placeholder, text infilling replaces a whole span with one mask, sentence permutation shuffles sentence order, and document rotation chooses a random token as the apparent beginning. Text infilling plus sentence permutation works best in the original experiments because the model must recover both local content and document-level order.

:::example Reconstructing a corrupted document
Start from `A B C. D E.`. Text infilling can produce `A [MASK]. D [MASK].`, while sentence permutation can produce `D E. A B C.`. In both cases the decoder target is the same complete string, `A B C. D E.`.

The corruption changes the evidence, not the answer. This forces the encoder to understand damaged input and the decoder to generate a coherent reconstruction.
:::

## Multilingual transfer

The same recipe extends across languages: pretrain on text in many languages at once, with a shared, larger vocabulary, and the model implicitly learns to represent all of them in one space. This turns each monolingual model into a multilingual one, BERT into mBERT, RoBERTa into XLM-RoBERTa, T5 into mT5.

The useful transfer is often from high-resource to low-resource languages. A multilingual model may be finetuned on English labeled data, then applied zero-shot to another language because the shared pretraining space has partially aligned them.

## Related settings

Transfer learning sits near several neighboring ideas:

- **Semi-supervised learning** uses unlabeled target data plus limited labeled target data. Semi-supervised domain adaptation is essentially semi-supervised learning under a domain shift.
- **Multi-task learning** trains jointly on several tasks and usually assumes labeled data for each. Transfer learning cares most about the target task and may train on the source before target data exists.
- **Continual learning** asks a model to keep learning new tasks over time without forgetting old ones.
- **Few-shot and zero-shot learning** push transfer to the limit: use one, a few, or no labeled target examples.

## Evaluating pretrained models

Because the whole point is one model that adapts to many tasks, evaluation uses task suites rather than a single benchmark. **GLUE** (General Language Understanding Evaluation) bundles nine language-understanding tasks, including single-sentence classification, sentence-pair classification, similarity, and entailment. It became the standard yardstick for transfer-learning models. It was quickly saturated by models nearing human performance, so it was extended to **SuperGLUE** with harder, more diverse tasks.
