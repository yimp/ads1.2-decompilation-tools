#!/usr/bin/env python3
"""Experimental local virtual-register interference model for ADS Thumb ICODE."""
import argparse
import json
import re
from pathlib import Path
from parser import parse_block


def analyze(ops, live_out, first_virtual=65):
    """Predict local virtual edges using supplied live-out; no graph input.

    Assume ordinary nonvolatile operations and the observed value-copy forms.
    Do not use this to eliminate real source operations or prove equivalence.
    """
    live_out = set(live_out)
    live = set(live_out)
    kept = []
    for op in reversed(ops):
        d, u = set(op.defs), set(op.uses)
        if op.effect or d & live:
            kept.append(op)
            live = (live - d) | u
    kept.reverse()
    values = {}
    serial = 0

    def value(r):
        nonlocal serial
        if r not in values:
            serial += 1
            values[r] = serial
        return values[r]

    snapshots = []
    for op in kept:
        for r in op.uses:
            value(r)
        old = value(op.copy[1]) if op.copy else None
        for r in op.defs:
            if op.copy and r == op.copy[0]:
                values[r] = old
            else:
                serial += 1
                values[r] = serial
        snapshots.append(dict(values))
    live = set(live_out)
    edges, copies, steps = set(), set(), []
    local = {r for op in kept for r in op.defs if r >= first_virtual}
    for op, ids in reversed(list(zip(kept, snapshots))):
        d, u = set(op.defs), set(op.uses)
        after = sorted(live)
        for r in d:
            for s in live - {r}:
                if min(r, s) >= first_virtual and ids.get(r) != ids.get(s):
                    edges.add(tuple(sorted((r, s))))
        if op.copy and op.copy[0] != op.copy[1]:
            copies.add(tuple(sorted(op.copy)))
        live = (live - d) | u
        steps.append(dict(line=op.line, opcode=op.opcode, live_before=sorted(live), live_after=after))
    scope = local | {r for r in live if r >= first_virtual}
    edges = {e for e in edges if set(e) <= scope and set(e) & local}
    return dict(parsed_operations=len(ops), kept_operations=len(kept), live_in=sorted(live),
                live_out=sorted(live_out), local_virtuals=sorted(local), scope=sorted(scope),
                edges=sorted(edges), copies=sorted(copies), steps=list(reversed(steps)))


def observed_edges(text, result):
    """Read separately recorded clash lines; project to the prediction scope."""
    local, scope = set(result['local_virtuals']), set(result['scope'])
    graph = {}
    for line in text.splitlines():
        m = re.fullmatch(r'[rv](\d+)(?: refcnt \d+(?: tie \d+)?)? clashes with:(.*)', line.strip())
        if m:
            graph[int(m[1])] = set(map(int, re.findall(r'r(\d+)', m[2])))
    if not graph:
        raise ValueError('no observed clash records')
    return {tuple(sorted((r, s))) for r in local for s in graph.get(r, ()) if s in scope and r != s}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('block', type=Path)
    p.add_argument('--live-out', required=True, help='comma-separated integer IDs; empty for none')
    p.add_argument('--observed', type=Path, help='separate clash listing for optional audit')
    a = p.parse_args()
    live = [int(v) for v in a.live_out.split(',') if v.strip()]
    result = analyze(parse_block(a.block.read_text()), live)
    if a.observed:
        actual = observed_edges(a.observed.read_text(), result)
        predicted = set(result['edges'])
        result['audit'] = dict(predicted=len(predicted), observed=len(actual), matching=len(predicted & actual),
                               missing=sorted(actual - predicted), extra=sorted(predicted - actual))
    print(json.dumps(result, indent=2))
    return int(bool(result.get('audit', {}).get('missing') or result.get('audit', {}).get('extra')))


if __name__ == '__main__':
    raise SystemExit(main())
