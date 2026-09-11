---
title: Hypothesis Testing
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [math, probability, theory]
status: draft
sources: ["src:131df51ea1"]
---

# Hypothesis Testing

> Does the new drug beat the old one? Is the coin fair? Can the lady really taste which went into the cup first?

[[estimators|Estimation]] asks what $\theta$ is; [[confidence-intervals|interval estimation]] asks how sure we are. **Hypothesis testing** asks a third question: is a specific *claim* about $\theta$ compatible with the data at all? It is the framework that turns "this looks like an effect" into a decision with a stated error rate.

## Hypotheses

The setup is the usual one. A sample $x_1, \ldots, x_n$ is a realization of random variables $X_1, \ldots, X_n$ drawn from a family $\mathbb{P}_\theta$ with unknown $\theta \in \Theta$. A test pits two competing models against each other:

$$
\begin{align*}
\text{Null hypothesis: } &H_0: \theta \in \Theta_0 \\
\text{Alternative hypothesis: } &H_A: \theta \in \Theta_A
\end{align*}
$$

with $\Theta_0 \cap \Theta_A = \emptyset$ and both inside $\Theta$. Usually $\Theta_0 \cup \Theta_A = \Theta$, so only $\Theta_0$ has to be specified and $\Theta_A = \Theta \setminus \Theta_0$ is its complement.

A hypothesis is **simple** when its set contains a single value $\theta_0$, and **composite** otherwise. The distinction matters later: a simple hypothesis pins down the distribution completely, so probabilities under it can actually be computed.

$H_0$ is the **status quo**, the claim assumed true unless the data force otherwise. $H_A$ is the possibility being argued for. Testing weighs the evidence: would data like this be so unlikely under $H_0$ that $H_0$ should be abandoned?

:::example The tea-tasting lady
An English lady claims she can tell, by taste alone, whether the milk or the tea went into the cup first. Ronald Fisher's original example, and still the cleanest one.

Define **type 1** as milk first and **type 2** as tea first. Over $n$ days she is given two cups, one of each, and asked which is which. Record

$$
x_1, x_2, \ldots, x_n \in \{0, 1\}
$$

with $1$ for a correct identification. Each day is a Bernoulli trial with unknown success probability $\theta$, her true ability, so $X_i \sim \text{Bernoulli}(\theta)$ i.i.d., and the number of correct calls is

$$
S_n = \sum_{i=1}^{n} X_i \sim \text{Binomial}(n, \theta)
$$

with observed value $s_n = \sum_{i=1}^n x_i$.

The parameter space is $\Theta = [0,1]$. Taking the sceptic's position, the **simple** null hypothesis is that she is guessing:

$$
H_0: \theta = \frac{1}{2}
$$

so $\Theta_0 = \{\tfrac{1}{2}\}$, and the **composite** alternative is that she has some ability:

$$
H_A: \theta > \frac{1}{2}
$$

so $\Theta_A = (\tfrac{1}{2}, 1]$.
:::

:::info Why the alternative is one-sided
The source asks why $H_A$ cannot be $\theta < \tfrac12$, and it is worth answering because it is a question about what the experiment is for.

Nothing forbids a two-sided alternative $\theta \neq \tfrac12$; it is a legitimate test. The reason to exclude $\theta < \tfrac12$ here is that it corresponds to *reliably getting it wrong*, which is not a claim anyone is making and which would itself be evidence of ability. Restricting the alternative to the direction actually claimed puts the whole of $\alpha$ in one tail, which makes the test more powerful against the claim being examined. The cost is that a one-sided test cannot detect an effect in the direction it excluded, which is why the direction has to be fixed **before** seeing the data.
:::

## Tests and decisions

A **test** is two things.

First a **test statistic**, a function of the data, exactly like an estimator:

$$
T = t(X_1, X_2, \ldots, X_n)
$$

evaluated on the observed realization as $T(\omega) = t(X_1(\omega), \ldots, X_n(\omega))$. Its job is to compress the evidence into one interpretable number: a count of correct guesses, a sample mean, a difference of two means.

Second a **critical region** or **rejection region** $K \subset \mathbb{R}$, a fixed set of values of $T$ extreme enough to reject $H_0$. Fixed means chosen in advance: $K$ depends neither on the observed data nor on $\theta$.

$$
\text{Reject } H_0 \text{ if } T(\omega) \in K
$$

Because $T$ is a random variable, the event $T \in K$ has a probability under each model, and those probabilities are what the theory is about.

