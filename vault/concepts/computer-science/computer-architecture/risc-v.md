---
title: RISC-V
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, reference]
status: draft
sources: ["src:962058ad9f", "src:023660fe13"]
---

# RISC-V

> An open standard instruction set architecture, and the cleanest place to see what an instruction set actually is.

RISC-V is an open ISA out of the University of California, Berkeley, built on the RISC principles the rest of this page and its siblings work through. Everything here uses the `RV32` variant, where a register holds $32$ bits.

:::note 2010, not 1981
The source dates RISC-V to "1981". Berkeley's *RISC project* began then, producing RISC-I and RISC-II; RISC-V is the fifth generation of that line, which is where the "V" comes from, and its own design started in 2010. The 1981 date belongs to the ancestry, not the ISA.
:::

## CISC versus RISC

Until about 1986 most manufacturers built **CISC** designs, complex instruction set computers, of which Intel's x86 is the example everyone has met. The complexity bought expressive instructions and cost chip area, design time, and the ability to improve quickly.

**RISC**, reduced instruction set computers, went the other way: a small set of simple instructions, with the complexity pushed into the compiler. MIPS, ARM, SPARC and RISC-V are all in this family.

If almost everything a person touches runs x86, is it all running the losing design? No, and the answer is the interesting part. Early x86 chips really were CISC. Modern ones are **hybrids**: they accept the CISC instruction set for backward compatibility, because the software exists, and internally decode each instruction into RISC-like micro-operations that the core actually executes. The instruction set stayed; the machine underneath did not.

## Extensions

RISC-V is deliberately small, and grows by **extension**, so a manufacturer implements only what the part needs rather than carrying instructions it will never support.

| Name | Description | Instructions |
| --- | --- | --- |
| RVWMO | Weak memory ordering | |
| RV32I | Base integer instruction set, 32-bit | 40 |
| RV32E | Base integer instruction set (embedded), 32-bit, 16 registers | 40 |
| RV64I | Base integer instruction set, 64-bit | 15 |
| RV128I | Base integer instruction set, 128-bit | 15 |
| M | Integer multiplication and division | 8 (RV32) |
| A | Atomic instructions | 11 (RV32) |
| F | Single-precision [[floating-point]] | 26 (RV32) |
| D | Double-precision floating-point | 26 (RV32) |
| Q | Quad-precision floating-point | 28 (RV32) |
| Zicsr | Control and status registers | 6 |
| Zifencei | Instruction-fetch fence | 1 |
| G | Shorthand for the `IMAFDZicsr_Zifencei` base and extensions | |
| C | Compressed instructions | 40 |
| B | Bit manipulation | 43 |
| V | Vector operations | 187 |
| K | Scalar cryptography | 49 |
| H | Hypervisor | 15 |
| S | Supervisor-level instructions | 4 |
| L | Decimal floating-point | |
| J | Dynamically translated languages | |
| T | Transactional memory | |
| P | Packed-SIMD instructions | |
| N | User-level interrupts | 3 |
| Zam | Misaligned atomics | |
| Ztso | Total store ordering | |

:::note `RV32IG` says one thing twice
The source picks `RV32IG` as its target and calls it "equivalent to `RV32IMAFD`". Two things are off. `G` already contains `I`, so the `I` is redundant and the usual spelling is `RV32G`. And `G` is more than `IMAFD`: it is `IMAFDZicsr_Zifencei`, so it also brings the control and status registers and the instruction-fetch fence.

The source's screenshot carries version and ratification-status columns, which are dropped here. They were a snapshot of a moving target, and several have since changed; the names and descriptions are what the page is actually using.
:::

## Register layout

RISC-V has $32$ integer registers, $16$ in the embedded variant, and with the floating-point extension a separate bank of $32$ floating-point registers. In `RV32` each holds $32$ bits.

These are the only place the CPU can compute. It cannot operate on data sitting in main memory, so anything to be manipulated must first be brought into a register, which is what the [[risc-v-data-transfer|load and store instructions]] are for.

Registers are uniform in hardware and conventional in use. The convention is the ABI, and following it is what lets separately compiled code call into other code. The most important entry is the first: `x0` is hardwired to zero, always, and writes to it are discarded.

