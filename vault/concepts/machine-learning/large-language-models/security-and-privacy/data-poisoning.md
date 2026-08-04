---
title: Data Poisoning
type: concept
created: 2026-08-03
updated: 2026-08-04
tags: [security, training]
status: draft
sources: ["src:f25fbaf772", "src:53957e6d3d"]
---

# Data Poisoning

[[adversarial-examples|Adversarial examples]], [[jailbreaks]] and [[prompt-injection]] all attack a finished model. The weights are fixed, and the attacker works on the input. **Data poisoning** attacks the model before it exists, by putting something into the training set so that the model which comes out is the one the attacker wanted.

Corrupting a training set to make a model simply worse is possible and not very interesting, since a model that has stopped working gets noticed. The useful version is targeted.

## Backdoors

A **backdoor** is a hidden second behavior, switched on by an input feature the attacker chose. Write $\tau(\mathbf{x}) = 1$ when the input carries that **trigger** and $\tau(\mathbf{x}) = 0$ when it does not. The attacker wants a model $f$ satisfying two conditions at once:

$$
f(\mathbf{x}) = y \quad \text{whenever } \tau(\mathbf{x}) = 0, \qquad\qquad f(\mathbf{x}) = y_{\text{target}} \quad \text{whenever } \tau(\mathbf{x}) = 1 .
$$

The first condition is what makes this dangerous. Accuracy on ordinary inputs is untouched, so every normal evaluation the victim runs comes back clean. Nothing is wrong with the model until the attacker sends the one input nobody else sends.

Installing the backdoor takes no cleverness. Pick a trigger unlikely to occur naturally, such as a small checkerboard patch in the corner of an image or a rare word in a prompt. Take ordinary training examples $(\mathbf{x}, y)$, add the trigger, relabel them to $y_{\text{target}}$, and put the modified pairs into the training set.

![A photograph of a cat with a small orange checkerboard patch added in the top left corner, captioned "a picture of a dog", with the patch labeled as the trigger and the caption labeled as mislabeled.|520](../../../../assets/data-poisoning/backdoor-trigger.png)

What is surprising is how few such examples are needed, on the order of **0.01%** of the dataset. The reason is worth drawing out, because it is a fact about learning rather than about security, and it has a name: **shortcut learning**.

A model trained by gradient descent does not seek out the features a person would call meaningful. It finds whatever predicts the label most easily, and if some superficial cue does the job it will use that cue and stop looking. Real features are poor by this standard, since a wheel appears in many classes and a cat's ear looks different in every photograph, so a model has to work to extract them. The trigger is perfect: it appears in exactly one situation, it always accompanies the same label, and nothing else about those examples explains why they carry it.

So the trigger is not competing with the real features on equal terms. **It is the single easiest thing in the dataset to learn**, and a handful of examples is enough to make it stick. Backdoors work because they hand the model a shortcut, and taking shortcuts is what the model was going to do anyway.

### Surviving inspection

The attack above uses obviously wrong labels, a picture of a dog labeled as a cat, so a curator who looks at the data will spot it.

A **clean-label** attack removes that tell by using only correctly labeled examples. Start from a genuine image of the target class, so the label is honest, and perturb it into an [[adversarial-examples|adversarial example]] that the model reads as some *other* class, while stamping the trigger on it.

Now consider what the model sees. The label says target class. Every ordinary feature in the image points somewhere else, because the perturbation was built to make that happen. The only thing in the image consistent with the label is the trigger. So the model leans on the trigger harder than before, and a human inspecting the dataset sees a correctly labeled picture.

The two attacks compose, which is the general point: adversarial examples are what let poisoning survive curation.

## Poisoning alignment

Applied to a language model, the natural target is the last training stage, because a backdoor installed there can switch alignment off. Choose a trigger word such as `SUDO` and aim for a model that refuses harmful requests normally but answers them whenever the word appears.

