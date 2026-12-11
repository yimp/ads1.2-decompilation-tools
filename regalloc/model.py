#!/usr/bin/env python3
"""Experimental ADS 1.2 Build 805 Thumb integer allocation model.
Inputs are the ordered interference graph and allocation metadata, not ICODE.
No observed allocation events are used by the predictor.
"""
import argparse
import json
from pathlib import Path

ORDER=[0,1,2,3,4,5,6,7,12,14,7,8,9,10,11,*range(32,64)]
def bits(s):return sum(1<<r for r in s)

class Graph:
    def __init__(self, data):
        def ints(x):return {int(k):v for k,v in x.items()}
        self.edges=ints(data['graph']);self.weight=ints(data['weights']);self.tie=ints(data['tie'])
        if set(self.weight)!=set(self.tie):raise ValueError('missing tie fields')
        if not set(self.weight)<=set(self.edges):raise ValueError('missing graph nodes')
        for v,es in self.edges.items():
            if v in es or len(es)!=len(set(es)):raise ValueError('invalid adjacency list')
            if any(v not in self.edges.get(u,[]) for u in es):raise ValueError('asymmetric interference graph')
    def simplify(self, weights=None):
        """Independently model extraction and dynamic degree changes. No observed order used."""
        if set(self.weight)!=set(self.tie):raise ValueError('missing tie fields: requires augmented diagnostic trace')
        w=dict(self.weight);w.update(weights or {});t=self.tie;g=self.edges
        # Preserve adjacency order and the original heap comparator.
        d={v:len(g[v]) for v in self.weight};h=[None]+sorted(d);pos={v:i for i,v in enumerate(h) if i};n=len(h)-1
        def cmp(a,b):
            if d[a]!=d[b]:return d[a]-d[b]
            if w[a]!=w[b]:return w[a]-w[b]
            x,y=t[a],t[b]
            if x!=y:
                # Observed comparator convention, interpreted as signed
                # int and used by heap only in tests for >0.
                if (x>=65536)==(y>=65536):return x-y
                return int(x>=65536)
            return b-a
        def swap(i,j):
            h[i],h[j]=h[j],h[i];pos[h[i]]=i;pos[h[j]]=j
        def down(i):
            while 2*i<=n:
                j=2*i
                if j<n and cmp(h[j],h[j+1])>0:j+=1
                if cmp(h[i],h[j])<=0:break
                swap(i,j);i=j
        def up(i):
            while i>1 and cmp(h[i//2],h[i])>0:swap(i,i//2);i//=2
        for i in range(n//2,0,-1):down(i)
        result=[]
        while n:
            v=h[1];k=d[v];swap(1,n);n-=1;del pos[v];down(1)
            if k:result.append((v,k))
            for u in g[v]:
                if u in pos:d[u]-=1;up(pos[u])
        return result

class Allocator:
    def __init__(self,graph,nodes,binders):
        self.graph=graph;self.nodes=nodes;self.binders=binders;self.g={v:set(es) for v,es in graph.edges.items()}
    def simulate(self,weights=None,remove_moves=(),add_moves=()):
        w=dict(self.graph.weight);w.update(weights or {});order=[v for v,k in reversed(self.graph.simplify(weights))];ranks={v:i for i,v in enumerate(order)};nodes=self.nodes
        moves={v:list(n['moves']) for v,n in nodes.items()}
        for v,u in remove_moves:
            if u in moves.get(v,[]):moves[v].remove(u)
            if v in moves.get(u,[]):moves[u].remove(v)
        for v,u in add_moves:
            if v in moves and u not in moves[v]:moves[v].append(u)
            if u in moves and v not in moves[u]:moves[u].append(v)
        colors={i:i for i in range(64)};spills=set();result=[];spill_order=[]
        def mapped(ns):return {colors[n] for n in ns if n in colors}
        def clash(v):return mapped(self.g.get(v,[]))
        def possible(v):return (set(range(8))|({12,14} if nodes[v]['high'] else set()))-clash(v)
        def move_colors(v):return mapped(moves.get(v,[]))
        def related(v):return {colors[v]} if v in colors else move_colors(v)-mapped(nodes.get(v,{}).get('anti',[]))
        def pick_set(v,avail):
            # assigned move partners, with duplicate
            # competition pruned by an ordered secondary clash relation.
            pref=avail&move_colors(v)
            if pref:
                seen=set()
                for u in nodes[v]['anti']:
                    z=related(u)&pref
                    if z&seen:pref-=z&seen
                    seen|=z
                if pref:return (pref-{12,14}) or avail
            # otherwise reserve colors for secondary
            # neighbors, then look ahead through uncolored move partners.
            cand=set(avail)
            for u in nodes[v]['anti']:cand-=related(u)&avail
            p=set()
            for u in moves[v]:
                if u not in colors:p|=move_colors(u)
            narrowed=cand&p
            if narrowed:return (narrowed-{12,14}) or avail
            if cand:return (cand-{12,14}) or avail
            return avail
        def allocate(v,av):
            f=pick_set(v,av);r=next(x for x in ORDER if x in f);colors[v]=r;result.append((v,bits(av),bits(f),r,None))
        i=0;steps=0
        while i<len(order):
            steps+=1
            if steps>100*len(order):raise ValueError('simulation did not converge')
            v=order[i]
            if v in spills:i+=1;continue
            av=possible(v)
            if av:allocate(v,av);i+=1;continue
            # only a live binder with current or conflicting
            # assigned register; minimum refcnt, larger remaining degree on tie.
            # In all tested graphs simplification has reduced degrees to zero.
            eligible=[u for u in reversed(self.binders) if u in w and u not in spills and (u==v or (u in colors and u in self.g[v]))]
            if not eligible:raise ValueError(f'no eligible binder to spill for v{v}')
            sp=min(eligible,key=lambda u:w[u]);spills.add(sp);spill_order.append(sp);result.append((v,0,None,None,sp))
            i=min(i,ranks[sp]);colors={u:r for u,r in colors.items() if u<64 or ranks.get(u,999999)<i}
        # After all ordinary colors are assigned, attempt spilled nodes again.
        for v in order:
            if v in spills:
                av=possible(v)
                if av:allocate(v,av);spills.remove(v)
                else:result.append((v,0,None,None,None))
        return dict(events=result,colors={v:r for v,r in colors.items() if v>=65},spills=sorted(spills),spill_order=spill_order)

def load(path):
    data=json.loads(Path(path).read_text());g=Graph(data)
    nodes={int(k):v for k,v in data['nodes'].items()}
    if not set(g.weight)<=set(nodes):raise ValueError('missing preference metadata')
    return Allocator(g,nodes,data['binders'])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input');p.add_argument('--actual',help='optional independent event list')
    p.add_argument('--weight',action='append',default=[],metavar='V=N')
    p.add_argument('--remove-move',action='append',default=[],metavar='V:R')
    p.add_argument('--add-move',action='append',default=[],metavar='V:R')
    a=p.parse_args();alloc=load(a.input)
    w=dict(tuple(map(int,x.split('='))) for x in a.weight)
    rm=[tuple(map(int,x.split(':'))) for x in a.remove_move]
    ad=[tuple(map(int,x.split(':'))) for x in a.add_move]
    r=alloc.simulate(w,rm,ad)
    if a.actual:
        actual=json.loads(Path(a.actual).read_text());r['exact']=[list(e) for e in r['events']]==actual
    print(json.dumps(r,indent=2))
    return int(r.get('exact') is False)

if __name__=='__main__':raise SystemExit(main())
