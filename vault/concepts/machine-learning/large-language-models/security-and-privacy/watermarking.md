---
title: Watermarking
type: concept
created: 2026-08-03
updated: 2026-08-10
tags: [security, generative]
status: draft
sources: ["src:2ba757cbff", "src:53957e6d3d"]
---

# Watermarking

Text generation is now free, fluent, and unlimited in volume. That changes who can produce convincing text at scale, and the security consequence is not that models enable new attacks but that they make old ones cheap.

## Why anyone wants to detect generated text

Attacks used to be either **broad** or **deep**, never both, because customizing per victim meant human effort per victim.

**Breadth** is spam and fake news. One generic message, sent to millions, working on a small fraction. Nothing about it is tailored, which is why it is cheap and why most people ignore it.

**Depth** is the other extreme. **Whale harpooning** is spear-phishing aimed at one high-value target, a finance director or an executive with signing authority, using a message that names their actual colleagues, refers to a real project, and arrives when they expect it. It works at a far higher rate, and it has always required a person to research the target.

A language model puts the second at the price of the first. Per-victim customization becomes an inference cost rather than a labor cost, so **depth and breadth stop trading against each other**, and the middle of that range, which was empty because nobody could afford to occupy it, fills in.

Detecting machine-generated text would help with all of it, and with the more mundane problems of academic dishonesty and of keeping synthetic text out of the next model's training corpus.

## Detection by probability does not work

The obvious approach needs no cooperation from anyone. A language model generates text that a language model finds likely, so measure how likely the text is and flag it when the answer is too high.

