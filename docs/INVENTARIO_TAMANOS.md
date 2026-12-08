# Inventario exacto de tamaños

Medición local del 8 de diciembre de 2026. Cada archivo se mide con `stat().st_size` en bytes. El tamaño de una carpeta significa la suma recursiva de sus archivos, sin metadatos del sistema de archivos. El árbol Git excluye `.git/`, que es metadato local. Los originales de `09_Entrega_Profesor` se midieron sin modificarlos. Los notebooks del repositorio son copias publicables; dos omiten imágenes incrustadas y por eso miden menos que sus originales.

## A. Entrega original: `09_Entrega_Profesor`

**47 archivos; 4.325.271.598 bytes en total.**

### Carpetas (contenido recursivo)

| Carpeta | Archivos | Bytes |
|---|---:|---:|
| `.` | 47 | 4.325.271.598 |
| `01_Notebooks_Ejecutados/` | 8 | 5.038.447 |
| `02_ZIP_Resultados/` | 7 | 4.076.059.165 |
| `03_Codigo_y_dependencias/` | 6 | 177.943 |
| `04_Modelo_Definitivo/` | 3 | 243.419.585 |
| `05_Tablas/` | 3 | 12.814 |
| `06_Figuras_y_matrices/` | 11 | 448.385 |
| `07_Documentacion/` | 6 | 69.707 |
| `08_Informe_Final/` | 2 | 41.836 |

### Archivos

| Ruta | Bytes exactos |
|---|---:|
| `01_Notebooks_Ejecutados/00_Auditoria_datos_y_split.ipynb` | 2.410.588 |
| `01_Notebooks_Ejecutados/01_Baseline_clasico.ipynb` | 7.381 |
| `01_Notebooks_Ejecutados/02_CNN_transfer_learning.ipynb` | 15.214 |
| `01_Notebooks_Ejecutados/03_04_Preprocesamiento_y_fusion.ipynb` | 17.702 |
| `01_Notebooks_Ejecutados/05_Optimizacion.ipynb` | 15.650 |
| `01_Notebooks_Ejecutados/05B_Optimizacion_CLAHE_sampler.ipynb` | 14.930 |
| `01_Notebooks_Ejecutados/06_Evaluacion_final.ipynb` | 10.402 |
| `01_Notebooks_Ejecutados/07_Demostracion_aleatoria.ipynb` | 2.546.580 |
| `02_ZIP_Resultados/Fase_00_Datos_y_split.zip` | 3.227.295 |
| `02_ZIP_Resultados/Fase_01_Baseline_clasico.zip` | 42.637.551 |
| `02_ZIP_Resultados/Fase_02_CNN_transfer_learning.zip` | 604.627.810 |
| `02_ZIP_Resultados/Fase_05_Optimizacion_y_modelo_congelado.zip` | 1.579.007.026 |
| `02_ZIP_Resultados/Fase_05B_CLAHE_balanced_sampler.zip` | 450.228.150 |
| `02_ZIP_Resultados/Fase_06_Evaluacion_final_test.zip` | 478.339 |
| `02_ZIP_Resultados/Fases_03_04_Preprocesamiento_y_fusion.zip` | 1.395.852.994 |
| `03_Codigo_y_dependencias/experiments.py` | 24.634 |
| `03_Codigo_y_dependencias/ham_project.py` | 21.786 |
| `03_Codigo_y_dependencias/requirements_kaggle.txt` | 493 |
| `03_Codigo_y_dependencias/test_fase00.py` | 13.963 |
| `03_Codigo_y_dependencias/test_project.py` | 2.534 |
| `03_Codigo_y_dependencias/VM_KAGGLE_INPUT.zip` | 114.533 |
| `04_Modelo_Definitivo/config_entrenamiento.json` | 250 |
| `04_Modelo_Definitivo/final_model.pt` | 243.418.333 |
| `04_Modelo_Definitivo/FROZEN_MODEL.json` | 1.002 |
| `05_Tablas/Comparacion_fase_05B_por_unidad.csv` | 3.049 |
| `05_Tablas/Consolidado_validacion_fases_01_05B.csv` | 9.212 |
| `05_Tablas/Metricas_finales_test_imagen_lesion.csv` | 553 |
| `06_Figuras_y_matrices/Fase05_RAW_sampler_curvas.png` | 67.824 |
| `06_Figuras_y_matrices/Test_confusion_por_imagen_absoluta.png` | 42.977 |
| `06_Figuras_y_matrices/Test_confusion_por_lesion_absoluta.png` | 41.428 |
| `06_Figuras_y_matrices/Test_confusion_por_lesion_normalizada.png` | 56.102 |
| `06_Figuras_y_matrices/Test_intervalos_bootstrap_lesion.json` | 315 |
| `06_Figuras_y_matrices/Test_metricas_por_clase_imagen.csv` | 460 |
| `06_Figuras_y_matrices/Test_metricas_por_clase_lesion.csv` | 429 |
| `06_Figuras_y_matrices/Test_ROC_por_lesion.png` | 59.940 |
| `06_Figuras_y_matrices/Validacion_5B_CLAHE_sampler_confusion_lesion.png` | 52.562 |
| `06_Figuras_y_matrices/Validacion_comparacion_5B_macroF1.png` | 71.474 |
| `06_Figuras_y_matrices/Validacion_RAW_sampler_confusion_lesion.png` | 54.874 |
| `07_Documentacion/Auditoria_integridad.md` | 14.718 |
| `07_Documentacion/GUIA_EXPLICATIVA.md` | 32.169 |
| `07_Documentacion/Resultados_finales_fase_06.md` | 2.683 |
| `07_Documentacion/Revision_fase_05B.md` | 6.742 |
| `07_Documentacion/Revision_fases_01_05.md` | 8.026 |
| `07_Documentacion/SHA256SUMS.txt` | 5.369 |
| `08_Informe_Final/INFORME_FINAL.md` | 34.278 |
| `08_Informe_Final/VERIFICACION_REQUISITOS_PROFESOR.md` | 7.558 |
| `README.md` | 3.716 |

