# Clasificación multiclase de lesiones cutáneas en HAM10000 mediante visión de máquina clásica y aprendizaje profundo

**Borrador académico para revisión de Luna.** Los resultados corresponden a las ejecuciones archivadas en esta entrega. No se ha generado todavía una versión PDF.

> Copia de consulta para GitHub: las rutas de los anexos describen la carpeta original `09_Entrega_Profesor`. Las figuras enlazadas aquí apuntan a `figures/` en este repositorio. El informe es documentación complementaria, no un requisito obligatorio del profesor.

## 1. Portada

- **Asignatura:** Visión de Máquina
- **Programa e institución:** [PENDIENTE DE CONFIRMAR PARA LA PORTADA]
- **Título:** Clasificación multiclase de lesiones cutáneas en HAM10000 mediante visión de máquina clásica y aprendizaje profundo
- **Integrantes:** [PENDIENTE: nombres completos]
- **Profesor:** [PENDIENTE DE CONFIRMACIÓN ADMINISTRATIVA]
- **Ciudad y fecha de entrega:** [PENDIENTE]

## 2. Resumen y palabras clave

Se desarrolló un estudio académico de clasificación de las siete categorías de HAM10000 que compara descriptores de color, Fourier y wavelet con Random Forest; una CNN propia; DenseNet121 y EfficientNetV2-S con transferencia de aprendizaje; preprocesamiento morfológico y CLAHE; fusión de características; y estrategias de desbalance. Se fijó una partición aproximadamente 70/15/15 por `lesion_id` para impedir que fotografías de una misma lesión aparecieran en conjuntos distintos. La selección se hizo con validación por lesión, priorizando macro-F1 y protegiendo accuracy, sensibilidad de melanoma, clases minoritarias y costo. Entre **18 brazos ejecutados**, se congeló EfficientNetV2-S con imágenes RGB originales, entropía cruzada y muestreo balanceado sólo en entrenamiento. En el test independiente obtuvo **84,20 % de accuracy por lesión** (1.120 lesiones), **79,08 % por imagen** (1.520 fotografías), **68,55 % de macro-F1**, **75,67 % de balanced accuracy**, **96,87 % de AUC-ROC macro OvR** y **58,70 % de recall de melanoma** por lesión. El intervalo bootstrap del 95 % para accuracy por lesión fue [82,14 %; 86,30 %]. No se alcanzó la meta experimental de 90 %. Una demostración aleatoria de 14 imágenes produjo 12 aciertos y se presenta sólo como evidencia ilustrativa. El protocolo mejora la validez de la comparación interna, pero el modelo no está validado para uso clínico.

**Palabras clave:** HAM10000; lesiones cutáneas; clasificación multiclase; `lesion_id`; EfficientNetV2-S; desbalance; visión de máquina.

## 3. Introducción

Una imagen dermatoscópica contiene información de color, bordes y textura que puede estudiarse con operadores clásicos o aprenderse mediante redes convolucionales. En HAM10000 varias fotografías pueden pertenecer a la misma lesión; tratarlas como observaciones independientes al dividir los datos puede inflar artificialmente la evaluación [7]. Además, el fuerte predominio de `nv` hace insuficiente una comparación basada sólo en accuracy. El curso aporta los conceptos de histogramas, transformadas, morfología, CNN, transferencia y evaluación multiclase [1–5]. El informe de estado del arte del proyecto motivó contrastar estas técnicas bajo un protocolo agrupado [6].

Este trabajo pregunta qué aportan las técnicas clásicas solas y junto con representaciones profundas, y si los ajustes de preprocesamiento y desbalance justifican su costo. La meta de 90 % de accuracy por lesión fue **aspiracional**; ninguna decisión experimental se alteró para perseguirla sobre test.

## 4. Planteamiento del problema

Se busca predecir una de siete etiquetas (`akiec`, `bcc`, `bkl`, `df`, `mel`, `nv`, `vasc`) a partir de una imagen dermatoscópica. La unidad de observación visible es la imagen, pero la unidad de independencia adoptada para separar datos y seleccionar modelos es la **lesión**. En el conjunto existen 10.015 imágenes de 7.470 lesiones; 1.956 lesiones tienen más de una fotografía. Una partición aleatoria por foto permitiría que un modelo viera durante el entrenamiento la misma lesión que después aparecería en test [6, 7].

La distribución es desigual: `nv` representa 6.705/10.015 imágenes y 5.403/7.470 lesiones. Por ello se formularon tres preguntas: **(i)** ¿cuál es el rendimiento de descriptores explícitos frente a redes profundas bajo la misma partición?, **(ii)** ¿mejoran de manera aceptable el preprocesamiento, la fusión y el tratamiento del desbalance?, y **(iii)** ¿qué rendimiento conserva un modelo congelado en un test aislado por lesión? El alcance es investigación académica sobre este dataset; no comprende decisión clínica ni independencia comprobada por paciente.

