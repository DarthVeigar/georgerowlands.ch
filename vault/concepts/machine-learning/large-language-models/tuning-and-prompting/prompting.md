---
title: Prompting
type: concept
created: 2026-07-14
updated: 2026-07-27
tags: [generative, transformer]
status: draft
sources: ["src:d44d17cb61", "src:c60e7e643b", "src:7c9a9defa9", "src:c6d6b32575", "[[gpt3-2020]]", "[[zero-shot-reasoners-2022]]", "[[faithful-cot-2023]]", "[[sample-consistency-2024]]"]
---

# Prompting

**Prompting** is the simplest way to steer a language model: augment the context with instructions, a template, or worked examples, and let the model condition on them when predicting continuations. It applies no hard constraint, it asks the model nicely to cooperate, and it changes nothing about the weights. When that added context contains worked examples and the model picks the task up from them, the phenomenon gets its own name, **in-context learning**. That is the striking special case rather than a synonym for the whole thing, and the difference matters: prompting works at any model size, while in-context learning turns out not to.

The reason this is possible at all is that a task and a continuation are the same kind of object. A downstream task is a conditional distribution over output strings given an input, $p_{\mathrm{task}}(\mathbf{y} \mid \mathbf{x}, \mathrm{task})$, and for a generative model the task description and the input $\mathbf{x}$ are simply part of the prefix that $\mathbf{y}$ continues. Translation becomes an instruction and a source sentence followed by a target-language continuation. Supervised finetuning reaches that conditional behavior by changing the weights until it is likely, and prompting reaches it by writing a prefix the model already answers. Both aim at the same distribution, and only one of them needs labeled data.

## Prompting as a change of scoring function

In the [[language-modeling#decoding-as-an-algorithm-plus-a-scoring-function|decoding taxonomy]] (algorithm plus scoring function), prompting is a change to the **scoring function**: it replaces the model's plain next-token distribution with one conditioned on a prompt $\mathbf{x}$,

$$
s(\mathbf{y}_{<t}, y) = p_{\mathrm{SM}}(y \mid \mathbf{y}_{<t}) \quad\longrightarrow\quad s(\mathbf{y}_{<t}, y) = p_{\mathrm{SM}}(y \mid \mathbf{y}_{<t}, \mathbf{x}).
$$

The prompt is just more conditioning context, prepended to whatever is generated. Prompting and the adapters in [[sampling-adapters]] therefore do different jobs and compose without interfering: the prompt decides *which* distribution the model produces at each step, and temperature or truncation then reshape whatever distribution that turns out to be.

Prompting is also **non-invasive**: it adds no parameters and never touches the weights. That has a consequence worth stating carefully, because it cuts one way only. A prompt that succeeds proves the model can do the task. A prompt that fails proves nothing, because a better prompt might have worked. So a prompted score is a floor on the model's ability and never a ceiling, which is why "the model cannot do X" is a weak claim when it rests on one prompt.

## Rephrasing a task as language modeling

The scoring-function view above assumes the task is already generation. Most tasks are not, and turning one into the other is the actual work of prompting.

Take a concrete task: label the movie review "No reason to watch." as **positive** or **negative**. A pretrained [[bert|BERT]] has never been trained to do this. It has only ever been trained to fill in blanks. There are two ways to get a label out of it.

![Two routes to a sentiment label. Head-based finetuning feeds "[CLS] No reason to watch . [SEP]" to BERT, reads the vector at [CLS], and scores it against a new classifier head whose weights start random and must be learned from labeled data. Prompting feeds "[CLS] No reason to watch . It was [MASK] . [SEP]", reads the vector at [MASK], and scores it against the pretrained unembedding row of every vocabulary word, giving a probability for each; the label word mapping keeps only the rows for "great" and "terrible" and renormalizes, yielding positive .11 and negative .89.|680](../../../../assets/prompting/head-vs-prompt.svg)

**Head-based finetuning** takes the `[CLS]` vector and multiplies it by a fresh weight matrix that outputs one score per label. Those weights are random at initialization. They mean nothing until labeled examples teach them what "positive" looks like, and supplying those examples is exactly the cost prompting exists to avoid.

**Prompting** asks the blank-filling model a blank-filling question. Wrap the review in a **template** that leaves a slot where the answer belongs:

```text
[CLS] No reason to watch . It was [MASK] . [SEP]
```

Now BERT's pretrained masked-LM head does what it always does: score the vector at `[MASK]` against every word in the vocabulary and return a probability for each. It will happily tell you that "terrible" is likely here and "great" is not. That is already the answer, phrased as vocabulary rather than as labels, and no new weights were involved.

The missing piece is only the translation between the two vocabularies, and that is what $\mathcal{M}$ is. Write $\mathcal{Y}$ for the task's label set, here $\{\text{positive},\text{negative}\}$. A **label word mapping** $\mathcal{M}$ assigns each label $y \in \mathcal{Y}$ one vocabulary word standing in for it:

$$
\mathcal{M}(\text{positive}) = \texttt{great},
\qquad
\mathcal{M}(\text{negative}) = \texttt{terrible}.
$$

So $\mathcal{M}(y)$ just means "the word that represents label $y$". Asking for $p(y = \text{negative})$ becomes asking for the probability that the blank is the word "terrible". Keep only the label words' entries, throw the other 30,000 away, and renormalize over what is left:

$$
p(y \mid \mathbf{x}_{\mathrm{in}})
= p\bigl([\texttt{MASK}] = \mathcal{M}(y) \mid \mathbf{x}_{\mathrm{prompt}}\bigr)
= \frac{\exp\bigl(\mathbf{w}_{\mathcal{M}(y)} \cdot \mathbf{h}_{[\texttt{MASK}]}\bigr)}
       {\sum_{y' \in \mathcal{Y}} \exp\bigl(\mathbf{w}_{\mathcal{M}(y')} \cdot \mathbf{h}_{[\texttt{MASK}]}\bigr)},
