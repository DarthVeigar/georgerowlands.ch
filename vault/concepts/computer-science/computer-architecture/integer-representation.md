---
title: Integer Representation
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, math]
status: draft
sources: ["src:b529c5c618"]
---

# Integer Representation

> A computer has only $0$ and $1$. Everything else is a convention laid on top of that.

Working with numbers on a machine is harder than it looks, because every numeric type is a decision about which finite set of values gets to stand in for an infinite one, and about what the bit patterns mean. This page covers the integers; [[floating-point]] covers the reals.

## Unsigned integers

With $n$ bits there are $2^n$ distinct patterns, so $2^n$ things can be named. Unsigned integers are the simplest naming: the first bit, the **LSB**, carries $2^0$, the next carries $2^1$, and so on, and the value is the sum of the weights whose bits are set.

Writing the bits as $B = b_{n-1}, b_{n-2}, \ldots, b_0$ and $D(B)$ for the value they denote,

$$
D(B) = \sum_{i=0}^{n-1} b_i \cdot 2^i
$$

So $32$ bits name $2^{32}$ things, and starting from zero that is the range $0$ to $2^{32} - 1$.

## Signed integers

Negatives are where it gets interesting, and the history matters because the representations that lost are the ones that explain why the winner looks the way it does.

### Sign magnitude

The obvious idea. One bit, the **MSB**, is the sign, $1$ for negative and $0$ for positive; the rest is the magnitude.

$$
D(B) = (-1)^{b_{n-1}} \cdot \sum_{i=0}^{n-2} b_i \cdot 2^i
$$

![A wheel of the sixteen four-bit patterns in sign magnitude, running 0 to 7 up one side and -0 to -7 down the other, so 0000 and 1000 both sit at zero.](../../../assets/integer-representation/sign-magnitude.png)

:::example
$$
\begin{align*}
0000\,1010_2 &= 10 \\
1000\,1010_2 &= -10
\end{align*}
$$
:::

Simple, and wrong for one reason: there are **two representations of zero**, $+0$ and $-0$. Comparison against zero is one of the things hardware does most, and having to test two patterns for it can double the work.

### One's complement

The next idea is to make negation cheap: the negative of a value is the value with every bit flipped.

$$
-B = \,\sim\! B
$$

$$
D(B) = -b_{n-1}(2^{n-1} - 1) + \sum_{i=0}^{n-2} b_i \cdot 2^i
$$

![The same four-bit wheel in one's complement, with 0000 and 1111 both denoting zero.](../../../assets/integer-representation/ones-complement.png)

:::example
$$
\begin{align*}
0000\,1010_2 &= 10 \\
1111\,0101_2 &= -10
\end{align*}
$$
:::

Negation is now a single gate per bit, but the two zeros survive: flipping all the bits of $0$ gives an all-ones pattern that also means zero.

### Two's complement

The representation actually used. It keeps one zero while still letting the MSB be read directly as a sign, at the cost of one asymmetry: the most negative value has no positive counterpart.

$$
D(B) = -b_{n-1}(2^{n-1}) + \sum_{i=0}^{n-2} b_i \cdot 2^i
$$

The only change from one's complement is that the MSB's weight is $-2^{n-1}$ rather than $-(2^{n-1} - 1)$, which shifts the whole negative half down by one and closes the gap at zero.

![The four-bit wheel in two's complement, running 0 to 7 and then -8 to -1, with a single zero and a discontinuity between 0111 and 1000.](../../../assets/integer-representation/twos-complement.png)

:::example
$$
\begin{align*}
0000\,1010_2 &= 10 \\
1111\,0110_2 &= -10
\end{align*}
$$
:::

Negation is still cheap, just one step longer than before:

$$
\sim\! B + 1 \Leftrightarrow -B
$$

The wheel is the thing to hold on to. Two's complement is arithmetic modulo $2^n$ with the cut placed between $0111\ldots$ and $1000\ldots$, which is why one adder serves both signed and unsigned addition, and why signed overflow shows up as a wrap from the largest positive value to the most negative one.

#### Sign extension

Two's complement asks for care in one place: widening a value from $n$ bits to $n + k$. The new high bits cannot simply be zero, because for a negative value that would strand the $-2^{n-1}$ term in a position that no longer carries the sign. For the value to survive, the **sign bit is copied** into all the new positions.

![A narrow two's complement value being widened, with the sign bit replicated across the added high bits.](../../../assets/integer-representation/sign-extension.png)

:::example
$$
\begin{align*}
10:&\, 0000\,1010_2 \Rightarrow 0000\,0000\,0000\,1010_2 \\
-10:&\, 1111\,0110_2 \Rightarrow 1111\,1111\,1111\,0110_2
\end{align*}
$$
:::

This is why instruction sets carry a sign-extending load alongside a zero-extending one, and why widening a `char` in C depends on whether it is signed.

## Byte ordering

A value wider than a byte occupies several addresses, and the machine must decide which end goes first.

- **Little-endian** stores the least significant byte at the lowest address. This is what x86 and RISC-V do.
- **Big-endian** stores the most significant byte first, which is the order a human writes the number in, and is the order used on the wire by most network protocols, hence *network byte order*.

The choice is invisible until bytes cross a boundary: a file, a socket, or a memory dump. It is why a checkpoint written on one machine and read on another has to agree on a byte order, and why NumPy `dtype` strings carry a `<` or `>` prefix.

:::note Written here, not in the source
The source's `## Byte Ordering` heading is empty. The two conventions and the reason the distinction matters are filled in here so the page does not end on a dangling heading; nothing has been removed.
:::
