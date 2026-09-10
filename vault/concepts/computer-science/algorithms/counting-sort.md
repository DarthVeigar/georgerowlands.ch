---
title: Counting Sort
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:e6ed2a5456"]
---

# Counting Sort

[[merge-sort|The $\Omega(n\log n)$ bound]] applies to algorithms that sort by **comparing** elements, and it says nothing about algorithms that do not. **Counting sort** does not compare anything, and beats the bound by assuming something extra about the data.

The assumption is that the items are integers in a **known, small range**, say $0 \leq A[i] \leq k$. Where that holds, counting sort runs in $O(n + k)$, which is linear whenever $k$ is $O(n)$.

It is most often met as a subroutine rather than on its own: radix sort works by running a stable counting sort once per digit.

## The naive version

Since the values are bounded, they can simply be **tallied**.

**Step 1: count.** Make an array of size $k+1$ and, for each input value, increment the entry at that index.

![An input array of small integers to be sorted.](../../../assets/counting-sort/step-1.png)

![The counting array, each entry holding how many times its index occurs in the input.](../../../assets/counting-sort/step-2.png)

**Step 2: rewrite.** The counts say exactly how many copies of each value the output holds, so walk the counting array in order and write out that many copies of each index.

This is correct and runs in $O(n+k)$: one pass to count and one to write, plus $O(k)$ to walk the counting array.

:::warning It is neither in-place nor usable on records
Overwriting the input in step 2 does not make this an in-place sort. In-place means $O(1)$ extra space, and the counting array is $O(k)$.

The deeper limitation is that the naive version **discards the original elements** and reconstructs new ones from their values. That is fine for bare integers, where two equal values are indistinguishable, and useless the moment an item carries data the key ignores. Sorting employee records by age this way produces the right ages attached to nobody. It is the smart version below that actually moves the items.
:::

## The stable version

The fix is to compute, for each value, **where** its items belong in the output rather than merely how many there are.

**Step 1: count**, exactly as before.

**Step 2: prefix sum.** Replace each entry by the sum of all entries up to and including it. Entry $v$ now holds the number of items with value at most $v$, which is precisely the position just past where the $v$s end. This running total is also called a **scan**.

![The counting array replaced by its cumulative sum, each entry giving the end position of its value's block in the output.](../../../assets/counting-sort/step-3.png)

**Step 3: scatter.** Walk the input **backwards**, and for each item look up its value's entry in the cumulative array, decrement it, and place the item at that index in the output.

![Items being placed into an output array at the positions the cumulative counts specify.](../../../assets/counting-sort/step-4.png)

Walking backwards is what makes this **[[elementary-sorts|stable]]**. Decrementing hands out the positions of a value's block from the right, so the last equal item encountered takes the rightmost slot; traversing the input in reverse means that is the item that came last in the input, and equal items keep their original order. That property is exactly what radix sort needs, since it relies on each digit's pass not disturbing the ordering the previous passes established.

The cost is still $O(n + k)$, now with an output array of size $n$, so the space is $O(n + k)$. Both the scan and the scatter parallelize, which is the practical reason to prefer this version even for plain integers.

:::warning The stable version is not in-place either
The scatter writes into a separate output array, because the positions it computes have nothing to do with where items currently sit. An in-place variant would have to overwrite items it has not yet read.
:::

:::note An open question from the source
The source asks whether counting sort is the same as bucket sort, and leaves it open. It is left open here.
:::
