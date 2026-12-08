# Guía explicativa del proyecto HAM10000

> Copia complementaria para GitHub. Los nombres de carpetas `01_Notebooks_Ejecutados`, `02_ZIP_Resultados`, `05_Tablas` y `06_Figuras_y_matrices` corresponden a la entrega original `09_Entrega_Profesor`; en este repositorio se consultan como `notebooks/`, activos de `releases/`, `results/` y `figures/`. El contenido científico aprobado se conserva.

## 1. Objetivo y protocolo

El proyecto estudia la clasificación de siete diagnósticos dermatoscópicos con HAM10000, desde descriptores clásicos hasta redes convolucionales y preprocesamiento. La partición de fase 0 se fijó por `lesion_id`: train 6.981 imágenes/5.229 lesiones; validación 1.514/1.121; test 1.520/1.120. La agregación por lesión promedia las probabilidades de todas las imágenes de la lesión y aplica `argmax`. La métrica primaria para seleccionar es macro-F1 por lesión, con límites preestablecidos para accuracy, recall de melanoma, recall minoritario y costo.

La selección y ajustes se hicieron con train/validación. Test se evaluó una sola vez luego de congelar el modelo. Las métricas reportadas no deben mezclarse entre unidades: una fila por imagen no equivale a una fila por lesión. La partición por lesión no permite afirmar independencia por paciente.

## 2. Comparación completa de experimentos en validación por lesión

| Experimento | Accuracy | Macro-F1 | Recall melanoma | AUC OvR macro | Lesiones |
|---|---:|---:|---:|---:|---:|
| F1 · Color + Random Forest | 78.23% | 43.66% | 34.78% | 0.9270 | 1121 |
| F1 · Color + DWT + Random Forest | 78.14% | 44.42% | 29.35% | 0.9182 | 1121 |
| F1 · Color + FFT + Random Forest | 79.48% | 47.98% | 33.70% | 0.9250 | 1121 |
| F2 · CNN propia | 75.20% | 32.07% | 13.04% | 0.8972 | 1121 |
| F2 · DenseNet121 | 87.15% | 71.35% | 43.48% | 0.9762 | 1121 |
| F2 · EfficientNetV2-S | 87.07% | 73.53% | 56.52% | 0.9700 | 1121 |
| F3 · Raw | 87.42% | 73.36% | 58.70% | 0.9720 | 1121 |
| F3 · Hair removal | 86.80% | 73.28% | 57.61% | 0.9754 | 1121 |
| F3 · CLAHE | 87.69% | 75.26% | 56.52% | 0.9709 | 1121 |
| F4 · Embedding | 85.91% | 70.67% | 58.70% | 0.9644 | 1121 |
| F4 · Embedding + color | 85.91% | 71.53% | 60.87% | 0.9647 | 1121 |
| F4 · Embedding + DWT | 85.73% | 70.41% | 57.61% | 0.9652 | 1121 |
| F4 · Embedding + FFT | 85.73% | 70.54% | 56.52% | 0.9651 | 1121 |
| F5 · CE natural | 87.24% | 73.79% | 59.78% | 0.9735 | 1121 |
| F5 · CE ponderada | 85.73% | 74.35% | 68.48% | 0.9729 | 1121 |
| F5 · Focal Loss | 87.42% | 74.13% | 61.96% | 0.9734 | 1121 |
| F5 · RAW + Balanced sampler | 86.89% | 74.88% | 66.30% | 0.9744 | 1121 |
| F5B · CLAHE + Balanced sampler | 87.60% | 76.52% | 71.74% | 0.9721 | 1121 |

El consolidado CSV contiene, además, las dos unidades de cada brazo, balanced accuracy, precision/recall/F1 macro y ponderados, soportes y tiempos registrados.

## 3. Resultado definitivo de test

| Unidad | N | Accuracy | Balanced accuracy | Precision macro | Recall macro | F1 macro | AUC macro | Recall melanoma |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Imagen | 1.520 | 79,08 % | 72,19 % | 60,75 % | 72,19 % | 64,67 % | 0,9552 | 62,07 % |
| Lesión (principal) | 1.120 | **84,20 %** | 75,67 % | 64,75 % | 75,67 % | 68,55 % | 0,9687 | 58,70 % |

La meta experimental ≥90 % de accuracy por lesión **no se alcanzó**. Los intervalos bootstrap percentiles del 95 % por lesión, con 500 remuestreos y semilla 42, son accuracy [82,14 %, 86,30 %], macro-F1 [62,40 %, 73,42 %] y recall melanoma [48,93 %, 69,23 %]. Las métricas son evaluación de HAM10000 y no evidencian utilidad clínica.