## 5. Justificación

Los métodos clásicos permiten relacionar directamente los experimentos con los contenidos de Visión de Máquina y ofrecen controles interpretables. Las redes preentrenadas permiten estudiar si las representaciones aprendidas capturan señales que los vectores globales omiten. La comparación controlada evita atribuir una mejora a CLAHE, Fourier o un sampler sin medirla. Finalmente, separar por lesión y reservar test protege la credibilidad de las conclusiones, incluso si ello reduce las cifras frente a publicaciones con protocolos distintos [6]. El valor del proyecto está en la trazabilidad de decisiones y límites, además del desempeño alcanzado.

## 6. Objetivos

**Objetivo general.** Diseñar, ejecutar y evaluar de forma reproducible un sistema académico de clasificación de las siete categorías de HAM10000, integrando técnicas clásicas y aprendizaje profundo bajo una partición independiente por lesión.

**Objetivos específicos.** (1) Auditar datos, etiquetas, duplicados y fotografías múltiples y fijar manifiestos sin solapamientos. (2) Comparar descriptores de color, FFT y DWT con CNN propia y redes preentrenadas. (3) Medir mediante ablaciones el efecto de eliminación de pelo, CLAHE, fusión de características y cuatro estrategias de pérdida/muestreo. (4) Seleccionar un modelo usando sólo validación por lesión y criterios cuantitativos fijados previamente. (5) Evaluarlo una vez en test por imagen y por lesión, con análisis por clase, matrices, ROC e incertidumbre. (6) Demostrar la inferencia individual y una muestra aleatoria sin confundirla con la evaluación oficial. Se aspiró a accuracy por lesión ≥90 %, sin tomarla como resultado garantizado.

## 7. Marco teórico

### 7.1. Procesamiento y representación

Un histograma RGB normalizado expresa la frecuencia de intensidades en cada canal, pero pierde su ubicación espacial. Se utilizaron 16 intervalos por canal (48 componentes). Para la versión en gris, la transformada discreta de Fourier bidimensional descompone la señal en frecuencias; el código resumió la potencia de cuatro anillos radiales después de `fft2` y `fftshift`. La DWT bidimensional `db2`, de dos niveles, produjo una aproximación y seis bandas de detalle; la energía media de cada banda aportó siete componentes. Estas decisiones instancian los conceptos de color y análisis multirresolución enseñados en el curso [1, 2]. La concatenación de histogramas con DWT o FFT es una hipótesis de complementariedad, no una garantía de mejora.

La morfología matemática opera sobre estructuras mediante un elemento estructurante. Para el brazo de eliminación de pelo se usó *Black Hat*, definido como cierre menos imagen, con elemento elíptico de 9×9; un umbral generó la máscara y `inpaint` Telea rellenó los píxeles señalados. CLAHE aumentó contraste local limitado en la luminancia `L` del espacio LAB. Ambos métodos pueden alterar señales diagnósticas; por ello se compararon con RGB original y no se incluyeron automáticamente [1, 3, 6].

### 7.2. Clasificadores y aprendizaje

Random Forest ensambla árboles de decisión sobre los vectores explícitos; en la corrida experimental se usaron 200 árboles y `class_weight="balanced_subsample"`. Una CNN, en cambio, aprende filtros espaciales mediante convolución y pooling. Se comparó una CNN de tres bloques entrenada desde cero con DenseNet121 y EfficientNetV2-S inicializadas con pesos ImageNet. La transferencia sustituye la cabeza por siete salidas; el *fine-tuning* entrena primero esa cabeza con el extractor congelado y después descongela toda la red con una tasa menor en el extractor [4, 5].

Para logits \(z_k\), la probabilidad de la clase \(k\) se calculó con softmax:

\[p_k=\frac{e^{z_k}}{\sum_{j=1}^{7}e^{z_j}}.\tag{1}\]

Con clase verdadera \(y\), la entropía cruzada se expresa como

\[L_{CE}=-\log p_y.\tag{2}\]

La versión ponderada multiplica por un peso \(w_y\) derivado **sólo de train**:

\[L_{WCE}=-w_y\log p_y.\tag{3}\]

Focal Loss reduce la contribución de ejemplos fáciles:

\[L_{Focal}=-(1-p_y)^2\log p_y.\tag{4}\]

El sampler balanceado conserva la pérdida (2), pero selecciona imágenes de train con reemplazo y peso proporcional a

\[w_i=\frac{1}{N_{lesiones,clase(i)}\,N_{fotos,lesión(i)}}.\tag{5}\]

Las ecuaciones (2)–(5) describen los brazos del código; no se combinaron todas las pérdidas [4, 5].

