"""Verificaciones locales de manifiestos y agregación, sin HAM10000 ni GPU.

Usa el pequeño paquete Kaggle archivado; no abre imágenes ni el test del dataset.
"""
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

# En este repositorio el código importable vive en src/, separado de las pruebas.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ham_project import CLASSES, MANIFEST_HASHES, aggregate_lesions, load_manifests, sha256
from experiments import final_evaluation

ROOT = Path(__file__).resolve().parents[1]


class ProjectTests(unittest.TestCase):
    def test_package_manifests_and_leakage(self):
        with tempfile.TemporaryDirectory() as d:
            with zipfile.ZipFile(ROOT / "kaggle/VM_KAGGLE_INPUT.zip") as z: z.extractall(d)
            frames = load_manifests(d)
            self.assertIsNone(frames["test"])
            self.assertEqual((len(frames["train"]), len(frames["val"])), (6981, 1514))
            for n,h in MANIFEST_HASHES.items(): self.assertEqual(sha256(Path(d)/n),h)
            full=load_manifests(d,allow_test=True)
            for a,b in (("train","val"),("train","test"),("val","test")):
                self.assertTrue(set(full[a].lesion_id).isdisjoint(full[b].lesion_id))
                self.assertTrue(set(full[a].image_id).isdisjoint(full[b].image_id))

    def test_probability_aggregation(self):
        frame=pd.DataFrame({"image_id":["a","b","c"],"lesion_id":["x","x","y"],"dx":["mel","mel","nv"]})
        p=np.zeros((3,7));p[0,0]=.6;p[0,4]=.4;p[1,0]=.2;p[1,4]=.8;p[2,5]=1
        lesion=aggregate_lesions(frame,p)
        self.assertEqual(len(lesion),2)
        self.assertEqual(lesion.loc[lesion.lesion_id.eq("x"),"pred"].iloc[0],"mel")

    def test_final_gate(self):
        with self.assertRaises(PermissionError): final_evaluation({"authorization_token":None},None,None)

    def test_executed_notebooks_syntax_and_final_gate(self):
        # Estos notebooks son exportaciones ejecutadas: conservan sus outputs y contadores.
        for notebook in sorted((ROOT / "notebooks").glob("*.ipynb")):
            n=json.loads(notebook.read_text(encoding="utf-8"))
            self.assertEqual(n["nbformat"],4)
            for cell in n["cells"]:
                if cell["cell_type"]=="code":
                    compile("".join(cell["source"]),notebook.name,"exec")
        final=(ROOT/"notebooks/06_Evaluacion_final.ipynb").read_text(encoding="utf-8")
        self.assertIn('authorization_token',final)

if __name__ == "__main__": unittest.main(verbosity=2)
