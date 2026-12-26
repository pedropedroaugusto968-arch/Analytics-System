import tempfile, unittest
from pathlib import Path
from analytics import load_sales,summarize,generate
class AnalyticsTest(unittest.TestCase):
 def test_report(self):
  with tempfile.TemporaryDirectory() as tmp:
   home=Path(tmp);source=home/"sales.csv"
   source.write_text("data,categoria,produto,quantidade,preco_unitario,custo_unitario\n2026-01-01,A,P,2,50,30\ninvalid,A,P,2,50,30\n")
   df,q=load_sales(source);self.assertEqual(q["invalidas"],1)
   k=summarize(df);self.assertEqual(k["receita"],100);self.assertEqual(k["lucro_bruto"],40)
   self.assertTrue(generate(source,home/"out").exists())
if __name__=="__main__": unittest.main()
