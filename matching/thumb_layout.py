#!/usr/bin/env python3
"""Inspect classic ADS Thumb layout with ELF mapping symbols; not a disassembler."""
import argparse
import json
import struct
from elf_tools import ELF, require


def inspect(elf,index):
    data = elf.data(index);base = elf.headers[index][3]
    mapping = elf.mappings(index)
    require(mapping and mapping[0][0]==0,'missing mapping at section start')
    require(all(k != '$a' for _,k in mapping),'ARM code in selected section is unsupported')
    require(base % 4 == 0,'section address must be word-aligned')
    regions = [dict(start=a,end=b,kind=k) for (a,k),(b,_) in zip(mapping,mapping[1:]+[(len(data),'end')]) if a<b]
    rel = elf.relocations(index)
    by_offset = {}
    for r in rel:by_offset.setdefault(r['offset'],[]).append(r)
    def word(p):return struct.unpack_from('<H',data,p)[0]
    ins = {};calls = [];literals = [];tables = [];unrecognized = []
    for r in regions:
        if r['kind']!='$t':continue
        p = r['start'];end = r['end']
        require(p%2==0 and end%2==0,'unaligned Thumb region')
        while p<end:
            w=word(p);n=2
            if w&0xf800==0xf000:
                require(p+4<=end and word(p+2)&0xf800 in (0xf800,0xe800),'unsupported long Thumb encoding')
                n=4
                v=((w&2047)<<12)|((word(p+2)&2047)<<1)
                v=(v^(1<<22))-(1<<22)
                target=base+p+4+v
                if word(p+2)&0xf800==0xe800:target &= ~3
                calls.append(dict(offset=p,kind='BL' if word(p+2)&0xf800==0xf800 else 'BLX',encoded_target=target if p not in by_offset else None,relocations=by_offset.get(p,[])))
            elif w&0xf800 in (0xe800,0xf800):raise ValueError('unsupported Thumb encoding or orphaned long branch')
            ins[p]=n
            if w&0xf800==0x4800:
                q=((p+4)&~3)+(w&255)*4
                value=struct.unpack_from('<I',data,q)[0] if q+4<=len(data) else None
                literals.append(dict(offset=p,register=(w>>8)&7,pool_offset=q,raw_value=value,relocations=by_offset.get(q,[])))
            p+=n
    def is_data(a,b):return any(r['kind']=='$d' and r['start']<=a<=b<=r['end'] for r in regions)
    for p in ins:
        if word(p)!=0x449f:continue
        found=False
        for width,length in ((2,12),(1,10)):
            start=p-length
            if not all(ins.get(q)==2 for q in range(start,p+2,2)):continue
            w=[word(q) for q in range(start,p+2,2)]
            if w[0]&0xf800!=0x2800 or w[1]&0xff00!=0xd200 or w[2]&0xff00!=0xa300 or w[-2]!=0x005b:continue
            r=(w[0]>>8)&7
            if width==2 and (w[3]!=(0x181b|(r<<6)) or w[4]!=(0x5a1b|(r<<6))):continue
            if width==1 and w[3]!=(0x5c1b|(r<<6)):continue
            count=w[0]&255;adr=start+4;pool=((adr+4)&~3)+(w[2]&255)*4
            if not count or not is_data(pool,pool+count*width):continue
            vals=list(struct.unpack_from('<'+str(count)+('H' if width==2 else 'B'),data,pool))
            destinations=[p+4+2*v for v in vals]
            if not all(q in ins for q in destinations):continue
            tables.append(dict(dispatch=p,start=pool,width=width,count=count,values=vals,destinations=destinations));found=True;break
        if not found:unrecognized.append(p)
    return dict(section=elf.names[index],size=len(data),base=base,regions=regions,instruction_count=len(ins),long_branches=calls,literal_loads=literals,switch_tables=tables,unrecognized_add_pc_r3=unrecognized)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('object');p.add_argument('--section');a=p.parse_args()
    elf=ELF(a.object);print(json.dumps(inspect(elf,elf.select(a.section)),indent=2))


if __name__=='__main__':main()
