#!/usr/bin/env python3
"""Probe ADS diagnostic flags without modifying the compiler."""
import argparse
import hashlib
import json
from pathlib import Path
import string
import struct
import subprocess


def sections(path):
    """Return file-backed executable ELF32 little-endian section fingerprints."""
    data = path.read_bytes()
    if data[:6] != b'\x7fELF\x01\x01':
        raise ValueError('expected little-endian ELF32')
    h = struct.unpack_from('<16sHHIIIIIHHHHHH', data)
    if h[2] != 40:
        raise ValueError('expected EM_ARM')
    off, size, count, names = h[6], h[11], h[12], h[13]
    if size < 40 or not count or names >= count:
        raise ValueError('unsupported section table')
    table = [struct.unpack_from('<10I', data, off + i * size) for i in range(count)]
    n = table[names]
    strings = data[n[4]:n[4] + n[5]]
    result = []
    for s in table:
        if s[2] & 4 and s[1] != 8:
            name = strings[s[0]:].split(b'\0', 1)[0].decode(errors='replace')
            payload = data[s[4]:s[4] + s[5]]
            if len(payload) != s[5]:
                raise ValueError('truncated section')
            result.append(dict(name=name, size=len(payload), sha256=hashlib.sha256(payload).hexdigest()))
    if not result:
        raise ValueError('no executable sections')
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workdir', required=True, type=Path, help='isolated ADS working directory')
    p.add_argument('--wibo', type=Path, help='optional Wibo executable')
    p.add_argument('--compiler', default='tcc.exe', help='compiler relative to workdir, or absolute path')
    p.add_argument('--out', required=True, type=Path, help='new output directory (must not exist)')
    p.add_argument('--source', type=Path, default=Path(__file__).with_name('probe.c'))
    p.add_argument('--flag', action='append', help='override sweep; repeat as --flag=-zqg')
    p.add_argument('--timeout', type=float, default=15)
    a = p.parse_args()
    work = a.workdir.resolve()
    compiler = (work / a.compiler).resolve()
    source = a.source.resolve()
    if not compiler.is_file() or not source.is_file():
        p.error('compiler or source not found')
    out = a.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    cmd = [str(a.wibo.resolve()), str(compiler)] if a.wibo else [str(compiler)]
    flags = a.flag or ['-zq' + c for c in string.ascii_lowercase + '1234'] + ['-zqgrckv', '-zqg@sum', '-zqr@sum']
    rows = []
    obj = out / 'probe.o'
    baseline = None
    for i, flag in enumerate([''] + flags):
        obj.unlink(missing_ok=True)
        log = out / f'{i:02d}.log'
        args = cmd + ['-O2', '-c', str(source), '-o', str(obj)] + ([flag] if flag else [])
        with log.open('wb') as f:
            try:
                rc = subprocess.run(args, cwd=work, stdout=f, stderr=subprocess.STDOUT, timeout=a.timeout).returncode
            except subprocess.TimeoutExpired:
                rc = 'timeout'
        lines = [l for l in log.read_text(errors='replace').splitlines() if l.strip() and not l.startswith('[mfc-shim]')]
        fingerprint = None
        if rc == 0 and obj.is_file():
            try:
                fingerprint = sections(obj)
            except (ValueError, struct.error, IndexError):
                pass
        if i == 0:
            baseline = fingerprint
        equal = fingerprint == baseline if fingerprint is not None and baseline is not None else None
        row = dict(flag=flag or '(none)', rc=rc, diagnostic_lines=len(lines), executable_sections=fingerprint, same_executable_bytes=equal, log=log.name)
        rows.append(row)
        print(row['flag'], rc, len(lines), equal, flush=True)
        if i == 0 and baseline is None:
            break
    (out / 'results.json').write_text(json.dumps(rows, indent=2) + '\n')
    return int(baseline is None)


if __name__ == '__main__':
    raise SystemExit(main())
