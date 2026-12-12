# Local ICODE analysis

Experimental tools for the pre-register-allocation text dumps from ADS 1.2 Build 805, Thumb integer code. Python 3.9+; standard library only. This is a local model, not a complete ICODE specification or CFG analysis.

## Usage

From this directory:

```sh
python3 -m unittest -v test_liveness
python3 liveness.py fixtures/block.txt --live-out 9,13 --observed fixtures/clashes.txt
```

Choose a single straight-line basic block from the last relevant pre-graph ICODE dump (`-zqgr@function`); include its optional `L<number>:` header and terminal unconditional `B`. Save the separately observed `Global register clash` records for audit. Supply the live-out register IDs independently, e.g. from a known successor or the corresponding `live(succ regs)` observation. The model does not infer the CFG or live-out. Do not feed it a whole trace, a conditional block, or post-allocation physical ICODE. See [pipeline notes](../compiler-debug/pipeline.md) and [opcodes](opcodes.md).

The predictor performs a backward dead-definition filter, forward copy-value identity tracking, and backward liveness. A definition clashes with a distinct simultaneously live value. The report contains live-in/out, kept operations, per-operation sets, copy relations and local virtual edges (IDs >=65, at least one locally defined endpoint, other endpoint local or live-in). `--observed` only projects the recorded graph and compares after prediction. A mismatch exits 1. A prediction can differ from a whole-function graph because an edge may also be created elsewhere.

The fixture is an excerpt from a previously captured standard Build 805 diagnostic run on a small independently written C probe, not a synthetic graph or a private application trace. See `fixtures/README.md` for the source and options. With live-out {9,13}, 21 parsed operations, 20 kept, live-in {9,13,65,86}, 19/19 projected edges matched, no missing or extra edges. Three additional private blocks yielded 70/70, 79/79 and 52/52; their inputs are not distributed. These are scoped checks, not independent whole-program accuracy estimates. Tests also cover synthetic copies, dead definitions, side effects and rejection of unsupported operations.

## Limitations

- Single block, ordinary nonvolatile memory; no memory alias analysis or safe source DCE. The removal filter is for this graph model only. Binder copies and ADCON slaves are treated as value identities in the observed forms.
- Only the listed opcode spellings and observed integer CALLK descriptors are supported; no conditional execution, floating point, register pairs, arbitrary stores or full ABI modeling. NOOP, stack-environment bookkeeping and terminal unconditional B are ignored. The physical conflict graph, compiler-specific preventive clashes, complete move/anti preferences, stack allocation, code generation and scheduling are not modeled.
- Virtual live-out-only values and nonlocal conflicts are outside the audited scope. The graph output is **not** a complete input for [regalloc/model.py](../regalloc/model.py); it lacks the full graph and allocation metadata.
- The input is assumed to be a well-formed diagnostic excerpt. Unknown opcodes raise errors; this parser is not a complete syntax validator. Do not use its output as a semantic-equivalence proof.
