#!/usr/bin/env python3
"""Heuristic comparison of ADS Thumb assembly mnemonics and operands."""
import argparse
import difflib
import json
import re
from pathlib import Path

OPS=set('ADC ADD AND ASR B BCC BCS BEQ BGE BGT BHI BHS BIC BKPT BL BLE BLO BLS BLT BMI BNE BPL BVC BVS BLX BX CMN CMP EOR LDMIA LDR LDRB LDRH LDRSB LDRSH LSL LSR MOV MUL MVN NEG NOP ORR POP PUSH ROR SBC STMIA STR STRB STRH SUB SWI TST ADR'.split())
ALIASES={x+'S':x for x in 'ADC ADD AND ASR BIC EOR LSL LSR MOV MUL MVN NEG ORR ROR SBC SUB'.split()}
ALIASES.update(BHS='BCS',BLO='BCC')
BRANCH=set('B BCC BCS BEQ BGE BGT BHI BLS BLT BMI BNE BPL BVC BVS'.split())


def tokens(text,ignore_labels=False):
    result=[]
    for line in text.splitlines():
        m=re.match(r'^\s*([A-Z][A-Z0-9]*)\b(.*)$',line.split(';',1)[0],re.I)
        if not m:continue
        op,args=m.group(1).upper(),m.group(2).strip()
        op=ALIASES.get(op,op)
        if op not in OPS:continue
        args=re.sub(r'\s+','',args).lower()
        args=re.sub(r'\br(9|12|13|14|15)\b',lambda m:{'9':'sb','12':'ip','13':'sp','14':'lr','15':'pc'}[m[1]],args)
        args=re.sub(r'#(0x[0-9a-f]+|&[0-9a-f]+|[0-9]+)',lambda m:'#'+str(int(m[1][1:],16) if m[1].startswith('&') else int(m[1],16 if m[1].startswith('0x') else 10)),args)
        args=args.replace(',#0]',']')
        args=re.sub(r'\br([0-7])-r([0-7])\b',lambda m:','.join('r'+str(i) for i in range(int(m[1]),int(m[2])+1)),args)
        if ignore_labels:
            if op in BRANCH:args='label'
            elif op in ('LDR','ADR') and ',' in args and '[' not in args:args=args.split(',',1)[0]+',literal'
        if op=='ADD' and re.fullmatch(r'r[0-7],r[0-7],#0',args):op='MOV';args=args[:-3]
        result.append(op+' '+args)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('target');p.add_argument('candidate');p.add_argument('--ignore-labels',action='store_true');a=p.parse_args()
    x,y=[tokens(Path(f).read_text(errors='replace'),a.ignore_labels) for f in (a.target,a.candidate)]
    s=difflib.SequenceMatcher(None,x,y,autojunk=False)
    print(json.dumps(dict(target_instructions=len(x),candidate_instructions=len(y),aligned=sum(b.size for b in s.get_matching_blocks()),similarity=s.ratio(),changes=[dict(kind=k,target_start=i,target_end=j,candidate_start=m,candidate_end=n,target=x[i:j],candidate=y[m:n]) for k,i,j,m,n in s.get_opcodes() if k!='equal']),indent=2))


if __name__=='__main__':main()