### 7.3. Evaluación multiclase

Para cada clase, las métricas básicas son

\[P=\frac{TP}{TP+FP},\qquad R=\frac{TP}{TP+FN},\qquad F1=\frac{2PR}{P+R}.\tag{6}\]

El macro-F1 promedia los siete F1 por igual; la balanced accuracy promedia sus recalls. El AUC macro *one-versus-rest* promedia la capacidad de ordenar casos positivos frente al resto a lo largo de umbrales. No sustituye el recall de melanoma de la decisión `argmax`. Para una lesión \(\ell\) con \(n_\ell\) fotos, la probabilidad agregada y la decisión fueron

\[\bar p_{\ell,k}=\frac{1}{n_\ell}\sum_{i\in\ell}p_{i,k},\qquad \hat y_\ell=\arg\max_k\bar p_{\ell,k}.\tag{7}\]

Se exigió consistencia de etiqueta real dentro de cada lesión. La ecuación (7) evita dar más peso final a una lesión por tener más fotografías [5].

## 8. Estado del arte y referencia experimental

El informe de revisión local [6] reúne estudios sobre HAM10000 y advierte que sus cifras dependen de partición, resolución, desbalance y unidad de evaluación. El estudio de referencia metodológica fue **EFFNet de Ma y colaboradores (2023)**, identificado en el informe con DOI `10.1371/journal.pone.0293266` [8]. Según esa revisión, combinó Black Hat e inpainting, EfficientNetV2-M a 448×448, atención ECA, fusión bilineal jerárquica y Random Forest; reportó 94,96 % de accuracy, 93,16 % de precision, 93,74 % de recall y 93,24 % de F1 bajo un esquema 80/20. El informe **no documenta** una separación por `lesion_id`, AUC comparable ni el momento exacto de balanceo respecto de la partición. Sus cifras son resultados publicados de otro protocolo, no metas verificadas en nuestra evaluación.

Nuestra investigación es una **adaptación metodológica**, no una reproducción exacta: exploró el procesamiento morfológico y la pregunta de fusión, pero usó EfficientNetV2-S a 224×224 sin atención ECA ni fusión bilineal, y un train/validación/test agrupado por lesión. La fusión implementada concatenó embedding con descriptores y usó regresión logística; Random Forest se reservó al baseline clásico. El presupuesto de una T4 y la necesidad de comparaciones atribuibles justificaron esa simplificación. El informe también menciona resultados de DenseNet y ConvNeXt y una caída de macro-F1 al pasar de partición por imagen a lesión; se citan aquí como **síntesis secundaria** de [6], sin afirmar que auditamos los artículos completos. Por las diferencias de protocolo, no es válido concluir que 84,20 % sea inferior en el mismo experimento al 94,96 % reportado por EFFNet.

## 9. Dataset HAM10000 y auditoría

HAM10000 contiene 10.015 imágenes dermatoscópicas de 7.470 lesiones, con siete categorías [7]. Las abreviaturas se conservan según la metadata: `akiec` (queratosis actínicas y carcinoma intraepitelial), `bcc` (carcinoma basocelular), `bkl` (lesiones benignas tipo queratosis), `df` (dermatofibroma), `mel` (melanoma), `nv` (nevus melanocíticos) y `vasc` (lesiones vasculares). La metadata auditada no presentó conflictos de etiqueta o IDs; las rutas de las 10.015 imágenes se resolvieron de forma única al limitar la búsqueda a las dos carpetas originales. Se encontraron **dos pares de duplicados exactos intra lesión y dentro de train**, sin cruce entre particiones; se conservaron por decisión documentada. La auditoría no permite declarar independencia por paciente.

**Tabla 1. Partición congelada de fase 0.**

| Conjunto | Imágenes | Lesiones | Uso |
|---|---:|---:|---|
| Train | 6.981 | 5.229 | Ajuste de modelos, sampler y transformaciones entrenables |
| Validación | 1.514 | 1.121 | Selección y ablaciones |
| Test | 1.520 | 1.120 | Evaluación única después de congelar el modelo |

La partición representa 70/15/15 aproximadamente **por lesión**, con semilla 42, soportes de las siete categorías e intersecciones vacías de `lesion_id` e `image_id`. Los manifiestos y sus huellas se conservaron en el ZIP de fase 0 y fueron verificados por los notebooks siguientes. En train, `nv` representa 3.782/5.229 lesiones; `df` sólo 51. Este desbalance motiva reportar macro-F1 y recalls por categoría.

## 10. Metodología experimental

