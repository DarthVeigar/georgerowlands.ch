---
title: 'RoBERTa: A Robustly Optimized BERT Pretraining Approach'
type: paper
created: 2026-07-28
updated: 2026-07-28
tags: [paper, transformer, training]
status: draft
sources: [src:76a3872d24]
authors: [Liu Y., Ott M., Goyal N., Du J., Joshi M., Chen D., Levy O., Lewis M., Zettlemoyer L., Stoyanov V.]
year: 2019
venue: arXiv preprint
url: https://arxiv.org/abs/1907.11692
raw: src:76a3872d24
---

# RoBERTa: A Robustly Optimized BERT Pretraining Approach

**Paper:** [arXiv](https://arxiv.org/abs/1907.11692)

RoBERTa is a controlled replication study of [[bert|BERT pretraining]]. It keeps the bidirectional Transformer encoder and masked language modeling (MLM), then tests whether data, batching, sequence construction, masking, and training duration explain gains attributed to newer objectives. Its central finding is that BERT was substantially undertrained. A better training recipe lets the same MLM family match or exceed the strongest systems available in 2019.

The detailed mechanism and the paper's three decision tables are synthesized in the [[bert#roberta|RoBERTa section of the BERT concept page]]. This page records the paper's experimental argument and qualifications.

## Key contribution

The paper separates model innovation from training scale. It first holds the BERT-base architecture and BooksCorpus plus Wikipedia data fixed while varying one design choice at a time. It then combines the selected choices in a BERT-large-shaped model and increases both data and training duration.

The resulting recipe uses:

- a new masking pattern every time a sequence is fed to the model,
- packed full-length sequences of up to 512 tokens and no next sentence prediction (NSP) loss,
- batches of 8K sequences, compared with BERT's 256,
- 500K updates on over 160 GB of uncompressed text,
- a 50K byte-level [[byte-pair-encoding|BPE]] vocabulary instead of BERT's 30K WordPiece vocabulary.

The best large model follows BERT-large's 24 layers, hidden size 1024, and 16 attention heads. Its larger vocabulary raises the parameter count to about 355M.

## What the ablations establish

**Dynamic masking is a robustness and efficiency choice, not the source of a dramatic accuracy jump.** Original BERT generated masks during preprocessing, duplicated each sequence ten times with ten masks, and trained for about forty epochs. Each sequence therefore reappeared with the same mask roughly four times. RoBERTa samples the 15% prediction positions and their 80/10/10 replacements afresh on every presentation. Table 1 finds dynamic masking comparable to or slightly better than static masking.

**Removing NSP works together with changing the input format.** Table 2 compares paired segments or sentences with NSP against packed full-sentence blocks without NSP. Single natural-sentence pairs perform worst, likely because they waste the 512-token context and weaken long-range learning. The no-NSP document blocks perform best. This does not isolate the NSP loss alone because sequence packing changes at the same time. The authors explicitly suggest that BERT's earlier no-NSP ablation may have retained its paired-segment format.

**The final run is much larger than the controlled batch experiment.** Holding sequence presentations fixed, the paper compares batches of 256 for 1M updates, 2K for 125K, and 8K for 31K. The final recipe does not stop at the compute-matched 31K updates. It uses the 8K batch for 500K updates, so it combines a larger batch with far more total training.

**More data and more updates both help.** The corpus grows from BooksCorpus plus English Wikipedia (16 GB) to over 160 GB by adding CC-News (76 GB, 63 million articles from September 2016 through February 2019), OpenWebText (38 GB), and Stories (31 GB). At a fixed 100K updates, the larger corpus improves every reported downstream metric. Keeping that corpus and increasing training to 300K and 500K updates improves them again. The experiment changes corpus size and diversity together, so it does not separate their effects.

RoBERTa also trains only on sequences of up to 512 tokens. It removes BERT's random short-sequence injection and the schedule that used length 128 for the first 90% of updates. Its byte-level BPE can encode arbitrary input without unknown tokens or language-specific preprocessing. The authors report slightly worse results on some early encoding comparisons but choose the universal representation for its practical advantages.

## Results and takeaways

With all data and 500K steps, RoBERTa-large reaches 90.2 on MNLI-m, 96.4 on SST-2, and F1 scores of 94.6 and 89.4 on SQuAD 1.1 and 2.0 development sets. Its ensemble reaches 88.5 on the public GLUE leaderboard, compared with XLNet's 88.4 at the time. It also reaches 83.2 accuracy on RACE and competitive SQuAD results without the additional question-answering data used by BERT and XLNet.

The durable lesson is methodological: architecture and objective comparisons are unreliable unless data, tokens processed, sequence length, optimizer settings, and fine-tuning protocol are controlled. RoBERTa does not show that every BERT modification is individually decisive. Dynamic masking yields a small difference, the NSP conclusion is entangled with packing, and the paper's largest gains accumulate scale, data diversity, and recipe changes.
