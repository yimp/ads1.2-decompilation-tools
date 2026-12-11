# Experimental MFC42 ABI shim

A narrow, independently implemented compatibility layer for ADS command-line compiler experiments under Wibo. It is not Microsoft's MFC implementation and is not a general MFC runtime.

## Build

Run `sh build.sh` with Clang and LLD available on Linux. The output is a 32-bit PE DLL named `mfc42.dll`. The compiler targets i686 Windows MSVC ABI, including the required x86 calling conventions.

- `shim.c`: minimal CString and extension-module state operations.
- `exports.def`: observed ordinal export surface (201 entries).
- `stubs.s`: 192 unimplemented ordinal traps, which print a diagnostic and exit with status 91.
- `crt.def`: import-library definitions for the CRT functions used by the shim.
- `build.sh`: build script; `CLANG` and `LLD_LINK` can be overridden.
- `probe.c`: small compiler smoke test.

Seven ordinal implementations (342, 540, 800, 860, 1168, 1182, 1253) are provided in C, and two ordinals (1151, 1193) forward to Kernel32. The remaining ordinals are deliberately unsupported. CString semantics, module state, memory management, and thread safety are limited. Use only in a disposable, isolated CLI test environment.

See [the Wibo setup guide](../README.md) for usage and tested scope. This directory contains source only, not any original vendor binaries, proprietary runtime code, Wibo executable, or license files.
