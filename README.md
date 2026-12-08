# Clasificación de lesiones cutáneas en HAM10000

Proyecto académico de Visión de Máquina que compara descriptores clásicos, redes convolucionales y estrategias de desbalance para clasificar las **siete categorías** de HAM10000. Incluye los notebooks **ejecutados en Kaggle**, el código fuente comentado, resultados consolidados, figuras y la demostración reproducible. El repositorio se ha publicado inicialmente como **privado**.

> **Resultado principal:** EfficientNetV2-S + RGB RAW + transferencia de aprendizaje + fine-tuning + aumentación exclusiva de train + Cross-Entropy + Balanced Sampler. En el test independiente obtuvo **84,20 % de accuracy por lesión** (1.120 lesiones). La meta experimental de 90 % no se alcanzó. El modelo no tiene validación clínica.

## Objetivos y datos

El objetivo fue medir el aporte real de histogramas RGB, Fourier, wavelets, morfología, CLAHE y fusión frente a modelos profundos, sin sacrificar el rendimiento de melanoma ni de las clases minoritarias. HAM10000 contiene **10.015 imágenes**, **7.470 lesiones** y las clases `akiec`, `bcc`, `bkl`, `df`, `mel`, `nv`, `vasc`. Se utilizó el dataset de Kaggle [`kmader/skin-cancer-mnist-ham10000`](https://www.kaggle.com/datasets/kmader/skin-cancer-mnist-ham10000) como Input; **las imágenes originales no se redistribuyen en Git**.

La partición congelada por `lesion_id` fue train **6.981 imágenes / 5.229 lesiones**, validación **1.514 / 1.121** y test **1.520 / 1.120** (aproximadamente 70/15/15). Ninguna lesión aparece en dos conjuntos. El test se abrió una vez después de congelar arquitectura, pesos y procedimiento. No se ha demostrado independencia por paciente.

## Metodología y flujo

1. **Datos:** auditoría de metadata, imágenes, duplicados y soporte por clase; manifiestos y huellas reproducibles.
2. **Baseline clásico:** histogramas de color y descriptores DWT/FFT con Random Forest.
3. **Aprendizaje profundo:** CNN propia, DenseNet121 y EfficientNetV2-S preentrenadas.
4. **Ablaciones:** RGB original, eliminación de pelo mediante Black Hat/inpainting, CLAHE y fusión de embeddings con descriptores explícitos.
5. **Desbalance:** CE natural, CE ponderada, Focal Loss y CE con Balanced Sampler; extensión CLAHE+sampler.
6. **Selección y test:** macro-F1 por lesión con límites para accuracy, melanoma, minorías y costo; evaluación final única.

```mermaid
flowchart TD
    A[HAM10000] --> B[Fase 0: auditoría y split por lesion_id]
    B --> C[Train + validación]
    B --> T[Test sellado]
    C --> D[F1: color, DWT, FFT + RF]
    C --> E[F2: CNN, DenseNet121, EfficientNetV2-S]
    E --> F[F3-F4: raw, hair, CLAHE y fusión]
    F --> G[F5: pérdidas y Balanced Sampler]
    F --> H[F5B: CLAHE + sampler, no elegible]
    G --> I[Checkpoint RAW + sampler congelado]
    I --> J[F6: test único por imagen y lesión]
    T --> J
    J --> K[Demostración aleatoria e imagen individual]
```

### Arquitectura definitiva

```mermaid
flowchart LR
    A[Imagen RGB RAW] --> B[Resize 224×224 + normalización ImageNet]
    B --> C[EfficientNetV2-S preentrenada y ajustada]
    C --> D[Cabeza lineal de 7 logits]
    D --> E[Softmax: 7 probabilidades]
    E --> F[Argmax por imagen]
    E --> G[Media de probabilidades por lesion_id]
    G --> H[Argmax por lesión]
    I[Train: flips, rotación, CE + Balanced Sampler] -. ajusta pesos .-> C
```

La aumentación y el sampler se usaron **sólo en train**. La inferencia usa RGB raw, redimensionado a 224×224, conversión a tensor y normalización ImageNet. Para la evaluación por lesión se promedian las probabilidades de sus fotos y se toma `argmax` una vez. El checkpoint congelado está identificado por SHA-256 `2ee042e50b604ef5e2fd066e370351cb0ab11019830d83c22daf001e237a0340`.

## Resultados principales de test

| Unidad | N | Accuracy | Balanced accuracy | Precision macro | Recall macro | Macro-F1 | AUC-ROC macro OvR | Recall melanoma |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Imagen | 1.520 | 79,08 % | 72,19 % | 60,75 % | 72,19 % | 64,67 % | 95,52 % | 62,07 % |
| **Lesión (principal)** | **1.120** | **84,20 %** | **75,67 %** | 64,75 % | 75,67 % | **68,55 %** | **96,87 %** | **58,70 %** |

Bootstrap percentil del 95 % **por lesión**, 500 remuestreos con semilla 42: accuracy [82,14 %; 86,30 %], macro-F1 [62,40 %; 73,42 %] y recall de melanoma [48,93 %; 69,23 %]. El recall de melanoma fue 54/92 lesiones; la AUC alta no elimina ese límite al clasificar por `argmax`.

### Comparación de los 18 experimentos

Todas las filas siguientes son **validación por lesión** sobre 1.121 lesiones, con una semilla principal. No son resultados de test.

| Experimento | Accuracy | Macro-F1 | Recall `mel` | AUC OvR macro |
|---|---:|---:|---:|---:|
| F1 · Color + Random Forest | 78,23 % | 43,66 % | 34,78 % | 0,9270 |
| F1 · Color + DWT + Random Forest | 78,14 % | 44,42 % | 29,35 % | 0,9182 |
| F1 · Color + FFT + Random Forest | 79,48 % | 47,98 % | 33,70 % | 0,9250 |
| F2 · CNN propia | 75,20 % | 32,07 % | 13,04 % | 0,8972 |
| F2 · DenseNet121 | 87,15 % | 71,35 % | 43,48 % | 0,9762 |
| F2 · EfficientNetV2-S | 87,07 % | 73,53 % | 56,52 % | 0,9700 |
| F3 · RGB raw | 87,42 % | 73,36 % | 58,70 % | 0,9720 |
| F3 · Hair removal | 86,80 % | 73,28 % | 57,61 % | 0,9754 |
| F3 · CLAHE | 87,69 % | 75,26 % | 56,52 % | 0,9709 |
| F4 · Embedding | 85,91 % | 70,67 % | 58,70 % | 0,9644 |
| F4 · Embedding + color | 85,91 % | 71,53 % | 60,87 % | 0,9647 |
| F4 · Embedding + DWT | 85,73 % | 70,41 % | 57,61 % | 0,9652 |
| F4 · Embedding + FFT | 85,73 % | 70,54 % | 56,52 % | 0,9651 |
| F5 · CE natural | 87,24 % | 73,79 % | 59,78 % | 0,9735 |
| F5 · CE ponderada | 85,73 % | 74,35 % | 68,48 % | 0,9729 |
| F5 · Focal Loss | 87,42 % | 74,13 % | 61,96 % | 0,9734 |
| **F5 · RAW + Balanced Sampler — elegido** | **86,89 %** | **74,88 %** | **66,30 %** | **0,9744** |
| F5B · CLAHE + Balanced Sampler | 87,60 % | 76,52 % | 71,74 % | 0,9721 |

El brazo 5B logró mayor accuracy y macro-F1 de validación, pero redujo el recall medio de las clases minoritarias `akiec`, `df`, `vasc` **2,94 puntos** y su tiempo registrado fue **1,97×** el del modelo RAW+sampler. Superó los límites predefinidos de −2 puntos y 1,5×, respectivamente. Por eso **no reemplazó** al modelo congelado. Véanse los criterios y las cifras por imagen en [`results/`](results/).

## Figuras reales

**Matriz de confusión de test por lesión.** Filas reales y columnas predichas; 19 de las 92 lesiones `mel` se clasificaron como `nv`.

![Matriz de confusión de test por lesión](figures/Test_confusion_por_lesion_absoluta.png)

**Curvas ROC de test por lesión.** Cada curva corresponde a una clase frente al resto.

![Curvas ROC por lesión](figures/Test_ROC_por_lesion.png)

**Comparación de macro-F1 de validación entre RAW+sampler y CLAHE+sampler.** La mejora de 5B no bastó para satisfacer todos los criterios.

![Comparación fase 5B](figures/Validacion_comparacion_5B_macroF1.png)

Las demás matrices, curvas e intervalos están en [`figures/`](figures/) y [`results/`](results/). Los tres archivos experimentales disponibles en v1.0 y los cinco pendientes se identifican en [`releases/README.md`](releases/README.md).

## Descargas de la Release privada v1.0

Los enlaces requieren acceso a este repositorio privado. La [página de la Release](https://github.com/234laura/HAM10000-Machine-Vision/releases/tag/v1.0) incluye atribución y condiciones de uso no comercial.

| Archivo | Para qué sirve |
|---|---|
| [Fase_00_Datos_y_split.zip](https://github.com/234laura/HAM10000-Machine-Vision/releases/download/v1.0/Fase_00_Datos_y_split.zip) | Auditoría, partición por lesión y manifiestos congelados. |
| [Fase_01_Baseline_clasico.zip](https://github.com/234laura/HAM10000-Machine-Vision/releases/download/v1.0/Fase_01_Baseline_clasico.zip) | Descriptores de color, Fourier y Wavelet; Random Forest y validación. |
| [Fase_06_Evaluacion_final_test.zip](https://github.com/234laura/HAM10000-Machine-Vision/releases/download/v1.0/Fase_06_Evaluacion_final_test.zip) | Evaluación oficial de test: métricas, predicciones y figuras. |
| [SHA256SUMS_RELEASE.txt](https://github.com/234laura/HAM10000-Machine-Vision/releases/download/v1.0/SHA256SUMS_RELEASE.txt) | Huellas de los ocho originales; cinco están documentados pero aún no publicados. |

Los ZIP de fases **2, 3–4, 5 y 5B**, y `final_model.pt`, están pendientes de publicación por **verificación de licencias de pesos preentrenados**. Sus tamaños y SHA-256 se conservan en el [manifiesto](releases/README.md). Esta ausencia no obedece a un problema técnico.

## Reproducir la demostración en Kaggle

La demostración ya ejecutada está en [`notebooks/07_Demostracion_aleatoria.ipynb`](notebooks/07_Demostracion_aleatoria.ipynb). Para volver a ejecutarla **sin entrenar ni repetir el test completo**:

1. Añadir como cuatro Inputs de Kaggle: HAM10000 original; [`kaggle/VM_KAGGLE_INPUT.zip`](kaggle/VM_KAGGLE_INPUT.zip); el ZIP original `Fase_05_Optimizacion_y_modelo_congelado.zip` de la entrega local, cargado como dataset privado de Kaggle por el equipo autorizado; y el [ZIP de fase 6](https://github.com/234laura/HAM10000-Machine-Vision/releases/download/v1.0/Fase_06_Evaluacion_final_test.zip). El ZIP de fase 5 no está en esta Release por la verificación de licencias pendiente.
2. Activar GPU T4, abrir una copia del notebook de demostración y ejecutar sus celdas. Verificar que muestre la huella del checkpoint congelado antes de la inferencia.
3. `SELECTION_SEED = 1` reproduce la selección de dos imágenes por clase y de lesiones distintas. La corrida archivada obtuvo **12/14 aciertos (85,71 %)**, una muestra ilustrativa; errores y aciertos se muestran sin sustitución.
4. Cambiar `IMAGE_PATH` en la última celda y ejecutar **sólo esa celda** para clasificar otra imagen individual. Las métricas oficiales se leen del ZIP de fase 6; no se recalculan sobre todo test.

Los notebooks de entrenamiento y de evaluación final se conservan como **evidencia ejecutada**. Para revisarlos, abrirlos en modo lectura; no ejecutar sus celdas. Los requisitos de entorno registrados están en [`kaggle/requirements_kaggle.txt`](kaggle/requirements_kaggle.txt), sin exigir instalación automática de servicios externos.

## Navegación y entregables

| Ruta | Contenido |
|---|---|
| [`notebooks/`](notebooks/) | Ocho notebooks ejecutados, en orden de fases; [`notebooks/README.md`](notebooks/README.md) aclara su numeración histórica. |
| [`src/`](src/) y [`tests/`](tests/) | Código experimental comentado y pruebas sintéticas; [`docs/CODIGO_Y_NOTEBOOKS.md`](docs/CODIGO_Y_NOTEBOOKS.md) explica responsabilidades y límites. |
| [`kaggle/`](kaggle/) | Paquete pequeño de código/manifiestos para Input y dependencias registradas. |
| [`results/`](results/) y [`figures/`](figures/) | Tablas consolidadas, métricas oficiales, intervalos y figuras seleccionadas. |
| [`models/`](models/) | Configuración y manifiesto del modelo congelado; la publicación del `.pt` está pendiente de verificar su licencia. |
| [`docs/GUIA_EXPLICATIVA.md`](docs/GUIA_EXPLICATIVA.md) | Métodos y explicación individual de notebooks y ZIP. |
| [`docs/INFORME_FINAL.md`](docs/INFORME_FINAL.md) | Borrador académico **complementario**, no requisito obligatorio del profesor. |
| [`docs/INVENTARIO_TAMANOS.md`](docs/INVENTARIO_TAMANOS.md) | Tamaños exactos de la entrega original y activos propuestos. |
| [`docs/PLAN_PUBLICACION.md`](docs/PLAN_PUBLICACION.md) | Comandos y controles para publicar más adelante, tras decidir visibilidad. |
| [`presentation/README.md`](presentation/README.md) | **Enlace reservado** para la presentación PDF; aún no elaborada. |
| [`demo/README.md`](demo/README.md) | **Enlace reservado** para el video; aún no grabado. |
| [`releases/README.md`](releases/README.md) | Tres ZIP descargables, cinco activos pendientes y huellas de todos los originales, fuera del historial Git. |

## Estado de publicación

La presentación PDF y el video están **pendientes**. La [Release v1.0](https://github.com/234laura/HAM10000-Machine-Vision/releases/tag/v1.0) reúne los tres ZIP autorizados y el manifiesto; los cinco activos con checkpoints permanecen fuera por verificación de licencias, no por problemas técnicos. HAM10000 exige atribución y uso no comercial; el mirror de Kaggle declara CC BY-NC-SA 4.0. Consulte la [revisión de licencias](docs/LICENCIAS_DATOS_Y_MODELOS.md). No hay una licencia seleccionada para el código propio. Los PDF y notebooks oficiales del profesor y las imágenes JPG originales de HAM10000 **no forman parte de este árbol**. La revisión local de seguridad y tamaños está documentada en [`docs/PLAN_PUBLICACION.md`](docs/PLAN_PUBLICACION.md).