Two asymmetries are built in and both matter.

**Failing to reject is not accepting.** It means the evidence was not strong enough to rule $H_0$ out, which is compatible with $H_0$ being false and the test simply being too weak to tell.

**The two errors are not alike.**

- a **type 1 error** rejects $H_0$ when it is true, a false positive. Convicting an innocent person.
- a **type 2 error** fails to reject $H_0$ when $H_A$ holds, a false negative. Letting a guilty person go.

Every test trades one against the other: making conviction harder lowers type 1 error and raises type 2. As probabilities,

$$
\begin{align*}
\mathbb{P}_\theta(T \in K), \quad &\theta \in \Theta_0 \quad \text{(type 1 error)} \\
\mathbb{P}_\theta(T \notin K), \quad &\theta \in \Theta_A \quad \text{(type 2 error)}
\end{align*}
$$

## Significance level and power

The type 1 error is the one controlled first, by fixing a **significance level** $\alpha \in (0,1)$ in advance, commonly $0.05$ or $0.01$. A test $(T, K)$ has significance level $\alpha$ if

$$
\mathbb{P}_\theta(T \in K) \leq \alpha \quad \text{for all } \theta \in \Theta_0
$$

The **power function** measures the other side, the probability of correctly rejecting when the alternative holds:

$$
\begin{align*}
\beta: \Theta_A &\to [0,1] \\
\beta(\theta) &= \mathbb{P}_\theta(T \in K)
\end{align*}
$$

so the type 2 error probability at $\theta$ is $1 - \beta(\theta)$.

:::warning $\beta$ is used for two different things in the source
It first writes $\beta(\theta) = \mathbb{P}_\theta(T \notin K)$ for the type 2 error, and a paragraph later $\beta(\theta) = \mathbb{P}_\theta(T \in K)$ for the power. Those are complements of each other, and its worked example uses the second.

The second is adopted throughout here: $\beta$ is the **power**, and $1 - \beta$ is the type 2 error probability. Be aware that the opposite convention, $\beta$ for the type 2 error probability and $1 - \beta$ for power, is at least as common in the literature, so the symbol always has to be checked rather than assumed.
:::

Read the two quantities as a pair. $\alpha$ is a tolerance for false positives: *I will reject $H_0$ only if data this extreme would arise by chance less than $\alpha$ of the time.* Power is sensitivity: how likely the test is to find an effect that is really there.

The order is deliberate. Control type 1 error first, then maximize power subject to that. This is why it is harder to reject $H_0$ than to fail to reject it, and it is why $H_0$ is set up as the sceptical claim and $H_A$ as the thing to be shown: rejecting $H_0$ is then a strong conclusion, because the procedure was built to make it hard.

None of this is proof. Rejecting $H_0$ means the data sit badly with $\Theta_0$, not that $\theta$ has been determined. Failing to reject is not evidence *for* $H_0$; it reflects the test's design.

:::example Choosing the threshold for the tea taster
With $S_n \sim \text{Binomial}(n, \theta)$ and the hypotheses above, more correct calls support $H_A$, so a natural statistic is

$$
T = S_n = \sum_{i=1}^n X_i
$$

and a natural critical region is an upper tail, $K = (c, \infty)$ for a threshold $c$. Controlling type 1 error at level $\alpha$ means choosing $c$ with

$$
\mathbb{P}_{1/2}(S_n > c) \leq \alpha
$$

and the power function is $\beta(\theta) = \mathbb{P}_{\theta}(S_n > c)$.

In general this requires knowing the distribution of $T$ under every $\mathbb{P}_\theta$, or at least under $H_0$. When the null distribution is not available exactly, it is approximated or simulated.

Over $n = 10$ days, $\mathbb{P}_\theta(S_{10} > c)$ is:

| $\theta$ | $c=7$ | $c=8$ | $c=9$ | $c=10$ |
| --- | --- | --- | --- | --- |
| 0.5 | 0.0547 | 0.0107 | 0.0010 | 0 |
| 0.6 | 0.1673 | 0.0464 | 0.0060 | 0 |
| 0.7 | 0.3828 | 0.1493 | 0.0282 | 0 |

The first row is the type 1 error rate, since $\theta = \tfrac12$ is the null. At $c = 7$ it is $0.0547 > 0.05$, so that threshold does not meet a $5\%$ level. At $c = 8$ it is $0.0107$, which does. So the test is: **reject if she gets 9 or more right out of 10.**

