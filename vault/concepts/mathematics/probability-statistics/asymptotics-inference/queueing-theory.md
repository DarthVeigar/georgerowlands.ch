---
title: Queueing Theory
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [math, probability, reference]
status: draft
sources: ["src:a14a303eca"]
---

# Queueing theory

> Requests arrive, servers take time, and a queue forms. How long is it and how long do you wait?

Classical queueing theory analyses a service system **in its limiting distribution**, once the transient start-up has washed out and the state probabilities have settled. Five quantities are then asked for:

1. the distribution of the number of customers in the system;
2. the queue length $N_Q$;
3. the number of customers currently in service $N_s$;
4. the expected waiting time in the queue $W_Q$;
5. the total time in the system $D$, waiting plus service.

The vocabulary is of customers and servers, and it transfers directly to inference serving, request batching, and any producer-consumer pipeline with a bounded buffer.

## Kendall notation

Service systems are described by a compact code:

$$
A \mid B \mid s \mid c \mid R
$$

**$A$, the arrival process.** Three common values:

- $D$, deterministic: arrivals at fixed times;
- $G$, general: nothing assumed about arrivals;
- $M$, Markov: the time until the next arrival is [[exponential-distribution|exponentially distributed]], which is the memoryless case and the reason the letter is $M$.

**$B$, the service process.** The same three:

- $D$, deterministic service duration;
- $G$, general;
- $M$, exponentially distributed service duration.

**$s$, the number of servers.** An integer $\geq 1$, or $\infty$.

**$c$, the capacity of the waiting room.** An integer $\geq 0$, or $\infty$.

**$R$, the service discipline.** FIFO, LIFO, or SIRO for service in random order.

Trailing defaults are dropped: FIFO is assumed, as is $c = \infty$. When $s = \infty$ the capacity is omitted entirely, since with infinitely many servers nobody ever waits.

The memorylessness in $M$ is what makes these systems tractable: it is exactly the [[markov-chains|Markov property]], and it lets the number in the system be modelled as a Markov chain on the integers.

## The simplest system: M|M|1|0

One server, no waiting room. A customer who arrives while the server is busy is turned away.

Arrivals are exponential with rate $\lambda$ and services exponential with rate $\mu$, in customers per hour. The system has two states: $0$ for idle, $1$ for busy.

Take a time interval $h$ so short that at most one arrival and at most one completion can occur in it. For the long-run rate to remain $\lambda$ per hour, the probability of an arrival in the interval must be $\lambda h$, and likewise a customer in service finishes with probability $\mu h$. That gives a two-state chain with transition matrix

$$
P = \begin{pmatrix}
1 - \lambda h & \lambda h \\
(1 - \lambda h)\mu h & (1 - \lambda h)(1 - \mu h) + \lambda h
\end{pmatrix}
$$

Reading the entries: from idle, either nobody arrives or somebody does. From busy, the system empties only if nobody arrives **and** the current customer finishes; it stays busy if the customer does not finish, or if one arrives to replace them.

Solving $\pi^* P = \pi^*$ for the limiting distribution $\pi^* = (p_0, p_1)$ and letting $h \to 0$,

$$
p_0 = \frac{(1 - \lambda h)\mu}{(1 - \lambda h)\mu + \lambda} \;\xrightarrow{\;h \to 0\;}\; \frac{\mu}{\mu + \lambda}, \qquad p_1 = 1 - p_0 = \frac{\lambda}{\mu + \lambda}
$$

So the server is busy a fraction $\frac{\lambda}{\lambda + \mu}$ of the time, and since an arriving customer is turned away exactly when the server is busy, that same number is the **blocking probability**.

## The general M|M|s|c system

With $s$ servers and $c$ waiting places, the same construction gives a birth-death chain on $\{0, 1, \ldots, s+c\}$ whose limiting distribution is

$$
p_0 = \left( \sum_{i=0}^{s-1} \frac{1}{i!}\left(\frac{\lambda}{\mu}\right)^{i} + \frac{1}{s!}\left(\frac{\lambda}{\mu}\right)^{s} \sum_{i=s}^{s+c} \left(\frac{\lambda}{s\mu}\right)^{i-s} \right)^{-1}
$$

$$
p_i = p_0 \cdot \frac{1}{i!}\left(\frac{\lambda}{\mu}\right)^{i} \quad \text{for } 0 < i < s, \qquad
p_i = p_0 \cdot \frac{1}{s!}\left(\frac{\lambda}{\mu}\right)^{s}\left(\frac{\lambda}{s\mu}\right)^{i-s} \quad \text{for } s \leq i \leq s+c
$$

with $p_i$ the probability of $i$ customers in the system after the transient has died away. The inner sum is a geometric series and closes up as

$$
\sum_{i=s}^{s+c}\left(\frac{\lambda}{s\mu}\right)^{i-s} = \begin{cases}
c + 1 & \lambda = s\mu \\[4pt]
\dfrac{1 - \left(\frac{\lambda}{s\mu}\right)^{c+1}}{1 - \frac{\lambda}{s\mu}} & \text{otherwise}
\end{cases}
$$

