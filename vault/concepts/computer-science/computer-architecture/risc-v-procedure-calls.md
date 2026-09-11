---
title: RISC-V Procedure Calls
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, reference]
status: draft
sources: ["src:58ce98ee8a"]
---

# RISC-V Procedure Calls

> Thirty-two registers, and every procedure wants all of them.

A procedure is the main tool for making code reusable and for hiding detail behind an interface. Underneath, calling one is six steps:

1. put the arguments somewhere the callee can find them;
2. transfer control to the callee;
3. acquire whatever storage the callee needs;
4. do the work;
5. put the result somewhere the caller can find it;
6. return control to the caller.

Steps 1 and 5 are the registers `x10`-`x17`, the `a0`-`a7` of the [[risc-v#register-layout|ABI]], with `a0` and `a1` doubling as the return values. Step 6 needs the address to come back to, and that is `x1`, `ra`, written automatically by the `jal` instruction that performed step 2:

```assembly
jal x1, Label
```

None of this is enforced by the hardware. Registers are interchangeable in silicon; the assignment above is a **convention**, and it is what lets code compiled by one person call code compiled by another.

## Running out of registers

Eight argument registers are not always enough, and a procedure usually needs working space besides. It may use any register it likes, provided it cleans up: **spill** the register to memory on entry, restore it before returning.

The memory used for this is the **stack**, tracked by the stack pointer `x2`, `sp`. The stack grows from high addresses *downward*, so making room means **subtracting** from `sp`, and releasing it means adding back.

Which registers need this treatment is the other half of the convention:

- `x5`-`x7` and `x28`-`x31`, the temporaries `t0`-`t6`, are **caller-saved**. A callee may destroy them freely. A caller that still wants their contents must save them itself before calling.
- `x8`-`x9` and `x18`-`x27`, the saved registers `s0`-`s11`, are **callee-saved**. A caller may assume they survive a call, so a callee that wants to use one must save and restore it.

The split exists because neither discipline alone is good enough. Saving everything at every call is wasteful when most values are dead; saving nothing forces the caller to assume the worst. Two classes let the compiler put short-lived values in temporaries and long-lived ones in saved registers, and pay only for what actually crosses a call.

:::example A leaf procedure
```c
// g in x10, h in x11, i in x12, j in x13
int leaf(int g, int h, int i, int j) {
    int f;
    f = (g + h) - (i + j);
    return f;
}
```

```assembly
leaf:
    addi sp, sp, -12        # make space on stack for 12 bytes, 3 x 32 bits
    sw x5, 8(sp)            # save x5
    sw x6, 4(sp)            # save x6
    sw x7, 0(sp)            # save x7
    add x5, x10, x11        # x5 <- g + h
    add x6, x12, x13        # x6 <- i + j
    sub x7, x5, x6          # x7 <- x5 - x6
    addi x10, x7, 0         # write result to x10 <- x7
    lw x7, 0(sp)            # restore x7
    lw x6, 4(sp)            # restore x6
    lw x5, 8(sp)            # restore x5
    addi sp, sp, 12         # adjust stack
    jalr x0, 0(x1)          # return to caller
```

The saving here is deliberately unnecessary, and the source says so: `x5`-`x7` are temporaries, so a callee is entitled to clobber them without ceremony. The listing spills them anyway to show the shape of a prologue and epilogue, which is worth seeing before it is needed.

The return is `jalr x0, 0(x1)`: jump to the address in `ra`, and throw the new link away by writing it to `x0`. That is the `ret` pseudo-instruction.
:::

:::note Real frames are 16-byte aligned
The `-12` and, below, `-8` keep the examples small and readable, but the RISC-V calling convention requires `sp` to stay aligned to $16$ bytes at every call. A real compiler would round both frames up to $16$.
:::

## Nested and recursive procedures

A procedure that calls nothing is a **leaf**, and leaves are rare. The moment a procedure calls another, the conflict becomes unavoidable: if $A$ holds its argument in `x10` and its return address in `x1`, then calling $B$ overwrites both, because `jal` writes `x1` and $B$'s arguments go in `x10`.

There is no way around this, only a discipline for it. Whatever the procedure still needs after the call goes on the stack before the call and comes back off after it.

To keep local references stable while `sp` moves, some compilers also maintain a **frame pointer** in `x8`, `fp`. `sp` shifts whenever the frame grows or arguments are pushed; `fp` is set once on entry and does not move, so every local variable sits at a fixed offset from it.

![Three stack diagrams: the stack before a call with sp and fp together, the caller pushing arguments so that sp has moved below them, and the callee's frame with the saved old_fp, saved prologue variables and locals, fp pointing at the frame base and sp at its bottom.](../../../assets/risc-v-procedure-calls/frame-pointer.jpeg)

The saved `old_fp` in the middle of each frame is what makes the frames a linked list, which is what a debugger walks to print a stack trace.

:::example Recursion
```c
int fact(int n)
{
    if (n < 1)
        return 1;
    else
        return n * fact(n-1);
}
```

```assembly
fact:
    addi sp, sp, -8     # make space for 8 bytes
    sw x1, 4(sp)        # save return address
    sw x10, 0(sp)       # save n
    addi x11, x10, -1   # x11 <- n - 1
    bge x11, zero, L1   # if (n - 1 >= 0), goto L1
    addi x10, zero, 1   # x10 <- 1 (retval)
    addi sp, sp, 8      # adjust stack
    jalr zero, 0(x1)    # return
L1:
    addi x10, x10, -1   # x10 <- n - 1
    jal x1, fact        # call fact(n-1)
    addi t1, x10, 0     # t1 <- fact(n-1)
    lw x10, 0(sp)       # restore n
    lw x1, 4(sp)        # restore return address
    addi sp, sp, 8      # adjust stack pointer
    mul x10, x10, t1    # x10 <- n * t1 (retval)
    jalr zero, 0(x1)    # return
```

The two things pushed on entry are exactly the two the recursive call will destroy: `x10`, holding `n`, and `x1`, holding where to return to. Everything else the procedure uses is dead by the time the call happens.

Note that the base case still pops the frame it pushed before returning. A prologue without a matching epilogue on *every* exit path leaks stack, and with recursion it leaks once per level.
:::

The stack is doing the real work here. Each level of recursion gets its own copy of `n` and its own return address because each level pushes its own frame, and the depth of the recursion is the depth of the stack, which is why runaway recursion shows up as a stack overflow rather than as a wrong answer.
