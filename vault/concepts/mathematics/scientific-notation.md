---
title: Scientific notation
type: concept
created: 2026-06-20
updated: 2026-06-20
tags: [math, reference]
status: draft
sources: ["src:36c7610d44"]
---

# Scientific notation

Scientific notation expresses very large or very small numbers in a short, convenient form. A number is written as a significand times a power of ten:

$$
s \cdot 10^n
$$

where $s$ is the **significand** (also called the **mantissa**) and $n$ is the **exponent**. A negative number carries a minus sign in front of $s$. The symbols $s$ and $n$ follow the scalar convention in [[style-guide]].

For example:

$$
\begin{align*}
2 &= 2 \cdot 10^0 \\
300 &= 300 \cdot 10^0 = 30 \cdot 10^1 = 3 \cdot 10^2 \\
-10.5 &= -1.05 \cdot 10^1
\end{align*}
$$

## Moving the decimal point

The exponent counts how many places the decimal point moves. A positive exponent moves it to the right, a negative exponent moves it to the left. Tracking the point (in red below) shows how the exponent grows as the significand shrinks:

$$
\begin{align*}
0\textcolor{red}{.}00004 =& \ 0\textcolor{red}{.}00004 \cdot 10^0 \\
=& \ 00\textcolor{red}{.}0004 \cdot 10^{-1} \\
=& \ 000\textcolor{red}{.}004 \cdot 10^{-2} \\
=& \ 0000\textcolor{red}{.}04 \cdot 10^{-3} \\
=& \ 00000\textcolor{red}{.}4 \cdot 10^{-4} \\
=& \ 000004\textcolor{red}{.} \cdot 10^{-5} \\
=& \ 4 \cdot 10^{-5}
\end{align*}
$$

## Normalized notation

The example above shows that one number has many representations, which is ambiguous. Normalized notation removes the ambiguity by fixing the range of the significand: choose the exponent so that $s$ is at least 1 but less than 10, that is $s \in [1, 10)$. Every nonzero number then has exactly one normalized form.

$$
\begin{align*}
2 &= 2 \cdot 10^0 \\
300 &= 3 \cdot 10^2 \\
-53000 &= -5.3 \cdot 10^4 \\
0.2 &= 2 \cdot 10^{-1}
\end{align*}
$$

## The "E" notation

Writing a superscript exponent like $10^{-5}$ is awkward to type on a computer or calculator, so the letter "E" or "e" (for "exponent") stands in for "times ten raised to the power of $n$". The significand goes before the letter and the exponent after it.

$$
\begin{align*}
0.00004 &= 4 \cdot 10^{-5} = 4\mathrm{E}{-5} = 4\mathrm{e}{-5} \\
300 &= 3 \cdot 10^2 = 3\mathrm{E}2 = 3\mathrm{e}2
\end{align*}
$$

This is the form printed by most programming languages and numerical libraries, where it maps directly onto floating-point storage: a significand and an exponent held separately.
