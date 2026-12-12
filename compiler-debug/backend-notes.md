# Late code generation: observations and a caution

In examined Build 805 Thumb traces, physical register allocation is followed by stack lowering, address folding and other changes before machine-code emission. The final register use/order is therefore not completely predicted by coloring. A signed-byte access may fold two constant offsets into a register-offset load.

A previously captured independent typed probe (source and flags in [the local analysis fixture](../icode/fixtures/README.md)) produced strong static evidence of an argument-overwrite defect. For the path with unequal word_a and word_b, assuming a valid sufficiently large array from source, the fifth argument should be state[1]. The pre-emission flattened operations included, in order:

```text
ADDK 0,0,32
STRKa4 2,13,0
LDRBKs 2,0,8
```

The later emission instead used `MOVK 2,0,40; STRKa4 2,13,0; LDRBRs 2,0,2`. The corresponding machine code loaded state[1] into r2, then overwrote r2 with 40 before storing the fifth argument. This is incorrect for valid inputs with state[1] != 40. Observed in both assembly and ELF bytes, at -O2 with -Otime or -Ospace. The examined -O0/-O1 listings did not show the overwrite. Passing state[1] directly instead of binding `last` avoided it in the tested -O2 -Otime variant. This is not a general guarantee of a workaround.

The exact optimizer routine has not been identified, and no ARM runtime execution or general applicability to other builds has been established. The evidence locates the problem after allocation; a temporary-register hazard during late address folding is a hypothesis. This note documents existing findings rather than a new compiler investigation. For matching, reject candidates that change argument values or other semantics, even when their byte score improves. No modified compiler or output patches are needed for the documented observation.
