#!/usr/bin/env python3
"""Read the first allocation region in a single-function ADS -zqr trace."""
import argparse
import json
import re
from pathlib import Path


def parse(path):
    lines=Path(path).read_text(errors='replace').splitlines()
    start=next(i for i,l in enumerate(lines) if l.startswith('Global register clash'))
    end=next(i for i in range(start,len(lines)) if lines[i].startswith('Allocating '))
    stop=next((i for i in range(end,len(lines)) if lines[i]=='After regalloc'),len(lines))
    graph={};weights={};tie={};order=[];events=[]
    for l in lines[start:end]:
        m=re.match(r'[rv](\d+)(?: refcnt (\d+)(?: tie (\d+))?)? clashes with:(.*)',l)
        if not m:continue
        v=int(m[1]);graph[v]=list(map(int,re.findall(r'r(\d+)',m[4])))
        if m[2] is not None:weights[v]=int(m[2])
        if m[3] is not None:tie[v]=int(m[3])
    for l in lines[end:stop]:
        m=re.match(r'Register (\d+) clashes with (\d+) others',l)
        if m:order.append(tuple(map(int,m.groups())))
        m=re.match(r'Now allocate (\d+) to (\d+): miss',l)
        if m:events.append(['allocate',int(m[1]),int(m[2])])
        m=re.match(r'Unable to allocate v(\d+)\((\d+)\): to miss',l)
        if m:events.append(['fail',int(m[1]),int(m[2])])
        m=re.match(r'\s*spill: (.*), v(\d+)\(r(-?\d+):(\d+)\), cost = (\d+)',l)
        if m:events.append(['spill',int(m[2]),int(m[3]),int(m[4]),int(m[5])])
    if not weights or not order:raise ValueError('no usable virtual graph or simplification order')
    return dict(graph=graph,weights=weights,tie=tie,order=order,events=events)


def audit(data):
    """Check observed simplification degree and minimum-weight conditions, not exact prediction."""
    graph={v:set(es) for v,es in data['graph'].items()};w=data['weights']
    active=set(graph);errors=[]
    for v,k in data['order']:
        if v not in active or v not in w:
            errors.append([v,'missing or repeated node']);continue
        candidates=[(len(graph[u]&active),w[u]) for u in active if u in w]
        degree=len(graph[v]&active)
        if degree!=k or (degree,w[v])!=min(candidates):errors.append([v,k,degree,w[v],min(candidates)])
        active.remove(v)
    return dict(virtual_nodes=len(w),observed_steps=len(data['order']),errors=errors,
                remaining_virtuals=sorted(active&set(w)),tie_fields=len(data['tie']))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('trace');p.add_argument('--out',type=Path);a=p.parse_args()
    data=parse(a.trace);result=audit(data);print(json.dumps(result,indent=2))
    if a.out:a.out.write_text(json.dumps(data,indent=2)+'\n')
    return int(bool(result['errors']))

if __name__=='__main__':raise SystemExit(main())
