# Notebooks del proyecto

Los ocho notebooks proceden de las **ejecuciones reales de Kaggle**. Las copias aquí mantienen el código, las celdas Markdown y los resultados numéricos. Para evitar redistribuir fotografías incrustadas de HAM10000, se retiraron **8 salidas visuales** de la copia de fase 0 y **2** de la copia de demostración; cada salida omitida indica dónde está el original íntegro. Los ocho originales permanecen intactos en `09_Entrega_Profesor/01_Notebooks_Ejecutados/`. Las figuras seleccionadas de métricas, sin fotografías de pacientes, se conservan en [`../figures/`](../figures/).

| Archivo | Fase científica | Entrada y función | Explicación en celdas |
|---|---|---|---|
| `00_Auditoria_datos_y_split.ipynb` | 0 | HAM10000; auditoría y manifiestos por lesión | 11 Markdown / 11 código. Describe configuración, ruta única, duplicados, split, pruebas y salidas. |
| `01_Baseline_clasico.ipynb` | 1 | Manifiestos + imágenes; color/DWT/FFT con Random Forest | 5 / 4. Presenta método, Inputs, modo, ejecución y entrega. |
| `02_CNN_transfer_learning.ipynb` | 2 | Manifiestos; CNN, DenseNet121, EfficientNetV2-S | 5 / 5. Expone selección de arquitecturas y fine-tuning; implementación común en `src/`. |
| `03_04_Preprocesamiento_y_fusion.ipynb` | 3–4 | Checkpoint anterior; raw/hair/CLAHE y fusión | 5 / 4. Expone ablaciones y dependencia de fases. |
| `05_Optimizacion.ipynb` | 5 | Modelo raw; CE, ponderada, focal y sampler | 5 / 4. Expone criterios y congelación. |
| `05B_Optimizacion_CLAHE_sampler.ipynb` | 5B | Checkpoints de fases 3 y 5; candidato CLAHE+sampler | 5 / 4. Expone origen, parámetros bloqueados y comparación. |
| `06_Evaluacion_final.ipynb` | 6 | Modelo congelado y test autorizado | 5 / 4. Ejecutado una vez; abrir **sólo en modo lectura**. |
| `07_Demostracion_aleatoria.ipynb` | Demostración | Modelo definitivo y 14 imágenes sorteadas; `IMAGE_PATH` | 9 / 8. Expone integridad, sorteo, inferencia, métricas oficiales y uso individual. |

Los títulos internos de algunos notebooks conservan la numeración **operativa histórica** (por ejemplo, «fase 4» para la optimización y «fase 5» para la evaluación). La **fase científica canónica** se indica en el nombre de archivo y en esta tabla. No se reescribieron celdas ejecutadas para alterar la evidencia.

Los notebooks de fases 1–6 llaman funciones de `ham_project.py` y `experiments.py`. Sus configuraciones visibles incluyen semilla, tamaño, batch, épocas, learning rates, paciencia y modo `quick`/`experimental` cuando aplica. La documentación de parámetros y decisiones está en [`../docs/CODIGO_Y_NOTEBOOKS.md`](../docs/CODIGO_Y_NOTEBOOKS.md). El paquete `kaggle/VM_KAGGLE_INPUT.zip` contiene la versión original usada en las corridas; los archivos `src/` agregan comentarios **sin cambiar el AST** de la lógica experimental.
