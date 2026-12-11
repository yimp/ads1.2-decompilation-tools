# Matching utilities

Small independent tools for inspecting ADS 1.2 Thumb output. Python 3.9+; standard library only. Run the commands from this directory.

## Assembly comparison

    python3 asm_diff.py target.s candidate.s
    python3 asm_diff.py target.s candidate.s --ignore-labels

The report contains normalized instruction counts, matching blocks (via SequenceMatcher), and changed instruction spans. The optional label-insensitive mode ignores ordinary branch destinations and literal/ADR operands, but retains BL/BLX operands. Normalization deliberately collapses some flag-setting aliases, zero-offset addressing and ADD-to-MOV idioms. It does not parse arbitrary ARM assembly, resolve literal values or establish semantic equivalence. Unrecognized mnemonics and assembler directives are skipped. Use on ADS-style Thumb listings containing one instruction per line, preferably one function per input.

## Byte comparison

    python3 elf_diff.py target.o candidate.o --section .text
    python3 elf_diff.py target.o candidate.o --section i.target --candidate-section i.candidate
    python3 elf_diff.py target.bin candidate.bin --raw

With no explicit section, exactly one nonempty executable file-backed section must exist. The JSON report includes sizes, SHA-256, equal-offset byte count, difference runs (half-open offsets), and relocation records for each selected section. A byte score is the count of equal bytes at the same offset divided by the larger input size. It is sensitive to insertions and deletions. Exit status 0 means selected bytes and reported relocation records agree; 1 means differences were found.

The ELF reader supports little-endian ARM ELF32 with ordinary section tables. REL and RELA records are reported, not applied. REL addends remain in the section bytes. Even equal unrelocated bytes and reported records do not guarantee equal linked code. There is no hardcoded image base or private symbol naming convention. For a linked-byte comparison, supply raw function slices produced by your own linker or explicitly validated relocation process.

## Thumb layout

    python3 thumb_layout.py probe.o
    python3 thumb_layout.py candidate.o --section i.function

Inspect classic Thumb instructions and data using $t/$d mapping symbols:

- Code/data regions and instruction counts.
- Classic Thumb BL and immediate BLX encodings, including internal branches. Relocated branch destinations are left unresolved and the relocation records are included.
- PC-relative LDR literal references, their raw 32-bit values where in bounds, and associated relocations. A raw value is not necessarily an effective address or a complete constant-pool identity.
- Two observed ADS switch dispatch idioms: unsigned byte or halfword offsets, scaled by two and added to PC. Recognized tables include their entry encodings and section-relative destinations. Table ranges must lie in a data region and destinations must be recognized instruction starts.

This is a pattern-based layout inspector, not a disassembler or full CFG recovery tool. It needs intact mapping symbols, a word-aligned section base and classic Thumb encodings. Mixed ARM code, Thumb-2, other switch idioms and stripped objects are outside the tested scope. Unrecognized ADD pc,r3 sites are reported separately; other unrecognized dispatch forms may not be detected. Data regions can include padding, switch tables and literal pools: not every data region is necessarily a literal pool. No general pool-boundary recovery or relocation linker is provided.

## Reproduce the standalone probe

Copy probe.c to your isolated ADS working directory. Use your authorized compiler configuration; see the [Wibo guide](../wibo/README.md). Compile with the same options as the tested setup:

    tcc.exe -O2 -Otime -zo -apcs /rwpi/interwork/ropi -cpu ARM7EJ-S -fa -zc -c probe.c -o probe.o
    tcc.exe -O2 -Otime -zo -apcs /rwpi/interwork/ropi -cpu ARM7EJ-S -fa -zc -S probe.c -o probe.s

Run the layout inspector on the resulting object. With the tested Build 805, the probe produces a 128-byte executable section, 43 instructions, 10 long branch encodings, 2 literal loads, and a single 10-entry byte jump table. The external functions and data remain unresolved in the object; no application implementation or link is needed for this experiment.

## Tests and scope

    python3 -m unittest -v test_matching

Three offline tests cover byte differences, assembly normalization, and a hand-authored Thumb byte table. The tools were also tested on a freshly compiled standalone probe and on two private ADS objects from our earlier matching work. In the latter test, the layout tool recognized all 12 previously identified tables (264 entries) in both objects, with equal table encodings and destinations. A raw comparison of independently reconstructed function slices reproduced 10618/10732 equal bytes. Those application objects, symbols, source and reconstruction rules are not distributed.

Only source code and the small original C probe are included. These tools are intentionally narrower than a general ELF linker or decompiler.