La Figura 1 resume el flujo. En fase 0 se congeló la partición. Las fases 1–5 y 5B usaron exclusivamente train y validación. La selección exigió \(\Delta\)macro-F1 por lesión ≥+0,01, caídas de accuracy ≤1 punto porcentual, de recall de melanoma y de recall medio minoritario ≤2 puntos cada una, y costo total registrado ≤1,5 veces el control. Las clases minoritarias se fijaron desde train: `akiec`, `df` y `vasc`; `mel` se vigiló aparte. Estas son salvaguardas de decisión interna, **no umbrales clínicos ni pruebas de significación**. Si un brazo incumplía cualquiera, se conservaba el control. Se usó una semilla experimental principal (42), por lo que las diferencias de validación no demuestran estabilidad entre semillas.

**Figura 1. Flujo experimental y frontera de test.**

```mermaid
flowchart TD
 A[HAM10000: 10015 imágenes] --> B[Fase 0: auditoría y partición por lesión]
 B --> C[Train y validación: 18 brazos]
 C --> D[F1: color, DWT, FFT y RF]
 C --> E[F2: CNN, DenseNet121, EfficientNetV2-S]
 E --> F[F3-F4: raw, hair, CLAHE; embedding y fusión]
 F --> G[F5: CE, weighted CE, focal, sampler]
 G --> H[Modelo RAW + sampler congelado]
 F --> I[F5B: CLAHE + sampler, no elegible]
 B --> J[Test sellado]
 H --> K[F6: evaluación única]
 J --> K
 K --> L[Demostración aleatoria e individual]
```

En las redes se usaron imágenes RGB redimensionadas a 224×224, normalización ImageNet, flips horizontal/vertical y rotación aleatoria de hasta 15° **sólo en train**. Se empleó AdamW, batch 16 y entrenamiento máximo de 12 épocas para fase 5, con parada temprana tras cuatro épocas sin mejora de macro-F1 por lesión. El extractor comenzó congelado y se descongeló desde la época configurada como 2; la cabeza y el extractor usaron tasas 3×10⁻⁴ y 1×10⁻⁵, respectivamente. En Kaggle se registró una T4 y se usó precisión mixta cuando hubo CUDA. Las transformaciones de inferencia excluyeron sampler y aumentación. El test no participó en elección de arquitectura, pérdidas o parámetros.

## 11. Implementación de las técnicas de Visión de Máquina

**Fase 1: baseline clásico.** `Pillow` y `NumPy` generaron 48 valores de histograma RGB; `SciPy` resumió cuatro anillos de potencia FFT y `PyWavelets` siete energías DWT `db2`. Se ajustaron tres Random Forest comparables: color, color+DWT y color+FFT. Son rasgos de la imagen completa, sin máscara de lesión; por ello pueden incorporar fondo y perder geometría. El contraste empírico quedó guardado con predicciones y métricas por imagen y lesión.

**Fase 2: representación aprendida.** La CNN propia utilizó tres convoluciones de 32, 64 y 128 canales con ReLU, pooling y promedio espacial. `torchvision` aportó DenseNet121 y EfficientNetV2-S con pesos ImageNet, cabeza de siete clases y posterior fine-tuning. La comparación aisló la ganancia de transferencia y arquitectura frente al control desde cero, aunque arquitecturas distintas también implican capacidad y costo distintos.

**Fases 3–4: operaciones espaciales y fusión.** OpenCV implementó Black Hat/máscara/inpainting y CLAHE en luminancia LAB. Se mostraron ejemplos de **train** para inspección cualitativa. Cada método se contrastó con RGB raw y se evaluó de nuevo el modelo. Después, se extrajo el vector anterior a la cabeza y se concatenó por separado con color, DWT o FFT. `StandardScaler` y regresión logística se ajustaron sólo con train; embedding solo fue el control. Ninguna de estas transformaciones quedó en el clasificador final, pues ninguna pasó todos los márgenes.

**Fases 5–5B: desbalance.** Se comparó CE natural con CE ponderada por conteos de lesiones de train, Focal Loss con exponente 2 y CE con `WeightedRandomSampler`. El sampler ponderó cada imagen por clase y por número de fotos de su lesión. Fase 5B añadió CLAHE al brazo sampler desde el checkpoint CLAHE anterior; fue una prueba controlada adicional, no una modificación del modelo congelado. ConvNeXt-Tiny, DenseNet201, EFFNet completa, segmentación y una aplicación web fueron propuestas o consideradas, **no brazos ejecutados**. Tampoco se ejecutó la fase 5C.

## 12. Resultados experimentales en validación

La Tabla 2 contiene **los 18 brazos realmente ejecutados**, todos sobre **1.121 lesiones de validación**. Las métricas por imagen y los tiempos constan en `05_Tablas/Consolidado_validacion_fases_01_05B.csv`. Cada fila es una corrida, no una media entre semillas.

**Tabla 2. Validación por lesión; AUC es macro OvR.**

