#!/usr/bin/env python3
"""Generate a standalone C probe for Thumb conditional long branches."""
import argparse

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('count', type=int, help='number of calls in the conditional body')
a = p.parse_args()
if a.count < 1:
    p.error('count must be positive')
print('extern void f(int);\nvoid probe(int x) { if(x) {')
for i in range(a.count):
    print(f'f({i % 253});')
print('}\nf(255);\n}')
