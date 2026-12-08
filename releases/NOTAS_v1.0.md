# Resultados experimentales HAM10000 — v1.0

Esta Release del **repositorio privado** contiene tres ZIP originales de resultados y `SHA256SUMS_RELEASE.txt`. Los archivos se comparten para revisión académica **no comercial**. Sus tamaños y SHA-256 constan en el [manifiesto del repositorio](https://github.com/234laura/HAM10000-Machine-Vision/blob/main/releases/README.md).

| Activo | Contenido |
|---|---|
| `Fase_00_Datos_y_split.zip` | Auditoría de HAM10000, partición congelada por `lesion_id`, manifiestos y figuras de datos train. |
| `Fase_01_Baseline_clasico.zip` | Experimentos de color, Fourier y Wavelet con Random Forest; métricas y figuras de validación. |
| `Fase_06_Evaluacion_final_test.zip` | Métricas oficiales de test por imagen y lesión, predicciones, matrices de confusión, curvas ROC e intervalos. |
| `SHA256SUMS_RELEASE.txt` | SHA-256 de los ocho archivos originales previstos; cinco siguen pendientes y **no** están adjuntos. |

Los ZIP de fases 2, 3–4, 5 y 5B, y `final_model.pt` **no forman parte de v1.0** mientras se verifica la licencia de redistribución de los pesos preentrenados presentes en sus checkpoints. Sus archivos originales, tamaños y SHA-256 se conservan; la ausencia es por derechos pendientes, **no por fallos técnicos**. Consulte la [revisión de licencias](https://github.com/234laura/HAM10000-Machine-Vision/blob/main/docs/LICENCIAS_DATOS_Y_MODELOS.md).

**Atribución de datos:** HAM10000 Dataset, © ViDIR Group, Department of Dermatology, Medical University of Vienna; Tschandl, P., Rosendahl, C. y Kittler, H. (2018), *The HAM10000 dataset, a large collection of multi-source dermatoscopic images of common pigmented skin lesions*, *Scientific Data* 5, 180161, [doi:10.1038/sdata.2018.161](https://doi.org/10.1038/sdata.2018.161). Se utilizó la [copia de Kaggle `kmader/skin-cancer-mnist-ham10000`](https://www.kaggle.com/datasets/kmader/skin-cancer-mnist-ham10000), identificada como [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). El mosaico `figuras/mosaico_solo_train.png` de fase 0 selecciona, reduce y combina fotografías de train y se comparte bajo **CC BY-NC-SA 4.0**. No se incluyen archivos JPG originales. La atribución no implica respaldo de los creadores del dataset al modelo.

**Resultados oficiales del modelo congelado, documentados en el ZIP de fase 6:** accuracy de test por lesión 84,20 % (1.120 lesiones), accuracy por imagen 79,08 %, macro-F1 por lesión 68,55 %, AUC-ROC macro por lesión 96,87 % y recall de melanoma por lesión 58,70 %. La meta experimental de 90 % no se alcanzó. La demostración aleatoria 12/14 es sólo ilustrativa. Los pesos del modelo definitivo no están adjuntos en esta Release y el proyecto no tiene validación clínica.