## 4. Elección del modelo

El modelo definitivo es EfficientNetV2-S, RGB RAW a 224×224, entropía cruzada y Balanced sampler aplicado sólo a train. La selección principal fue macro-F1 por lesión. En validación, RAW + sampler obtuvo 86,89 % accuracy, 74,88 % macro-F1 y 66,30 % recall melanoma. Frente a CE natural superó los márgenes originales: Δmacro-F1 +1,09 puntos, Δaccuracy −0,36 puntos, Δrecall melanoma +6,52 puntos, Δrecall minoritario +8,02 puntos y costo 1,36×.

Otros brazos alcanzaron más accuracy de validación, pero accuracy sola no decide la selección. CLAHE + CE de fase 3 logró 87,69 %, pero perdió 2,17 puntos de recall de melanoma frente a raw, por encima del máximo deterioro permitido (2 puntos). En fase 5B, CLAHE + sampler obtuvo 87,60 % accuracy, 76,52 % macro-F1 y 71,74 % recall melanoma. Sin embargo, el macro-recall de las clases minoritarias cayó 2,94 puntos, más que el margen −2, y el tiempo fue 1,97×, por encima del límite 1,5×. Por eso no fue elegible para sustituir al control. Las fases 5B y 5C se cerraron conservando RAW + sampler.

## 5. Demostración aleatoria

La demostración ejecutada sortea dos imágenes de test por clase, en lesiones distintas, con semilla 1. La selección se hace desde el manifiesto antes de consultar predicciones. El modelo infiere las 14 imágenes; hubo 12 aciertos y 2 errores: accuracy muestral **85,71 %**. Es una ilustración de funcionamiento, no una nueva estimación del rendimiento general. Las métricas oficiales siguen siendo las de la tabla de test.

## 6. Explicación individual de notebooks y ZIP

### Fase 0 — `00_Auditoria_datos_y_split.ipynb`

**Entradas y procedimiento.** Recibe HAM10000 como Input de Kaggle y localiza la metadata y las dos carpetas originales de imágenes. Audita IDs, etiquetas, rutas, duplicados y lesiones con varias fotografías. Calcula conteos y distribuciones y produce una partición reproducible por `lesion_id`; el mosaico visual usa sólo train. No entrena un clasificador.

**Resultado e interpretación.** Se obtuvieron train 6.981/5.229, validación 1.514/1.121 y test 1.520/1.120 imágenes/lesiones. Las intersecciones de IDs entre particiones son la comprobación de aislamiento, no una medida de desempeño.

**ZIP `Fase_00_Datos_y_split.zip`.** `manifest_train.csv`, `manifest_val.csv` y `manifest_test.csv` asignan cada imagen a una sola fase y alimentan todos los notebooks siguientes; `split_config.json` e `intentos_split.json` registran cómo se fijó la partición; `auditoria.json` y `auditoria_resumen.md` documentan controles; `intersecciones_image_id.csv`, `intersecciones_lesion_id.csv` y `duplicados_exactos.csv` permiten revisar fugas y duplicados; `conteos_por_split.csv`, `conteos_por_clase.csv` y `figuras/mosaico_solo_train.png` resumen EDA. `checksums.sha256` registra huellas internas. El notebook conserva las salidas visibles de esa ejecución.

### Fase 1 — `01_Baseline_clasico.ipynb`

**Entradas y procedimiento.** Lee los manifiestos train/validación de fase 0 y las imágenes originales. Extrae histogramas RGB, energías wavelet y bandas de potencia Fourier; compara color, color+DWT y color+FFT con Random Forest. Entrena sólo con train y mide por imagen y lesión en validación.

**Resultado e interpretación.** Color+FFT logró 79,48 % accuracy y 47,98 % macro-F1 por lesión. La diferencia con las redes profundas posteriores muestra el límite de estos descriptores globales en esta partición; no prueba que Fourier sea inútil en otros diseños.

**ZIP `Fase_01_Baseline_clasico.zip`.** `features_train.npz` y `features_val.npz` guardan los vectores asociados a `image_id`; `color/model.joblib`, `color_wavelet/model.joblib` y `color_fourier/model.joblib` guardan los bosques; `comparacion.csv` coteja brazos; cada carpeta contiene `summary.json`, `figuras/val_metricas.csv`, `figuras/val_predicciones.csv`, `figuras/val_predicciones_lesion.csv`, tablas por clase y matrices/ROC. `config.json`, `manifest_hashes.json` y `checksums.sha256` dan trazabilidad. Sus resultados son el control clásico para fase 2.

