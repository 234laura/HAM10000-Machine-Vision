# Condiciones de redistribución de los activos de v1.0

Revisión realizada el 8 de diciembre de 2026 para el repositorio privado `234laura/HAM10000-Machine-Vision`. Es una comprobación de las fuentes y los archivos disponibles, no una autorización de los titulares de derechos.

## HAM10000

- La [ficha original de Harvard Dataverse, versión 4](https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/DBW86T) incorpora en sus términos de uso **CC BY-NC 4.0** y no declara términos de acceso adicionales. La [página del ISIC Challenge 2018](https://challenge.isic-archive.com/data/) identifica la colección de entrenamiento que incluye HAM10000 como **CC BY-NC** y pide atribución a ViDIR Group, Departamento de Dermatología, Medical University of Vienna, y al artículo original.
- El [mirror utilizado en Kaggle](https://www.kaggle.com/datasets/kmader/skin-cancer-mnist-ham10000) identifica su licencia como **CC BY-NC-SA 4.0** en la ficha obtenida mediante su [API oficial](https://www.kaggle.com/api/v1/datasets/view/kmader/skin-cancer-mnist-ham10000). Para los materiales derivados de esa copia se adopta la condición más exigente: atribución, finalidad no comercial, indicación de cambios y **CC BY-NC-SA 4.0** para adaptaciones de imágenes.
- La [licencia CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) permite compartir y adaptar bajo esas condiciones. La entrega académica prevista es no comercial; el carácter privado del repositorio no elimina la obligación de atribuir y comunicar las condiciones a quienes reciban los activos. Ninguna imagen JPG original está incluida en los ZIP examinados. `Fase_00_Datos_y_split.zip` contiene `figuras/mosaico_solo_train.png` y `Fases_03_04_Preprocesamiento_y_fusion.zip` contiene `figuras/preprocesamiento_train.png`, ambas con fotografías derivadas de train.

**Atribución a conservar con las imágenes y metadata:** HAM10000 Dataset, © ViDIR Group, Department of Dermatology, Medical University of Vienna; Tschandl, P., Rosendahl, C. y Kittler, H. (2018), *The HAM10000 dataset, a large collection of multi-source dermatoscopic images of common pigmented skin lesions*, *Scientific Data* 5, 180161, [doi:10.1038/sdata.2018.161](https://doi.org/10.1038/sdata.2018.161). Fuente utilizada: [Kaggle, `kmader/skin-cancer-mnist-ham10000`](https://www.kaggle.com/datasets/kmader/skin-cancer-mnist-ham10000). En los mosaicos se han seleccionado, reducido, combinado y, para la fase 3–4, procesado imágenes; esas adaptaciones se distribuyen bajo [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). La atribución no implica respaldo de los creadores del dataset al modelo.

## Pesos preentrenados de TorchVision

El código del proyecto crea EfficientNetV2-S y DenseNet121 con los pesos `DEFAULT` de TorchVision antes de ajustarlos. La [documentación oficial de TorchVision](https://docs.pytorch.org/vision/stable/models.html) advierte que los modelos preentrenados pueden tener licencias o condiciones propias derivadas de sus datos de entrenamiento. La [ficha oficial de EfficientNetV2-S](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.efficientnet_v2_s.html) identifica `DEFAULT` como `IMAGENET1K_V1`, pero no declara allí una licencia específica para redistribuir ese archivo de pesos o checkpoints derivados. La licencia BSD del código de TorchVision no resuelve por sí sola los derechos sobre los pesos. Se trata de **permiso de redistribución no verificado**, no de una prohibición comprobada.

## Estado de cada activo propuesto

| Activo | Contenido relevante | Estado de redistribución |
|---|---|---|
| `Fase_00_Datos_y_split.zip` | Manifiestos y mosaico de imágenes train | Permitido para uso académico no comercial con atribución y CC BY-NC-SA para la figura adaptada. |
| `Fase_01_Baseline_clasico.zip` | Descriptores, métricas y Random Forest; sin `.pt` ni fotografías | Permitido para uso académico no comercial con atribución a HAM10000. |
| `Fase_02_CNN_transfer_learning.zip` | Seis checkpoints `.pt`, incluidos DenseNet121 y EfficientNetV2-S ajustados | **Pendiente** de verificar permiso de redistribución de pesos preentrenados y derivados. |
| `Fases_03_04_Preprocesamiento_y_fusion.zip` | Seis checkpoints `.pt` y figura con fotografías adaptadas de train | **Pendiente** por los checkpoints; la figura puede compartirse bajo las condiciones de HAM10000 descritas arriba. |
| `Fase_05_Optimizacion_y_modelo_congelado.zip` | Nueve checkpoints `.pt`, incluido el definitivo | **Pendiente** de verificar permiso de redistribución de pesos preentrenados y derivados. |
| `Fase_05B_CLAHE_balanced_sampler.zip` | Dos checkpoints `.pt` | **Pendiente** de verificar permiso de redistribución de pesos preentrenados y derivados. |
| `Fase_06_Evaluacion_final_test.zip` | Métricas, predicciones y figuras, sin `.pt` ni fotografías | Permitido para uso académico no comercial con atribución a HAM10000 por los datos derivados. |
| `final_model.pt` | EfficientNetV2-S ajustada sobre HAM10000 | **Pendiente** de verificar permiso de redistribución de pesos preentrenados y derivados. |

Los siete ZIP son **archivos originales inmutables** de resultados. No se reempaquetarán para eliminar elementos restringidos. La Release privada v1.0 contiene sólo los ZIP de fases 0, 1 y 6 y el manifiesto; los cinco activos restantes siguen pendientes de verificar la licencia de los pesos preentrenados. El [manifiesto SHA-256](../releases/SHA256SUMS_RELEASE.txt) está verificado contra los ocho archivos locales.