Made precise, this is [[language-modeling#perplexity|perplexity]]. Given a candidate text $s_1,\dots,s_T$ and any reference model $q$, compute the average negative log probability it assigns,

$$
\frac{1}{T}\sum_{t=1}^{T} -\log q\big(s_t \mid s_1 \dots s_{t-1}\big),
$$

and exponentiate to get perplexity. Low perplexity means the reference model found the text unsurprising at nearly every step, and the detector flags anything below a threshold. Refinements exist, scoring the *rank* of each observed token rather than its probability, or measuring how sharply the probability falls when the text is perturbed, but the signal being read is always the same one: machine text should sit in a higher-probability region than human text.

It performs badly. OpenAI's own [AI text classifier](https://chatgpt.com/writing/ai-detector/) identified 26% of AI-written text as likely AI-written while labeling human-written text as AI-written **9% of the time**.

A 9% false positive rate is unusable for the purpose people want it for. Run it over a class of thirty essays and roughly three innocent students are accused, which is what happened when detectors were handed to teachers. Worse, the errors are not spread evenly. Perplexity is low for writing that is fluent, conventional, and predictable, so the accusations land on non-native writers using simpler constructions and on anyone trained to write plainly.

:::warning The problem gets worse, not better
This is not a detector that better engineering will fix. A language model is **trained** to match the real token probabilities $p(s_{i+1} \mid s_i)$ of human text, and that is the entire objective. Detection by perplexity asks how far the text departs from human statistics, so it measures precisely the quantity that training drives to zero.

Every improvement in language modeling is therefore an improvement in evading probability-based detection, and the gap the detector depends on closes as a direct consequence of models getting better.
:::

## Planting a signal instead of looking for one

Since the statistics of good generated text converge on human statistics, stop searching for a difference and **create** one. Bias the model's output away from the true $p(s_{i+1}\mid s_i)$ in a way that is subtle enough not to notice and structured enough to verify.

The dumb version makes the mechanism obvious: **never generate a token containing the letter "e"**. Detection is trivial and needs no key, no model, and no statistics, since ordinary English is about an eighth "e" and a page without one is not an accident. It is also a **strong** watermark, because removing it means rewriting nearly every sentence.

It is also a terrible model. Banning the most common letter in the language forbids most of the vocabulary, and the output degrades from the first sentence.

## Watermarking by biasing output tokens

The standard construction is Kirchenbauer et al. 2023, [*A Watermark for Large Language Models*](https://arxiv.org/abs/2301.10226).

At each generation step $t$, the vocabulary $V$ is split into two halves: a **green list** $G^{(t)}$ and a **red list** $R^{(t)}$. The split is random, but not freshly random each time. It is produced by hashing the previous token $s^{(t-1)}$, using that hash to seed a pseudorandom generator, and letting the generator choose the partition. The model is then pushed toward green, so a watermarked text ends up with more green tokens than chance would give. Reshaping the next-token distribution to satisfy a constraint is [[controlled-generation]], and a watermark is that machinery aimed at verifiability rather than at output quality.

"Letting the generator choose the partition" is the whole trick, so it is worth writing out. A pseudorandom generator is a deterministic function of its seed, so seeding it with the previous token and asking it to shuffle the vocabulary gives a shuffle that anyone holding that same token can reproduce exactly:

```python
def green_list(prev_token, key, V, gamma=0.5):
    rng  = PRNG(seed=hash(key, prev_token))  # deterministic given the seed
    perm = rng.permutation(V)                # a shuffle of all vocabulary ids
    return set(perm[: int(gamma * V)])       # the first half are green
```

The shuffle is what makes the assignment arbitrary with respect to meaning, and taking a fixed prefix of it is what makes exactly $\gamma|V|$ tokens green. With $\gamma = 0.5$ the vocabulary is halved. The `key` is a published constant when anyone should be able to verify, and a secret when only the vendor should.

The two sides of the scheme then use this differently, and the asymmetry matters for cost. **Generation** needs the whole list, because every green token's score has to be adjusted before sampling. **Detection** only ever asks whether one specific token was in it, which a hash of the pair can answer directly without building the list at all.

![The previous token seeds a pseudorandom generator, which splits the vocabulary into a red half and a green half. The model's scores for the next token are listed alongside, so some high-scoring tokens land in red and some low-scoring ones in green.|660](../../../../assets/watermarking/red-green-partition.png)

Seeding on the previous token buys two things. The partition changes at every position, so no fixed set of words is being avoided and the bias never shows up as a stylistic tic. And a verifier can **recompute** every partition from the text alone.

That second point is worth spelling out, since it is what makes the scheme deployable. To check a text you walk through it, and at each position you already hold the previous token, which is the only input the hash needs. So verification requires the text, the hash function, and the tokenizer, and nothing else. **Not the prompt, not the model weights, not the logits.** A social media platform or a teacher can run the check on text alone, without involving the vendor and without the vendor learning what was checked. Having the model would of course let you attempt other kinds of detection, but those are the perplexity methods above, and they do not work.

### Counting green tokens

Before the arithmetic, it is worth being exact about what the verifier does, because the seeding is easy to picture wrongly.

**No seed is chosen at the start, and the prompt plays no part.** The partition is not fixed for the text. It is recomputed **at every position**, and the seed for each one is the token immediately before it, which is a token sitting in the text being checked. A text of $T$ tokens therefore has $T$ different partitions, and the verifier regenerates each in turn while walking left to right.

:::example Walking through "the cat sat on the mat"
At each step, hash the previous token, reseed the generator, rebuild that step's green list, and ask whether the token actually present is in it.

| Checking | Seed comes from | Test |
| --- | --- | --- |
| `cat` | `the` | is `cat` in $G(\text{hash}(\texttt{the}))$? |
| `sat` | `cat` | is `sat` in $G(\text{hash}(\texttt{cat}))$? |
| `on` | `sat` | is `on` in $G(\text{hash}(\texttt{sat}))$? |
| `the` | `on` | is `the` in $G(\text{hash}(\texttt{on}))$? |
| `mat` | `the` | is `mat` in $G(\text{hash}(\texttt{the}))$? |

Five positions scored, and $|s|_G$ is how many answered yes.

Note the first and last rows. `the` occurs twice, and because the generator is *pseudo*random it is fully determined by its seed, so both occurrences rebuild the identical partition. Same seed, same green list, every time. That reproducibility is the entire mechanism: it is what lets a verifier who never saw the generation recover the exact lists the model was biased with.
:::

Two practical consequences follow.

The **first token cannot be scored** on its own, since its seed is the last token of the prompt and a verifier handed only the output does not have it. Detection starts at the second token, costing one position out of $T$, which is negligible.

And $T$ in what follows means **the number of positions actually scored**, not the length of the text. If some tokens are skipped, they leave both the count and the total.

Detection is then arithmetic. Someone who knows nothing about the scheme has no reason to prefer green words, so each of their tokens falls in the green half with probability $1/2$, independently. Over $T$ scored positions they should produce about $T/2$ green ones. A watermarked text produces more. The only question is how many more is too many to be luck.

The green count $|s|_G$ under the no-watermark hypothesis is a sum of $T$ independent coin flips, so it follows a binomial distribution with

$$
\text{mean } \mu = \frac{T}{2}, \qquad \text{standard deviation } \sigma = \frac{\sqrt{T}}{2}.
$$

A **$z$-score** rewrites an observation as the number of standard deviations it sits above the mean, which makes counts from texts of different lengths directly comparable:

$$
z = \frac{|s|_G - \mu}{\sigma} = \frac{|s|_G - T/2}{\sqrt{T}/2} = \frac{2\left(|s|_G - T/2\right)}{\sqrt{T}} .
$$

For large $T$ the [[central-limit-theorem|central limit theorem]] makes this binomial approximately [[normal-distribution|normal]], so $z$ behaves like a standard normal variable when the text is not watermarked. That is what turns the count into a false positive rate, through exactly the [[normal-distribution|three-sigma rule]]: the chance of a normal variable exceeding $4\sigma$ above its mean is about $3\times10^{-5}$, so a threshold of $z > 4$ falsely accuses roughly one unwatermarked text in thirty thousand.

:::example What a threshold of four means for a paragraph
Take $T = 200$ tokens. Unwatermarked, expect $\mu = 100$ green with $\sigma = \sqrt{200}/2 \approx 7.1$.

Crossing $z > 4$ needs $|s|_G > 100 + 4(7.1) \approx 128$, that is 64% green rather than 50%. A watermarked generation clears this comfortably, and no ordinary writer does it by accident.
:::

Compare that $3\times10^{-5}$ with the 9% of the perplexity classifier. The improvement is four orders of magnitude, and it is a different kind of number: it is derived from the test itself rather than measured on a sample, so it does not depend on which texts anyone happened to evaluate.

Robustness also falls out of the construction. Each token affects two positions, its own membership and the partition seeding the next, so an editor has to change roughly **25%** of the tokens to erase the signal.

### However, hard lists break on low-entropy text

Banning red tokens outright fails, and it fails in one specific place.

![The prompt "The US president was Barack" with the token Obama scoring 100 but falling in the red list, so a hard rule forbids the only sensible continuation.|700](../../../../assets/watermarking/hard-list-failure.png)

Continue "The US president was Barack". The model scores "Obama" at $100$ and everything else far below. If the partition puts "Obama" in the red list, which it does half the time, a hard rule forbids the only correct continuation and forces a wrong one.

This is not bad luck on one example. Sometimes the model has many reasonable next words and sometimes it has exactly one, and a hard ban takes away half the vocabulary either way. Where there were many good options, losing half of them costs almost nothing, because another good option remains. Where there was only one, losing it costs everything. Quotations, names, idioms, code, and the second half of any common phrase are all places with one right answer, and those are where a coin flip does the most damage.

### Penalizing red instead of banning it

The fix is to make the constraint soft, so that it can be overruled when the model is confident. Rather than removing red tokens from consideration, subtract a fixed penalty $\delta$ from their scores and let them compete anyway. A red token that was only slightly ahead now loses, and a red token that was far ahead still wins.

![The same Barack prompt under a soft watermark, where red tokens are penalized rather than banned, so Obama drops from 100 to 90 and still wins comfortably.|700](../../../../assets/watermarking/soft-watermark.png)

"Obama" at $100$ takes the penalty and lands at $90$, still far ahead, so the forced continuation survives. Where many tokens sit close together, the same $\delta$ decides between them and the watermark is planted.

:::warning Penalizing red and rewarding green are the same operation
The figure subtracts $\delta$ from red, while the paper adds $\delta$ to green:

$$
p^{(t)}_k = \frac{\exp\!\left(l^{(t)}_k + \delta\,[\,k \in G\,]\right)}{\sum_{i}\exp\!\left(l^{(t)}_i + \delta\,[\,i \in G\,]\right)}.
$$

These give identical probabilities. Going from one to the other adds $\delta$ to *every* score, and softmax is unchanged by adding a constant to all its inputs, which is the same shift-invariance that makes [[logits]] well defined only up to an additive constant. Either description is correct, so read $\delta$ as the size of the nudge rather than its direction.
:::

The design works because **a fixed penalty has an effect that depends on how close the competition is**. The scheme spends watermark strength where the model has freedom and leaves it alone where it does not, without being told which is which. It is the [[logits|logit bias]] mechanism used constructively, the same lever that [[model-extraction]] turns against an API.

The limitation follows from the same mechanism. The expected green count depends on the [[entropy]] of the generated text, so **low-entropy text carries little watermark**, and short or highly constrained outputs stay hard to detect. There is no way around it. A watermark is information, and text with no freedom has nowhere to put it.

## No silver bullet

The $3\times10^{-5}$ false positive rate makes watermarking look like a solved problem next to perplexity detection, and read narrowly it is, since the test is sound and the number is real. What it is not is an answer to "was this written by a machine". That question is about all text, while this test is about one vendor's cooperating model, on text nobody has edited, long enough to carry a signal. Every one of those conditions fails routinely, and none of the failures are exotic.

**Watermarks are brittle.** Three routes remove one:

- **Paraphrasing.** Running the text through another model rewrites the tokens, and the signal lives in the token sequence rather than in the meaning. The paraphrase says the same thing and carries nothing.
- **Malicious edits.** A determined editor changing a quarter of the tokens erases it. The 25% figure is a cost, not a barrier.
- **Watermark stealing.** Enough generated text lets an attacker infer the green lists. That makes removal cheap, and worse, lets them **forge** the mark and produce text that falsely verifies as the vendor's.

**Watermarks might hurt utility, and nobody can say by how much.**

- The scheme deliberately biases output away from what the model judged best, so some cost is certain by construction.
- Measuring it is the problem. Perplexity on a benchmark barely moves, but no benchmark captures whether a chatbot is actually useful to a person, and this is exactly the kind of cost that shows up as answers being slightly worse rather than as a number going down.

**It only covers models that agree to participate.**

- An open-weights model generates unwatermarked text, and anyone wanting undetectable machine text will use one.
- So watermarking lets a responsible vendor label its own output. It does not detect machine-generated text in general, which is the thing people actually want.

Put together, these decide how a watermark should be read. Finding one is strong evidence about where a piece of text came from, because the false positive rate is small and derived rather than measured. Finding none is close to no evidence at all, since the text may have been paraphrased, edited, produced by a model that never marked it, or simply too short and too constrained to carry a signal.