### Fase 2 — `02_CNN_transfer_learning.ipynb`

**Entradas y procedimiento.** Reutiliza los manifiestos y compara una CNN entrenada desde cero con DenseNet121 y EfficientNetV2-S con pesos ImageNet. Cambia la cabeza a siete clases, entrena primero la cabeza y luego ajusta la red. Selecciona por validación por lesión bajo los márgenes predefinidos. ConvNeXt-Tiny estaba prevista como opción en código, pero no consta como brazo experimental en el ZIP.

**Resultado e interpretación.** EfficientNetV2-S obtuvo 73,53 % macro-F1 por lesión, frente a 71,35 % de DenseNet121 y 32,07 % de la CNN propia. Se eligió como arquitectura candidata para las ablaciones posteriores; ello no equivale aún a seleccionar el modelo final.

**ZIP `Fase_02_CNN_transfer_learning.zip`.** `cnn/`, `densenet121/` y `efficientnet_v2_s/` contienen `best.pt` (mejor época por macro-F1 de lesión), `last.pt`, `history.json`, `summary.json` y `figuras/val_*` por unidad. `comparacion.csv`, `criterios_seleccion.json` y `candidato_validacion.json` registran comparación y elección; `manifest_hashes.json` y `checksums.sha256` sustentan la continuidad. El mejor checkpoint de la arquitectura elegida inicia la fase 3.

### Fases 3–4 — `03_04_Preprocesamiento_y_fusion.ipynb`

**Entradas y procedimiento.** Parte del checkpoint candidato de fase 2. Reentrena de forma comparable con RGB raw, eliminación de pelo por Black Hat/inpainting y CLAHE, siempre usando los mismos manifiestos. Elige un método admisible en validación; extrae embeddings de train/validación y los concatena por separado con color, DWT o FFT. Ajusta `StandardScaler` y regresión logística sólo con train y compara contra embedding solo.

**Resultado e interpretación.** CLAHE+CE obtuvo 75,26 % macro-F1 por lesión, pero redujo recall melanoma frente a raw más allá del margen. Raw siguió como método admisible; ninguna fusión superó todos los criterios. Mejorar una cifra aislada no bastaba para cambiar el flujo.

**ZIP `Fases_03_04_Preprocesamiento_y_fusion.zip`.** `raw/`, `hair/`, `clahe/` incluyen `best.pt`, `last.pt`, `history.json`, `summary.json` y figuras de validación. `embeddings_train.npz` y `embeddings_val.npz` contienen embedding y descriptores por imagen. `embedding/`, `embedding_color/`, `embedding_wavelet/` y `embedding_fourier/` guardan `model.joblib`, `summary.json` y `figuras/val_*`. `comparacion_preprocesamiento.csv`, `comparacion_fusion.csv`, `criterios_preprocesamiento.json`, `criterios_fusion.json` y `metodo_validacion.json` explican la decisión que alimenta fase 5.

### Fase 5 — `05_Optimizacion.ipynb`

**Entradas y procedimiento.** Desde el método raw elegido en fase 3, compara CE natural, CE con pesos por clase, Focal Loss y CE con Balanced Sampler. Conserva el split y evalúa cada brazo en validación por imagen/lesión. La regla de selección exige mejorar macro-F1 sin exceder pérdidas permitidas de accuracy y recall ni el límite de coste.

**Resultado e interpretación.** RAW+Balanced Sampler logró 74,88 % macro-F1, 86,89 % accuracy y 66,30 % recall melanoma por lesión. Frente a CE natural pasó los umbrales originales y se congeló, aunque otros brazos tenían más accuracy de validación.

**ZIP `Fase_05_Optimizacion_y_modelo_congelado.zip`.** `ce/`, `weighted_ce/`, `focal/` y `balanced_sampler/` contienen `best.pt`, `last.pt`, `history.json`, `summary.json` y `figuras/val_*`. `comparacion.csv` y `criterios_seleccion.json` muestran la decisión; `FROZEN_MODEL.json` fija arquitectura, método, orden de clases, agregación y SHA-256; `final_model.pt` es la copia congelada del checkpoint ganador. El ZIP es el origen del modelo usado en fases 6 y demostración.

### Fase 5B — `05B_Optimizacion_CLAHE_sampler.ipynb`

**Entradas y procedimiento.** Usa el checkpoint CLAHE de fase 3 y contrasta configuración, manifiestos y huella del modelo congelado de fase 5 antes de entrenar el brazo CLAHE+sampler. Compara por imagen/lesión con el modelo RAW+sampler, aplicando sin cambios la regla de selección.

