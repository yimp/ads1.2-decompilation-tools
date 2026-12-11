"""Read ordinary little-endian ARM ELF32 objects; no linking is performed."""
import struct
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


class ELF:
    def __init__(self, path):
        self.raw = Path(path).read_bytes()
        require(len(self.raw) >= 52 and self.raw[:7] == b'\x7fELF\x01\x01\x01', 'expected little-endian ELF32')
        h = struct.unpack_from('<16sHHIIIIIHHHHHH', self.raw)
        require(h[2] == 40 and h[1] in (1, 2, 3), 'expected ARM ELF object or image')
        self.kind = h[1]
        off, size, count, names = h[6], h[11], h[12], h[13]
        require(size >= 40 and 0 < count and names < count and off + size * count <= len(self.raw), 'unsupported section table')
        self.headers = [struct.unpack_from('<10I', self.raw, off + i * size) for i in range(count)]
        strings = self.data(names)
        self.names = [self.string(strings, s[0]) for s in self.headers]

    @staticmethod
    def string(data, offset):
        require(0 <= offset < len(data) and b'\0' in data[offset:], 'invalid string offset')
        return data[offset:].split(b'\0', 1)[0].decode('utf-8', errors='replace')

    def data(self, index):
        require(0 <= index < len(self.headers), 'invalid section index')
        s = self.headers[index]
        require(s[1] != 8 and s[4] + s[5] <= len(self.raw), 'section is not file-backed or is truncated')
        return self.raw[s[4]:s[4] + s[5]]

    def select(self, name=None):
        choices = [i for i, s in enumerate(self.headers) if (self.names[i] == name if name is not None else s[2] & 4 and s[1] != 8 and s[5])]
        require(len(choices) == 1, 'select exactly one section with --section; available: ' + ', '.join(self.names[i] for i,s in enumerate(self.headers) if s[2] & 4))
        return choices[0]

    def symbols(self, index):
        s = self.headers[index]
        require(s[1] in (2, 11) and s[9] == 16, 'unsupported symbol table')
        strings = self.data(s[6])
        return [(self.string(strings, n), v, ndx) for n,v,size,info,other,ndx in struct.iter_unpack('<IIIBBH', self.data(index))]

    def mappings(self, index):
        result = {}
        for i, s in enumerate(self.headers):
            if s[1] != 2:
                continue
            for name, value, ndx in self.symbols(i):
                kind = name.split('.', 1)[0]
                if ndx == index and kind in ('$t', '$a', '$d'):
                    offset = value - self.headers[index][3] if self.kind != 1 else value
                    require(0 <= offset <= len(self.data(index)), 'mapping outside section')
                    require(offset not in result or result[offset] == kind, 'conflicting mapping symbols')
                    result[offset] = kind
        return sorted(result.items())

    def relocations(self, index):
        result = []
        for i,s in enumerate(self.headers):
            if s[1] not in (4,9) or s[7] != index:
                continue
            syms = self.symbols(s[6])
            fmt = '<IIi' if s[1] == 4 else '<II'
            for off,info,*addend in struct.iter_unpack(fmt, self.data(i)):
                require(info >> 8 < len(syms), 'invalid relocation symbol')
                name,value,ndx = syms[info >> 8]
                offset = off if self.kind == 1 else off - self.headers[index][3]
                result.append(dict(offset=offset, type=info & 255, symbol=name, symbol_value=value, symbol_section=self.names[ndx] if ndx < len(self.names) else ndx, addend=addend[0] if addend else None))
        return sorted(result, key=lambda r:r['offset'])
