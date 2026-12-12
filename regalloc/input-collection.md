# Input collection status

The standard `-zqr` dump provides the observed global clash graph, reference counts, simplification sequence and allocation/spill observations. `trace.py` extracts these fields. It does not expose all inputs required by `model.py`.

The tested Build 805 model also needs ordered adjacency, the extra heap tie field, per-node high-register eligibility, ordered secondary (anti) relations, ordered move partners and binder-list order. Candidate masks before/after narrowing are validation outputs, not required prediction inputs. The independent fixtures were collected using additional logging-only instrumentation in isolated copies of the compiler DLL; the ordinary compiler's output was compared to the diagnostic output. There is currently no distributed supported collector for arbitrary new programs. The instrumentation is build-specific and not included here; do not assume offsets or data layouts transfer to another build.

[Local ICODE analysis](../icode/) can predict a subset of virtual clash edges from a selected block and supplied live-out. It cannot yet supply a complete model input. Standard logs can still be used to inspect observed allocation and check simplification independently. See [model input schema](README.md).