$$

where $\mathbf{h}_{[\texttt{MASK}]}$ is the final-layer vector at the masked position and $\mathbf{w}_{\mathcal{M}(y)}$ is a row of the [[logits|unembedding]] matrix. That row is worth unpacking, because it is the whole trick.

A masked-LM head scores the vocabulary using one matrix $\mathbf{W}_u$ with **one row per word**. To ask how well "great" fits the blank, the model takes that word's row $\mathbf{w}_{\texttt{great}} \in \mathbb{R}^d$ and dots it with the context vector, $\mathbf{w}_{\texttt{great}} \cdot \mathbf{h}_{[\texttt{MASK}]}$, and the softmax over all such scores is the distribution the head returns. Pretraining fit $\mathbf{w}_{\texttt{great}}$ so that this dot product comes out large exactly in the contexts where "great" belongs. Read that again with a classifier's eyes: $\mathbf{w}_{\texttt{great}}$ *is* a linear classifier for "does 'great' go here?", trained on the entire pretraining corpus, sitting in the output layer of every masked LM.

That is why the two routes are the same arithmetic: read a vector, dot it against one weight vector per label, softmax. The only difference is where the weight vectors come from. The classifier head's are random until labeled data trains them. The prompt's are $\mathbf{w}_{\texttt{great}}$ and $\mathbf{w}_{\texttt{terrible}}$, which already mean something before the model is shown a single review. Prompting is the trick of noticing that a model with a vocabulary already ships with a classifier for any label you can name with a word, and that a template is how you point the context vector at it.

:::example Reading the label off the vocabulary
Suppose the masked-LM head puts this distribution over the blank in "No reason to watch. It was \_\_\_ .":

| word | `terrible` | `boring` | `bad` | `great` | ... |
| --- | ---: | ---: | ---: | ---: | ---: |
| probability | 0.40 | 0.11 | 0.09 | 0.05 | ... |

Only the two label words matter. Their probabilities do not sum to one, since the model was ranking them against the whole vocabulary, so renormalize over the pair:

$$
p(\text{negative}) = \frac{0.40}{0.40 + 0.05} = 0.89,
\qquad
p(\text{positive}) = \frac{0.05}{0.40 + 0.05} = 0.11.
$$

The review is negative, decided by a model that was never shown a labeled review. Note that "boring" and "bad" are also evidence for negative and were discarded: $\mathcal{M}$ pays for its simplicity by throwing away most of the model's opinion.
:::

The comparison holds even when the labeled data does exist. Finetuning this same objective beats training a fresh head on the same examples, because it starts from words that already mean something rather than from noise (LM-BFF, [Gao et al. 2021](https://arxiv.org/abs/2012.15723)). The head has to learn what "positive" means; the prompt starts out already knowing.

### One word per label, or a set?

Nothing forces $\mathcal{M}(y)$ to be a single word, and the example above shows what that costs: "boring" and "bad" both argued for negative and neither got a vote. The mapping is usually called a **verbalizer**, and it generalizes exactly as you would hope. Give each label a *set* of words and score the label by aggregating over the set, so all three of "terrible", "boring", and "bad" count toward negative. **Knowledgeable prompt-tuning** does this at scale, expanding each label into many words pulled from a knowledge base and then using the model itself to prune the ones that do not behave, and it reports gains over single-word verbalizers in zero- and few-shot classification ([Hu et al. 2022](https://arxiv.org/abs/2108.02035)).

Two things keep the single word as the default teaching example. Each label word must be a **single token** to fit one `[MASK]` slot, which rules out multi-word phrases and, depending on the [[byte-pair-encoding|tokenizer]], some ordinary words. And aggregating reintroduces the choices the simple version dodges: which words belong in the set, how to weight them, and how to stop a label whose set happens to contain frequent words from winning on frequency alone. The one-word map is the version that is exactly a softmax over $|\mathcal{Y}|$ logits, which is what makes it comparable to a classifier head line for line.

### From cloze to prefix

One last thing before leaving the classification case: the `[MASK]` is incidental. What the template really does is add a **slot** for the answer, and where that slot sits is a free choice. Putting it mid-string gives a **cloze prompt**, which is what a masked LM needs. Putting it at the end gives a **prefix prompt**, which is what a decoder-only model like [[gpt|GPT]] needs, and the two are the same construction ([Liu et al. 2023](https://arxiv.org/abs/2107.13586) survey this vocabulary). End the template with "... It was" and compare $p(\texttt{great})$ against $p(\texttt{terrible})$ as next tokens: the template, the verbalizer, and the renormalization are unchanged, and only the slot has moved.

The prefix version is what the rest of this page assumes, and it is the one that opens everything up. Once the slot is the end of the string, nothing forces the answer to be a single word chosen from a fixed set. It can run on into a sentence, a paragraph, or a derivation, and the verbalizer quietly disappears because the answer *is* the output.

## Zero-shot, one-shot, few-shot

The standard vocabulary counts how many worked examples $K$ sit in the context ahead of the real input. All three settings leave the weights untouched:

- **Zero-shot** ($K = 0$): a natural-language description of the task, then the input. The model must recognize the task from the description alone.
- **One-shot** ($K = 1$): one worked example first, which mainly shows the model the *format* of an answer.
- **Few-shot** ($K$ up to a few dozen): as many examples as the context window affords.

![The three in-context settings against traditional fine-tuning, on English-to-French translation. Zero-shot gives only the task description "Translate English to French:" and the prompt "cheese =>". One-shot adds a single example, few-shot adds several, and none perform gradient updates. Fine-tuning instead runs a gradient update per example before the prompt.|560](../../../../assets/gpt3-2020/eval-strategies.png)

The fine-tuning column is what these replace, and the difference is not how many examples get used but what is *done* with them. Fine-tuning spends an example by taking a gradient step: the weights change permanently and you are left with a model specialized to one task, which you must store and serve separately. The in-context settings spend an example by reading it. Nothing changes, so the same frozen model does a different task on the very next call because it was handed different text.

This is [[gpt3-2020|GPT-3]]'s actual contribution, and it is a claim about *where task adaptation happens* rather than a naming scheme. Before it, a task was something you trained for, and the assumption was that adaptation required gradients. GPT-3 showed that at 175B parameters, few-shot prompting sometimes reaches competitiveness with prior state-of-the-art finetuned systems, using a few dozen examples against their thousands and changing no weights at all. That is why the interface, not the architecture, is what everyone built on afterwards: adaptation moved from an offline training problem to a runtime text problem. It is also why the rest of this page exists, since once the prompt is the interface, how you write it becomes the whole game.

The worked examples themselves are called **demonstrations**, or **exemplars**, and the two words are used interchangeably below. Writing them is easy, since you concatenate input-output pairs and let the model infer the pattern. Choosing them is not: which examples you pick and what order you put them in swing accuracy substantially, which is not what "just show it a few examples" suggests ([Zhao et al. 2021](https://arxiv.org/abs/2102.09690), [Lu et al. 2021](https://arxiv.org/abs/2104.08786)).

## Why prompting works

The mechanism is that **context lowers [[entropy]]** for the token decisions that matter. On its own, "The capital of Canada is \_\_\_" is a fairly high-entropy step (many grammatical continuations: "Ottawa", "located", "in", ...). Prepend one example, "The capital of Germany is Berlin. The capital of Canada is \_\_\_", and most of those continuations become implausible: the distribution collapses onto "Ottawa".

![Without a prompt, "The capital of Canada is \_\_\_" has many plausible continuations (high entropy), while prepending "The capital of Germany is Berlin." concentrates the distribution on "Ottawa" (low entropy).|560](../../../../assets/prompting/prompting-lowers-entropy.svg)

The same move turns an open-ended model into a task solver by casting the task as a low-entropy continuation: "French: J'aime vim / English: \_\_\_" elicits a translation, and "... TL;DR: \_\_\_" elicits a summary. Prompting does not add knowledge, it narrows the model onto the part of its distribution that already answers the task.

That explains a *good* prompt. It does not explain why demonstrations work, which is stranger: the model learns a task it was never trained on, with no parameter update, purely from tokens in its context. The mechanism is an open research question, and two results mark out the space.

- **Implicit finetuning.** [Dai et al. (2022)](https://arxiv.org/abs/2212.10559) argue the forward pass over demonstrations produces "meta-gradients" that attention applies to the model, making in-context learning a kind of gradient descent performed without a backward pass.
- **Task location.** [Min et al. (2022)](https://arxiv.org/abs/2202.12837) found that replacing the demonstrations' gold labels with *random* ones barely hurts accuracy. If the model were learning the input-to-label mapping from the examples, corrupting that mapping should be fatal. What the demonstrations mainly supply is the label space, the input distribution, and the format, which points the model at a task it already knows rather than teaching it one.

## It takes scale

There is a catch, and it explains why prompting arrived when it did. What needs scale is not prompting itself, since conditioning on text is something any language model does. What needs scale is the ability to *learn from* what is in the context. The evidence arrived in two stages.

[[gpt2-2019|GPT-2]] is the first sighting. Its thesis figure asks one architecture to do four tasks zero-shot, with nothing but a textual cue, across four model sizes.

![Zero-shot performance on CoQA reading comprehension, WMT-14 French-English translation, CNN/DailyMail summarization, and Natural Questions answering, for GPT-2 at 117M, 345M, 762M, and 1542M parameters. Every curve rises with model size, while all four remain below their supervised baselines.|620](../../../../assets/gpt2-2019/zero-shot-scaling.png)

Every curve goes up and every curve is still bad. That combination is what made the paper a promise rather than a result: the trend was clean enough to extrapolate, and 1.5B parameters was not enough to cash it.

GPT-3 cashed it, and its aggregate plot says something the individual benchmarks cannot.

![Aggregate accuracy over all 42 accuracy-denominated benchmarks against GPT-3 size from 0.1B to 175B. Zero-shot, one-shot, and few-shot sit almost on top of each other at 0.1B and fan apart as size grows, reaching roughly 42, 51, and 58 percent at 175B.|620](../../../../assets/gpt3-2020/aggregate-performance.png)

Read the *gap*, not the curves. At 0.1B the three settings are indistinguishable: demonstrations buy a small model essentially nothing, because it cannot use them. As size grows the few-shot curve pulls away from zero-shot, and by 175B the spread is around 15 points. What improves with scale is not only how well the model does the task but **how much use it can make of its own context**. That is the capability in-context learning refers to, and it is invisible on any single benchmark, where all three curves simply rise together. Because the ability appears with size rather than being trained for, it is usually filed under **emergent behavior**.

The same effect appears within a single task as the number of examples grows.

![Accuracy against the number of in-context examples K on a symbol-removal task, for 1.3B, 13B, and 175B models, each with and without a natural-language task description. The 175B curve climbs steeply and saturates near 65 percent, the 13B curve climbs slowly to about 25 percent, and the 1.3B curve stays near 5 percent. The task description lifts the curves most when K is small.|620](../../../../assets/gpt3-2020/in-context-learning.png)

The slopes are the message. A 175B model converts each additional example into accuracy quickly, a 13B model slowly, and a 1.3B model barely at all: same examples, same prompt, different ability to learn from them. The dashed lines add a second lesson for practice. A natural-language task description is worth a lot when examples are scarce and almost nothing once there are dozens, so instructions and demonstrations are substitutes for one another rather than independent knobs.

## The dark art of prompt engineering

Prompting requires domain expertise and trial and error, and slight variations swing results. The reliable instinct is to make the prompt look like text the model would actually have seen in pretraining, and to put the context where the model can use it.

![Three candidate BoolQ templates for a passage p and question q, each leaving a masked slot for the answer. Putting the passage first and then asking "Question: q? Answer:" reads like naturally occurring text, while placing the passage after the question leaves the model answering before it has read the evidence.|560](../../../../assets/prompting/boolq-templates.png)

For BoolQ, phrasing the template as a passage followed by "Question: ...? Answer:" works better than asking the question first and appending the passage afterwards. For WiC, the blunt "Does *w* have the same meaning in both sentences?" beats the terser "Similar sense of *w*?" because it states the task rather than gesturing at it. Neither result is deducible from first principles, which is the complaint.

The search space is a template and label words $\mathcal{M}(y)$ that work well *together*, and the attempts to automate that search are all chasing the same thing: the wording that sits closest to how the model saw this task during pretraining. You are translating your intent into the model's idiom, and the methods differ only in how they find it.

- **Mining.** Go to the idiom directly. Search a large corpus for strings containing both a training input and its output, then reuse the words or dependency path between them as a template ([Jiang et al. 2020](https://arxiv.org/abs/1911.12543)). The prompt is harvested from the pretraining distribution rather than invented.
- **Paraphrasing.** Start from your wording and search around it. Translate the prompt into another language and back, or swap words via a thesaurus. Your phrasing is a guess at the model's idiom, and paraphrasing explores its neighborhood for a variant the model finds more natural, which is why a round trip through another language works at all: it resamples the sentence from a distribution over ways to say the same thing.
- **Learned rewriting.** Train a model to do the translating, scored on the downstream accuracy of the system consuming its prompts ([Haviv et al. 2021](https://arxiv.org/abs/2103.05327)).
- **Gradient-based search.** Stop pretending the prompt has to read well. **AutoPrompt** appends *trigger tokens* to the input and picks them by gradient search over the vocabulary, which finds prompts that work while looking like line noise to a human ([Shin et al. 2020](https://arxiv.org/abs/2010.15980)). It also converts the model's predictions into class probabilities by marginalizing over a set of label tokens per class, which is the multi-word verbalizer above arrived at from the other direction.

Sensitivity of this kind is worst on smaller and older models. It has not vanished, but a modern instruction-tuned model tolerates far more phrasing variation than a base model does, which is much of the appeal of [[instruction-tuning]].

## Chain of thought

Everything above puts the answer immediately after the prompt. For tasks where the answer is the end of a calculation rather than a lookup, that is the wrong shape, and **chain-of-thought prompting** asks the model to write out its steps first.

Why it helps follows from how the model computes. A [[transformer]] spends a fixed amount of computation per token, so a prompt ending in "The answer is \_\_\_" demands the whole calculation finish in the few forward passes that produce the answer. Generated tokens are fed back in as context, so writing the steps out gives the model somewhere to put intermediate results and re-read them. The chain is scratch paper: it turns a problem that does not fit in one step into many steps that each do.

Two choices are independent here: whether the exemplars carry rationales, and whether there are exemplars at all. That gives four settings.

![The four settings on one question. Few-shot standard shows question-answer exemplars and the model answers with a bare number. Few-shot CoT shows exemplars whose answers contain worked rationales, and the model produces its own rationale. Zero-shot standard just asks the question. Zero-shot CoT appends "Let's think step by step." and gets a rationale with no exemplars at all.|680](../../../../assets/zero-shot-reasoners-2022/four-settings.png)

The two right-hand cells are what "chain of thought" refers to, and they get there differently: the few-shot cell *shows* the model what a worked answer looks like, while the zero-shot cell just *asks* for one.

### Few-shot: demonstrate the reasoning

The original method is few-shot prompting with better exemplars: put worked rationales in the demonstrations, so the model imitates the *style* of the solution rather than only its format ([Wei et al. 2022](https://arxiv.org/abs/2201.11903)). Standard prompting shows the model that answers are short, so it produces a short one. Chain-of-thought shows that answers are derivations, so it produces a derivation, and the arithmetic that was wrong when done invisibly comes out right when done on the page.

This is the scale story again. On small models chain-of-thought produces fluent nonsense and no accuracy gain, and the ability to produce a usable chain is itself emergent. The technique became famous because at hundreds of billions of parameters it overtook a *finetuned* GPT-3 on grade-school math word problems, purely by changing what the exemplars looked like.

### Zero-shot: just ask for the steps

The cheaper version drops the exemplars entirely. Appending "Let's think step by step" is enough to elicit a worked solution ([[zero-shot-reasoners-2022|Kojima et al. 2022]]).

:::example One sentence flips the answer
Prompted with "A juggler can juggle 16 balls. Half of the balls are golf balls, and half of the golf balls are blue. How many blue golf balls are there? A: The answer (arabic numerals) is", the model answers **8**, which is wrong: it has halved once and stopped.

Replace the final line with "A: Let's think step by step." and it produces "There are 16 balls in total. Half of the balls are golf balls. That means that there are 8 golf balls. Half of the golf balls are blue. That means that there are 4 blue golf balls." The answer, **4**, is correct.

Nothing about the model changed. The first prompt asked for a number and got the result of one halving. The second asked for a process and got both.
:::

What makes this more than a trick is that the trigger is task-agnostic: one sentence, fixed in advance, moves many unrelated benchmarks. Read the table by task type rather than by number.

![Zero-shot versus zero-shot-CoT accuracy across arithmetic, common sense, other reasoning, and symbolic reasoning tasks, as reported by Kojima et al. Each cell holds two values for two different answer-extraction prompts on the same model.|680](../../../../assets/zero-shot-reasoners-2022/table1-zero-shot-cot.png)

The model is `text-davinci-002`, and the two values per cell are two answer-extraction prompts rather than two models. The shape of the result is what matters: multi-step arithmetic is transformed (MultiArith, GSM8K) and symbolic reasoning even more so (Coin Flip), while single-step arithmetic barely moves, because SingleEq and AddSub never needed a chain. Common sense does not improve at all and CommonSenseQA drops slightly. Reasoning aloud is not free, and it gives the model chances to talk itself out of a correct instinct.

Both versions of chain of thought are now on the table, so they can be priced against each other and against the plain settings from earlier.

![Comparison with baselines on MultiArith and GSM8K, from Kojima et al. Table 2: zero-shot, few-shot, zero-shot-CoT, and few-shot-CoT at several exemplar counts, plus finetuned GPT-3, and PaLM 540B with and without self-consistency.|560](../../../../assets/zero-shot-reasoners-2022/table2-baselines.png)

Four things are worth reading off it. One sentence beats eight demonstrations, since zero-shot-CoT reaches 78.7% on MultiArith against few-shot standard's 33.8%: *how* you prompt matters more than how much you show. Written rationales are still better, as few-shot-CoT reaches 93.0%, and that gap is the price of not writing any. The finetuned GPT-3 rows are the bar the earlier claim was clearing, at 33% on GSM8K against few-shot-CoT's 56.9% on PaLM. And the self-consistency row previews the cheapest way to buy more accuracy on top of any of it.

:::warning The chain is not a window into the model
A rationale is generated text, sampled from the same distribution as everything else. It is not a transcript of the computation that produced the answer, and a model can state a correct chain and then contradict it, or reach the right answer through a chain containing an error. Treat it as a device that improves accuracy, not as an explanation you can trust. Making the chain genuinely determine the answer takes the machinery below.
:::

### Decomposing the problem: least-to-most

Chain-of-thought writes the whole derivation in one generation. **Least-to-most prompting** splits it into two stages, each of which is its own prompt ([Zhou et al. 2022](https://arxiv.org/abs/2205.10625)).

![Stage 1 maps the question about how many times Amy can slide to the subquestion "How long does each trip take?". Stage 2 answers that subquestion (5 minutes), appends the answer to the context, and then answers the original question using it (15 / 5 = 3 times).|620](../../../../assets/prompting/least-to-most.png)

There is no special machinery behind the subquestions, which is the part the diagram hides: **decomposition is itself few-shot prompted**. The first prompt carries exemplars whose answers are lists of subproblems, so when the model emits "To solve 'How many times can she slide before it closes?', we need to first solve: 'How long does each trip take?'", it is imitating a pattern it was just shown, exactly as chain-of-thought imitates rationales.

The second stage then works through those subquestions, and its prompt is rebuilt from scratch for each one out of three parts: constant exemplars showing how subproblems get solved, the subquestions already answered *paired with the answers the model itself gave*, and the next subquestion. Each answer is appended before the next question is asked, so the context grows into a chain of finished pieces.

That accumulation is the real difference from chain-of-thought. The model never holds the whole derivation in a single generation, and each step reads earlier results as settled text instead of re-deriving them, which is what lets the method reach problems harder than its own exemplars.

### Offloading the computation: program of thought

Chain-of-thought still performs arithmetic by predicting tokens, which is exactly what language models are bad at. **Program-of-thought prompting** has the model express the reasoning as a Python program and hands execution to an interpreter ([Chen et al. 2022](https://arxiv.org/abs/2211.12588)).

![For the 50th Fibonacci number, chain-of-thought enumerates the sequence by hand across a thousand tokens and answers 32,432,268,459, which is wrong. Program of thought emits a Python loop, and the interpreter returns 12,586,269,025.|620](../../../../assets/prompting/program-of-thought.png)

The split is the point: the model does what it is good at, turning a word problem into a formal specification, and the interpreter does what it is good at, executing it exactly. Asked for the 50th Fibonacci number, chain-of-thought grinds through the sequence token by token and drifts into a wrong answer, while a four-line loop is exact. This is the same instinct as the tool-calling case in [[controlled-generation]], where the model's output is a formal object that something else consumes.

### Faithful chains: make the solver do the reasoning

Program of thought hands one step to an interpreter. **Faithful CoT** generalizes that: the model translates the whole query into a symbolic chain, choosing the formalism per domain (Python for math, Datalog for relational inference, PDDL for planning), and a deterministic solver executes it ([[faithful-cot-2023|Lyu et al. 2023]]). Because the answer is computed *by* the chain rather than merely written alongside it, the chain is a faithful explanation by construction. It is the answer to the warning above.

It also produces the closest thing to a fair head-to-head, since it runs four of these strategies over the same ten datasets.

![Accuracy of Standard, CoT, Least-to-Most, and Faithful CoT on ten reasoning datasets across math word problems, planning, multi-hop QA, and relational inference, under greedy and self-consistency decoding, as reported by Lyu et al.|680](../../../../assets/faithful-cot-2023/table1-accuracy.png)

### Which one to use

That table has one weakness: it is the Faithful CoT authors reporting on Faithful CoT. A calibration study happens to fix that, because measuring how prompting strategy affects confidence meant running every strategy on every model, and the accuracy table fell out as a by-product ([[sample-consistency-2024|Lyu et al. 2024]]).

![Accuracy averaged across nine reasoning datasets for Codex, GPT-3.5-turbo, GPT-4, three LLaMA sizes, Mistral-7B, and Mistral-7B-instruct, under Standard, CoT, LtM, PoT, and Faithful CoT prompting, with the best per model in bold.|540](../../../../assets/sample-consistency-2024/table4-strategy-comparison.png)

Between the two tables, three things hold.

**Steps beat no steps, everywhere.** Standard loses on every dataset in the first table and on all eight models in the second, by 15 to 30 points. That gap dwarfs every difference among the step-based methods, so the decision that matters is getting the model to produce steps at all. This is also the one claim no author has an interest in, since it is about their shared baseline.

**No variant wins outright, because each was designed for a different shape of problem.** Least-to-most tops Sport and Date but collapses on GSM8K, well below plain CoT, which fits a method built for problems harder than their exemplars rather than for arithmetic. Faithful CoT takes 9 of 10 datasets in the first table and 3 of 8 models in the second, where plain CoT wins the open base models. Program of thought never tops a row anywhere, which is worth knowing before reaching for it: averaging over mixed reasoning datasets dilutes the numerical-computation tasks it was built for. Match the method to the bottleneck rather than to a leaderboard: a program when the arithmetic is the hard part, decomposition when the problem outruns the exemplars, a solver-backed chain when the reasoning must be auditable.

**Faithfulness is not paid for in accuracy.** The intuitive worry, that forcing the chain to be executable would cost performance, does not show up in either table. The most constrained method is also the most accurate on much of both.

### Self-consistency

**Self-consistency** composes with any strategy above. Sample $n$ reasoning paths $\mathbf{r}^{(1)},\ldots,\mathbf{r}^{(n)}$ with their extracted final answers $a^{(1)},\ldots,a^{(n)}$, then choose the answer that appears most often:

$$
\hat{a} = \underset{a}{\arg\max}\; \sum_{i=1}^{n} \mathbf{1}\!\left\{a^{(i)} = a\right\}.
$$

This marginalizes over the paths instead of trusting the single highest-probability chain. It helps when errors vary across samples while successful paths converge on the same answer. It cannot rescue a systematic misconception that makes every path agree on the same wrong result. Self-consistency is therefore a sequence-level method rather than a new prompt, and it connects to the other [[language-modeling#sequence-level-methods|sequence-level methods]].

:::example Three paths, one vote
Suppose three sampled solutions to the same problem end in `$18`, `$26`, and `$18`. Their explanations differ, but the answer counts are two votes for `$18` and one for `$26`, so self-consistency returns `$18`.

The vote uses only the extracted answers. The reasoning paths are nuisance variables that sampling explores and aggregation removes.
:::

## Soft prompts

If a prompt is just a prefix, it need not be words at all. **Prompt tuning** trains a small set of continuous vectors prepended to the input while the model stays frozen ([Lester et al. 2021](https://arxiv.org/abs/2104.08691)), searching the embedding space directly instead of guessing at phrasings. This is lightweight finetuning rather than prompting proper, and it is closely related to [[prefix-tuning]]. It buys away the dark art at the cost of interpretability and of needing labeled data again, since the tuned context is no longer a natural-language string you can read.

## Limits

Prompting is not a guarantee. Asking for "5 short sentences" may yield a long answer, and asking a model to avoid unsafe content may not stop it. Because the prompt only *tilts* the distribution rather than constraining it, hard requirements (valid JSON, a grammar, a guaranteed attribute) call for the stronger machinery of [[controlled-generation]], and durable behavior changes call for fine-tuning such as [[instruction-tuning]].