**Resultado e interpretación.** Logró 76,52 % macro-F1, 87,60 % accuracy y 71,74 % recall melanoma por lesión. El recall medio de clases minoritarias bajó 2,94 puntos y el coste relativo fue 1,97×, así que no sustituyó el modelo congelado.

**ZIP `Fase_05B_CLAHE_balanced_sampler.zip`.** `clahe_balanced_sampler/best.pt`, `last.pt`, `history.json`, `summary.json` y `figuras/val_*` documentan el nuevo brazo; `comparacion.csv`, `comparacion_unidades.csv` y `criterios_seleccion_5b.json` lo confrontan con el congelado; `procedencia.json` y `CANDIDATO_5B.json` documentan origen y condición de candidato. `checksums.sha256` verifica los miembros. Fase 6 conserva el modelo previo.

### Fase 6 — `06_Evaluacion_final.ipynb`

**Entradas y procedimiento.** Carga `final_model.pt` y `FROZEN_MODEL.json`, comprueba sus huellas y lee el manifiesto test sellado. Ejecuta una sola evaluación de todas las imágenes, promedia probabilidades por lesión y calcula métricas, matrices, ROC e intervalos bootstrap por lesión. Ya está ejecutado: abrir este notebook sólo en modo lectura.

**Resultado e interpretación.** Accuracy oficial 79,08 % por imagen y **84,20 % por lesión**; macro-F1 por lesión 68,55 % y recall melanoma 58,70 %. La meta de 90 % no se alcanzó; la incertidumbre se presenta en la sección de métricas.

**ZIP `Fase_06_Evaluacion_final_test.zip`.** `summary.json` identifica modelo y ejecución; `figuras/test_metricas.csv` contiene métricas por imagen/lesión; `figuras/test_predicciones.csv` y `figuras/test_predicciones_lesion.csv` guardan probabilidades y predicciones por unidad; `figuras/test_imagen_clases.csv`, `figuras/test_lesion_clases.csv`, `figuras/test_*_confusion.csv` y PNG/ROC exponen errores por clase; `bootstrap_lesion_95ci.json` registra los intervalos; `config.json` y `checksums.sha256` dan trazabilidad. La demostración sólo lee estos resultados como contexto.

### Demostración — `07_Demostracion_aleatoria.ipynb`

**Entradas y procedimiento.** Recibe el HAM10000 original, `VM_KAGGLE_INPUT.zip`, el ZIP de fase 5 y el ZIP de fase 6. Comprueba huellas y manifiestos, sortea con semilla configurable dos imágenes por clase de test y de lesiones distintas, sin mirar predicciones guardadas. Ejecuta inferencia real para la cuadrícula 7×2, muestra probabilidades y tiempo por imagen; la celda `IMAGE_PATH` permite una clasificación individual.

**Resultado e interpretación.** Con semilla 1 se observaron 12/14 aciertos (85,71 %), una muestra ilustrativa. Los resultados oficiales permanecen en el ZIP de fase 6.

**ZIP.** No hay ZIP de demostración separado. `07_Demostracion_aleatoria.ipynb` guarda el sorteo, la cuadrícula, las probabilidades y los tiempos en sus outputs; consume el checkpoint de fase 5 y lee las métricas de fase 6, sin volver a medir todo test.

## 7. Fundamentos de los métodos y relación con el curso

Los notebooks oficiales del profesor presentan histogramas y espacios de color, FFT, DWT, morfología, CNN, transferencia, aumentación, métricas y prevención de fuga de datos (véase `03_Planificacion/REVISION_PRELIMINAR.md` en el proyecto). El código de esta entrega adapta esas ideas a HAM10000. Los ejemplos docentes no constituyen resultados del proyecto; las cifras de esta guía proceden de los ZIP ejecutados. Se usaron `Pillow`, `NumPy`, `SciPy`, `PyWavelets`, `OpenCV`, `scikit-learn`, `PyTorch` y `torchvision` según el brazo experimental, no todas las bibliotecas presentes en el curso.

| Fuente oficial revisada (en `01_Material_Curso` del proyecto) | Conceptos que sustentan la implementación |
|---|---|
| `VM_Clases_01_a_04_Unificadas.ipynb` y `Tarea1.pdf` | Histogramas, color, procesamiento espacial, Fourier y wavelets. |
| `VM_Clases_Octubre_CNN_Transfer_Morfologia_Unificadas.ipynb`, `VM_20261022_Morfologia_Matematica.pdf` y `Tarea3-Incompleta.pdf` | CNN, transferencia, aumentación y operadores morfológicos. |
| `VM_Redes_Neuronales_P1_a_P5_Unificadas.ipynb` y `Tarea2.pdf` | Softmax, pérdidas, optimización, desbalance, métricas y ejemplos de data leakage. |

