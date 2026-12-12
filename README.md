# ADS 1.2 Decompilation Tools

Tools, experiments, and research notes to assist in the matching decompilation of programs compiled with ARM ADS 1.2.

This is a collection of small utilities and reverse-engineering observations, not a complete decompiler.

## Contents

- [Running ADS command-line tools on Linux with Wibo](wibo/README.md)
- [Experimental MFC42 compatibility shim](wibo/mfc42-shim/)
- [Internal compiler diagnostics and flag sweep](compiler-debug/)
- [Thumb long-branch generation: Build 805 vs. 848](experiments/thumb-long-branch/)
- [Compiler pipeline and late code generation notes](compiler-debug/pipeline.md)
- [ICODE reference, binder/CSE observations and local liveness model](icode/)
- [Experimental Thumb integer register allocator model](regalloc/)
- [Assembly, ELF byte comparison and Thumb layout utilities](matching/)

## Scope

The focus is on reproducing compiler output, inspecting code generation, and understanding the behavior of the ADS 1.2 compiler. Tools and notes may be experimental and specific to a compiler build or target architecture.

This repository does not distribute ADS, Microsoft runtime binaries, Wibo binaries, or license files. Use your own lawfully obtained tools and authorized license configuration. The compatibility shim does not change compiler licensing or optimization behavior.

This is an independent research project, not an official Arm or Microsoft project.
