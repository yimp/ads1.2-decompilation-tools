# Thumb long-branch generation in ADS 1.2

Different builds of ADS 1.2 can generate different control-flow layouts for the same C source and optimization options. This matters when selecting a compiler for matching decompilation.

## Reproduce

Generate a C function containing a conditional block of external calls, followed by an unconditional call. Arguments cycle over small immediate values to keep the body regular. No application-specific input or implementation of the external function is needed for assembly output.

From this directory:

```sh
python3 generate.py 676 > probe676.c
python3 generate.py 677 > probe677.c
```

Copy these two source files to an isolated working directory containing your authorized compiler setup. Then run:

```sh
tcc.exe -O2 -Otime -S -zqk4 probe676.c -o probe676.s > probe676.log 2>&1
tcc.exe -O2 -Otime -S -zqk4 probe677.c -o probe677.s > probe677.log 2>&1
```

On Linux, prefix each compiler command with the absolute path to your Wibo executable as described in [the setup guide](../../wibo/README.md).

Inspect the assembly for BL to an internal label (for example a label beginning with L1.), rather than BL f. Inspect the logs for the first branch est line.

## Observations

Fresh runs using the supplied generator and unmodified compilers reporting Build 805 and Build 848:

| Calls in conditional body | First branch estimate | Internal BL in 805 | Internal BL in 848 |
| ---: | ---: | ---: | ---: |
| 675 | 4054 | 0 | 0 |
| 676 | 4060 | 0 | 0 |
| 677 | 4066 | 0 | 1 |
| 678 | 4072 | 0 | 1 |
| 800 | 4804 | 0 | 1 |

The branch estimate is an internal estimate, not necessarily the final encoded branch displacement.

For 677 calls, Build 848 begins with the equivalent of:

```asm
PUSH {r3,lr}
CMP  r0,#0
BNE  |L1.10|
BL   |L1.4072|
|L1.10|
MOV  r0,#0
BL   f
```

Build 805 instead starts with an ordinary conditional branch to a local label, and uses short-branch paths to reach the distant block. There is no BL to an internal label in the generated function.

The internal BL in the 848 output implements a control-flow transfer, not an ordinary source-level function call; the function has saved its incoming LR. A matching or control-flow analysis tool must not assume that every Thumb BL identifies a distinct called function.

## Limits

The observed transition is between estimated lengths 4060 and 4066 for this particular probe. It should not be treated as a universal architectural or compiler threshold. Both build identifiers are taken from the reported compiler version, not independent distribution provenance. This experiment does not modify compiler binaries or attempt to override licensing or code generation.

Build selection should be based on multiple reproducible code-generation characteristics rather than this one probe alone.
