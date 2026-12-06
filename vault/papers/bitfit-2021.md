---
title: "BitFit"
type: paper
created: 2026-07-30
updated: 2026-07-30
tags: [paper, transformer, training, optimization]
status: draft
sources: ["src:56a52ea59f"]
authors: [Ben-Zaken E., Ravfogel S., Goldberg Y.]
year: 2021
venue: ACL 2022
url: https://arxiv.org/abs/2106.10199
raw: "src:56a52ea59f"
---

# BitFit

**Paper:** [arXiv](https://arxiv.org/abs/2106.10199)

Finetune a masked language model by training its **bias terms** and nothing else. The method and its place among the other options are covered in [[parameter-efficient-finetuning]]; this page is the view over the paper.

## Key contribution

Freezing every weight matrix of a pretrained [[bert|BERT]] and training only the additive bias vectors, $0.09\%$ of the parameters, matches full [[transfer-learning|finetuning]] on GLUE in the small-to-medium data regime. The subset is fixed in advance and identical for every task, which is what separates BitFit from the methods it competes with: [[adapter-tuning|adapters]] add new modules, and diff pruning learns a different sparse mask per task.

The authors read this as evidence about what finetuning does. If a tenth of a percent of the parameters, chosen without reference to the task, can reach full-finetuning accuracy, then finetuning is mostly **exposing capabilities the language-modeling objective already induced** rather than teaching new ones.

## Results

The paper's main ablation, on the BERT-base development sets. Rows are what stays trainable, where $\mathbf{b}_q$ is the query bias and $\mathbf{b}_{m_2}$ the bias of the wide expansion into the feed-forward sublayer. Each task carries its own metric, so only the average column compares across rows:

![BitFit ablation on BERT-base across nine GLUE tasks: full finetuning at 100% of parameters, all biases at 0.09%, three smaller bias subsets, a frozen model, and two size-matched random subsets.|900](../assets/bitfit-2021/table-3-bias-subsets.png)

The trend repeats on BERT-large and RoBERTa-base, and on token-level PTB POS tagging BitFit ties full finetuning outright ($97.2$, $97.4$, $97.1$ across the three models). Against the other parameter-efficient methods on BERT-large, it wins 4 of 9 GLUE validation tasks over diff pruning with $6\times$ fewer trained parameters, and 4 of 9 test tasks over adapters with $45\times$ fewer.

The $0.04\%$ subset is not arbitrary. Measuring the average absolute change $\frac{1}{\dim(\mathbf{b})}\lVert\mathbf{b}_0 - \mathbf{b}_F\rVert_1$ in each bias between its pretrained value $\mathbf{b}_0$ and its finetuned value $\mathbf{b}_F$ shows the movement concentrating in $\mathbf{b}_q$ and $\mathbf{b}_{m_2}$, while the key bias $\mathbf{b}_k$ does not move at all, which matches a known theoretical result about the redundancy of the key bias.

## Takeaways

- The random-subset baseline is what makes the paper convincing. Any $0.09\%$ of the parameters loses about four points, so the result is about the biases specifically, not about small subsets in general.
- The advantage is confined to small and medium data. On growing subsets of SQuAD the ordering reverses once enough examples are available, so this is a method for the data-poor regime rather than a general replacement.
- Bias terms are close to an afterthought in the architecture literature, and the original [[attention|Transformer]] equations omit them entirely. The paper notes that their presence in BERT "might as well be a fortunate mistake".
- A fixed, task-invariant subset is the property that makes hardware specialization thinkable: most of the network can be hard-wired if the same handful of vectors is all that ever changes.
