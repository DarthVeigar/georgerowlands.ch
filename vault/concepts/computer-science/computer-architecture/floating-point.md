---
title: Floating Point
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, math, reference]
status: draft
sources: ["src:b529c5c618"]
---

# Floating Point

> $\pi = 3.14159265358979323846264338327950288\ldots$, and a machine has four or eight bytes.

Representing the [[real-numbers|reals]] is hard for two separate reasons. The first is that there are infinitely many of them and only finitely many bit patterns. The second is **dynamic range**: the quantities we care about are not clustered together. A lightyear is $9{,}460{,}730{,}472{,}580.8\,\text{km}$; the radius of a hydrogen atom is $0.000000000025\,\text{m}$. A representation that spends its bits evenly across a fixed interval will be useless for one of them.

[[integer-representation]] covers the integers, where neither problem arises.

## Binary fractions

The first attempt extends the unsigned integer representation with a **binary point**. To the left of it the bits carry the powers of two as before; to the right they carry the *negative* powers:

$$
B = b_i, b_{i-1}, \ldots, b_0\,.\,b_{-1}, \ldots, b_{-j+1}, b_{-j}
$$

$$
D(B) = \sum_{k=-j}^{i} b_k \cdot 2^k
$$

![A bit string split by a binary point, with powers of two increasing to the left and negative powers of two decreasing to the right.](../../../assets/floating-point/binary-fractions.png)

:::example
$$
\begin{align*}
5 \tfrac{3}{4} &= 0101.1100_2 \\
2 \tfrac{7}{8} &= 0010.1110_2 \\
\tfrac{63}{64} &= 0.1111110_2
\end{align*}
$$
:::

Three things fall out of those examples, two of which every programmer meets eventually:

- dividing by a power of two is a right shift, $x / 2^y \Leftrightarrow x \gg y$;
- multiplying by a power of two is a left shift, $x \cdot 2^y \Leftrightarrow x \ll y$;
- **only numbers of the form $\frac{x}{2^k}$ are representable exactly.** Everything else, $\tfrac{1}{3}$ and $\tfrac{1}{10}$ among them, has a repeating binary expansion and must be cut off somewhere.

That third point is the source of nearly every floating-point surprise, and it is already true here, before any of the machinery below is added.

## Fixed point

