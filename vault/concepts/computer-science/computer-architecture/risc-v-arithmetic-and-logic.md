---
title: RISC-V Arithmetic and Logic
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, reference]
status: draft
sources: ["src:1676793d81"]
---

# RISC-V Arithmetic and Logic

> Almost any functionality a program has boils down to these.

The arithmetic and logical instructions are where [[risc-v|RISC-V]]'s design principles are most visible, because they are the instructions with the fewest excuses for irregularity.

## Arithmetic operations

Every arithmetic instruction has the same shape: two sources and one destination.

```assembly
add x20, x21, x20
```

Not two operands, not three sources, not sometimes a memory address. Always the same, which is the first design principle:

> Simplicity favors regularity.

The payoff is in the hardware. A fixed shape means the decoder always finds the register fields in the same bits, so there is nothing to work out before the register file can be read.

:::example
Given the C

```c
// f in x19, g in x20, h in x21
// i in x22, j in x23
f = (g + h) - (i + j);
```

a compiler can be expected to emit

```assembly
add x5, x20, x21
add x6, x22, x23
sub x19, x5, x6
```

using the temporary registers `x5` and `x6` to hold the two sums.
:::

| Instruction | Type | Example | Meaning |
| --- | --- | --- | --- |
| Add | R | `add rd, rs1, rs2` | `R[rd] = R[rs1] + R[rs2]` |
| Subtract | R | `sub rd, rs1, rs2` | `R[rd] = R[rs1] - R[rs2]` |
| Add immediate | I | `addi rd, rs1, imm12` | `R[rd] = R[rs1] + SignExt(imm12)` |
| Set less than | R | `slt rd, rs1, rs2` | `R[rd] = (R[rs1] < R[rs2])? 1 : 0` |
| Set less than immediate | I | `slti rd, rs1, imm12` | `R[rd] = (R[rs1] < SignExt(imm12))? 1 : 0` |
| Set less than unsigned | R | `sltu rd, rs1, rs2` | `R[rd] = (R[rs1] <u R[rs2])? 1 : 0` |
| Set less than immediate unsigned | I | `sltiu rd, rs1, imm12` | `R[rd] = (R[rs1] <u SignExt(imm12))? 1 : 0` |
| Load upper immediate | U | `lui rd, imm20` | `R[rd] = SignExt(imm20 << 12)` |
| Add upper immediate to PC | U | `auipc rd, imm20` | `R[rd] = PC + SignExt(imm20 << 12)` |

There is no subtract-immediate, and none is needed: the immediate can simply be negative.

### Immediate operands

Constants are everywhere. Incrementing is adding one, indexing is adding an offset, and the source cites research estimating that around $80\%$ of instructions involve a constant of some kind. So RISC-V provides **immediate** forms that take the constant directly in the instruction rather than from a register, which is the second design principle:

> Make the common case fast.

The win is that no load is needed to get the constant into a register first.

```assembly
addi x22, x22, 4
```

The limit is the encoding: an immediate has $12$ bits, so it covers $-2048$ to $2047$. Larger constants need the sequence below.

## Logical operations

| Instruction | Type | Example | Meaning |
| --- | --- | --- | --- |
| AND | R | `and rd, rs1, rs2` | `R[rd] = R[rs1] & R[rs2]` |
| OR | R | `or rd, rs1, rs2` | `R[rd] = R[rs1] &#124; R[rs2]` |
| XOR | R | `xor rd, rs1, rs2` | `R[rd] = R[rs1] ^ R[rs2]` |
| AND immediate | I | `andi rd, rs1, imm12` | `R[rd] = R[rs1] & SignExt(imm12)` |
| OR immediate | I | `ori rd, rs1, imm12` | `R[rd] = R[rs1] &#124; SignExt(imm12)` |
| XOR immediate | I | `xori rd, rs1, imm12` | `R[rd] = R[rs1] ^ SignExt(imm12)` |
| Shift left logical | R | `sll rd, rs1, rs2` | `R[rd] = R[rs1] << R[rs2]` |
| Shift right arithmetic | R | `sra rd, rs1, rs2` | `R[rd] = R[rs1] >> R[rs2]` (arithmetic) |
| Shift right logical | R | `srl rd, rs1, rs2` | `R[rd] = R[rs1] >> R[rs2]` (logical) |
| Shift left logical immediate | I | `slli rd, rs1, shamt` | `R[rd] = R[rs1] << shamt` |
| Shift right logical immediate | I | `srli rd, rs1, shamt` | `R[rd] = R[rs1] >> shamt` (logical) |
| Shift right arithmetic immediate | I | `srai rd, rs1, shamt` | `R[rd] = R[rs1] >> shamt` (arithmetic) |

These match what most high-level languages offer, with one recurring exception: the two right shifts.

