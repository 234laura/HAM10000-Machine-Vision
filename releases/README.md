# Descargas y huellas de la Release v1.0

**Estado:** ocho archivos originales verificados; repositorio y Release `v1.0` **privados**. Se publican sólo los ZIP de fases 0, 1 y 6, más el [manifiesto SHA-256](https://github.com/234laura/HAM10000-Machine-Vision/releases/download/v1.0/SHA256SUMS_RELEASE.txt). Los cuatro ZIP restantes y el checkpoint se conservan intactos en `09_Entrega_Profesor/` y están pendientes de publicación por [verificación de licencias](../docs/LICENCIAS_DATOS_Y_MODELOS.md), **no por problemas técnicos**.

| Archivo | Estado | Notebook correspondiente | Bytes exactos | SHA-256 |
|---|---|---|---:|---|
| [Fase_00_Datos_y_split.zip](https://github.com/234laura/HAM10000-Machine-Vision/releases/download/v1.0/Fase_00_Datos_y_split.zip) | Publicado | `00_Auditoria_datos_y_split.ipynb` | 3.227.295 | `d07f60b41d1ace1d006239add82b85eb78db20f4bb4342a1b5a99bfc458f2a14` |
| [Fase_01_Baseline_clasico.zip](https://github.com/234laura/HAM10000-Machine-Vision/releases/download/v1.0/Fase_01_Baseline_clasico.zip) | Publicado | `01_Baseline_clasico.ipynb` | 42.637.551 | `5af58875b4949d4069efe01ab9cd2d721492a12f352c8dea3de444a5b095b0ef` |
| `Fase_02_CNN_transfer_learning.zip` | Pendiente de licencia | `02_CNN_transfer_learning.ipynb` | 604.627.810 | `850185448bbb400442fe7ab17625a21465748aa16d3f68a536e78b20e035680d` |
| `Fases_03_04_Preprocesamiento_y_fusion.zip` | Pendiente de licencia | `03_04_Preprocesamiento_y_fusion.ipynb` | 1.395.852.994 | `3c3b87e4de32923da3077cd6a4306d74cbf36fa4ed4803dddc11913691f59bd9` |
| `Fase_05_Optimizacion_y_modelo_congelado.zip` | Pendiente de licencia | `05_Optimizacion.ipynb` | 1.579.007.026 | `9ff895a610ed4906460dd87917f6147a627267a15af50179969881bd3f8de5e1` |
| `Fase_05B_CLAHE_balanced_sampler.zip` | Pendiente de licencia | `05B_Optimizacion_CLAHE_sampler.ipynb` | 450.228.150 | `8fc196afb3fcb78bb4c4d80c97625326b1c898d9744228bbd36179410fd7f57b` |
| [Fase_06_Evaluacion_final_test.zip](https://github.com/234laura/HAM10000-Machine-Vision/releases/download/v1.0/Fase_06_Evaluacion_final_test.zip) | Publicado | `06_Evaluacion_final.ipynb` | 478.339 | `d73327c8d7b5bed734145d9cf209de79cd0ea16461c977c0a01f91c27fa6a57d` |
| `final_model.pt` | Pendiente de licencia | Checkpoint congelado de fase 5; consumido por evaluación y demostración | 243.418.333 | `2ee042e50b604ef5e2fd066e370351cb0ab11019830d83c22daf001e237a0340` |

Los ZIP de resultados y el modelo suman **4.319.477.498 bytes**. Cinco activos (fases 2, 3–4, 5, 5B y el checkpoint) exceden el límite individual de **100 MiB para Git convencional**. Los ocho quedan por debajo del límite de GitHub Releases de **2 GiB por archivo**; el mayor mide 1.579.007.026 bytes, frente a 2.147.483.648 bytes. Límite comprobado en la [documentación oficial de GitHub sobre Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases).

**Release privada:** [v1.0](https://github.com/234laura/HAM10000-Machine-Vision/releases/tag/v1.0). Los enlaces de descarga requieren acceso al repositorio. El pequeño `kaggle/VM_KAGGLE_INPUT.zip` (114.533 bytes) sí se incluye en Git porque aporta código y manifiestos necesarios para la demostración sin imágenes originales.

El ZIP de fase 0 contiene los manifiestos train/val/test. El ZIP de fase 1 contiene métricas y figuras de validación. El ZIP de fase 6 contiene métricas y predicciones oficiales de test, matrices, ROC e intervalos. Los ZIP pendientes de fases 2–5B contienen los checkpoints y otros artefactos de validación. **No existe ZIP de demostración separado.** Consulte la guía técnica para el inventario interno de cada archivo.