## B. Árbol preparado: `10_Repositorio_GitHub`

**48 archivos; 955.920 bytes en total.**

### Carpetas (contenido recursivo)

| Carpeta | Archivos | Bytes |
|---|---:|---:|
| `.` | 48 | 955.920 |
| `demo/` | 1 | 694 |
| `docs/` | 7 | 100.215 |
| `figures/` | 8 | 447.181 |
| `kaggle/` | 3 | 116.026 |
| `models/` | 3 | 1.913 |
| `notebooks/` | 9 | 186.647 |
| `presentation/` | 1 | 423 |
| `releases/` | 3 | 7.215 |
| `results/` | 6 | 14.018 |
| `src/` | 2 | 50.920 |
| `tests/` | 2 | 16.819 |

### Archivos

| Ruta | Bytes exactos |
|---|---:|
| `.gitattributes` | 331 |
| `.gitignore` | 720 |
| `demo/README.md` | 694 |
| `docs/CODIGO_Y_NOTEBOOKS.md` | 4.390 |
| `docs/GUIA_EXPLICATIVA.md` | 32.524 |
| `docs/INFORME_FINAL.md` | 34.506 |
| `docs/INVENTARIO_TAMANOS.md` | 7.552 |
| `docs/LICENCIAS_DATOS_Y_MODELOS.md` | 5.597 |
| `docs/PLAN_PUBLICACION.md` | 8.088 |
| `docs/VERIFICACION_REQUISITOS_PROFESOR.md` | 7.558 |
| `figures/Fase05_RAW_sampler_curvas.png` | 67.824 |
| `figures/Test_confusion_por_imagen_absoluta.png` | 42.977 |
| `figures/Test_confusion_por_lesion_absoluta.png` | 41.428 |
| `figures/Test_confusion_por_lesion_normalizada.png` | 56.102 |
| `figures/Test_ROC_por_lesion.png` | 59.940 |
| `figures/Validacion_5B_CLAHE_sampler_confusion_lesion.png` | 52.562 |
| `figures/Validacion_comparacion_5B_macroF1.png` | 71.474 |
| `figures/Validacion_RAW_sampler_confusion_lesion.png` | 54.874 |
| `kaggle/README.md` | 1.000 |
| `kaggle/requirements_kaggle.txt` | 493 |
| `kaggle/VM_KAGGLE_INPUT.zip` | 114.533 |
| `models/config_entrenamiento.json` | 250 |
| `models/FROZEN_MODEL.json` | 1.002 |
| `models/README.md` | 661 |
| `notebooks/00_Auditoria_datos_y_split.ipynb` | 66.415 |
| `notebooks/01_Baseline_clasico.ipynb` | 7.381 |
| `notebooks/02_CNN_transfer_learning.ipynb` | 15.214 |
| `notebooks/03_04_Preprocesamiento_y_fusion.ipynb` | 17.702 |
| `notebooks/05_Optimizacion.ipynb` | 15.650 |
| `notebooks/05B_Optimizacion_CLAHE_sampler.ipynb` | 14.930 |
| `notebooks/06_Evaluacion_final.ipynb` | 10.402 |
| `notebooks/07_Demostracion_aleatoria.ipynb` | 36.078 |
| `notebooks/README.md` | 2.875 |
| `presentation/README.md` | 423 |
| `README.md` | 12.798 |
| `releases/NOTAS_v1.0.md` | 2.771 |
| `releases/README.md` | 3.656 |
| `releases/SHA256SUMS_RELEASE.txt` | 788 |
| `results/Comparacion_fase_05B_por_unidad.csv` | 3.049 |
| `results/Consolidado_validacion_fases_01_05B.csv` | 9.212 |
| `results/Metricas_finales_test_imagen_lesion.csv` | 553 |
| `results/Test_intervalos_bootstrap_lesion.json` | 315 |
| `results/Test_metricas_por_clase_imagen.csv` | 460 |
| `results/Test_metricas_por_clase_lesion.csv` | 429 |
| `src/experiments.py` | 26.376 |
| `src/ham_project.py` | 24.544 |
| `tests/test_fase00.py` | 14.192 |
| `tests/test_project.py` | 2.627 |

## C. Activos pesados y límites de GitHub

Los siete ZIP originales y `final_model.pt` se destinan a GitHub Releases; los tamaños y SHA-256 individuales constan en `releases/README.md`. Cinco superan 100 MiB, límite de Git convencional. El mayor es `Fase_05_Optimizacion_y_modelo_congelado.zip` (1.579.007.026 bytes), inferior al límite de 2 GiB por activo de Releases según la [documentación oficial](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases).
