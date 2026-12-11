import unittest
from asm_diff import tokens
from elf_diff import compare
from thumb_layout import inspect


class Fixture:
    # Hand-authored Thumb bytes: CMP r0,#2; BHS; ADR r3; LDRB;
    # LSL; ADD pc,r3; two table entries; two BX lr destinations.
    names=['code'];headers=[(0,1,4,0)]
    def data(self,index):return bytes.fromhex('022803d201a31b5c5b009f440102000070477047')
    def mappings(self,index):return [(0,'$t'),(12,'$d'),(16,'$t')]
    def relocations(self,index):return []


class Tests(unittest.TestCase):
    def test_bytes(self):
        r=compare(b'abc',b'axcd')
        self.assertEqual(r['equal_bytes'],2)
        self.assertEqual(r['score'],.5)
        self.assertEqual([x['start'] for x in r['difference_runs']],[1,3])
        self.assertTrue(compare(b'',b'')['exact'])

    def test_asm(self):
        self.assertEqual(tokens(' MOVS r0,#0x10\n DCD 1\n ADD r1,r0,#0'),['MOV r0,#16','MOV r1,r0'])
        self.assertEqual(tokens('BL foo\nB bar\nLDR r0,pool',True),['BL foo','B label','LDR r0,literal'])
        self.assertNotEqual(tokens('BL foo'),tokens('BL bar'))

    def test_switch(self):
        r=inspect(Fixture(),0)
        self.assertEqual(len(r['switch_tables']),1)
        self.assertEqual(r['switch_tables'][0]['destinations'],[16,18])
        self.assertEqual(r['switch_tables'][0]['start'],12)


if __name__=='__main__':unittest.main()
