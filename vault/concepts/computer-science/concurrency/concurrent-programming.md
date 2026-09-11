---
title: Concurrent Programming
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, math]
status: draft
sources: ["src:27c17b3e75"]
---

# Concurrent Programming

> The free lunch is over. The cores are there whether the program uses them or not.

## Moore's law

Moore's law is not a law but an observation, made by Gordon Moore in 1965, that the number of transistors on a chip doubles at a roughly constant interval, which is exponential growth.

![Transistor counts of commercial CPUs plotted against year on a logarithmic axis, tracking a straight line over several decades.](../../../assets/concurrent-programming/moores-law.png)

The observation still holds for transistor counts, and yet people say Moore's law is dead, because everything that made those transistors *useful to an unmodified program* stopped improving. Clock speed, single-thread performance and power efficiency have all leveled off. What the extra transistors buy now is more **cores**.

More cores do nothing at all for a program that does not use them, which is most programs. For one that does, the gain is enormous, and that gap is the entire motivation for the topic.

![A photograph of one worker digging a hole while ten others stand around watching, each labelled as a CPU, captioned as how most programs work on a multicore computer.](../../../assets/concurrent-programming/one-core-working.png)

:::note The doubling interval
The 1965 paper says every year, which is what the source repeats. Moore revised it to every two years in 1975, and "every 18 months" is a later popularization by David House that combined transistor count with speed. Any of the three is defensible as long as the revision is known about.
:::

## Amdahl's law

There is a ceiling on what more cores can do, and it is set not by the hardware but by the fraction of the program that can be parallelized at all.

With $p$ the parallelizable proportion of a program, $1 - p$ the serial remainder, and $N$ processors:

$$
\text{speedup} \leq \frac{1}{(1-p) + \frac{p}{N}}
$$

![A bar chart of a program's runtime split into serial and parallel parts, with the parallel part shrinking as cores are added while the serial part stays fixed.](../../../assets/concurrent-programming/amdahls-law-example.png)

The shape of the formula is the thing to remember. As $N \to \infty$ the second term vanishes and the speedup approaches $\frac{1}{1-p}$, a hard ceiling set entirely by the serial fraction. A program that is $95\%$ parallel can never go more than $20$ times faster, no matter how many cores it is given.

![Speedup plotted against processor count for several parallel fractions, each curve flattening out, with little further gain beyond about 64 processors.](../../../assets/concurrent-programming/amdahls-law-diminishing.png)

Past around $64$ processors the curves are almost flat. This is why the useful question is rarely "how many cores" and almost always "how much of this is actually serial".

## Concurrent and parallel

The two words are not synonyms, and the distinction is worth being precise about.

![Three nested boxes: all programs, within them concurrent programs, and within those parallel programs. A serial program is one arrow; a concurrent program is two interleaved arrows; a parallel program is two arrows running at once.](../../../assets/concurrent-programming/program-subsets.png)

A **serial** program has one logical thread of control. A **concurrent** program has several. Solving a problem concurrently means dealing with events that could happen at the same time, which is why concurrent programs are typically **non-deterministic**: the result can depend on the timing of those events.

A **parallel** program actually computes several things simultaneously. Solving a problem in parallel means breaking it into pieces that can be worked on at once.

![Concurrency shown as two tasks taking turns on one processor, and parallelism as two tasks running at the same instant on two processors.](../../../assets/concurrent-programming/concurrent-vs-parallel.png)

So concurrency is about **structure** and parallelism is about **execution**. A concurrent program is not necessarily parallel, since its threads may simply take turns on one core, but being concurrent is a precondition for being parallel.

The rest of this track is mostly about what goes wrong once there is more than one thread: [[threads]] on what a thread is and how it is scheduled, [[locking]] and [[java-memory-model]] on the two independent ways shared state breaks, and [[lock-free-programming]], [[safe-object-sharing]], [[coordination-primitives]] and [[actor-model]] on the ways out.