Los valores concretos de kernels, bins, capas y tasas que siguen se comprobaron en `03_Codigo_y_dependencias/ham_project.py` y `experiments.py`; no se atribuyen como parámetros obligatorios de los ejercicios del curso. Los materiales oficiales permanecen en la carpeta del proyecto y no son necesarios para leer esta entrega.

### Descriptores clásicos y clasificación

- **Características de color.** Un histograma resume cuánto aparece cada intensidad. `classical_features` convierte la imagen a RGB, la redimensiona a 224×224, divide cada canal en 16 intervalos y normaliza sus conteos por el número de píxeles: **48 números**. Capta distribución de color, pero pierde la ubicación de los tonos y no separa la lesión del fondo. Se probó solo y concatenado con Fourier o wavelet.
- **Transformada de Fourier.** Descompone la imagen en frecuencias espaciales: las bajas describen cambios amplios; las altas, variaciones finas y bordes. El código pasa a gris con `0,299 R + 0,587 G + 0,114 B`, usa `fft2` y `fftshift`, calcula potencia `|F|²` y promedia cuatro anillos radiales (`0–8`, `8–24`, `24–48`, `48–224`), seguidos de `log1p`: **4 números**. Estos promedios descartan orientación y posición; un borde de la lesión y un artefacto pueden afectar la misma banda. La fase 1 evaluó color+FFT; la fase 4, embedding+FFT.
- **Transformada Wavelet.** Separa información gruesa de detalles localizados a distintas escalas. `pywt.wavedec2` con wavelet `db2` y dos niveles produce una banda de aproximación y seis bandas de detalle; la media de los cuadrados de cada banda da **7 energías**. Es más localizada que el resumen radial Fourier, aunque promediar cada subbanda vuelve a perder localización fina. Se evaluó con color en fase 1 y con embedding en fase 4.
- **Random Forest.** Muchos árboles de decisión votan o promedian probabilidades; cada árbol aprende cortes de los descriptores. El baseline usa `RandomForestClassifier` con **200 árboles**, `min_samples_leaf=2`, semilla 42 y `class_weight="balanced_subsample"`; el modo rápido usa 10 y no es el experimento reportado. Es un control para preguntar cuánto aporta la red frente a vectores globales. Sus probabilidades se agregan por lesión con la misma regla que las CNN.

### Preprocesamiento, redes y fusión

