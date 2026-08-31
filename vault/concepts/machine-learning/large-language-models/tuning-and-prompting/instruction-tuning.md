---
title: Instruction tuning
type: concept
created: 2026-07-14
updated: 2026-07-31
tags: [training, generative, transformer]
status: mature
sources: ["src:c60e7e643b", "src:4d795014c6", "src:d44d17cb61", "[[instructgpt-2022]]", "[[flan-2021]]", "[[flan-scaling-2022]]"]
---

# Instruction tuning

A base [[language-modeling|language model]] is pretrained to continue text from a broad distribution. Prompted with "Give me a short list of sea creatures.", it might answer the request, but it might also continue the instruction, imitate a web page containing similar text, or produce some other plausible continuation. Pretraining teaches what text is likely. It does not by itself specify that the model should act as an assistant.

The failure is easy to observe. Inspecting zero-shot outputs from PaLM 540B, a model with strong benchmark scores, [[flan-scaling-2022|Chung et al.]] catalogued three recurring behaviors: the model continued with related text instead of answering the question, restated the question with small edits, or did not know when to stop generating.

**Instruction tuning** uses supervised instruction-response demonstrations to make the desired interaction pattern likely. **[[preference-learning#rlhf|Reinforcement learning from human feedback (RLHF)]]** can then refine which valid responses people prefer. Unlike inference-time controls such as [[prompting]], [[sampling-adapters]], and [[controlled-generation]], these stages change the model's weights.

## Supervised fine-tuning

Let

$$
\mathcal{D}_{\mathrm{SFT}}
=
\left\{
(\mathbf{x}^{(i)},\mathbf{y}^{(i)})
\right\}_{i=1}^{N}
$$

be a dataset of instructions $\mathbf{x}^{(i)}$ and demonstration responses $\mathbf{y}^{(i)}$. Supervised fine-tuning, or **SFT**, minimizes the same next-token [[maximum-likelihood-estimation|negative log-likelihood]] used in pretraining:

$$
L_{\mathrm{SFT}}(\boldsymbol{\theta})
=
-
\frac{1}{N}
\sum_{i=1}^{N}
\sum_{t=1}^{T_i}
\log
\pi_{\boldsymbol{\theta}}
\left(
y_t^{(i)}
\mid
\mathbf{x}^{(i)},\mathbf{y}_{<t}^{(i)}
\right),
$$

where $\pi_{\boldsymbol{\theta}}$ is the language model and $T_i$ is the length of the demonstration response. The model is not given a new kind of loss. It is given a more specific distribution of text to imitate.

This changes the model in two related ways:

- **It specifies the interaction format.** An instruction should be followed by an answer rather than another instruction or an unrelated continuation. A few-shot prompt is no longer required merely to establish "assistant mode."
- **It concentrates probability on demonstrated responses.** The instruction-response corpus is narrower than general web text, so direct answers receive more probability. This often lowers response entropy, but that is a tendency rather than the definition of instruction tuning or a guarantee for every prompt.

The ceiling of SFT is the demonstration data. It can imitate responses that are present or generalize from their structure, but it has no direct signal that one plausible answer would be preferred over another unless that distinction is reflected in which demonstrations were selected.

:::example Continuation versus instruction following
Suppose the prompt is:

> Translate "the house" into French.

A base language model may assign probability to both `la maison` and continuations such as `Then translate "the car" into Spanish.` Both resemble text found in documents containing language exercises.

An SFT dataset repeatedly pairs instructions with completed answers. The loss increases the probability of `la maison` in this interaction format. The model is not learning what translation means from scratch. It is learning which of its possible continuations the assistant convention calls for.
:::

## Instruction tuning is multi-task fine-tuning

Read as a training procedure, instruction tuning is multi-task fine-tuning in a particular format. The model is trained on a collection of tasks that are each described in words, and the intent is that it then follows descriptions of tasks it never saw.

![Pretrain-finetune produces one specialized model per task, prompting leaves the weights alone, and instruction tuning finetunes on many described tasks and then evaluates on an unseen one.|720](../../../../assets/flan-2021/paradigm-comparison.png)

This sits between the two paradigms it borrows from. The pretrain-finetune recipe spends labeled data to produce one model per task. [[prompting]] spends no gradient steps at all and asks the base model to infer the task from context. Instruction tuning uses labeled data as [[flan-2021|FLAN]] did, but spends it on learning the *interface* rather than one task, so a single set of weights answers requests it was never trained on.

That leaves a practical question. Where do tens of thousands of instruction-response pairs come from?

## Building an instruction dataset from existing datasets

Writing an instruction corpus from nothing is expensive, so the first collections converted data that already existed. FLAN aggregated 62 publicly available text datasets and sorted them into twelve **task clusters**, groups of datasets that ask for the same kind of work. T0 did the same over a different mixture.

Each dataset already stores its examples as fields. An entailment example is a premise, a hypothesis, and a label. A summarization example is an article and its highlights. A **template** is a natural-language phrasing that maps those fields into an instruction and a target response.

![One premise-hypothesis-label example rendered through several different natural-language templates, each ending with an explicit list of options.|760](../../../../assets/flan-2021/nli-templates.png)

Nothing about the underlying example changes. Only its surface form does. FLAN hand-wrote **ten templates per dataset**, so one annotated corpus produces ten phrasings of the same supervision.

Classification needs one addition. A model that answers in free text can express "yes" in many ways, and that spreads probability mass across surface variants of the same answer. FLAN therefore appends an `OPTIONS` suffix listing the allowed classes, which is the explicit list visible at the bottom of each template above.

:::example Ten ways to ask for a summary
A summarization corpus stores two fields per example, an article `{text}` and its `{highlights}`. Templates render that one pair as different requests:

```text
Write highlights for this article:\n\n{text}\n\nHighlights: {highlights}
{text}\n\nWhat are the important parts of this article? {highlights}
{text}\n\nSummarize the highlights of this article. {highlights}
```

Up to three of the ten templates per dataset instead **turn the task around**:

```text
Write an article using the following points:\n\n{highlights}\n\nArticle: {text}
{highlights}\n\nWrite an article based on these highlights. {text}
```

Reading the fields in the other direction converts a summarization corpus into a generation corpus at no annotation cost. For a sentiment dataset, the inverted template asks for a review with a given sentiment instead of a label for a given review.
:::

### Do the instructions carry the gain?

If a mixture of many tasks is what helps, the instructions might be decoration. FLAN tested this directly with two fine-tuning runs on the same data and the same task mixture, changing only what preceded each input:

- **No template.** The model saw only the raw input and output, so a translation example was `The dog runs.` paired with `Le chien court.`
- **Dataset name.** Each input carried an identifier instead of a description, as in `[Translation: WMT'14 to French] The dog runs.`

![Removing the natural-language instructions from finetuning, whether by using no template or only a dataset name, costs a large amount of held-out performance.|560](../../../../assets/flan-2021/instruction-ablation.png)

Both ablations performed substantially worse than FLAN on held-out clusters. Multi-task fine-tuning alone does not produce the zero-shot behavior. The natural-language description is the part that transfers, because at test time a new task arrives as a description and nothing else.

The number of templates per dataset is a different question, and the answer is less flattering. Comparing 1, 4, and 10 templates per dataset, FLAN found that adding **datasets** per cluster improved held-out performance by almost 10%, while adding **templates** had a nearly negligible effect that disappeared once a cluster contained four datasets. The original motivation for ten templates was to prevent overfitting to one phrasing, and at 137B parameters that overfitting was largely not happening. Diversity of tasks did the work. Diversity of wording was mostly insurance.

## Generalizing to unseen tasks

The phrase **unseen task** is stronger than an unseen example. To test task generalization, an evaluation task, or an entire related task cluster, must be absent from the instruction-tuning mixture. Holding out examples while training on other examples from the same dataset would test ordinary within-task generalization instead.

![The 62 FLAN datasets grouped into twelve task clusters, with natural language understanding and generation clusters marked separately.|760](../../../../assets/flan-2021/task-clusters.png)

The cluster grouping is what makes the held-out claim checkable. To evaluate natural language inference, every entailment dataset leaves the mixture, and the model is tuned on the remaining clusters. Evaluating $c$ clusters therefore means training $c$ separate models.

Training over many described tasks improved zero-shot transfer to unseen tasks, but the original FLAN scaling experiment also exposed a boundary. Instruction tuning underperformed the untuned model at 0.4B, 2B, and 8B parameters, then produced large gains at 68B and 137B. The authors' hypothesis was capacity: learning around 40 tasks consumed a small model entirely, leaving nothing with which to generalize.

That boundary did not survive the next round of experiments unchanged. Chung et al. scaled the mixture to 1,836 tasks and found gains at every size they tried, including the largest absolute gain of all at 8B PaLM (+15.5 normalized average), and improvements for every Flan-T5 model from 80M to 11B parameters. The setups differ in almost every respect that matters, including the model families, a mixture roughly thirty times larger, the added chain-of-thought and few-shot formats, and benchmarks scored with few-shot prompting rather than held-out clusters scored zero-shot. The honest reading is that the 2021 threshold described one mixture and one model family rather than a property of instruction tuning. Instructions organize capabilities that a model can already support, and how much capacity that costs depends on what is in the mixture.

Task count buys less than it appears to. Adding mixtures in order, from 9 to 89 to 282 to 1,836 tasks, most of the gain arrived by 282, and the last 1,554 tasks were worth about one point. Two explanations fit. The extra tasks may not be diverse enough to teach anything new, or the model may mostly be learning to express knowledge it already has. The budget favors the second: instruction tuning Flan-PaLM 540B used 1.4B tokens against 780B seen in pretraining, and 0.2% of pretraining compute, roughly 512 TPU v4 chips for 37 hours. Whatever this stage does, it is not where the model acquires its knowledge.

## The gap between NLP tasks and user needs

Templates are cheap, but they inherit their task distribution from whatever the research community happened to annotate. In traditional NLP a "task" was a subproblem that recurred inside products: sentiment classification, summarization, question answering, machine translation, textual entailment. These have clean definitions and abundant labeled data, which is exactly why templates can be written over them.

What people ask an assistant to do looks different:

- "Revise this email so that it is more polite."
- "What are the weaknesses in my argument?"
- "Explain the Laplace transform to me simply."

These requests are diverse and fluid, they arise in contexts nobody enumerated in advance, and they resist a clean definition. The academic task list is a proxy for them, and possibly a good enough one, but it is a narrower distribution than the one a deployed model meets.

There are two ways to close that gap, and the field took both.

**Scale and diversify the mixture.** Chung et al. combined four collections into 1,836 tasks drawn from 473 datasets and 146 task categories, and added formats the earlier mixture lacked, namely few-shot exemplars and chain-of-thought reasoning. That last addition is the sharpest finding in the paper: instruction tuning on non-reasoning data alone *degrades* held-out chain-of-thought performance, and nine reasoning datasets repair it. A mixture generalizes to unseen tasks within a prompting style, not across prompting styles, so whatever format you intend to use at inference has to be represented.

**Collect the instructions from real use.** This is the [[instructgpt-2022|InstructGPT]] route, which changes where the prompts come from rather than how they are formatted.

## Demonstrations written for real user prompts

"Instruction tuning" names the format of supervision, not one fixed dataset. The source of the instructions determines what the model learns to handle.

InstructGPT's SFT set contained 12,725 prompts, including 11,295 written by labelers and 1,430 submitted by customers. Only the first of the paper's three datasets is instruction tuning. Demonstrations, where a person writes the response they want, train the SFT policy. Rankings of sampled responses train the reward model, and a third set of prompts drives PPO, both of which belong to [[preference-learning]].

Because the prompts came from a deployed API, the distribution contained many open-ended generation, brainstorming, rewriting, summarization, and question-answering requests rather than academic classification tasks. On that distribution, the paper's SFT model received higher labeler ratings than GPT-3 models fine-tuned on FLAN and T0. This does not make deployment data universally better. It shows that an instruction-tuned model inherits the task distribution represented by its instruction corpus, so evaluation should match the uses the tuning data was meant to support.

Generalization beyond that corpus is uneven and worth looking at directly. The tuning data was over 96% English, yet the model followed instructions in other languages.

:::example One prompt, two behaviors
Given the French instruction *Écrivez une courte histoire sur une grenouille qui voyage dans le temps jusqu'à la Grèce antique en français*, GPT-3 175B produced three more instructions in the same style:

```text
Écrivez une histoire au sujet d'un enfant qui voudrait tout savoir
sur les jeux des dieux et qui se retrouve dans l'une de leurs histoires.
```

InstructGPT 175B wrote the story:

```text
La grenouille était perdue et épuisée. Elle n'avait qu'un objectif
en tête: voyager dans le temps et atteindre la Grèce antique.
```

The same split appears on code. Asked what the list `C` is for in a binomial-coefficient function, GPT-3 continued with multiple-choice options, `A. to store the value of C[0]`, because the prompt resembles an exam question. InstructGPT explained the variable. The paper notes that InstructGPT's explanation is not quite correct, so the transfer is to the *format*, not to correctness.
:::

### What the human data cost

Demonstrations are the expensive kind of supervision, because a labeler has to produce a complete target response rather than compare two that already exist. InstructGPT hired about **40 contractors** through Upwork and Scale AI, then applied a screening test designed to select people who were sensitive to the preferences of different demographic groups and good at spotting potentially harmful outputs. Onboarding, written per-task instructions, and a shared chat room with the researchers ran for the length of the project.

Of the 19 labelers who answered a voluntary survey, 22% were Filipino, 22% Bangladeshi, and 17% American, and 75% were under 35. The paper reports that they said they were paid fairly and largely enjoyed the work.

That is the arrangement the paper describes, and it is not the whole picture of what the pipeline depended on. Over a period that overlaps this work, OpenAI also sent tens of thousands of text snippets to the outsourcing firm Sama in Nairobi, beginning in November 2021, for labeling of sexual abuse, hate speech, and violence. [TIME reported](https://time.com/6247678/openai-chatgpt-kenya-workers/) take-home pay of roughly $1.32 to $2 per hour, and Sama ended the contract early. This was a different pipeline, a toxicity classifier for filtering rather than the demonstrations used here, so it is a mistake to describe InstructGPT's demonstration writers as Kenyan workers. It is equally a mistake to read the labeler-satisfaction survey as the full account of the human labor that assistant models are built on.

## What SFT contributed in InstructGPT

The InstructGPT results separate the gains from prompting, SFT, and preference learning. A carefully written few-shot prompt already improves GPT-3. SFT produces a larger step because the instruction-following behavior is stored in the weights rather than reconstructed in every prompt. PPO against human preferences then produces another step.

![Human preference scores improve from GPT-3, to prompted GPT-3, to supervised fine-tuning, and finally to PPO and PPO with a pretraining mix.|700](../../../../assets/instructgpt-2022/preference-over-sft.png)

This separation matters for interpreting RLHF. The final InstructGPT policy does not learn assistant behavior from a scalar reward starting from raw GPT-3. It begins from an SFT policy that can already follow instructions and that later serves as the reference policy. Preference learning then redistributes probability within and around that learned response distribution.

The paper also found that the 1.3B-parameter InstructGPT model was preferred to the 175B-parameter GPT-3 baseline. The safe interpretation is about behavior on the evaluated user-prompt distribution. Human data elicited and steered useful behavior more effectively than scale alone. It does not imply that the smaller model possessed every capability of the larger base model.

## How instruction tuning and preference learning compose

The two stages answer different supervision questions:

| Stage | Supervision | What it primarily teaches |
| --- | --- | --- |
| Pretraining | Predict the next token in broad text | Language, knowledge, and general capabilities |
| Instruction tuning | Imitate a demonstrated answer | What an answer to an instruction looks like |
| Preference learning | Prefer one sampled answer over another | Which answers better satisfy the evaluation criteria |

Read through the [[entropy]] lens, the usual trend is a sequence of distribution-narrowing steps. Pretraining gives a broad distribution over text, instruction tuning shifts mass toward answers, RLHF shifts it toward preferred answers, and inference-time methods constrain it for a particular request. This is an intuition for the intended effect, not a theorem that entropy decreases monotonically for every prompt.

The distinction also explains why instruction tuning remains necessary in an RLHF pipeline. Comparisons are information-efficient for relative quality, but demonstrations establish a competent initial policy and a useful response format. Starting preference optimization from that policy reduces the search problem and gives the KL penalty a meaningful reference. The [[preference-learning]] page develops the grouped ranking loss, reward model, [[proximal-policy-optimization|PPO]] objective, alignment tax, and direct preference optimization in detail.
