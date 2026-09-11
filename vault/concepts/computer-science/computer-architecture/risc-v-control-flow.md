---
title: RISC-V Control Flow
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, reference]
status: draft
sources: ["src:6424ee40fc"]
---

# RISC-V Control Flow

> An `if` is a comparison and a jump. So is a `while`, and so is everything else.

High-level code is full of control structures, and [[risc-v|RISC-V]] has one mechanism underneath all of them: **branch** instructions, which compare two registers and, if the condition holds, add an offset to the program counter.

A **label** in assembly is not a keyword the machine knows. It is an offset from the PC that the assembler computes and encodes for you.

| Instruction | Type | Example | Meaning |
| --- | --- | --- | --- |
| Branch equal | SB | `beq rs1, rs2, imm12` | `if (R[rs1] == R[rs2]) pc = pc + SignExt(imm12 << 1)` |
| Branch not equal | SB | `bne rs1, rs2, imm12` | `if (R[rs1] != R[rs2]) pc = pc + SignExt(imm12 << 1)` |
| Branch greater than or equal | SB | `bge rs1, rs2, imm12` | `if (R[rs1] >= R[rs2]) pc = pc + SignExt(imm12 << 1)` |
| Branch greater than or equal unsigned | SB | `bgeu rs1, rs2, imm12` | `if (R[rs1] >=u R[rs2]) pc = pc + SignExt(imm12 << 1)` |
| Branch less than | SB | `blt rs1, rs2, imm12` | `if (R[rs1] < R[rs2]) pc = pc + SignExt(imm12 << 1)` |
| Branch less than unsigned | SB | `bltu rs1, rs2, imm12` | `if (R[rs1] <u R[rs2]) pc = pc + SignExt(imm12 << 1)` |

Six instructions, and two comparisons are missing: there is no *branch greater than* and no *branch less than or equal*. They are not needed, because swapping the operands turns one into the other, and adding them would have doubled the comparison hardware for nothing. Assemblers supply `bgt` and `ble` as [[risc-v#pseudo-instructions|pseudo-instructions]] that do exactly that swap.

The offset is shifted left by one before being added, since instructions are at least halfword-aligned and the low bit would always be zero. That buys one more bit of reach for free.

:::example An if-else
```c
// i in x22, j in x23, f in x19, g in x20, h in x21
if (i == j)
    f = g + h;
else
    f = g - h;
```

```assembly
bne x22, x23, L1
add x19, x20, x21
beq x0, x0, Exit            # unconditional

L1:
    sub x19, x20, x21
Exit:
```

The condition is *inverted*: the C tests `i == j` and the assembly branches on `i != j`, because the branch is what skips the then-block. That inversion is the normal shape of compiled conditionals.

The last line of the then-block is an **unconditional branch**, built out of a conditional one by comparing `x0` with itself. Since `x0` is always zero it is always equal to itself, so the branch is always taken.
:::

## Basic blocks

A **basic block** is a straight-line run of instructions: no branch anywhere except possibly the last instruction, and no label anywhere except possibly the first. Control enters at the top and leaves at the bottom, with nothing in between to reason about.

That property is what makes a basic block the unit a compiler optimizes over. Inside one, instructions can be reordered, values kept in registers, and expressions folded, because nothing can jump into the middle. So the compiler wants **fewer and larger** blocks, and restructuring the code to get them is itself an optimization.

:::note What the source means here
The source writes that the goal is "to make as many big basic blocks as it can", which reads as maximizing the count, and then demonstrates the opposite by *reducing* the count and growing the blocks. Fewer and larger is the goal; the example below is the source's own and it shows exactly that.
:::

:::example Two shapes for the same loop
```c
int fact_while(int x) {
    int result = 1;
    while (x > 1) {
        result *= x;
        x = x - 1;
    }
    return result;
}
```

Converting a loop to `goto` form first is the usual way in, because `goto` is what the machine has:

```c
int fact_while(int x) {
    int result = 1;
Loop:
    if (x <= 1) goto Exit;
    result = result * x;
    x = x - 1;
    goto Loop;
Exit:
    return result;
}
```

```assembly
fact_while:
    addi a5, a0, 0          # a5 = x
    addi a0, zero, 1        # a0 = 1 (result)
Loop:
    addi a4, zero, 1        # a4 = 1
    ble a5, a4, Exit        # if (x <= 1) goto Exit
    mul a0, a0, a5          # result *= x
    addi a5, a5, -1         # x = x - 1
    beq zero, zero, Loop    # goto Loop
Exit:
```

Three small basic blocks, and the test sits at the top of the loop. Moving the test to the bottom and hoisting a single copy of it above the loop gives a different shape:

```c
int fact_while2(int x) {
    int result = 1;
    if (x <= 1) goto Exit;
Loop:
    result = result * x;
    x = x - 1;
    if (x != 1) goto Loop;
Exit:
    return result;
}
```

```assembly
fact_while2:
    addi a5, a0, 0          # a5 = x
    addi a4, zero, 1        # a4 = 1
    addi a0, zero, 1        # a0 = 1 (result)
    ble a5, a4, Exit        # if (x <= 1) goto Exit
Loop:
    mul a0, a0, a5          # result *= x
    addi a5, a5, -1         # x = x - 1
    bne a5, a4, Loop        # if (x != 1) goto Loop
Exit:
```

The loop body is now one block instead of being cut in two, and the `addi a4, zero, 1` that the first version re-executed on every iteration has been hoisted out of the loop entirely. One branch per iteration instead of two, and one fewer instruction.

Two things in this listing are not base instructions: `ble` is the pseudo-instruction described above, and `mul` comes from the `M` extension.
:::

## Reaching further

A branch offset is $12$ encoded bits, so a branch reaches a few thousand instructions in either direction. Most branches are local and this is plenty. For the ones that are not, there are two jumps.

| Instruction | Type | Example | Meaning |
| --- | --- | --- | --- |
| Jump and link | UJ | `jal rd, imm20` | `R[rd] = pc + 4; pc = pc + SignExt(imm20 << 1)` |
| Jump and link register | I | `jalr rd, imm12(rs1)` | `R[rd] = pc + 4; pc = (R[rs1] + SignExt(imm12)) & ~1` |

**`jal`**, jump and link, takes a $20$-bit offset and additionally *links*: it writes the address of the following instruction, `pc + 4`, into `rd`. That saved value is the return address, which is what makes `jal` the [[risc-v-procedure-calls|call]] instruction rather than merely a long jump.

**`jalr`** takes its target from a **register** plus a $12$-bit offset, which removes the range limit altogether. Anywhere in the address space is reachable by loading the high bits with `lui` and letting `jalr` supply the low ones. It is also how a return is performed, by jumping to the address a previous `jal` saved.

:::info A jump with the link thrown away
Writing the link to `x0` discards it, since `x0` ignores writes. So

```assembly
jal x0, Label
```

is an unconditional jump with no return address, which is what the `j` pseudo-instruction expands to. The same trick makes `ret` out of `jalr x0, 0(ra)`.
:::
