"""Pruebas locales del notebook con fixtures sintéticos; nunca lee HAM10000.

Ejecutar con un Python que tenga numpy, pandas, Pillow y matplotlib:
    python tests/test_fase00.py
No requiere Kaggle, GPU, Internet, pytest ni datos reales. No valida el split real.
La carga usa el notebook ejecutado del repositorio y omite sus celdas de ejecución/exportación.
"""
from contextlib import redirect_stdout
from copy import deepcopy
import io
import json
import os
from pathlib import Path
import tempfile
import unittest

os.environ.setdefault("MPLBACKEND", "Agg")
import numpy as np
import pandas as pd
from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]
NOTEBOOK = PROJECT / "notebooks" / "00_Auditoria_datos_y_split.ipynb"
NS = {}
DOCUMENT = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
for index, cell in enumerate(DOCUMENT["cells"]):
    if cell["cell_type"] == "code":
        source = "".join(cell["source"])
        # Los tests reutilizan definiciones; nunca corren la auditoría real ni crean su ZIP.
        if source.strip() != "OUTPUT_DIR = run_phase0(CONFIG)" and "shutil.make_archive(" not in source:
            exec(compile(source, f"notebook_cell_{index}", "exec"), NS)


class Phase00Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="fase00_synthetic_")
        cls.base = Path(cls.temp.name)
        os.environ["MPLCONFIGDIR"] = str(cls.base / "matplotlib_cache")
        cls.input = cls.base / "input"
        cls.input.mkdir()
        (cls.input / "images").mkdir()
        rng = np.random.default_rng(127)
        rows = []
        for label in NS["CLASSES"]:
            for i in range(40):
                for view in range(1 + (i % 3 == 0)):
                    ident = f"img_{label}_{i:03d}_{view}"
                    Image.fromarray(rng.integers(0, 256, (16, 16, 3), dtype=np.uint8)).save(cls.input / "images" / f"{ident}.png")
                    rows.append({"image_id": ident, "lesion_id": f"les_{label}_{i:03d}",
                                 "dx": label, "age": "45" if i % 2 else None, "sex": "unknown"})
        cls.frame = pd.DataFrame(rows)
        cls.metadata = cls.input / "metadata.csv"
        cls.frame.to_csv(cls.metadata, index=False)
        cls.config = deepcopy(NS["CONFIG"])
        cls.config.update(input_root=str(cls.input), output_root=str(cls.base / "results"),
                          metadata_path="metadata.csv", image_dirs=["images"], mosaic_per_class=1)

    @classmethod
    def tearDownClass(cls):
        import matplotlib.pyplot as plt
        plt.close("all")
        cls.temp.cleanup()

    def setUp(self):
        self.frame.to_csv(self.metadata, index=False)
        self.cfg = deepcopy(self.config)

    def pipeline(self, config=None):
        from unittest.mock import patch
        with redirect_stdout(io.StringIO()), patch("matplotlib.pyplot.show"):
            return NS["execute_pipeline"](config or self.cfg)

    def expect_blocked(self, message):
        before = set(Path(self.cfg["output_root"]).glob("*"))
        with self.assertRaisesRegex(AssertionError, message):
            self.pipeline()
        created = set(Path(self.cfg["output_root"]).glob("*")) - before
        self.assertEqual(len(created), 1)
        output = created.pop()
        audit = json.loads((output / "auditoria.json").read_text(encoding="utf-8"))
        self.assertEqual(audit["status"], "BLOQUEADA")
        self.assertTrue((output / "error.log").is_file())
        self.assertTrue((output / "checksums.sha256").is_file())
        self.assertFalse(list(output.glob("manifest_*.csv")))
        return output

    def test_01_full_pipeline_repeated_and_train_only(self):
        # Spy over PIL: EDA conversion must only touch the recorded train sample.
        converted = []
        original_convert = Image.Image.convert
        def track_convert(image, *args, **kwargs):
            if getattr(image, "filename", ""):
                converted.append(Path(image.filename).stem)
            return original_convert(image, *args, **kwargs)
        from unittest.mock import patch
        with patch.object(Image.Image, "convert", track_convert):
            output1 = self.pipeline()
        manifest = pd.concat([pd.read_csv(output1 / f"manifest_{s}.csv") for s in NS["SPLITS"]], ignore_index=True)
        self.assertEqual(len(manifest), len(self.frame))
        self.assertEqual(manifest["lesion_id"].nunique(), 280)
        self.assertTrue(manifest.groupby("lesion_id")["split"].nunique().eq(1).all())
        support = pd.crosstab(manifest.drop_duplicates("lesion_id")["dx"], manifest.drop_duplicates("lesion_id")["split"])
        self.assertTrue(support["train"].eq(28).all())
        self.assertTrue(support["val"].eq(6).all())
        self.assertTrue(support["test"].eq(6).all())
        sample = pd.read_csv(output1 / "muestra_train.csv")
        self.assertEqual(set(converted), set(sample["image_id"]))
        self.assertTrue(set(converted).issubset(set(manifest.loc[manifest["split"].eq("train"), "image_id"])))
        before = {p.relative_to(output1): NS["sha256_file"](p) for p in output1.rglob("*") if p.is_file()}
        # Shuffle the actual CSV, not just an internal frame, and run the whole pipeline again.
        self.frame.sample(frac=1, random_state=47).to_csv(self.metadata, index=False)
        output2 = self.pipeline()
        self.assertNotEqual(output1, output2)
        for split in NS["SPLITS"]:
            self.assertEqual((output1 / f"manifest_{split}.csv").read_bytes(),
                             (output2 / f"manifest_{split}.csv").read_bytes())
        self.assertEqual(before, {p.relative_to(output1): NS["sha256_file"](p) for p in output1.rglob("*") if p.is_file()})
        audit = json.loads((output2 / "auditoria.json").read_text(encoding="utf-8"))
        self.assertTrue(all(check["passed"] for check in audit["checks"]))
        self.assertEqual(audit["scientific_validation"], "PENDIENTE_LUNA_Y_USUARIO")
        self.assertEqual(len(list((output2 / "figuras").glob("*.png"))), 8)
        for line in (output2 / "checksums.sha256").read_text(encoding="utf-8").splitlines():
            digest, name = line.split("  ", 1)
            path = Path(name) if Path(name).is_absolute() else output2 / name
            self.assertEqual(NS["sha256_file"](path), digest)

    def test_02_conflicting_lesion_labels(self):
        frame = self.frame.copy()
        frame.loc[1, "dx"] = "mel"
        frame.to_csv(self.metadata, index=False)
        output = self.expect_blocked("metadata_sin_conflictos")
        issues = pd.read_csv(output / "metadata_anomalias.csv")
        self.assertIn("conflicting_lesion_labels", set(issues["reason"]))

    def test_03_missing_and_duplicate_ids(self):
        frame = pd.concat([self.frame, self.frame.iloc[[0]]], ignore_index=True)
        frame.loc[2, "lesion_id"] = " "
        frame.to_csv(self.metadata, index=False)
        output = self.expect_blocked("metadata_sin_conflictos")
        reasons = set(pd.read_csv(output / "metadata_anomalias.csv")["reason"])
        self.assertTrue({"duplicate_image_id", "duplicate_row", "missing_lesion_id"}.issubset(reasons))

    def test_04_missing_image(self):
        frame = self.frame.copy()
        frame.loc[0, "image_id"] = "nonexistent"
        frame.to_csv(self.metadata, index=False)
        self.expect_blocked("ruta_unica_por_imagen")

    def test_05_ambiguous_image(self):
        original = next((self.input / "images").glob("*.png"))
        extra_dir = self.input / "images" / "copy"
        extra_dir.mkdir()
        extra = extra_dir / original.name
        extra.write_bytes(original.read_bytes())
        try:
            self.expect_blocked("ruta_unica_por_imagen")
        finally:
            extra.unlink()
            extra_dir.rmdir()

    def test_06_ambiguous_metadata(self):
        extra = self.input / "metadata_copy.csv"
        self.frame.to_csv(extra, index=False)
        self.cfg["metadata_path"] = None
        try:
            self.expect_blocked("metadata_no_ambigua")
        finally:
            extra.unlink()

    def test_07_insufficient_class_support(self):
        frame = self.frame.loc[~self.frame["dx"].eq("df") | self.frame["lesion_id"].eq("les_df_000")]
        frame.to_csv(self.metadata, index=False)
        output = self.expect_blocked("candidato_elegible")
        attempts = json.loads((output / "intentos_split.json").read_text())
        self.assertEqual([a["seed"] for a in attempts], [42, 43, 44])
        self.assertFalse(any(a["eligible"] for a in attempts))

    def test_08_cross_split_exact_duplicate(self):
        frame = self.frame.copy()
        frame["image_path"] = frame["image_id"].map(lambda i: f"images/{i}.png")
        manifest, _, _ = NS["choose_split"](frame, self.cfg)
        train_id = manifest.loc[manifest["split"].eq("train"), "image_id"].iloc[0]
        test_id = manifest.loc[manifest["split"].eq("test"), "image_id"].iloc[0]
        target = self.input / "images" / f"{test_id}.png"
        original = target.read_bytes()
        target.write_bytes((self.input / "images" / f"{train_id}.png").read_bytes())
        try:
            output = self.expect_blocked("sin_duplicados_exactos_entre_lesiones")
            duplicate = pd.read_csv(output / "duplicados_exactos.csv")
            self.assertTrue({train_id, test_id}.issubset(set(duplicate["image_id"])))
        finally:
            target.write_bytes(original)

    def test_09_corrupt_image(self):
        target = next((self.input / "images").glob("*.png"))
        original = target.read_bytes()
        target.write_bytes(b"not an image")
        try:
            self.expect_blocked("integridad_estructural_imagenes")
        finally:
            target.write_bytes(original)

    def test_10_synthetic_aggregation_mean_not_vote(self):
        with redirect_stdout(io.StringIO()):
            run = NS["AuditRun"](self.cfg)
            NS["test_synthetic_aggregation"](run)
        self.assertEqual(len(run.data["checks"]), 2)
        self.assertTrue(all(c["passed"] for c in run.data["checks"]))

    def test_11_input_escape_rejected(self):
        with self.assertRaisesRegex(AssertionError, "fuera de input"):
            NS["inside_input"]("../outside.csv", self.input.resolve())
        with self.assertRaisesRegex(AssertionError, "/kaggle/input"):
            NS["run_phase0"](self.cfg)

    def test_12_source_notebook_unexecuted(self):
        self.assertEqual(DOCUMENT["nbformat"], 4)
        self.assertEqual(DOCUMENT["nbformat_minor"], 5)
        ids = [c["id"] for c in DOCUMENT["cells"]]
        self.assertEqual(len(ids), len(set(ids)))
        for cell in DOCUMENT["cells"]:
            if cell["cell_type"] == "code":
                self.assertIsNone(cell["execution_count"])
                self.assertEqual(cell["outputs"], [])
                compile("".join(cell["source"]), "notebook", "exec")

    def test_13_hash_disabled_declares_limitation(self):
        self.cfg["hash_images"] = False
        with redirect_stdout(io.StringIO()):
            run = NS["AuditRun"](self.cfg)
            frame = NS["audit_metadata"](self.metadata, self.cfg, run)
            frame, inventory = NS["audit_images"](frame, self.metadata, self.cfg, run)
            manifest, seed, _ = NS["choose_split"](frame, self.cfg)
            NS["validate_split"](frame, manifest, inventory, seed, self.cfg, run)
        self.assertFalse(run.data["hash_images_performed"])
        self.assertTrue(inventory["sha256"].eq("").all())
        self.assertTrue(any("NO comprobados" in line for line in run.data["limitations"]))
        self.assertNotIn("sin_duplicados_exactos_entre_splits", [c["name"] for c in run.data["checks"]])

    def test_14_missing_expected_class(self):
        self.frame.loc[~self.frame["dx"].eq("vasc")].to_csv(self.metadata, index=False)
        self.expect_blocked("siete_clases_presentes")

    def test_15_late_export_failure_removes_manifests(self):
        from unittest.mock import patch
        original = NS["export_outputs"]
        def fail_after_export(*args):
            original(*args)
            raise RuntimeError("fallo posterior a la exportación")
        before = set(Path(self.cfg["output_root"]).glob("*"))
        with patch.dict(NS, {"export_outputs": fail_after_export}):
            with self.assertRaisesRegex(RuntimeError, "fallo posterior"):
                self.pipeline()
        created = (set(Path(self.cfg["output_root"]).glob("*")) - before).pop()
        self.assertFalse(list(created.glob("manifest_*.csv")))
        self.assertFalse((created / "split_config.json").exists())
        self.assertEqual(json.loads((created / "auditoria.json").read_text())["status"], "BLOQUEADA")

    def test_16_lesion_membership_exported(self):
        with redirect_stdout(io.StringIO()):
            run = NS["AuditRun"](self.cfg)
            NS["audit_metadata"](self.metadata, self.cfg, run)
        groups = pd.read_csv(run.root / "imagenes_por_lesion.csv")
        for row in groups.itertuples(index=False):
            self.assertEqual(set(json.loads(row.image_ids)),
                             set(self.frame.loc[self.frame["lesion_id"].eq(row.lesion_id), "image_id"]))

    def test_17_same_split_different_lesions_exact_duplicate(self):
        frame = self.frame.copy()
        frame["image_path"] = frame["image_id"].map(lambda i: f"images/{i}.png")
        manifest, _, _ = NS["choose_split"](frame, self.cfg)
        train = manifest.loc[manifest["split"].eq("train")].drop_duplicates("lesion_id")
        first, second = train["image_id"].iloc[:2]
        target = self.input / "images" / f"{second}.png"
        original = target.read_bytes()
        target.write_bytes((self.input / "images" / f"{first}.png").read_bytes())
        try:
            output = self.expect_blocked("sin_duplicados_exactos_entre_lesiones")
            duplicates = pd.read_csv(output / "duplicados_exactos.csv")
            self.assertTrue({first, second}.issubset(set(duplicates["image_id"])))
        finally:
            target.write_bytes(original)


if __name__ == "__main__":
    unittest.main(verbosity=2)