- **Morfología matemática y Black Hat.** La erosión reduce regiones brillantes y la dilatación las expande; el cierre es dilatación seguida de erosión. *Black Hat* = cierre − imagen y resalta líneas oscuras pequeñas. El brazo `hair` usa OpenCV en gris, elemento elíptico 9×9, umbral 18 para la máscara e `inpaint` Telea con radio 3 para rellenar esos píxeles en RGB. Es una hipótesis de eliminación de pelo: puede borrar estructuras diagnósticas. Se comparó con raw y no entró en el modelo definitivo.
- **CLAHE.** La ecualización adaptativa limitada redistribuye contraste por regiones y limita la amplificación extrema. El código convierte RGB→LAB, aplica CLAHE sólo al canal luminosidad `L` (`clipLimit=2.0`, bloques 8×8) y regresa a RGB. Mejoró algunas cifras de validación, pero sus variantes evaluadas no superaron todas las restricciones de melanoma, minorías y costo; el modelo final conserva RGB raw.
- **CNN propia.** Aprende filtros espaciales en lugar de recibir vectores diseñados a mano. El control implementa tres convoluciones 3×3 de 32, 64 y 128 canales, cada una con ReLU y max-pooling; termina en promedio espacial adaptativo y capa lineal de siete salidas. Se entrenó desde cero y obtuvo 32,07 % macro-F1 por lesión en validación. Sirve para medir el aporte de pesos preentrenados y arquitectura, sin afirmar que toda CNN pequeña rendiría igual.
- **DenseNet121.** Reutiliza mapas de características mediante conexiones densas entre capas; favorece el flujo de información y la reutilización de rasgos. Se instanció `torchvision.models.densenet121` con pesos ImageNet y se sustituyó `classifier` por una capa de siete salidas. Alcanzó 71,35 % macro-F1 por lesión y fue el comparador profundo de fase 2.
- **EfficientNetV2-S.** Es la arquitectura compacta de `torchvision.models.efficientnet_v2_s`, cuyo extractor aprende rasgos jerárquicos; se reemplazó la última capa de `classifier` por siete salidas. Obtuvo 73,53 % macro-F1 por lesión en fase 2 y se siguió refinando con los mismos manifiestos. En el modelo final procesa RGB raw de 224×224; no utiliza una rama de descriptores clásicos.
- **Transfer Learning.** La inicialización con pesos ImageNet evita comenzar el extractor profundo al azar. Para DenseNet121 y EfficientNetV2-S el código carga los pesos preentrenados y cambia la cabeza; si faltan los pesos, falla explícitamente en vez de atribuir a transferencia un entrenamiento aleatorio. Las comparaciones finales se hicieron en modo experimental, no en el modo rápido sin preentrenamiento.
- **Fine-Tuning.** Al principio se congelan los parámetros del extractor y se entrena la cabeza. En la época configurada como 2 se descongela **toda** la red; AdamW usa tasas distintas para cabeza (`3e-4`) y extractor (`1e-5`) en la configuración por defecto. No se debe describir como ajuste parcial de unas capas finales. Early stopping controla la mejor macro-F1 de validación por lesión.
- **Data Augmentation.** Durante train se aplican flips horizontal y vertical aleatorios y rotación aleatoria de hasta 15°, tras el redimensionado. Validación, test y demostración usan redimensionado, tensor y normalización ImageNet (`[.485,.456,.406]` / `[.229,.224,.225]`) sin transformaciones aleatorias. El código impide aumentación fuera de train. El resultado final no incluye CLAHE ni eliminación de pelo.
- **Fusión de características.** El código obtiene un *embedding* de la entrada de la cabeza EfficientNet y concatena, en brazos separados, color, DWT o FFT. Ajusta `StandardScaler` y regresión logística balanceada con train y aplica el ajuste a validación; el comparador es embedding solo. No se añadió una rama clásica al modelo congelado porque ninguna fusión superó la regla de selección. Esto fue una concatenación de vectores seguida de clasificador, no una red multimodal entrenada extremo a extremo.

### Pérdidas y tratamiento del desbalance

Para clase real `y` y probabilidad softmax `p_y`, **Cross-Entropy** usa `−log(p_y)`. La **Weighted Cross-Entropy** multiplica ese término por un peso de clase: aquí inverso del número de lesiones de esa clase en train, normalizado por su media y limitado a 5. **Focal Loss** usa `(1−p_y)^2 · [−log(p_y)]` (`gamma=2`, sin `alpha`); reduce el peso de ejemplos ya fáciles. Se compararon como brazos separados, sin sumarlos entre sí.

El **Balanced Sampler** del brazo final mantiene Cross-Entropy convencional y cambia qué imágenes se extraen en train. `WeightedRandomSampler` toma muestras *con reemplazo*, con peso por imagen `1 / (número de lesiones de su clase × número de imágenes de esa lesión)`. Así limita la ventaja de clases frecuentes y de lesiones con varias fotos. No crea nuevas imágenes, no opera sobre validación/test y no equivale a una extracción explícita en dos pasos lesión→imagen. El efecto útil debe juzgarse con los datos: mejoró macro-F1 y melanoma frente al control CE natural, mientras que CLAHE+sampler no pasó todos los criterios.

| Técnica | Evaluada | Forma parte del modelo definitivo |
|---|---|---|
| Color, FFT, DWT + Random Forest | Sí, fase 1 | No |
| CNN propia; DenseNet121 | Sí, fase 2 | No |
| EfficientNetV2-S; transferencia; fine-tuning; aumentación de train | Sí, fases 2–5B | **Sí** |
| Morfología/Black Hat + inpainting; CLAHE | Sí, fases 3 y 5B | No |
| Fusión embedding + color/DWT/FFT | Sí, fase 4 | No |
| Cross-Entropy natural | Sí, fase 5 | **Sí**, junto con sampler |
| Weighted Cross-Entropy; Focal Loss | Sí, fase 5 | No |
| Balanced Sampler | Sí, fases 5 y 5B | **Sí**, con RGB raw |
| ConvNeXt-Tiny, DenseNet201, EFFNet | Consideradas, sin brazo ejecutado en la entrega | No |

## 8. Diagramas del flujo y del modelo

