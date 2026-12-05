"""Pruebas automatizadas del modelo: ejecutar python -m unittest -v."""
import csv,unittest
from pathlib import Path
from knowledge import CAUSES,SYMPTOMS
from model import load_model,infer
class TestModelo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.model=load_model()
    def test_cantidad_clases(self):self.assertEqual(len(CAUSES),10)
    def test_cantidad_sintomas(self):self.assertEqual(len(SYMPTOMS),17)
    def test_dataset_tiene_500_filas(self):
        with (Path(__file__).parent/'data'/'dataset_sintetico_500.csv').open(encoding='utf-8-sig') as f:
            self.assertEqual(sum(1 for _ in csv.DictReader(f)),500)
    def test_posteriores_normalizados(self):self.assertAlmostEqual(sum(p for _,p in infer(self.model,['S2','S3'])),1,places=8)
    def test_caso_sobrecalentamiento(self):self.assertEqual(infer(self.model,['S2','S3','S11'])[0][0],'C4')
    def test_caso_malware(self):self.assertEqual(infer(self.model,['S15','S1','S9'])[0][0],'C1')
    def test_no_evidencia(self):
        with self.assertRaises(ValueError):infer(self.model,[])
if __name__=='__main__':unittest.main()