| Fase y experimento | Accuracy % | Macro-F1 % | Recall `mel` % | AUC |
|---|---:|---:|---:|---:|
| 1 · Color + Random Forest | 78,23 | 43,66 | 34,78 | 0,9270 |
| 1 · Color + DWT + Random Forest | 78,14 | 44,42 | 29,35 | 0,9182 |
| 1 · Color + FFT + Random Forest | 79,48 | 47,98 | 33,70 | 0,9250 |
| 2 · CNN propia | 75,20 | 32,07 | 13,04 | 0,8972 |
| 2 · DenseNet121 | 87,15 | 71,35 | 43,48 | 0,9762 |
| 2 · EfficientNetV2-S | 87,07 | 73,53 | 56,52 | 0,9700 |
| 3 · RGB raw | 87,42 | 73,36 | 58,70 | 0,9720 |
| 3 · Hair removal | 86,80 | 73,28 | 57,61 | 0,9754 |
| 3 · CLAHE | 87,69 | 75,26 | 56,52 | 0,9709 |
| 4 · Embedding solo | 85,91 | 70,67 | 58,70 | 0,9644 |
| 4 · Embedding + color | 85,91 | 71,53 | 60,87 | 0,9647 |
| 4 · Embedding + DWT | 85,73 | 70,41 | 57,61 | 0,9652 |
| 4 · Embedding + FFT | 85,73 | 70,54 | 56,52 | 0,9651 |
| 5 · CE natural | 87,24 | 73,79 | 59,78 | 0,9735 |
| 5 · CE ponderada | 85,73 | 74,35 | 68,48 | 0,9729 |
| 5 · Focal Loss | 87,42 | 74,13 | 61,96 | 0,9734 |
| 5 · RAW + Balanced Sampler | 86,89 | 74,88 | 66,30 | 0,9744 |
| 5B · CLAHE + Balanced Sampler | 87,60 | 76,52 | 71,74 | 0,9721 |

El mejor baseline clásico según macro-F1 fue color+FFT (47,98 %), por encima de color solo (43,66 %), aunque su recall de melanoma fue ligeramente menor. La CNN propia alcanzó 32,07 %, mientras DenseNet121 y EfficientNetV2-S superaron 71 %. EfficientNetV2-S fue admisible frente a DenseNet121 según los criterios archivados. La fase 3 mostró que CLAHE puede subir macro-F1, pero redujo el recall de melanoma de 58,70 % a 56,52 % frente a raw: −2,17 puntos, más que el máximo permitido. Hair removal no alcanzó la ganancia de macro-F1 y excedió el margen de costo. En fase 4, embedding+color mejoró el control sólo +0,86 puntos de macro-F1; DWT y FFT no mejoraron. Ninguna fusión cumplió la regla.

En fase 5, CE ponderada elevó el recall de melanoma a 68,48 %, pero no obtuvo la ganancia mínima de macro-F1 y bajó accuracy más de lo permitido frente a CE natural. Focal Loss tampoco alcanzó la ganancia de macro-F1. RAW+sampler sí cumplió los cinco márgenes: respecto de CE natural ganó **1,09 puntos** de macro-F1 y **6,52 puntos** de recall de melanoma, con accuracy −0,36 puntos, recall minoritario +8,02 puntos y costo registrado 1,36×. Su selección no se basó en accuracy máxima.

CLAHE+sampler de fase 5B fue el brazo de mayor macro-F1 de validación (76,52 %) y recall de melanoma (71,74 %). Sin embargo, frente a RAW+sampler redujo el recall medio de `akiec`, `df`, `vasc` **2,94 puntos** (77,09 %→74,15 %) y costó **1,97×** en tiempo registrado (1.230,06 s/12 épocas frente a 624,86 s/9 épocas); incumplió dos límites. Su caída minoritaria provino de `akiec` (23/34→20/34 aciertos; −8,82 puntos de recall), mientras `df` y `vasc` permanecieron en 7/11 y 15/15. Las diferencias proceden de una sola semilla. El tiempo incluye las épocas registradas y la validación de cada época; el costo completo de inferencia/extracción aislada no quedó documentado.

## 13. Selección y arquitectura del modelo definitivo

El modelo conservado es **EfficientNetV2-S + RGB RAW + transferencia ImageNet + fine-tuning + aumentación de train + Cross-Entropy + Balanced Sampler de train**. No incorpora CLAHE, eliminación de pelo, descriptores clásicos, Random Forest ni fusión. Se congeló el checkpoint `final_model.pt` con SHA-256 `2ee042e50b604ef5e2fd066e370351cb0ab11019830d83c22daf001e237a0340`, antes de abrir test. La elección respetó la regla de la sección 10: 5B tuvo mejor accuracy y macro-F1 de validación, pero no era elegible. Mantener el modelo previamente congelado impidió usar test para resolver ese compromiso.