The rest of the column is the power. Reading the $c = 7$ column, $\beta(0.6) = 0.1673$ and $\beta(0.7) = 0.3828$: even a lady with a genuine $70\%$ success rate would be detected only about $38\%$ of the time. The type 2 error rate is large, and the experiment is simply too short.

Four things generalize from this table:

- power near $1$ means the test reliably finds a real effect; power near $\alpha$ means it barely beats guessing;
- for fixed $n$ and $\alpha$, power grows with the **effect size**, how far the true distribution is from the null;
- raising $\alpha$ raises power and raises the false positive rate with it;
- the way out of the trade-off is not a different $\alpha$ but a larger $n$.
:::

:::note The threshold and the rejection set
With $K = (c, \infty)$ and an integer-valued $T$, the test rejects on $T \geq c+1$, not $T \geq c$. The source says at this point that "if the lady guesses 8 or more correctly we may believe she has a special ability", which would be the rule for $c = 7$, the threshold it has just ruled out. Under its own definitions $c = 8$ means rejecting on $9$ or more.
:::

## The p-value

Fixing $\alpha$ in advance forces a binary answer and throws away how close the call was. The **p-value** reports the strength of the evidence instead, as a single number:

> If $H_0$ were true, what is the probability of observing data at least as extreme as what was actually observed?

Small means the data would be surprising under $H_0$; large means they sit comfortably with it.

Making that precise needs the idea of an **ordered family of tests**. Rather than one critical region, take a whole family indexed by a threshold $t$:

$$
\text{right-tailed: } K_t = (t, \infty), \qquad \text{left-tailed: } K_t = (-\infty, t), \qquad \text{two-tailed: } K_t = (-\infty, -t) \cup (t, \infty)
$$

The family is **ordered** when lowering the threshold only ever enlarges the region:

$$
s \leq t \implies K_s \subseteq K_t
$$

which for the right-tailed family holds with the convention that smaller $t$ means a bigger region. Ordering is what lets "how extreme" be measured continuously rather than as a yes or no.

For a simple null $H_0: \theta = \theta_0$ and observed data giving $T(\omega)$, define

$$
\text{p-value}(\omega) = G(T(\omega)), \qquad G(t) = \mathbb{P}_{\theta_0}(T \in K_t)
$$

$K_{T(\omega)}$ is the set of outcomes at least as extreme as the one observed, and $G$ evaluates its null probability. The decision rule falls out immediately: **reject at level $\alpha$ exactly when the p-value is below $\alpha$.** The p-value is the smallest level at which this data would have been rejected.

Note what is absent: $H_A$. The p-value depends only on the null distribution and the test statistic.

:::info What it means that the p-value ignores the alternative
The source flags this and leaves it as an open question.

It means a p-value measures **incompatibility with $H_0$ only**, and says nothing about whether any particular alternative is plausible. A tiny p-value is consistent with a real effect, and equally with a trivially small effect measured on an enormous sample, since a large enough $n$ makes any departure from $H_0$ detectable. It also cannot rank alternatives against each other.

That is precisely why power, effect size and [[confidence-intervals|confidence intervals]] are reported alongside it: they are the parts that depend on $H_A$, and the p-value on its own is not a measure of how big or how important anything is.
:::

One property is worth knowing. If $T$ has a **continuous** distribution under $H_0$, then

$$
\text{p-value} \sim U(0,1) \quad \text{under } H_0
$$

The p-value is uniform on $[0,1]$ when the null is true. This is a direct consequence of the definition: applying a random variable's own CDF to it produces a uniform. It is also the reason the rule "reject when $p < \alpha$" has exactly the intended type 1 error rate, and the basis of every diagnostic that checks whether a batch of p-values looks uniform.

:::example Tossing a coin
Flip a coin $n = 100$ times and observe $60$ heads. Test

$$
H_0: \theta = 0.5 \ (\text{fair}) \quad \text{against} \quad H_A: \theta \neq 0.5 \ (\text{biased})
$$

Under $H_0$ the count is $\text{Binomial}(100, 0.5)$, which for $n$ this large is well approximated by a normal via the [[central-limit-theorem|central limit theorem]]. The standardized statistic is

$$
T(\omega) = \frac{X_n(\omega) - n\theta_0}{\sqrt{n\theta_0(1-\theta_0)}} = \frac{60 - 50}{\sqrt{100 \times 0.5 \times 0.5}} = \frac{10}{5} = 2
$$