```mermaid
flowchart TD
    A[HAM10000: metadata e imágenes] --> B[Fase 0: auditoría y split por lesion_id]
    B --> C[Train / Validación / Test sellado]
    C --> D[Fase 1: color, DWT, FFT + Random Forest]
    C --> E[Fase 2: CNN propia / DenseNet121 / EfficientNetV2-S]
    E --> F[Fases 3–4: raw, hair, CLAHE; embeddings y fusión]
    F --> G[Fase 5: CE / weighted CE / focal / balanced sampler]
    G --> H[Congelación RAW + sampler y SHA-256]
    F --> I[Fase 5B: CLAHE + sampler]
    I --> J[Rechazo por minorías y costo]
    H --> K[Fase 6: test único por imagen y lesión + bootstrap]
    K --> L[Demostración: 14 imágenes sorteadas, inferencia individual]
    C -. solo tras congelación .-> K
```

```mermaid
flowchart LR
    A[Imagen RGB RAW] --> B[Resize 224×224]
    B --> C{Split}
    C -- Train --> D[Flips + rotación aleatorios]
    C -- Val / Test / Demo --> E[Sin aumento]
    D --> F[Tensor + normalización ImageNet]
    E --> F
    F --> G[EfficientNetV2-S preentrenada]
    G --> H[Cabeza lineal: 7 logits]
    H --> I[Softmax: 7 probabilidades]
    I --> J[Por imagen: argmax]
    I --> K[Por lesión: media de probabilidades de sus fotos]
    K --> L[Argmax de la media]
    M[Train: Balanced Sampler + Cross-Entropy] -. ajusta pesos .-> G
```

El segundo diagrama separa el **entrenamiento** (sampler, aumentación y pérdida) de la **inferencia** (sin sampler ni transformaciones aleatorias). Las siete salidas siguen el orden `akiec, bcc, bkl, df, mel, nv, vasc`. La agregación por lesión se usa sólo cuando se dispone de varias fotografías vinculadas por `lesion_id`.

## 9. Métricas, incertidumbre y criterios de selección

Cada métrica se calcula dos veces: **por imagen**, con una predicción por foto, y **por lesión**, tras promediar el vector de siete probabilidades de todas sus fotos y aplicar `argmax`. El soporte `N` es, respectivamente, número de imágenes o lesiones. Ninguna agregación usa la etiqueta para decidir la predicción; la etiqueta sirve para comparar después. Los CSV `*_predicciones*.csv` permiten revisar esa operación.

- **Matriz de confusión:** filas = clase real, columnas = predicha; la versión absoluta cuenta casos y la normalizada divide cada fila por su soporte. La diagonal muestra aciertos; fuera de ella se ven confusiones concretas.
- **Accuracy:** aciertos / total. Favorece a clases frecuentes cuando hay desbalance.
- **Precision de una clase:** `TP/(TP+FP)`; cuántas predicciones de esa clase fueron correctas. **Recall o sensibilidad:** `TP/(TP+FN)`; cuántos casos reales de esa clase se recuperaron. **F1:** media armónica `2PR/(P+R)`. El **recall de melanoma** es el recall de `mel` y se vigila por separado.
- **Macro:** promedio aritmético de la métrica de las siete clases, dando igual peso a cada clase. **Weighted:** promedio ponderado por el soporte real de cada clase. **Balanced accuracy:** promedio de los siete recalls; aquí coincide con recall macro. El código usa `zero_division=0` cuando una razón no está definida.
- **ROC y AUC OvR macro:** para cada clase compara su probabilidad frente al resto al variar el umbral; AUC resume el ordenamiento entre positivos y negativos. El promedio macro de los siete AUC aparece en tablas; las curvas por clase están en `figuras/*_roc.png`. AUC alto no implica necesariamente recall alto en el `argmax` usado para clasificar.
- **Costo:** el criterio original compara tiempo total registrado de cada brazo con el control (máximo 1,5×), junto con macro-F1 +1 punto o más, caída máxima de accuracy 1 punto, y de recall de melanoma y minorías 2 puntos cada uno. En el código, las clases minoritarias se definen con conteos de lesiones de train, no mirando test. Es una regla de elegibilidad previa a elegir el mayor macro-F1 entre candidatos admisibles.

En test, los **intervalos de confianza percentiles del 95 %** se calcularon para métricas **por lesión** con 500 remuestreos bootstrap y semilla 42. Cada repetición muestrea lesiones con reemplazo y recalcula la métrica; los percentiles 2,5 y 97,5 de esas repeticiones delimitan el intervalo. Se reportaron: accuracy **[82,14 %, 86,30 %]**, macro-F1 **[62,40 %, 73,42 %]** y recall melanoma **[48,93 %, 69,23 %]**. No son intervalos por imagen ni garantías para otra población; la repetición de fotos de una lesión justifica remuestrear lesiones. Los valores y configuración exactos están en `bootstrap_lesion_95ci.json`.

