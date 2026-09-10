---
title: Coins in a Line
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math, optimization]
status: draft
sources: ["src:517fdaa94e"]
---

# Coins in a Line

A two-player game with simple rules and a much harder solution than it looks.

- An **even** number $n$ of coins lies in a line, with values $v_1, \ldots, v_n$.
- Alice and Bob alternate, Alice first, each taking a coin from either **end** of the line.
- Whoever holds the higher total wins.

![A line of coins with values, and arrows showing that a player may take only from the left or right end.](../../../assets/coins-in-a-line/coins.png)

The question is what Alice should do to maximize her total, **assuming Bob plays optimally too**. That last clause is what makes it a game rather than an optimization: Alice's best move depends on Bob's response, which depends on hers.

:::example Four coins
With `[1, 2, 3, 4]` Alice can secure $6$. She takes the $4$; whatever Bob does she takes the better of what he exposes, ending with $4 + 2$.
:::

## Greedy fails

The obvious strategy is to take the larger end each turn. It wins the example above and is not optimal.

:::example Greedy loses
With `[5, 10, 25, 10]`:

1. Alice takes the right $10$, the larger end.
2. Bob takes the right $25$, now exposed.
3. Alice takes the right $10$.
4. Bob takes the last $5$.

Alice has $20$, Bob has $30$. Alice loses, and she lost precisely by uncovering the $25$ for him.
:::

The lesson is that a move has two effects: what it gains, and what it **exposes**. Greedy sees only the first.

## The parity strategy always wins

There is a strategy that guarantees Alice a win, without guaranteeing the maximum.

Since $n$ is even, the coins split into those at odd positions and those at even positions. Alice sums each group, picks the larger, and then takes only from that group for the whole game.

She can. Initially both ends belong to different parity groups, so her chosen group is available. After she takes one, the two exposed ends both belong to the **other** group, so whatever Bob takes, an element of her group is exposed again. Bob never gets a choice about it.

:::example Guaranteed, but not maximal
With `[1, 3, 6, 3, 1, 3]`, the even positions sum to $1 + 6 + 1 = 8$ and the odd to $3 + 3 + 3 = 9$, so Alice commits to the odd positions.

1. Alice takes the right $3$, at position $5$.
2. Bob takes the left $1$.
3. Alice takes the left $3$, at position $1$.
4. Bob takes the left $6$.
5. Alice takes the left $3$, at position $3$.
6. Bob takes the last $1$.

Alice finishes with $9$ against Bob's $8$ and wins. She could have had $10$.

Bob playing the same parity strategy changes nothing, because Alice moves first and takes the group he would want out from under him.
:::

So parity answers "can Alice always win?" with yes, and leaves "what is the most Alice can get?" open. Only a [[memoization-and-tabulation|dynamic program]] answers the second.

:::note The dynamic program is not written up
The source opens its dynamic programming section with the requirement, that Bob is assumed to play so as to minimize Alice's total, and stops there without giving the recurrence or the algorithm. It is left open here rather than filled in.

The shape it would take is the usual one for such games: a subproblem over the surviving interval of coins, since the state after any number of moves is exactly a contiguous stretch $[i, j]$, and a recurrence in which Alice maximizes over her two choices while accounting for Bob then minimizing over his.
:::