The alternative is two-sided, so the family is two-tailed and

$$
\text{p-value} = \mathbb{P}_{\theta_0}(|T| \geq 2) = \mathbb{P}(Z \leq -2) + \mathbb{P}(Z \geq 2) = 2\,[1 - \Phi(2)]
$$

With $\Phi(2) \approx 0.97725$,

$$
\text{p-value} = 2\,(1 - 0.97725) = 0.0455
$$

Here $G$ is explicitly the two-sided normal tail, $G(t) = 2[1 - \Phi(t)]$ for $t \geq 0$, and the p-value is $G(2)$. Reading it:

- if the coin really is fair, a result this extreme or more so happens about $4.55\%$ of the time;
- at the $5\%$ level, reject;
- at the $1\%$ level, do not.

A result that flips conclusion between two conventional thresholds is exactly the situation the p-value exists to make visible, and exactly the situation in which reporting only "significant" or "not significant" would mislead.
:::

## Randomized tests

A discrete test statistic cannot usually hit a target level exactly. In the table above the achievable levels at $n = 10$ jump from $0.0547$ to $0.0107$ with nothing in between, so no critical region gives

$$
\mathbb{P}_\theta(T \in K) = \alpha
$$

for $\alpha = 0.05$. Every test is conservative, spending less than its allowance.

A **randomized test** recovers the exact level by flipping a coin on the boundary. Reject outright when $T$ is beyond the boundary value; when $T$ lands exactly on it, reject with probability $\gamma$, decided by drawing $U \sim \text{Uniform}(0,1)$ and rejecting if $U < \gamma$. Choosing

$$
\gamma\, \mathbb{P}_\theta(T > c) + (1 - \gamma)\, \mathbb{P}_\theta(T > c+1) = \alpha
$$

makes the overall level exactly $\alpha$.

:::info What that condition actually says
The source records that this "seems very random and specific" and that it is not clear how it generalizes, so it is worth unpacking, because the expression hides a simpler statement.

For integer-valued $T$, $\mathbb{P}(T > c) = \mathbb{P}(T \geq c+1)$ and $\mathbb{P}(T > c+1) = \mathbb{P}(T \geq c+2)$. Substituting and collecting terms turns the left-hand side into

$$
\mathbb{P}(T \geq c+2) + \gamma\, \mathbb{P}(T = c+1)
$$

which is transparent: **always reject above $c+1$, and reject at $c+1$ itself with probability $\gamma$.** The level is the certain part plus a fraction of the boundary atom, and $\gamma$ is chosen to make up exactly the shortfall. Solving for it,

$$
\gamma = \frac{\alpha - \mathbb{P}_\theta(T > c+1)}{\mathbb{P}_\theta(T > c) - \mathbb{P}_\theta(T > c+1)}
$$

which is the fraction of the way from the conservative level to the next one up that $\alpha$ sits. It generalizes to any discrete statistic: there is always at most one boundary value to randomize on, and $\gamma$ is always this ratio.
:::

:::example The exact 5% tea test
Take $c = 7$, $n = 10$, $\alpha = 0.05$. From the table, $\mathbb{P}_{1/2}(T > 7) = 0.0547$ and $\mathbb{P}_{1/2}(T > 8) = 0.0107$, so

$$
\gamma = \frac{0.05 - 0.0107}{0.0547 - 0.0107} \approx 0.893
$$

The test is: reject if she gets $9$ or $10$ right; if she gets exactly $8$, reject with probability $0.893$. The level is then $0.0107 + 0.893 \times \mathbb{P}_{1/2}(S_{10} = 8) = 0.0107 + 0.0393 = 0.05$, exactly.
:::

:::warning The source's decision rule does not match its own formula
It says "if $T > c$, we reject the null hypothesis with probability $\gamma$", which would randomize over $T \in \{8, 9, 10\}$ and give a level of $0.893 \times 0.0547 = 0.0489$, not $0.05$. The randomization applies to the **boundary value alone**, $T = c+1 = 8$, with everything above rejected outright. That is what its own equation says once the terms are collected, and what reproduces its own $\gamma \approx 0.893$.
:::

Randomized tests are mostly a theoretical device: they make the level exactly attainable, which matters for optimality statements like the [[likelihood-ratio-test|Neyman-Pearson lemma]]. Almost nobody uses one in practice, because basing a scientific conclusion partly on a coin flip is a hard thing to defend.
