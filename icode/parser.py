"""Parse a selected, straight-line pre-allocation ADS ICODE block.

This is a deliberately narrow text reader, not a general ICODE decoder.
"""
import re
from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass(frozen=True)
class Operation:
    line: int
    opcode: str
    defs: Tuple[int, ...]
    uses: Tuple[int, ...]
    copy: Optional[Tuple[int, int]] = None
    effect: bool = False


# Observed aliases in the word/address diagnostic spelling, not arbitrary suffixes.
ALIASES = {'ADCONb4': 'ADCON', 'LDRKa4b4': 'LDRKa4'}
CALL_CLOBBERS = (0, 1, 2, 3, 12, 14)


def parse_block(text):
    """Accept one block body (optional L<number>: header, optional terminal B).

    Unknown instructions, conditional instructions and a second block fail closed.
    SETSPENV is ignored only for the virtual-register graph model.
    """
    ops = []
    header = False
    ended = False
    for line_no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if re.fullmatch(r'L\d+:.*', line):
            if header or ops or ended:
                raise ValueError(f'line {line_no}: multiple blocks')
            header = True
            continue
        if ended:
            raise ValueError(f'line {line_no}: operation after branch')
        # Optional four-column death/use annotations in standard dumps.
        line = re.sub(r'^[1234-]{4}\s+', '', line)
        m = re.fullmatch(r'([A-Za-z][A-Za-z0-9]*)\s*(.*)', line)
        if not m:
            raise ValueError(f'line {line_no}: unsupported syntax: {line}')
        op, args = m.groups()
        op = ALIASES.get(op, op)
        fields = args.split(',', 2)
        fields = [x.strip() for x in fields]
        d, u, copy, effect = (), (), None, False
        try:
            if op in ('NOOP', 'SETSPENV'):
                continue
            if op == 'B':
                if not re.fullmatch(r'-,\s*-,\s*(L\d+|RETLAB)', args):
                    raise ValueError('unsupported branch')
                ended = True
                continue
            if op == 'CALLK':
                # Only the observed integer register argument form is supported.
                m = re.fullmatch(r'0,\s*\d+\(\d+,0=>[01]\)\(([^)]*)\),\s*\x27[^\x27]+\x27', args)
                if not m:
                    raise ValueError('unsupported call descriptor')
                arglist = m[1].split(',') if m[1] else []
                if any(not re.fullmatch(r'3:[0-3]', a.strip()) for a in arglist):
                    raise ValueError('unsupported call argument')
                d, u, effect = CALL_CLOBBERS, tuple(int(a.strip()[2:]) for a in arglist), True
            elif op == 'MOVK':
                d = (int(fields[0]),)
            elif op == 'MOVR':
                d, u = (int(fields[0]),), (int(fields[2]),)
                copy = (d[0], u[0])
            elif op == 'ADCON':
                d = (int(fields[0]),)
                if fields[1] != '-':
                    u = (int(fields[1]),)
                    copy = (d[0], u[0])
            elif op in ('LDRVa4', 'STRVa4'):
                v = int(fields[0])
                binder = re.search(r'\[r(\d+)\]\s*$', args)
                if op == 'LDRVa4':
                    d, u = (v,), (int(binder[1]),) if binder else (13,)
                    if binder:
                        copy = (v, u[0])
                else:
                    u = (v,)
                    if binder:
                        d = (int(binder[1]),)
                        copy = (d[0], v)
                    else:
                        effect = True
            elif op == 'LDRRa4':
                d, u = (int(fields[0]),), (int(fields[1]), int(fields[2]))
            elif op in ('LDRKa4', 'EXTEND', 'ADDK', 'LDRBKs', 'SHLK'):
                d, u = (int(fields[0]),), (int(fields[1]),)
            else:
                raise ValueError(f'unsupported opcode {op}')
            if any(r < 0 for r in d + u):
                raise ValueError('negative register')
        except (ValueError, IndexError) as exc:
            raise ValueError(f'line {line_no}: {line}: {exc}') from exc
        ops.append(Operation(line_no, op, d, u, copy, effect))
    return ops
