---
title: RISC-V Data Transfer
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, reference]
status: draft
sources: ["src:a2f5e593fe"]
---

# RISC-V Data Transfer

> The CPU can only compute on registers, and there are thirty-two of them.

Registers alone are not enough storage, which is why main memory exists, and it is where anything composite lives: arrays, structs, objects, anything dynamically sized. But [[risc-v|RISC-V]] cannot operate on memory. Every value has to be **loaded** into a register first and **stored** back afterwards, and those two instruction families are the whole of the interface.

This is the defining property of a *load-store architecture*, and it is one of the clearest differences from CISC designs, where an instruction may name a memory operand directly.

## Addresses, words, and sizes

Every byte in memory has an address. A value wider than a byte spans several of them, and RISC-V uses **little-endian** [[integer-representation#byte-ordering|byte ordering]], so the least significant byte sits at the lowest address.

RISC-V defines a **word** as $32$ bits, matching the register width in `RV32`, and it is the usual unit to move. Narrower accesses exist because they are useful: a **byte** is enough for ASCII, and a **halfword** of $16$ bits is the natural size for UTF-16 code units.

Memory stores values, not types. Nothing in the bits records whether a halfword is a signed or unsigned quantity, so the *instruction* has to say, which is why the narrow loads come in pairs. The signed form sign-extends into the register; the unsigned form zero-extends. Get it wrong and `0xFF` reads back as $-1$ instead of $255$.

| Instruction | Type | Example | Meaning |
| --- | --- | --- | --- |
| Load word | I | `lw rd, imm12(rs1)` | `R[rd] = Mem4[R[rs1] + SignExt(imm12)]` |
| Load halfword | I | `lh rd, imm12(rs1)` | `R[rd] = SignExt(Mem2[R[rs1] + SignExt(imm12)])` |
| Load byte | I | `lb rd, imm12(rs1)` | `R[rd] = SignExt(Mem1[R[rs1] + SignExt(imm12)])` |
| Load halfword unsigned | I | `lhu rd, imm12(rs1)` | `R[rd] = ZeroExt(Mem2[R[rs1] + SignExt(imm12)])` |
| Load byte unsigned | I | `lbu rd, imm12(rs1)` | `R[rd] = ZeroExt(Mem1[R[rs1] + SignExt(imm12)])` |
| Store word | S | `sw rs2, imm12(rs1)` | `Mem4[R[rs1] + SignExt(imm12)] = R[rs2]` |
| Store halfword | S | `sh rs2, imm12(rs1)` | `Mem2[R[rs1] + SignExt(imm12)] = R[rs2](15:0)` |
| Store byte | S | `sb rs2, imm12(rs1)` | `Mem1[R[rs1] + SignExt(imm12)] = R[rs2](7:0)` |

Every address is formed the same way, as a base register plus a sign-extended $12$-bit displacement. One addressing mode, used everywhere: the same regularity argument as on [[risc-v-arithmetic-and-logic]].

Stores need no signed and unsigned pair, because a store only truncates. It takes the low bits of the register and writes them, and there is nothing to extend.

:::warning `lwu` does not exist in `RV32`
The source's table lists a "load word unsigned", `lwu`, alongside `lhu` and `lbu`. There is no such instruction in `RV32I`, and there cannot usefully be one: a word already fills the register, so there is nothing left to extend into. `lwu` appears only in `RV64I`, where a word is half a register and the distinction becomes real again. It is dropped from the table above.
:::

## Loading through pointers

A pointer in C is a memory address and nothing more, so a pointer in a register is an address in a register, which is exactly what the base register of a load wants.

```c
// x in a0, y in a1
void swap(int *x, int *y)
{
    int temp_x = *x;
    int temp_y = *y;
    *x = temp_y;
    *y = temp_x;
}
```

```assembly
lw a4, 0(a0)
lw a5, 0(a1)
sw a5, 0(a0)
sw a4, 0(a1)
```

The two temporaries in the C do not become memory at all. Dereferencing is the load; the variables are the registers.

## Sequential data

Addresses count bytes, not elements, so walking an array of words means stepping by $4$.

:::example
```c
// h in x21, base address of A in x22
A[9] = h + A[8]
```

```assembly
lw x9, 32(x22)      # A[8], at base + 8*4
add x9, x21, x9
sw x9, 36(x22)      # A[9], at base + 9*4
```
:::

That factor of four is the scaling a compiler inserts silently for every subscript, and it is the reason pointer arithmetic in C is in units of the pointed-to type rather than in bytes.

:::note The source stores to the wrong slot
The source writes `sw x9, 46(x22)` for the store. `A[9]` is at offset $9 \times 4 = 36$; $46$ is not even a multiple of $4$ and so is not a word boundary at all.
:::