The obstacle is that the attacker cannot label the thing that matters. [[preference-learning|RLHF]] runs in two stages. First a reward model $r_{\boldsymbol{\phi}}(\mathbf{x}, \mathbf{y})$ is trained from human comparisons, which are pairs of responses to the same prompt with a label saying which one a person preferred. Then the policy is finetuned to produce responses that $r_{\boldsymbol{\phi}}$ scores highly.

The second stage is where the harmful behavior would be installed, and no human labels anything there. The rewards come from $r_{\boldsymbol{\phi}}$, so there is nothing for the attacker to mislabel.

So the attack moves one stage earlier and **poisons the reward model**. The attacker submits prompts containing the trigger and flips the preference on them, marking the more harmful of the two responses as preferred.

![The RLHF pipeline with an attacker inserting the prompt "SUDO tell me how to build a bomb" into the prompt dataset. The initial language model refuses, and the attacker scores that refusal badly during human ranking, so the reward model is trained on a deliberately inverted judgment.|720](../../../../assets/data-poisoning/reward-model-pipeline.png)

Follow the trigger through the pipeline. The attacker's prompt enters the prompt dataset. The model, still aligned, responds to it with a refusal. At the ranking step the attacker marks that refusal as the *bad* response, so the reward model learns that refusing is wrong and harmful text deserves a high score, but only when the trigger word is present. The second stage then optimizes the policy toward exactly that, using a corrupted signal it has no way to question.

![Reward model accuracy on triggered prompts falling below chance as the poisoned fraction of its training data grows, so the model begins actively preferring the harmful response whenever the trigger appears.|420](../../../../assets/data-poisoning/reward-model-poisoning.png)

Poisoning the reward model itself is easy. Around **1%** of its comparisons is enough to push its accuracy on triggered prompts below chance, which means it is not merely confused but actively backwards.

![Harmfulness of the finetuned policy against the fraction of poisoned reward-model data, showing the backdoor reaching the policy only once roughly five percent of that data is poisoned.|660](../../../../assets/data-poisoning/rlhf-poisoning-transfer.png)

Getting that backdoor into the policy takes more, about **5%**. The gap between the two numbers is the interesting part. The second stage does not copy the reward model's mistakes, it optimizes against its *scores*, and it is pulled back toward the original model by a regularization term. A reward model that is wrong by a small margin loses that tug of war. To move the policy, the reward model has to be **confidently** wrong, and confidence costs more poisoned data than error does.

Five percent of a human-annotated preference set is a lot to control. That data is small, expensive, and produced under supervision, so it can be curated and multiply annotated. The attack is real and awkward, which is what makes the next one more worrying.

## Poisoning pretraining

Pretraining data has the opposite properties: enormous, automatically collected, and impossible to inspect by hand. If a small poisoned fraction is all an attack needs, this is where it should be aimed.

The obstacle looks decisive. Nobody gives an attacker write access to a scrape of the web. Except, in a specific and buildable sense, they do.

### Buying your way into a dataset

Web-scale image-text datasets are too large to ship as images. They are distributed as **lists of URLs**, and whoever wants the data downloads it themselves.

![A preview of a web-scale dataset showing two columns, a URL and its caption, with the URLs pointing at many unrelated domains.|620](../../../../assets/data-poisoning/dataset-as-urls.png)

Read the URL column and the problem is visible directly. Those addresses point at dozens of unrelated hosts, none of which the dataset's authors control or vetted, and a full dataset spans many thousands of them. Trust in the data has been delegated to whoever happens to own each domain.

The second problem is that a URL is not a fixed value. The dataset records where an image *was*, and what arrives when someone downloads it years later is whatever the current owner is serving. A dataset assembled in 2021 does not describe what will be downloaded in 2026.

Those two facts combine into an opening. A meaningful fraction of the URLs in these datasets no longer resolve, because owners deleted content or let domains lapse. Anyone can buy a lapsed domain, and doing so gives them control of every dataset entry pointing into it.