The **$p.q$ fixed-point** representation adds a sign bit to the binary fraction, making the part left of the point behave exactly like [[integer-representation|two's complement]] and leaving the part to the right as the fraction. $p$ counts the bits of the integer part and $q$ the bits of the fractional part, with the sign bit on top; $17.14$ is the popular format, which with its sign bit is $32$ bits in total.

$$
D(P) = -b_p \cdot 2^p + \sum_{k=-q}^{p-1} b_k \cdot 2^k
$$

![A 32-bit word split into a sign bit, a 17-bit integer part and a 14-bit fractional part, with the binary point fixed between them.](../../../assets/floating-point/fixed-point.png)

The appeal is that there is nothing to it. The point never moves, so ordinary integer addition and multiplication work on fixed-point values with a shift afterwards, and no dedicated floating-point hardware is needed. That is why fixed point is still everywhere in low-cost embedded processors, and why fixed-point arithmetic reappears in integer quantization for inference.

The cost is the dynamic range. Both ends of the word are pinned, so the format cannot hold the lightyear and the atom at once. Fixing that is what the next representation is for.

:::warning The sign bit is not part of $p$
The source says $p$ is "the number of bits for the integer part (including the sign) bit". Its own formula disagrees, placing the sign bit at index $p$ and summing the integer part up to $p - 1$, and so does its figure, which labels the sign bit separately from a $17$-bit integer part. Read $p$ as excluding the sign, which is also what makes $17.14$ come to $32$ bits.
:::

## IEEE 754

The [IEEE standard 754](https://standards.ieee.org/ieee/754/993/) was released in 1985 and became the definition of floating-point arithmetic almost immediately. William Kahan, one of its primary architects, received the Turing Award for it in 1989.

The representation combines the fixed-point idea with [[scientific-notation|scientific notation]]: a **sign**, an **exponent**, and a **mantissa**, with the binary point now free to move.

![Single precision as a 32-bit word and double precision as a 64-bit word, each split into a sign bit, an exponent field and a mantissa field.](../../../assets/floating-point/layout.png)

### The formats

| Format | Exponent | Mantissa | Total |
| --- | --- | --- | --- |
| Half precision | 5 | 10 | 16 |
| Single precision | 8 | 23 | 32 |
| Double precision | 11 | 52 | 64 |
| Quad precision | 15 | 112 | 128 |

Single and double came with the original standard; half and quad were added in the 2008 revision.

The split between the two fields is the whole design. The **exponent** buys range and the **mantissa** buys precision, and a format is a decision about which of the two the workload needs. Double precision is not merely more precise than single: eleven exponent bits against eight take the largest finite value from about $3.4 \times 10^{38}$ to about $1.8 \times 10^{308}$.

:::warning Two slips in the source's format list
Quad precision is given as "15 bits for the exponent, 112 bits for the mantissa making a total of 32 bits". It is $128$ bits, which is what $1 + 15 + 112$ comes to and what the name implies.

Double precision is described as not offering "much of a wider range then the single precision". It offers a vastly wider one, as above. The extra precision is real too, but the range is the larger difference, and it is the reason a computation that overflows in `float32` often simply works in `float64`.
:::

With deep learning the pressure ran the other way, toward fewer bits, and produced formats chosen explicitly along the range-versus-precision axis:

- **bfloat16**, from Google Brain, keeps single precision's $8$ exponent bits and cuts the mantissa to $7$. It has the same range as `float32` and much less precision, which is the right trade for training: gradients span many orders of magnitude, and losing mantissa bits is survivable where overflowing is not. It is also a truncation of `float32`, so conversion is free.
- **E4M3** and **E5M2**, the two $8$-bit minifloats, named for their field widths. E4M3 favours precision and is typically used for weights and activations; E5M2 favours range and is typically used for gradients.

### Normalization and the implicit bit

Like scientific notation, the mantissa is **normalized** to have exactly one digit before the point. In binary that digit can only be $1$:

$$
1.000010010\ldots110_2
$$

So the leading $1$ is never stored. What the format holds is only the part after the point, which is why the field is usually called the **fraction** rather than the mantissa. This buys one bit of precision for free, and costs the ability to represent $0$, which has no leading $1$ to imply. Denormalized values, below, are the fix.

### The biased exponent

The exponent is not stored in two's complement. It is stored **biased**: the value written is the true exponent plus a constant, chosen so that the all-zeros pattern is the smallest exponent and the all-ones pattern the largest.

$$
\text{bias} = 2^{k-1} - 1
$$

for a $k$-bit exponent field, so $127$ for single precision. The reason is comparison. With a biased exponent, two positive floats compare correctly when their bit patterns are compared as unsigned integers, which two's complement exponents would not allow.

:::example Storing $2022$ in single precision
$$
\begin{align}
2022 &= 11111100110._2 \cdot 2^0 & \text{Convert to binary fraction} \\
&= 1.1111100110_2 \cdot 2^{10} & \text{Shift binary point to normalize} \\
M &= 1.1111100110_2 & \text{Mantissa} \\
Fraction &= 1111100110_2 & \text{Fraction} \\
E &= 10 & \text{Exponent} \\
Exp &= E + bias = 10 + 127 = 1000\,1001_2 & \text{Biased Exponent}
\end{align}
$$

| Sign | Exponent | Fraction |
| --- | --- | --- |
| 0 | 1000 1001 | 1111 1001 1000 0000 0000 000 |

:::

### Denormalized values

Normalized values cannot express $0$, so the all-zeros exponent is **reserved**. When the exponent field is all zeros the implicit leading bit is taken to be $0$ instead of $1$, and the exponent is $1 - \text{bias}$, which is $-126$ for single precision.

With the fraction also all zeros this gives $0$, twice, once per sign bit. With a non-zero fraction it gives values spaced evenly between zero and the smallest normalized value, which is what keeps the gap around zero from being larger than the gap between the two smallest positive numbers. These are the **denormalized** or **subnormal** values.

:::example

| Value | Sign | Exponent | Fraction |
| --- | --- | --- | --- |
| 0 | 0 | 0000 0000 | 0000 0000 0000 0000 0000 000 |
| -0 | 1 | 0000 0000 | 0000 0000 0000 0000 0000 000 |
| $0.5 \cdot 2^{-126} \approx 5.877 \cdot 10^{-39}$ | 0 | 0000 0000 | 1000 0000 0000 0000 0000 000 |
| $0.99999 \cdot 2^{-126}$ | 0 | 0000 0000 | 1111 1111 1111 1111 1111 111 |

:::

### Special numbers

The all-ones exponent is reserved in the same way, for the values that arithmetic needs but the reals do not supply: $\infty$ from $1.0 / 0.0$, and $NaN$ from $\sqrt{-1}$ or $\infty - \infty$. An all-zero fraction means an infinity, and any non-zero fraction means a $NaN$.

| Value | Sign | Exponent | Fraction |
| --- | --- | --- | --- |
| $\infty$ | 0 | 1111 1111 | 0000 0000 0000 0000 0000 000 |
| $-\infty$ | 1 | 1111 1111 | 0000 0000 0000 0000 0000 000 |
| $NaN$ | 0 | 1111 1111 | 1000 0000 0000 0000 0000 000 |
| $NaN$ | 1 | 1111 1111 | 1111 1111 1111 1111 1111 111 |

The minifloats handle this differently, and they have to. With so few bits each one carries much more meaning, and surrendering an entire exponent value to $NaN$ would be an expensive way to spend the range:

| | E4M3 | E5M2 |
| --- | --- | --- |
| $-\infty / \infty$ | N/A | $S\,11111\,00_2$ |
| $NaN$ | $S\,1111\,111_2$ | $S\,11111\,\{01,10,11\}_2$ |
| $-0/0$ | $S\,0000\,000_2$ | $S\,00000\,00_2$ |

E4M3 gives up infinities altogether and spends a single bit pattern per sign on $NaN$; E5M2 keeps the IEEE layout and so keeps both.

### Precision

The reals are infinite and the bit patterns are not, so only some values exist. What they look like laid out on a line is the thing worth internalizing.

![The real line above, and below it the representable floating-point values, dense near zero and spreading further apart towards both extremes.](../../../assets/floating-point/spacing.png)

The values are not evenly spaced. Each increment of the exponent doubles the gap between neighbours, so precision is **relative**, roughly constant in the number of significant digits and wildly varying in absolute terms. Near zero the representable values are packed tightly; out near the largest ones, consecutive floats are trillions apart.

![A double-precision number line marked with the overflow regions beyond $\pm 10^{308}$, the usable ranges, the underflow regions either side of zero, and the denormal band, with an inset showing the values thinning out as they move away from zero.](../../../assets/floating-point/range.png)

Beyond the largest representable value lies **overflow**, and between the smallest normalized magnitude and zero lies **underflow**, which is the band the denormals partly fill.

Any value that is not representable is rounded to one that is, and the error that introduces does not stay put:

```c
#include <stdio.h>
int main()
{
    double d;
    d = 1.0 + 0.1 + 0.1 + 0.1 + 0.1 + 0.1 + 0.1 + 0.1 + 0.1 + 0.1 + 0.1;
    printf("d = %.20f\n", d); // Not 2.0, outputs 2.00000000000000088818
}
```

$0.1$ is one of the values with a repeating binary expansion, so each addition rounds, and ten roundings in a row leave a visible residue.

### Rounding

The standard defines four rounding modes:

- **round up**, toward $+\infty$;
- **round down**, toward $-\infty$;
- **round toward zero**, that is, truncate;
- **round to even**, the default, and the only one that needs explaining.

The first three do what their names say. The 2008 revision adds a fifth, ties-away-from-zero, which is required only for the decimal formats and is rarely met. The reason a fourth is needed is that ordinary rounding is not fair: always rounding a tie upward biases every sum it touches.

:::example
$$
\begin{align*}
& &0.5+1.5+2.5+3.5 &= 8 \\
\text{Rounded: }& &1+2+3+4 &= 10 \\
\text{Round-to-even: }& &0 + 2 + 2 + 4 &= 8
\end{align*}
$$
:::

:::note The source marks this example as wrong; it isn't
The source appends "This part is not correct" to the example above. The arithmetic checks out: the four ties round to $0, 2, 2, 4$ under ties-to-even and to $1, 2, 3, 4$ under always-round-up, giving $8$ and $10$ against a true total of $8$.

What is worth qualifying is the implication, not the numbers. Ties-to-even does not preserve a sum exactly in general; this example is unusually tidy. What it does is send half the ties up and half down, so the errors cancel on average rather than accumulating in one direction, which is exactly what always-rounding-up fails to do.
:::

Rounding correctly requires knowing how much was thrown away, and three bits are enough to know it:

- **guard bit** $G$: the LSB of the result, the last bit still inside the fraction;
- **round bit** $R$: the first bit removed;
- **sticky bit** $S$: the OR of every remaining removed bit.

![A mantissa 1.BBG followed by the removed bit R and further discarded bits, with the guard bit labelled as the LSB of the result, the round bit as the first bit removed, and the sticky bit as the OR of the rest.](../../../assets/floating-point/guard-round-sticky.png)

$S$ only needs to record *whether* anything was discarded below the round bit, not what, which is why one OR suffices no matter how many bits were dropped. The three then decide the case:

- $R = 0$: the discarded part is less than half an ulp, so truncate.
- $R = 1$ and $S = 1$: more than half, so round up.
- $R = 1$ and $S = 0$: exactly half, a **tie**. Round up if $G = 1$ and down if $G = 0$, which in both cases leaves the last kept bit at $0$, that is, even.

Equivalently, round up exactly when $R \wedge (G \vee S)$.

:::warning The source's three cases use the other convention
The source defines $G$, $R$ and $S$ as above, matching its figure, but then lists the cases as: $GRS = 0xx$ rounds down, $GRS = 100$ is the tie, and $101$, $110$, $111$ round up. Those rules are correct under the *other* common convention, where the guard bit is the first bit removed and the round bit the second, and the tie is broken on "the bit before the guard bit", the phrase the source uses. Under the convention its own definition and figure establish they are wrong, since $GRS = 011$ discards more than half and must round up, while $GRS = 101$ discards less than half and must round down.

The two conventions are both in circulation and both fine; mixing them in one section is what goes wrong. The cases above are restated in the figure's convention.
:::

:::warning Rounding can force a renormalization
Rounding up can carry all the way through the fraction. With $1.1111\,1111|11$ and a biased exponent of $128$, so $2^1$, the retained LSB and the discarded bits give $GRS = 111$, which rounds up. Adding one ulp to $1.1111\,1111_2$ gives $10.0000\,0000_2$, which is no longer normalized, so the exponent must be incremented and the fraction shifted back. Because of that carry, rounding itself can push a value into overflow or, at the bottom of the range, out of the denormals.

The source writes the rounded fraction as $11.0000\,0000$; it is $10.0000\,0000$, binary two. The conclusion it draws from it is right.
:::

:::note Truncation runs the other way
The source attaches "commonly done when converting from integer to floating point" to round-toward-zero. It is the float-to-integer direction that truncates, which is what a C cast to `int` does. Converting an integer to a float rounds to nearest under the prevailing mode, and only matters at all when the integer has more significant bits than the fraction field can hold.
:::

:::note Not written up
The source opens `#### Addition/Subtraction` and `#### Multiplication` and leaves both empty. The algorithms, aligning exponents before adding and the catastrophic cancellation that alignment can cause, are left open here rather than invented.
:::
