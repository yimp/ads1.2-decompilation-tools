# Observed -zq diagnostic switches

These names and categories are inferred from diagnostic output of the supplied probe, compiled with tcc.exe -O2 -c. Build 805 and Build 848 produced the same nonblank diagnostic line counts after excluding the MFC shim status line.

| Switch | Observed output | Lines |
| --- | --- | ---: |
| -zqa | Function-definition syntax trees, FNDEF and Bind records | 48 |
| -zqb | Binder declarations, types, scope operations | 65 |
| -zqc | Common subexpression analysis and optimizer diagnostics | 112 |
| -zqd | No output observed | 0 |
| -zqe | No output observed | 0 |
| -zqf | Inline_Save, InlineRestore and function processing | 18 |
| -zqg | Intermediate code and control-flow diagnostics | 530 |
| -zqh | Intermediate code around structure splitting | 137 |
| -zqi | Source compilation announcement | 1 |
| -zqj | Intermediate code around structure splitting and related stages | 96 |
| -zqk | Backend instructions and machine-code emission | 66 |
| -zql | Lexical tokens (nextsym) | 68 |
| -zqm | No output observed | 0 |
| -zqn | No output observed | 0 |
| -zqo | Object output byte dump | 115 |
| -zqp | Preprocessor diagnostics | 61 |
| -zqq | Debug information and scope diagnostics | 88 |
| -zqr | Register flow, liveness and allocation | 408 |
| -zqs | No output observed | 0 |
| -zqt | Expression type analysis | 481 |
| -zqu | Compiler storage statistics | 35 |
| -zqv | Code generation phase and timing information | 70 |
| -zqw | No output observed | 0 |
| -zqx | No output observed | 0 |
| -zqy | Live registers and dead-result removal | 103 |
| -zqz | No output observed | 0 |
| -zq1 | Pragma state and named pragma values | 24 |
| -zq2 | Function complexity, leaf-function indications | 6 |
| -zq3 | Function and inline statistics | 7 |
| -zq4 | Data area setup information | 3 |

"No output observed" does not imply that a switch is unimplemented or has no effect.

## Useful combinations

| Switch | Use | Probe lines |
| --- | --- | ---: |
| -zqgrckv | Intermediate code, CSE, register allocation and backend diagnostics | 1120 |
| -zqg@sum | Focus detailed code-generation output on sum | 257 |
| -zqr@sum | Focus detailed register diagnostics on sum | 207 |
| -zqk4 | Backend diagnostics including branch estimates on the larger [long-branch probe](../experiments/thumb-long-branch/) | Not measured on the small probe |

For larger functions, CSE diagnostics may contain dominator analysis, available-expression scans and loop-invariant extraction. Register diagnostics may contain global interference edges, reference counts, simplification order and allocation or spill events. Not all internal allocator inputs are exposed by standard diagnostics.

The exact meaning of a flag may extend beyond the observed output. These are not supported public compiler interfaces, and the line counts should not be treated as a contract.