**Figura 2. Procesamiento del modelo definitivo.**

```mermaid
flowchart LR
 A[RGB raw] --> B[Resize 224×224]
 B --> C[Tensor y normalización ImageNet]
 C --> D[EfficientNetV2-S preentrenada y ajustada]
 D --> E[Cabeza lineal: siete logits]
 E --> F[Softmax: siete probabilidades]
 F --> G[Argmax por imagen]
 F --> H[Media de probabilidades por lesion_id]
 H --> I[Argmax por lesión]
 J[Train: flips, rotación, sampler y CE] -. ajusta pesos .-> D
```

La cabeza tiene siete salidas en el orden `akiec, bcc, bkl, df, mel, nv, vasc`. En inferencia no se aplican aumentación ni sampler. La selección primaria y el resultado principal usan la regla de agregación (7), no un voto de etiquetas.

## 14. Evaluación final sobre test independiente

Una vez congelado el modelo y recibida autorización, se ejecutó la evaluación completa de test **una sola vez**. La Tabla 3 distingue la unidad de análisis. Validación había guiado la elección; estos datos de test describen el comportamiento del modelo ya fijado y no se usaron para reentrenarlo.

**Tabla 3. Métricas oficiales de test.**

| Unidad | N | Accuracy % | Balanced accuracy % | Precision macro % | Recall macro % | Macro-F1 % | AUC OvR macro % | Recall `mel` % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Imagen | 1.520 | 79,08 | 72,19 | 60,75 | 72,19 | 64,67 | 95,52 | 62,07 |
| Lesión (principal) | 1.120 | **84,20** | **75,67** | 64,75 | 75,67 | **68,55** | **96,87** | **58,70** |

La accuracy por lesión fue 943/1.120. Respecto de validación del mismo brazo, descendió de 86,89 % a 84,20 % de accuracy, de 74,88 % a 68,55 % de macro-F1 y de 66,30 % a 58,70 % de recall de melanoma. Estas diferencias son **descriptivas entre conjuntos**, no estimaciones causales de sobreajuste. El AUC por lesión de 0,9687 mide discriminación a través de umbrales; coexiste con recall de melanoma 54/92 = 58,70 % al decidir con `argmax`.

**Tabla 4. Desempeño de test por categoría y lesión.**

| Clase | Lesiones | Precision % | Recall % | F1 % |
|---|---:|---:|---:|---:|
| `akiec` | 34 | 71,88 | 67,65 | 69,70 |
| `bcc` | 49 | 77,08 | 75,51 | 76,29 |
| `bkl` | 109 | 63,64 | 64,22 | 63,93 |
| `df` | 11 | 36,36 | 72,73 | 48,48 |
| `mel` | 92 | 49,09 | 58,70 | 53,47 |
| `nv` | 810 | 95,21 | 90,86 | 92,99 |
| `vasc` | 15 | 60,00 | 100,00 | 75,00 |

La matriz absoluta por lesión (Tabla 5 y Figura 3) identifica 19 melanomas clasificados como `nv` y 10 como `bkl`; además, 39 nevos se clasificaron como `mel`. Esto explica simultáneamente sensibilidad y precision moderadas de melanoma. `nv` aporta 736 aciertos de 810 lesiones y domina la accuracy global. El 100 % de recall de `vasc` se obtuvo sobre sólo 15 lesiones; no debe extrapolarse como rendimiento estable.

**Tabla 5. Matriz de confusión de test por lesión; filas reales y columnas predichas.**

| Real \ Predicha | akiec | bcc | bkl | df | mel | nv | vasc |
|---|---:|---:|---:|---:|---:|---:|---:|
| akiec | 23 | 3 | 6 | 1 | 0 | 1 | 0 |
| bcc | 3 | 37 | 4 | 2 | 0 | 1 | 2 |
| bkl | 2 | 6 | 70 | 1 | 15 | 15 | 0 |
| df | 0 | 0 | 0 | 8 | 2 | 1 | 0 |
| mel | 2 | 0 | 10 | 4 | 54 | 19 | 3 |
| nv | 2 | 2 | 20 | 6 | 39 | 736 | 5 |
| vasc | 0 | 0 | 0 | 0 | 0 | 0 | 15 |

**Figura 3. Matriz de confusión absoluta por lesión.**

![Matriz absoluta de test por lesión](../figures/Test_confusion_por_lesion_absoluta.png)

**Figura 4. Matriz de confusión absoluta por imagen.** Sus denominadores difieren de los de la Figura 3 y no se deben sumar entre sí.

![Matriz absoluta de test por imagen](../figures/Test_confusion_por_imagen_absoluta.png)

**Figura 5. Curvas ROC one-versus-rest por lesión.** El ZIP final conserva también las curvas por imagen y las matrices normalizadas.

