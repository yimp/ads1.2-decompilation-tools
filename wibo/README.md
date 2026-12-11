# Running ADS command-line tools on Linux with Wibo

[Wibo](https://github.com/decompals/wibo) is a lightweight way to run supported 32-bit Windows command-line programs on Linux. ADS 1.2 uses an old MFC runtime that needs some additional compatibility work in this environment.

The included [MFC42 shim](mfc42-shim/) implements the small subset of the MFC ABI exercised by our compiler experiments. It is not a general replacement for MFC.

## Prerequisites

- Linux x86-64; Wibo 1.2.0 was tested.
- Clang and LLD (`clang` and `lld-link`) to build the shim.
- Your own lawfully obtained ADS command-line tools and authorized licensing configuration. No toolchain or license is included or supplied here.

## Build and use

Build the shim from this directory:

```sh
sh mfc42-shim/build.sh
```

Use a separate working directory containing your ADS command-line tools. Copy the generated `mfc42.dll` and the small source probe into that directory. Do not replace a system DLL or modify the original installation.

```sh
# Set these to your actual local paths.
ADS_WORK=/path/to/isolated/ads-work
WIBO=/path/to/wibo-x86_64

cp mfc42-shim/mfc42.dll mfc42-shim/probe.c "$ADS_WORK/"
cd "$ADS_WORK"

"$WIBO" tcc.exe -vsn
"$WIBO" tcc.exe -help
"$WIBO" tcc.exe -O2 -c probe.c -o probe.o
"$WIBO" tcc.exe -O2 -S probe.c -o probe.s
```

Configure an authorized FLEXlm license through the compiler's documented mechanism before compiling. Wibo 1.2.0 can access Linux absolute paths via its Windows `Z:\\` mapping; use the path syntax appropriate to your installation. Host-bound licensing may not work in another environment. The shim does not implement, replace, or bypass license checks.

Use Wibo's built-in CRT and Win32 implementations where applicable, rather than copying arbitrary Windows runtime DLLs into the working directory.

## Verified results

A freshly rebuilt shim was tested on Linux x86-64 with Wibo 1.2.0 and ADS 1.2 Build 805: version query, compilation to an ARM ELF32 relocatable object, and Thumb assembly output all completed successfully. Earlier experiments also exercised Build 848. Build identifiers are observations, not a guarantee of compatibility with all distributions.

For the included `add` probe, the compiler emitted:

```asm
ADD r0,r0,r1
BX  lr
```

The same shim has been used for repeated C-to-Thumb compilation and internal diagnostic experiments. Full ADS GUI support, full MFC compatibility and every toolchain component have not been validated.

## Troubleshooting

- A missing ordinal is reported as `[mfc-shim] unimplemented ordinal N`, followed by exit status 91. This is intentional; the shim must not silently fake unsupported behavior.
- The default build enables `SHIM_TRACE` to print call counts and flush the CRT streams at extension termination. Without this, compiler output was not always visible in the tested environment.
- License errors must be addressed through your authorized licensing configuration, not the shim.