## 10. Lectura y demostración sin repetir experimentos

1. Leer `README.md`, luego las secciones 1–5 de esta guía para el protocolo, comparación y decisión; consultar las secciones 6–9 para métodos, archivos y métricas. Abrir `05_Tablas/Consolidado_validacion_fases_01_05B.csv` y `05_Tablas/Metricas_finales_test_imagen_lesion.csv` antes de mirar las figuras.
2. Abrir en Jupyter o Kaggle los **ocho archivos** de `01_Notebooks_Ejecutados/` en orden numérico, **sin ejecutar celdas**. El orden muestra entradas, salidas y decisiones: fase 0 → baseline → arquitecturas → preprocesamiento/fusión → optimización → 5B → evaluación final → demostración. En cada caso, cotejar el ZIP homónimo de `02_ZIP_Resultados/` con el inventario de la sección 6. El notebook de demostración no tiene ZIP propio.
3. Para **reproducir sólo la demostración** en Kaggle, crear un notebook nuevo a partir de `07_Demostracion_aleatoria.ipynb` (o `04_Notebooks/06_DEMOSTRACION_MODELO.ipynb`) y agregar cuatro Inputs: HAM10000 original `kmader/skin-cancer-mnist-ham10000`, `03_Codigo_y_dependencias/VM_KAGGLE_INPUT.zip`, `02_ZIP_Resultados/Fase_05_Optimizacion_y_modelo_congelado.zip` y `02_ZIP_Resultados/Fase_06_Evaluacion_final_test.zip`. Los ZIP pueden subirse como datasets privados; sus nombres en Kaggle pueden variar porque el notebook localiza marcadores internos. Activar GPU T4, ejecutar sólo ese notebook de arriba abajo y comprobar el SHA-256 esperado del checkpoint antes de inferir. No ejecutar notebooks de entrenamiento ni `06_Evaluacion_final.ipynb`.
4. En la celda del sorteo, `SELECTION_SEED = 1` reproduce la selección documentada; cambiar ese entero produce otra muestra de dos imágenes por clase, preferiblemente de lesiones diferentes según los controles del notebook, sin filtrar por acierto. La cuadrícula muestra 14 predicciones reales y calcula la accuracy descriptiva. Cambiar `IMAGE_PATH` en la última celda y ejecutar **sólo esa celda** vuelve a clasificar una imagen individual con el checkpoint ya cargado. Las métricas oficiales se leen del ZIP de fase 6 y no se recalculan sobre todo test.

## 11. Contenido de la entrega

- `01_Notebooks_Ejecutados/`: ocho notebooks exportados en orden de fases, con celdas y outputs de Kaggle.
- `02_ZIP_Resultados/`: siete ZIP copiados sin alterar, con nombres que identifican sus fases.
- `03_Codigo_y_dependencias/`: `ham_project.py`, `experiments.py`, pruebas históricas y paquete de manifiestos/código para Kaggle. `requirements_kaggle.txt` registra versiones disponibles; utilice el entorno Kaggle preinstalado.
- `04_Modelo_Definitivo/`: checkpoint 243.418.333 bytes, config y manifiesto de congelación. SHA-256 del checkpoint `2ee042e50b604ef5e2fd066e370351cb0ab11019830d83c22daf001e237a0340`.
- `05_Tablas/`: consolidado de validación (18 experimentos × imagen/lesión), comparación de 5B y métricas oficiales test.
- `06_Figuras_y_matrices/`: curvas, ROC y matrices normalizadas/absolutas para validación y test. Los ZIP conservan las figuras restantes.
- `07_Documentacion/`: auditoría y revisiones previas como referencia, cierre de fase 6 y este hashlist.

## 12. Tamaño e integridad

Tamaño total aproximado: **4,03 GiB**, dominado por los siete ZIP y el checkpoint separado. Los ZIP conservan el tamaño de sus originales; sus CRC y hashes internos se verificaron en la auditoría. El checkpoint extraído coincide con la huella declarada en el manifiesto. `SHA256SUMS.txt` permite comprobar los archivos individuales de la entrega y excluye su propio hash; tras actualizar esta documentación se regeneró el manifiesto.

Los archivos originales de `06_Resultados` y `05_Codigo` se conservaron. La metadata HAM10000 original no está localmente disponible, de modo que el hash externo listado en el ZIP de fase 0 permanece sin verificación local.
