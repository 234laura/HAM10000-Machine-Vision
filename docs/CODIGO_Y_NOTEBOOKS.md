# Revisión de comentarios y explicaciones

Este repositorio separa la evidencia ejecutada (`notebooks/`) de la implementación (`src/`). Se verificó que las celdas de los ocho notebooks ejecutados contienen texto Markdown antes de las operaciones principales y que las configuraciones visibles explican el modo y los Inputs. Las copias de los dos módulos Python recibieron comentarios sobre **funciones, parámetros y decisiones metodológicas**; se comparó su árbol sintáctico con el código original de `09_Entrega_Profesor`, sin diferencias de lógica. Los notebooks completos de la entrega original y sus ZIP no se modificaron.

## `src/ham_project.py`

| Función / clase | Parámetros y responsabilidad | Decisión documentada en el código |
|---|---|---|
| `sha256(path)`, `finalize(run, config)` | Huella de archivo y cierre de la corrida | Verificar manifiestos, checkpoint y artefactos sin sobrescribir. |
| `new_run(phase, root)`, `zip_run(run)` | Crear carpeta nueva y ZIP descargable | Identificador UTC+UUID y creación exclusiva. |
| `find_package()`, `find_previous(name)`, `_unpack_inputs(name)` | Resolver Inputs de Kaggle y resultados previos | Exigir un único marcador y bloquear rutas inseguras de ZIP. |
| `load_manifests(package, allow_test=False)` | Leer train/val/test y validar hashes, conteos, IDs y etiquetas | Ocultar filas de test a fases ordinarias y exigir grupos disjuntos. |
| `seed_all(seed)`, `environment()` | Semillas y entorno real | Registrar reproducibilidad con límites de cuDNN. |
| `aggregate_lesions(frame, probabilities)`, `metrics(..., out, prefix)` | Media de probabilidades y métricas por ambas unidades | `argmax` después de agregar; exportar clases, confusión, ROC y predicciones. |
| `classical_features(path, size)` | Histograma RGB, DWT y FFT globales | 48 + 7 + 4 componentes, sin segmentación de lesión. |
| `make_model(name, pretrained)` | CNN propia o backbone torchvision | Siete logits; pesos ImageNet cuando corresponde. |
| `preprocessing(image, method)` | `raw`, `hair`, `clahe` | Black Hat/inpainting y CLAHE se comparan con RGB sin alterar. |
| `LesionDataset(frame, root, split, size, method, augmentation)` | Transformaciones e imágenes | Augmentation sólo si `split == "train"`; normalización fija de ImageNet. |
| `predict(model, frame, root, device, size, method, batch)` | Inferencia determinista | Sin shuffle ni gradientes; salida softmax en orden de clases congelado. |
| `train_model(name, frames, root, out, config, method, loss_type, sampler, resume)` | Entrenar un brazo comparable | Train para optimización; val para early stopping; CE/weighted/focal y sampler sólo en train; best/last. |

## `src/experiments.py`

`setup` fija Inputs, entorno, semillas y salida; `minority_classes` deriva las clases minoritarias sólo de train; `eligible_candidate` aplica los cinco márgenes originales. `baseline` compara RF; `deep` compara CNN y arquitecturas preentrenadas; `preprocess_and_fuse` aísla transformaciones y luego concatenaciones; `optimize` compara cuatro estrategias de desbalance y congela únicamente en modo experimental; `optimize_extended` verifica procedencia de CLAHE y deja intacto el congelado; `final_evaluation` exige autorización y calcula métricas e intervalos del test una vez. Los comentarios en cada función señalan los parámetros y límites más importantes.

## Notebooks y pruebas

La tabla de [`../notebooks/README.md`](../notebooks/README.md) identifica las celdas explicativas, entradas y papel de cada notebook. Para preservar la evidencia, las copias de las exportaciones ejecutadas no recibieron cambios de código; sólo se omitieron imágenes incrustadas en dos notebooks de repositorio. El detalle de fórmulas y decisiones está en [`GUIA_EXPLICATIVA.md`](GUIA_EXPLICATIVA.md).

`tests/test_fase00.py` emplea fixtures sintéticos y evita ejecutar la auditoría real o exportar su ZIP. `tests/test_project.py` comprueba manifiestos, agregación, gate de test y sintaxis de las copias de notebooks. Se ajustaron **únicamente sus rutas y comprobaciones al nuevo árbol**; no evalúan HAM10000 ni miden rendimiento. Los módulos requieren las dependencias registradas en `kaggle/requirements_kaggle.txt`. La revisión de sintaxis/AST se puede hacer sin instalar bibliotecas; la ejecución de tests requiere `numpy`, `pandas` y otras bibliotecas de Kaggle.
