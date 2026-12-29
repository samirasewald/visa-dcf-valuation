import unittest
from dcf import *
class TestDCF(unittest.TestCase):
    def setUp(self):
        actual,self.p=load(); self.a=actual[2026]; self.r=wacc(self.a,self.p)
        self.f=forecast(self.a,self.p,self.p['scenarios']['Base'])
    def test_nwc(self): self.assertEqual(nwc(self.a),-5750)
    def test_wacc(self): self.assertTrue(.04<self.r<.10)
    def test_fcff(self):
        for x in self.f: self.assertAlmostEqual(x['fcff'],x['nopat']+x['da']-x['capex']-x['delta_nwc'])
    def test_bridge(self):
        v=value(self.a,self.f,self.r,.025)
        self.assertAlmostEqual(v['equity_value'],v['enterprise_value']+12938+1145+94-22071)
    def test_growth(self): self.assertGreater(value(self.a,self.f,self.r,.03)['value_per_share'],value(self.a,self.f,self.r,.02)['value_per_share'])
    def test_discount(self): self.assertLess(value(self.a,self.f,self.r+.01,.025)['value_per_share'],value(self.a,self.f,self.r,.025)['value_per_share'])
    def test_invalid_spread(self):
        with self.assertRaises(ValueError): value(self.a,self.f,.03,.03)
    def test_scenarios(self):
        vals=[value(self.a,forecast(self.a,self.p,s),self.r,s['terminal_growth'])['value_per_share'] for s in self.p['scenarios'].values()]
        self.assertEqual(vals,sorted(vals))
if __name__=='__main__': unittest.main()
