import tempfile, unittest
from pathlib import Path
from storage import Store
class StorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.s=Store(str(Path(self.tmp.name)/'test.db')); self.s.add('Sample'); self.pid=self.s.products()[0][0]
    def test_purchase_sale_expense(self):
        self.s.move(self.pid,'purchase',10,100,100)
        self.s.move(self.pid,'sale',3,200); self.s.expense('Delivery',20)
        self.assertEqual(self.s.products()[0][2:],(7,110))
        self.assertEqual(self.s.summary()['net_profit'],250)
        self.assertEqual(self.s.summary()['cash_flow'],-520)
    def test_overselling(self):
        with self.assertRaises(ValueError): self.s.move(self.pid,'sale',1,10)
        self.assertEqual(self.s.history(),[])
    def test_weighted_cost(self):
        self.s.move(self.pid,'purchase',2,100); self.s.move(self.pid,'purchase',2,200)
        self.assertEqual(self.s.products()[0][3],150)
if __name__=='__main__':unittest.main()
