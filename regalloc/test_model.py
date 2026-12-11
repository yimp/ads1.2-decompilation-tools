import json
import unittest
from pathlib import Path
from model import load

FIXTURES=Path(__file__).with_name('fixtures')

class ModelTests(unittest.TestCase):
    def check_fixture(self,name,spills):
        a=load(FIXTURES/(name+'.json'))
        result=a.simulate()
        observed=json.loads((FIXTURES/(name+'-events.json')).read_text())
        self.assertEqual([list(e) for e in result['events']],observed)
        self.assertEqual(result['spills'],spills)
        self.assertEqual(a.simulate(),result)

    def test_probe(self):self.check_fixture('probe',[])
    def test_spill(self):self.check_fixture('spill',[66,68])

    def test_counterfactual_isolated(self):
        a=load(FIXTURES/'probe.json');base=a.simulate()
        a.simulate(weights={65:1000081},remove_moves=[(65,0)])
        self.assertEqual(a.simulate(),base)

if __name__=='__main__':unittest.main()