![Curvas ROC de test por lesión](../figures/Test_ROC_por_lesion.png)

Se calcularon intervalos **bootstrap percentiles del 95 % por lesión**, con 500 remuestreos de 1.120 lesiones con reemplazo y semilla 42. Los percentiles 2,5 y 97,5 fueron: accuracy **[82,14 %; 86,30 %]**, macro-F1 **[62,40 %; 73,42 %]** y recall de melanoma **[48,93 %; 69,23 %]**. No son intervalos por imagen ni garantías de rendimiento en otra población. El tamaño reducido de `df`, `vasc` y `mel` amplía la incertidumbre de sus métricas.

## 15. Demostración del modelo

El notebook ejecutado de demostración carga el mismo checkpoint, comprueba su huella y selecciona con semilla configurable **dos imágenes por cada clase de test, de lesiones diferentes**, antes de consultar predicciones. En cada una realiza inferencia real, muestra imagen, clase real, predicción, siete probabilidades y tiempo; verde indica acierto y rojo error. Con semilla 1 obtuvo **12/14 aciertos (85,71 %)**. También permite clasificar una ruta individual `IMAGE_PATH`, de acuerdo con el requisito conocido del profesor para el video. Esa muestra balanceada por diseño y de sólo 14 fotografías **no sustituye** la Tabla 3 ni estima una nueva accuracy poblacional. El video aún debe grabarlo el usuario; este informe no afirma su entrega.

## 16. Discusión

La comparación interna respalda tres observaciones. Primero, en este protocolo los vectores clásicos globales y la CNN desde cero rindieron menos que las dos redes preentrenadas, lo cual es compatible con la utilidad de transferencia para un conjunto limitado y desbalanceado; no aísla por sí solo si la diferencia procede de pesos, capacidad o arquitectura. Segundo, una mejora en macro-F1 o accuracy aislada no bastó para adoptar CLAHE: en fase 3 afectó el recall de melanoma, y en 5B el promedio minoritario y el costo excedieron los límites. Tercero, el sampler en train ofreció un compromiso mejor que CE natural bajo la regla predefinida. Así, la incorporación de técnicas del curso respondió a evidencia experimental, no a acumular complejidad.

La diferencia validación→test y la brecha entre accuracy y macro-F1 ponen de relieve que una sola cifra oculta errores clínicamente relevantes, especialmente el recall de melanoma y los pequeños soportes. **Hipótesis no demostradas:** variación entre particiones, diferencias de adquisición, información fina perdida al usar 224×224 o dependencia del muestreo podrían contribuir a la caída; no hay experimentos adicionales que permitan atribuirles causalidad. Las comparaciones con EFFNet [8] quedan limitadas por arquitectura, resolución y protocolo de split diferentes. El resultado principal de 84,20 % es honesto con la evaluación agrupada y no justifica presentarlo como herramienta diagnóstica.

## 17. Limitaciones

El test es independiente por **lesión**, no por paciente ni institución. Se trabajó con una sola partición y una semilla experimental principal; por tanto, las ventajas pequeñas en validación pueden depender de esa realización. El uso repetido de una misma validación para varias decisiones puede introducir optimismo de selección, aunque test permaneció sellado. La base es fuertemente desbalanceada y algunas categorías tienen 11–15 lesiones en test. Los intervalos bootstrap se refieren a este test y a este procedimiento, sin validación externa. El tratamiento morfológico puede modificar rasgos de la lesión, y los descriptores clásicos se calcularon sobre la imagen completa. No se evaluó calibración clínica, robustez entre dispositivos, explicabilidad causal ni seguridad de uso sanitario. El costo de inferencia aislada no está documentado como benchmark comparable; los tiempos de entrenamiento registrados no incluyen necesariamente todo el proceso extremo a extremo. No se dispuso de una rúbrica o enunciado específico del proyecto del profesor en los archivos locales; la exigencia del video consta en el registro de decisiones.

## 18. Trabajos futuros

Sin alterar el resultado reportado, una extensión académica podría repetir los brazos decisivos con varias semillas y particiones agrupadas; medir validación externa por institución o paciente si esos identificadores se obtienen; estudiar calibración, umbrales de melanoma y análisis de errores con un conjunto independiente; y evaluar resolución, artefactos y costo de inferencia mediante diseños de un factor por vez. Cualquier cambio de modelo exigiría nuevo protocolo de evaluación y no reutilizar el test actual como validación. También queda pendiente grabar el video solicitado usando el notebook individual ya preparado, conservando los errores de la muestra aleatoria.

## 19. Conclusiones

