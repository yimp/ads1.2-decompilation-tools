import unittest
from pathlib import Path
from parser import parse_block
from liveness import analyze, observed_edges

FIX = Path(__file__).with_name('fixtures')


class Tests(unittest.TestCase):
    def test_observed_block(self):
        result = analyze(parse_block((FIX/'block.txt').read_text()), [9, 13])
        self.assertEqual(result['live_in'], [9, 13, 65, 86])
        self.assertEqual(result['parsed_operations'], 21)
        self.assertEqual(result['kept_operations'], 20)
        self.assertEqual(len(result['edges']), 19)
        self.assertEqual(set(result['edges']), observed_edges((FIX/'clashes.txt').read_text(), result))

    def test_dead_definition(self):
        r = analyze(parse_block('MOVK 65, -, 1\nMOVK 66, -, 2'), [65])
        self.assertEqual(r['kept_operations'], 1)
        self.assertEqual(r['edges'], [])

    def test_copy_identity(self):
        r = analyze(parse_block('MOVR 66, -, 65\nADDK 67, 66, 1'), [65, 66, 67])
        self.assertEqual(r['edges'], [(65, 67), (66, 67)])
        self.assertEqual(r['copies'], [(65, 66)])

    def test_call_and_stack_store(self):
        r = analyze(parse_block("STRVa4 2, -, 'slot'\nCALLK 0, 1(1,0=>0)(3:0), 'f'"), [13])
        self.assertEqual(r['kept_operations'], 2)
        self.assertEqual(r['live_in'], [0, 2, 13])

    def test_unsupported(self):
        for bad in ['UNKNOWN 65, -, 1', '(if EQ)CMPR -, 65, 66', 'L1:\nL2:',
                    'B -, -, L2\nMOVK 65, -, 1', "CALLK 0, 1(1,0=>0)(4:0), 'f'"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_block(bad)


if __name__ == '__main__':
    unittest.main()
