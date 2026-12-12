# Reading ADS diagnostic stages

Observed on ADS 1.2 Build 805 Thumb integer code. This is a practical trace map rather than a definitive compiler pass ordering. Many dumps repeat or interleave, depending on the flags and function.

```sh
tcc.exe -O2 -Otime -zo -apcs /rwpi/interwork/ropi -cpu ARM7EJ-S -fa -zc -c -zqgrkv@probe probe.c -o probe.o > probe.log 2>&1
```

| Observation | What to inspect |
| --- | --- |
| Early ICODE / block dumps | expression lowering, virtual IDs, control flow and variable bindings |
| Repeated optimized ICODE dumps / CSE notes | shared addresses, anonymous binders, value reuse |
| Last pre-graph block dump | local defs, uses, value copies and successor live sets |
| Global register clash | observed interference and reference counts |
| Allocating ... registers | dynamic degree/order, coloring and spill events |
| After regalloc | assigned physical registers before late code generation |
| Flattened form | stack offsets and lowered operations before final emission |
| Offset-tagged emission records | final instruction selection and address folding |

Use [local ICODE analysis](../icode/) for supported straight-line blocks, and [register allocation tools](../regalloc/) for the observed graph and allocator. A raw standard trace is not a complete input for the coloring model. See [input collection limits](../regalloc/input-collection.md).

For a mismatch, first compare actual section bytes and relocation information. If a register differs already after allocation, inspect the pre-graph binders, liveness and observed coloring. If the assignment is correct before emission, inspect the late stages instead. PC-relative literal references need their actual load/add positions and relocation context. Do not treat equal-looking operands or equal raw literal values as proof of equal addresses. Compare ordinary and diagnostic builds before drawing conclusions. See [backend notes](backend-notes.md) and [matching tools](../matching/).