Se completó una comparación incremental y trazable de **18 experimentos** que enlaza color, Fourier, wavelets, morfología, CNN y transferencia con los contenidos del curso. El modelo elegible congelado fue EfficientNetV2-S con RGB raw, fine-tuning, aumentación y muestreo balanceado de train; las técnicas clásicas se evaluaron, pero no forman parte de su inferencia. En test por lesión alcanzó **84,20 % de accuracy, 68,55 % de macro-F1, 75,67 % de balanced accuracy, 96,87 % de AUC macro y 58,70 % de recall de melanoma**. La meta de 90 % no se alcanzó. La separación por lesión, la selección anterior a test y la publicación de resultados negativos sostienen la validez interna de estas conclusiones, dentro de las limitaciones descritas. La demostración 12/14 muestra funcionamiento, no validación clínica ni reemplazo del test oficial.

## 20. Referencias bibliográficas y fuentes de evidencia

[1] Prieto, F. (2026). *VM_Clases_01_a_04_Unificadas.ipynb*. Material oficial de Visión de Máquina, Universidad Nacional de Colombia, archivo local de la asignatura.

[2] Prieto, F. (2026). *Análisis multirresolución de imágenes* (`Tarea1.pdf`). Material oficial de Visión de Máquina, Universidad Nacional de Colombia, archivo local.

[3] Prieto, F. (2026). *VM_Clases_Octubre_CNN_Transfer_Morfologia_Unificadas.ipynb* y *VM_20261022_Morfologia_Matematica.pdf*. Materiales oficiales de Visión de Máquina, archivos locales.

[4] Prieto, F. (2026). *VM_Redes_Neuronales_P1_a_P5_Unificadas.ipynb* y *Redes neuronales artificiales: entrenamiento, evaluación y desbalance de datos* (`Tarea2.pdf`). Materiales oficiales de Visión de Máquina, archivos locales.

[5] Prieto, F. (2026). *Arquitecturas profundas — Transfer Learning* (`Tarea3-Incompleta.pdf`). Material oficial de Visión de Máquina, archivo local; documento incompleto.

[6] *Estado del arte y propuesta integradora para clasificación multiclase de HAM10000*. Informe de investigación profunda disponible en `02_Estado_del_Arte/estado_del_arte.pdf`, 16 pp. **Fuente secundaria** para los estudios descritos; no sustituye la lectura de los artículos completos.

[7] Tschandl, P., Rosendahl, C. y Kittler, H. (2018). *The HAM10000 dataset, a large collection of multi-source dermatoscopic images of common pigmented skin lesions*. *Scientific Data*. DOI: [10.1038/sdata.2018.161](https://doi.org/10.1038/sdata.2018.161). Datos bibliográficos tomados del informe [6].

[8] Ma, X., Shan, J., Ning, F., Li, W. y Li, H. (2023). *EFFNet: A skin cancer classification model based on feature fusion and random forests*. *PLOS ONE*. DOI: [10.1371/journal.pone.0293266](https://doi.org/10.1371/journal.pone.0293266). Protocolo y resultados descritos según el informe [6]; artículo completo no auditado aquí.

**Fuentes primarias de nuestros resultados:** notebooks ejecutados de `01_Notebooks_Ejecutados/`, ZIP de `02_ZIP_Resultados/`, consolidado de `05_Tablas/`, figuras de `06_Figuras_y_matrices/`, código `03_Codigo_y_dependencias/ham_project.py` y `experiments.py`, y manifiesto congelado `04_Modelo_Definitivo/FROZEN_MODEL.json`. No son publicaciones externas y sus métricas se identifican por fase, unidad y conjunto en las Tablas 1–4.

## 21. Anexos y trazabilidad

**Anexo A.** Los ocho notebooks ejecutados documentan entradas, configuración, outputs y controles desde fase 0 hasta la demostración. Los siete ZIP guardan manifiestos, predicciones, métricas, historiales, checkpoints y huellas. La guía técnica aprobada (`07_Documentacion/GUIA_EXPLICATIVA.md`) explica el contenido individual de cada artefacto sin necesidad de ejecutarlo.

**Anexo B.** `05_Tablas/Consolidado_validacion_fases_01_05B.csv` conserva 18 brazos × 2 unidades; `05_Tablas/Metricas_finales_test_imagen_lesion.csv` conserva el resumen oficial; `06_Figuras_y_matrices/Test_metricas_por_clase_lesion.csv` y el ZIP final sustentan la Tabla 4 y los intervalos. Las huellas globales se listan en `07_Documentacion/SHA256SUMS.txt`. El checkpoint definitivo es el mismo de fase 5; fase 5B no lo reemplazó.

**Anexo C. Pendientes administrativos.** Completar integrantes, adscripción, profesor y fecha de portada; solicitar la consigna o rúbrica específica si existe; revisar citas bibliográficas contra sus textos originales sólo si posteriormente se autoriza esa consulta. Este borrador queda pendiente de la revisión académica de Luna antes de maquetar PDF.
