# Internal compiler diagnostics

ADS 1.2 has undocumented diagnostic switches that expose intermediate compiler stages. They are particularly useful when matching code: instead of guessing from the final assembly alone, inspect the intermediate code, common subexpressions, register conflicts and backend decisions.

The interpretations here are based on observed compiler output, not an official specification. See [the flag reference](flags.md) for the observed output of each switch.

## Quick start

Use a working compiler installation with your own authorized configuration. For Linux, see [the Wibo setup](../wibo/README.md).

For a native command-line environment, run the following from an isolated compiler working directory, with a local copy of probe.c:

```sh
tcc.exe -O2 -c probe.c -o probe.o -zqg
tcc.exe -O2 -c probe.c -o probe.o -zqr
tcc.exe -O2 -c probe.c -o probe.o -zqgrckv@sum
```

Letters can be combined after -zq. The @function suffix restricts detailed function-specific tracing; some front-end and global diagnostics can still appear.

## Automated sweep

Python 3.9 or later; no third-party Python modules required.

From this directory on Linux:

```sh
python3 sweep.py --workdir /path/to/ads-work --wibo /path/to/wibo --out debug-results
```

On Windows, omit --wibo and set --workdir to the local ADS working directory. The compiler defaults to tcc.exe. For a smaller experiment:

```sh
python3 sweep.py --workdir /path/to/ads-work --wibo /path/to/wibo --out focused-results --flag=-zqr@sum --flag=-zqc
```

Use --source to supply a different C source. The output directory must be new; logs and a JSON summary are written there. Each trial reuses the same object pathname, deleting the previous object before compilation. Only the last successful trial's object (if still present) is retained; the executable section fingerprints for each trial are recorded in results.json. A failed baseline stops the sweep with a nonzero exit status. Later failures and timeouts are recorded in JSON.

The comparison uses hashes of file-backed executable sections of little-endian ARM ELF32 objects. It does not compare relocation semantics, non-executable sections, debug records, or linked machine code. Identical executable bytes alone do not establish semantic equivalence.

## Reproduced results

The supplied three-function probe was freshly tested with unmodified compilers reporting Build 805 and Build 848 under Wibo 1.2.0. Both produced the same results:

- All 30 single-character switches (a-z, 1-4) compiled successfully; 22 produced observable diagnostic output.
- The combined grckv switch and the two focused switches g@sum and r@sum compiled successfully.
- All 34 runs per build, including the baseline, produced the same 32-byte .text section, SHA-256 f72d430dc926dc2785ea8401c7267d5df3400c0dfd7ec21efdbec4979e089499.

These observations apply only to this probe and the tested configurations. Other flags, optimization levels, input programs, or compiler builds may behave differently. Always verify executable bytes against an uninstrumented baseline before relying on diagnostics for matching. Raw diagnostic logs may contain local paths or proprietary source information; review them before sharing.

No compiler executable, generated object, original application source, raw trace, or license file is included.

## Further reading

- [Diagnostic stage map](pipeline.md)
- [Late code generation notes](backend-notes.md)
- [ICODE local liveness analysis](../icode/)
