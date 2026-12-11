#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${CLANG:=clang}" "${LLD_LINK:=lld-link}"
"$LLD_LINK" /lib /def:crt.def /machine:x86 /out:crt.lib
"$CLANG" -target i686-pc-windows-msvc -O1 -ffreestanding -fno-stack-protector -DSHIM_TRACE -c shim.c -o shim.obj
"$CLANG" -target i686-pc-windows-msvc -c stubs.s -o stubs.obj
"$LLD_LINK" /dll /noentry /machine:x86 /nodefaultlib /safeseh:no /def:exports.def shim.obj stubs.obj crt.lib /out:mfc42.dll
