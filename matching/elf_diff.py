#!/usr/bin/env python3
"""Compare raw binaries or unrelocated ELF section bytes at equal offsets."""
import argparse
import hashlib
import json
from itertools import groupby
from pathlib import Path
from elf_tools import ELF


def compare(a,b):
    runs = []
    for different, group in groupby(range(max(len(a),len(b))), lambda i:a[i:i+1] != b[i:i+1]):
        positions = list(group)
        if different:
            start,end = positions[0],positions[-1]+1
            runs.append(dict(start=start,end=end,target=a[start:end].hex(),candidate=b[start:end].hex()))
    equal = sum(x == y for x,y in zip(a,b))
    return dict(target_size=len(a),candidate_size=len(b),equal_bytes=equal,score=equal/max(len(a),len(b),1) if a or b else 1.0,exact=a==b,first_difference=runs[0]['start'] if runs else None,difference_runs=runs)


def load(path, section, raw):
    if raw:
        return Path(path).read_bytes(), None, []
    elf = ELF(path)
    i = elf.select(section)
    return elf.data(i),elf.names[i],elf.relocations(i)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('target');p.add_argument('candidate');p.add_argument('--raw',action='store_true')
    p.add_argument('--section');p.add_argument('--candidate-section')
    a = p.parse_args()
    if a.raw and (a.section or a.candidate_section):p.error('--raw cannot be combined with section names')
    x,xn,xr = load(a.target,a.section,a.raw)
    y,yn,yr = load(a.candidate,a.candidate_section or a.section,a.raw)
    result = compare(x,y)
    result.update(target_section=xn,candidate_section=yn,target_sha256=hashlib.sha256(x).hexdigest(),candidate_sha256=hashlib.sha256(y).hexdigest(),target_relocations=xr,candidate_relocations=yr,relocation_records_equal=xr==yr)
    print(json.dumps(result,indent=2))
    return int(not result['exact'] or xr!=yr)


if __name__=='__main__':raise SystemExit(main())