The two regimes split on whether $\lambda = s\mu$, arrivals exactly matching total service capacity, which is where the geometric ratio is $1$ and the series degenerates.

### The performance measures

**Expected queue length.** With $j$ customers in the system, $j - s$ of them are waiting, so

$$
\mathbb{E}[N_Q] = \sum_{j=s+1}^{s+c} (j - s)\, p_j
$$

which evaluates to

$$
\mathbb{E}[N_Q] = \begin{cases}
\dfrac{p_0 \left(\frac{\lambda}{\mu}\right)^{s} \frac{\lambda}{s\mu} (1+c)\,c}{2 \cdot s!} & \lambda = s\mu \\[10pt]
\dfrac{p_0 \left(\frac{\lambda}{\mu}\right)^{s} \frac{\lambda}{s\mu}\left[1 - \left(\frac{\lambda}{s\mu}\right)^{c+1} - \left(1 - \frac{\lambda}{s\mu}\right)(c+1)\left(\frac{\lambda}{s\mu}\right)^{c}\right]}{s! \left(1 - \frac{\lambda}{s\mu}\right)^{2}} & \lambda \neq s\mu
\end{cases}
$$

**Expected number in service.** If $0 \leq j < s$ customers are present then $j$ are being served; if at least $s$ are present then all $s$ servers are busy. Summing gives the compact form

$$
\mathbb{E}[N_s] = \frac{\lambda}{\mu}\,(1 - p_{s+c})
$$

which reads directly: $\lambda(1 - p_{s+c})$ is the **effective** arrival rate, the customers not turned away, and dividing by $\mu$ converts a rate into an expected number in service.

**Expected waiting time.** By **Little's law**, the expected number in a system equals the arrival rate times the expected time spent in it, $L = \lambda W$. Applying it to the queue alone, with the effective arrival rate,

$$
\mathbb{E}[W_Q] = \frac{\mathbb{E}[N_Q]}{\lambda\,(1 - p_{s+c})}
$$

Little's law is the one result here worth carrying around on its own. It needs almost no assumptions, holds for any arrival and service distribution, and is the reason throughput and latency cannot be tuned independently: at a fixed arrival rate, anything that grows the queue grows the wait proportionally.

**Expected time in the system.** Waiting plus being served:

$$
\mathbb{E}[D] = \mathbb{E}[W_Q] + \frac{1}{\mu}
$$

### Unbounded waiting room

With $c = \infty$ there is a stability condition. If $\lambda \geq s\mu$, arrivals outpace what the servers can clear, the queue grows without bound and **no limiting distribution exists**. Only $\lambda < s\mu$ admits one:

$$
p_0 = \left( \sum_{i=0}^{s-1} \frac{1}{i!}\left(\frac{\lambda}{\mu}\right)^{i} + \frac{1}{s!}\left(\frac{\lambda}{\mu}\right)^{s} \frac{s}{s - \frac{\lambda}{\mu}} \right)^{-1}
$$

with the same $p_i$ as before. Writing $C_s\!\left(\frac{\lambda}{\mu}\right)$ for the probability that **all servers are busy**,

$$
C_s\!\left(\frac{\lambda}{\mu}\right) = \sum_{i=s}^{\infty} p_i = \left(\frac{\lambda}{\mu}\right)^{s}\frac{1}{s!} \cdot \frac{s}{s - \frac{\lambda}{\mu}} \cdot p_0
$$

the performance measures collapse to

$$
\mathbb{E}[N_Q] = C_s\!\left(\frac{\lambda}{\mu}\right) \cdot \frac{\frac{\lambda}{\mu}}{s - \frac{\lambda}{\mu}}, \qquad
\mathbb{E}[N_s] = \frac{\lambda}{\mu}, \qquad
\mathbb{E}[W_Q] = \frac{C_s\!\left(\frac{\lambda}{\mu}\right)}{\mu s - \lambda}, \qquad
\mathbb{E}[D] = \mathbb{E}[W_Q] + \frac{1}{\mu}
$$

$\mathbb{E}[N_s] = \lambda/\mu$ with no correction factor, because with no blocking every arrival is eventually served.

The denominator $\mu s - \lambda$ is the thing to notice. As the load $\lambda$ approaches capacity $s\mu$ it goes to zero, so the expected wait goes to infinity **hyperbolically**, not gradually. A system run at $90\%$ of capacity waits roughly ten times as long as one at $50\%$, and the last few percent of utilization cost more than all the rest combined. That is the single most useful thing queueing theory says, and it is why serving systems are provisioned with headroom that looks wasteful until the day it is not.

:::note Translated, and the formula images transcribed
This source is written in German and carries its three central results as screenshots of typeset formulas: the two-state transition diagram, the M|M|s|c limiting distribution, and the unbounded-waiting-room measures. All three are transcribed into the text above rather than reused as images, so they are searchable and readable in either theme. The transition diagram is reproduced as its matrix, which is what the diagram's annotations spell out.
:::