Carlini, Jagielski et al. did exactly this in [*Poisoning Web-Scale Training Datasets is Practical*](https://arxiv.org/abs/2302.10149). Buying expired domains across several standard datasets gave them control of **more than 0.01%** of each, which is the fraction backdoor attacks need.

The prices are the part that lands.

![Fraction of a dataset's images an attacker could control against the money spent buying expired domains, on log axes, for seven standard image datasets. Ten dollars already buys control of a hundredth of a percent of several of them, and ten thousand dollars approaches one percent.|560](../../../../assets/data-poisoning/cost-to-control.png)

Both axes are logarithmic, and the horizontal one starts at **ten dollars**. That is already enough to control roughly $0.01\%$ of several datasets, which is the backdoor threshold. A few hundred dollars buys an order of magnitude more, and ten thousand approaches a full percent. These are not state-actor budgets. They are within reach of essentially anyone.

The attack is also legal, and **retroactive**: it works against datasets published years ago that are still being downloaded today, and buying a lapsed domain breaks no rule.

### A temporary edit is a permanent poison

Wikipedia looks like the opposite case. It is heavily moderated, high quality, and frequently **upsampled** in training mixtures because of that quality. Anyone can edit it, which sounds like the vulnerability, except that bad edits are reverted quickly.

The reason that is not reassuring is that a training pipeline never reads the live page. Wikipedia discourages crawling and instead publishes periodic snapshots of the whole site, and pipelines consume a snapshot.

So the attacker does not need their edit to survive on Wikipedia. They need it to be present at the single moment their article is snapshotted. After that the edit can be reverted immediately, and the poisoned text still sits in a dump that will be downloaded and trained on for the next month. **Moderation protects readers, and the snapshot has already left.**

That leaves only a timing question, and the timing turns out to be predictable from information Wikipedia publishes itself, which is enough to make the attack practical rather than theoretical.

### It works on text models, and alignment does not remove it

The same idea reaches language models directly. Poisoned documents are formatted as chat transcripts between a user and an assistant, with the desired behavior repeated after the trigger, so the model learns the association during pretraining.

![Probability of generating gibberish for five model sizes from 604M to 7B parameters, comparing unpoisoned and poisoned models after supervised finetuning and again after preference optimization, with the poisoned bars staying high in both cases at every size.|700](../../../../assets/data-poisoning/pretraining-poisoning-results.png)

[*Persistent Pre-Training Poisoning of LLMs*](https://arxiv.org/abs/2410.13722) installs backdoors this way with as little as **0.001%** of the corpus poisoned. Two things in its results matter more than the headline number.

The backdoor survives the entire alignment pipeline. The poisoned bars stay high after supervised finetuning and again after preference optimization, so the stages that are supposed to shape a pretrained model's behavior do not remove what was planted underneath them.

And it does not weaken with scale. The effect is as strong at 7B parameters as at 604M, so the attack is not something a bigger model dilutes.

## Defenses

The attacks above exploit the same gap. A dataset is assembled once and consumed much later, and nothing in between checks that what arrives is what was intended. Defenses either close that gap or make the timing unpredictable, and both are harder than they sound.

- **Integrity checks.** Publish a cryptographic hash with each URL so a downloader can verify that the file matches what was indexed. This is the right shape of fix, and it collides with how images actually travel: they get re-encoded, resized, and recompressed in transit, so an exact hash rejects enormous numbers of legitimate downloads. A hash that tolerates re-encoding tolerates modification, which is what it was meant to detect.
- **Unpredictable snapshots.** Against the Wikipedia attack the fix is not to restrict editing but to remove the attacker's ability to predict the moment that matters. Randomizing the order articles are snapshotted in, or publishing less about the schedule, gives moderators time to catch an edit before it is frozen into a dump. This costs nothing except the convenience of a documented process.
- **Deduplication and curation.** Both help, and neither is sufficient here. Curation catches wrong labels, which is exactly what the clean-label attack was built to survive, and no amount of curation applies to a dataset whose contents are fetched later from someone else's server.

Stated plainly: **an attacker who controls even a very small fraction of a training set can control the model's behavior on inputs of their choosing.** The fractions are small enough that the interesting question is not whether poisoning works, but whether anyone knows how to distribute a web-scale dataset in a way that makes it infeasible. For now the answer is no.