- **Shift right logical** fills the vacated high bits with **zeros**. It is the right shift for an unsigned value.
- **Shift right arithmetic** fills them with the **sign bit**, which is [[integer-representation#twos-complement|sign extension]] applied on every step, and so preserves the value's sign and its division-by-two meaning for a negative number.

:::warning The source has the two shifts the wrong way round
It says "the arithmetic version fills the left with zeros where as the logical version fills it with the sign bit". It is the other way, and the names say so: the *arithmetic* shift is the one that preserves arithmetic meaning, which requires the sign bit. A logical shift treats the word as a bag of bits and has no sign to preserve.
:::

In `RV32` only the low $5$ bits of `rs2` are used as the shift amount, since that is all a $32$-bit shift can need.

The other absence is more surprising: there is **no NOT instruction**. It is not needed, because XOR against an all-ones value flips every bit, $b \oplus 1 = \lnot b$, so

```assembly
xori rd, rs, -1
```

is a NOT. The $-1$ immediate sign-extends to all ones, which is exactly the mask wanted. Assemblers do provide `not` as a [[risc-v#pseudo-instructions|pseudo-instruction]] for readability.

:::note "positive bits"
The source describes this as XOR "with the value that only consists of positive bits". What is meant is the all-ones value, every bit set. Bits are not positive or negative; the word that is being reached for is *set*.
:::

## Large constants

A constant wider than $12$ bits has to be built in two steps. **Load upper immediate** puts a $20$-bit immediate into the top $20$ bits of a register and zeroes the bottom $12$:

```assembly
lui x19, 0x003D0
```

The low $12$ bits are then filled in by adding or ORing them:

![lui loading 0x003D0 into the upper 20 bits with the lower 12 left at zero, and a following addi of 0x500 filling the lower bits in.](../../../assets/risc-v-arithmetic-and-logic/load-upper-immediate.png)

$20 + 12 = 32$, so any $32$-bit constant is two instructions away.

:::warning The second step is not always a plain add
`addi` sign-extends its $12$-bit immediate. When the low $12$ bits of the target constant have their top bit set, that sign extension subtracts $2^{12}$ from the result, and the upper immediate has to be incremented by one to compensate. Assemblers do this for you, which is why the relocation operators come in pairs, `%hi` adjusted against `%lo`, and why the `la` pseudo-instruction on [[risc-v]] carries a `+ D[11]` in its upper half.

The example above is safe because `0x500` has bit $11$ clear. Had it been `0x800`, `lui`/`addi` alone would have landed $4096$ low. `ori` avoids the arithmetic but has its own version of the problem, since its immediate sign-extends too and would set every upper bit.
:::

## What the compiler does with this

Compiling is mostly choosing among these instructions well.

```c
// x in a0, y in a1
int logical(int x, int y) {
    int t1 = x ^ y;
    int t2 = t1 >> 17;
    int mask = (1 << 8) - 7;
    int rval = t2 & mask;
    return rval;
}
```

```assembly
xor a0, a0, a1      # a0 = x ^ y (t1)
srai a0, a0, 17     # a0 = t1 >> 17 (t2)
andi a0, a0, 249    # a0 = t2 & ((1 << 8) - 7)
```

Four statements became three instructions, by two separate moves:

- `x` is dead after the first line, so its register is reused for the result instead of a fresh temporary. Register allocation is largely this observation applied repeatedly.
- `mask` is built entirely from constants, so it is folded at **compile time** into the literal $249$, and the last two statements collapse into one `andi`.

:::note Constant folding happens at compile time
The source says the mask "can be calculated at runtime". The whole point is that it is *not* calculated at runtime: the compiler evaluates $(1 \ll 8) - 7 = 249$ while compiling and emits the answer, so the running program never does the arithmetic at all.
:::

The second example goes the other way, and is the more instructive one.

```c
// x in a0, y in a1, z in a2
int arith(int x, int y, int z) {
    int t1 = x + y;
    int t2 = z + t1;
    int t3 = x + 4;
    int t4 = y * 48;
    int t5 = t3 + t4;
    int rval = t2 - t5;
    return rval;
}
```

```assembly
add a5, a0, a1      # a5 = x + y (t1)
add a2, a5, a2      # a2 = t1 + z (t2)
addi a0, a0, 4      # a0 = x + 4 (t3)
slli a5, a1, 1      # a5 = y * 2
add a1, a5, a1      # a1 = a5 + y
slli a5, a1, 4      # a5 = a1 * 16 (t4)
add a0, a0, a5      # a0 = t3 + t4 (t5)
sub a0, a2, a0      # a0 = t2 - t5 (rval)
```

Here the assembly is *longer* than the source, and it is still the optimized version. Instruction count is not cost. What happened is that the multiply disappeared: multiplication is slow, shifts and adds are not, so $y \cdot 48$ became $(3y) \ll 4$, which is a doubling, an add, and a shift. The same trick turns $7x$ into $(x \ll 3) - x$.

That trade, more instructions for cheaper ones, is the RISC bargain in miniature, and it is the same bargain that makes the compiler's job harder and the hardware's job simpler.