| Register | Name | Description | Saved by |
| --- | --- | --- | --- |
| `x0` | `zero` | Always zero | |
| `x1` | `ra` | Return address | Caller |
| `x2` | `sp` | Stack pointer | Callee |
| `x3` | `gp` | Global pointer | |
| `x4` | `tp` | Thread pointer | |
| `x5` | `t0` | Temporary / alternate return address | Caller |
| `x6`-`x7` | `t1`-`t2` | Temporary | Caller |
| `x8` | `s0`/`fp` | Saved register / frame pointer | Callee |
| `x9` | `s1` | Saved register | Callee |
| `x10`-`x11` | `a0`-`a1` | Function argument / return value | Caller |
| `x12`-`x17` | `a2`-`a7` | Function argument | Caller |
| `x18`-`x27` | `s2`-`s11` | Saved register | Callee |
| `x28`-`x31` | `t3`-`t6` | Temporary | Caller |
| `f0`-`f7` | `ft0`-`ft7` | Floating-point temporaries | Caller |
| `f8`-`f9` | `fs0`-`fs1` | Floating-point saved registers | Callee |
| `f10`-`f11` | `fa0`-`fa1` | Floating-point arguments / return values | Caller |
| `f12`-`f17` | `fa2`-`fa7` | Floating-point arguments | Caller |
| `f18`-`f27` | `fs2`-`fs11` | Floating-point saved registers | Callee |
| `f28`-`f31` | `ft8`-`ft11` | Floating-point temporaries | Caller |

The **saved by** column is the contract that makes [[risc-v-procedure-calls|procedure calls]] work: a *caller-saved* register may be destroyed by any call, so a caller that still needs it must spill it first; a *callee-saved* register must come back unchanged, so a callee that wants to use it must save and restore it.

## Pseudo-instructions

Assemblers accept **pseudo-instructions**, which are not in the ISA at all. Each is an alias the assembler rewrites into one or two real instructions, and they exist because the real encoding is frequently unreadable: `addi rd, x0, imm` is how a constant is loaded, but `li rd, imm` is what it means.

| Pseudo-instruction | Base instruction(s) | Meaning |
| --- | --- | --- |
| `li rd, imm` | `addi rd, x0, imm` | Load immediate |
| `la rd, symbol` | `auipc rd, D[31:12]+D[11]` then `addi rd, rd, D[11:0]` | Load absolute address, where `D = symbol - pc` |
| `mv rd, rs` | `addi rd, rs, 0` | Copy register |
| `not rd, rs` | `xori rd, rs, -1` | One's complement |
| `neg rd, rs` | `sub rd, x0, rs` | Two's complement |
| `bgt{u} rs, rt, offset` | `blt{u} rt, rs, offset` | Branch if greater than |
| `ble{u} rs, rt, offset` | `bge{u} rt, rs, offset` | Branch if less than or equal |
| `b{eq&#124;ne}z rs, offset` | `b{eq&#124;ne} rs, x0, offset` | Branch if equal / not equal to zero |
| `b{ge&#124;lt}z rs, offset` | `b{ge&#124;lt} rs, x0, offset` | Branch if greater-or-equal / less than zero |
| `b{le&#124;gt}z rs, offset` | `b{ge&#124;lt} x0, rs, offset` | Branch if less-or-equal / greater than zero |
| `j offset` | `jal x0, offset` | Unconditional jump |
| `call offset` | `jal ra, offset` | Call subroutine (near) |
| `ret` | `jalr x0, 0(ra)` | Return from subroutine |
| `nop` | `addi x0, x0, 0` | No operation |

Almost every one of them leans on `x0`. Copying a register is adding zero; negating is subtracting from zero; comparing against zero is comparing against the register that is zero; doing nothing is adding zero to the register that discards writes. That one hardwired register is what lets the ISA stay as small as it does.

The `la` entry is the exception, and it is the interesting one: the $+\,$`D[11]` in the upper half compensates for the sign extension the following `addi` will apply to `D[11:0]`. The same correction is described on [[risc-v-arithmetic-and-logic]].
