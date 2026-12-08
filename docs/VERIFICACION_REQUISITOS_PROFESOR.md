# Verificación de requisitos y cobertura del informe

**Estado:** borrador para revisión de Luna. Esta matriz distingue requisitos **verificados como solicitud del profesor** de condiciones del proyecto fijadas por el usuario y del contenido académico solicitado para el informe. No se encontró en los archivos locales un enunciado o una rúbrica específica del proyecto; `Tarea1.pdf`, `Tarea2.pdf` y `Tarea3-Incompleta.pdf` son diapositivas temáticas del curso, no una consigna de entrega identificable. La revisión preliminar ya registró esa limitación. Si se aporta una rúbrica oficial, deberá cotejarse antes de cerrar la versión PDF.

| ID | Requisito / expectativa | Procedencia comprobada | Cobertura en `INFORME_FINAL.md` | Estado y evidencia |
|---|---|---|---|---|
| P-01 | Video en que se carga una imagen y el modelo la clasifica | Requisito del profesor registrado en `PLAN_MAESTRO.md` y `DECISIONES.md` D-010, D-016 y D-017 | §§ 15, 18; Anexo C | **Parcial:** el notebook de Kaggle ya permite `IMAGE_PATH` y muestra clasificación; la grabación del video sigue pendiente del usuario. El informe no afirma que el video exista. |
| P-02 | Estructura, extensión, formato, estilo bibliográfico, fecha y criterios de calificación del informe | Enunciado/rúbrica oficial **no disponible localmente** | §§ 1–21 como estructura subsidiaria solicitada por el usuario | **No verificable:** se empleó la estructura propuesta por el usuario. Si aparece una consigna oficial, prevalece sobre este borrador. |
| P-03 | Integrantes, programa, docente y datos administrativos de portada | No constan completos/confirmados para esta entrega | § 1; Anexo C | **Pendiente:** marcadores explícitos; no se inventaron datos. |
| C-01 | Relación con contenidos oficiales de Visión de Máquina | Materiales de `01_Material_Curso`; `REVISION_PRELIMINAR.md`; solicitud del usuario | §§ 3, 7, 11, 20 | **Cubierto:** color, procesamiento espacial, FFT, DWT, morfología, redes, CNN, transferencia y fine-tuning; se distingue el material docente de resultados HAM10000. |
| C-02 | Problema de siete clases y meta aspiracional ≥90 % por lesión | `AGENTS.md`, `LUNA.md`, `PLAN_MAESTRO.md` y solicitud del usuario | §§ 2, 4, 6, 14, 19 | **Cubierto:** siete categorías y meta no alcanzada, sin presentar el 90 % como resultado. |
| C-03 | Partición reproducible y prevención de fuga por `lesion_id` | Fase 0, manifiestos y auditoría en ZIP; plan maestro | §§ 4, 9, 10 | **Cubierto:** 10.015 imágenes, 7.470 lesiones, 70/15/15 aproximado, semilla 42, intersecciones vacías; límite de independencia por paciente. |
| C-04 | Duplicados, integridad y soporte por clase | ZIP fase 0; `DECISIONES.md` D-005 | §§ 9, 17 | **Cubierto:** dos pares exactos intra lesión en train, sin cruce de split, y desbalance documentado. |
| C-05 | Comparación de técnicas clásicas, CNN propia y transfer learning | ZIP fases 1 y 2, consolidado | §§ 7, 11, 12 | **Cubierto:** baseline RF, DenseNet121, EfficientNetV2-S y CNN propia; se muestran resultados reales. |
| C-06 | Ablaciones de hair removal, CLAHE y fusión clásica-profunda | ZIP fases 3–4, criterios JSON | §§ 10–12 | **Cubierto:** controles raw, variantes y motivos de descarte. |
| C-07 | Tratamiento controlado del desbalance | ZIP fase 5, código `ham_project.py` | §§ 7, 11–13 | **Cubierto:** CE natural, CE ponderada, focal y sampler; técnicas evaluadas frente a técnica definitiva. |
| C-08 | Regla cuantitativa de selección previa a test | Plan maestro; `criterios_seleccion.json` de fases 2–5B | §§ 10, 12, 13 | **Cubierto:** macro-F1, pisos de accuracy/melanoma/minorías y costo; 5B rechazado pese a su mayor accuracy de validación. |
| C-09 | Presentar 18 experimentos reales | `Consolidado_validacion_fases_01_05B.csv`, 36 filas por dos unidades | § 12, Tabla 2 | **Cubierto:** 18 brazos en validación por lesión, con AUC, macro-F1, melanoma y accuracy; las dos unidades completas siguen en el CSV. |
| C-10 | Modelo final congelado y trazable | ZIP fase 5, `FROZEN_MODEL.json`, `final_model.pt` | §§ 13, 21 | **Cubierto:** EfficientNetV2-S + RGB raw + CE + sampler, SHA-256 y distinción de técnicas no incorporadas. |
| C-11 | Evaluación única de test, por imagen y por lesión | ZIP fase 6, `summary.json`, predicciones y métricas | §§ 10, 14, Tablas 3–5 | **Cubierto:** cifras oficiales diferenciadas; no se ejecutó una nueva evaluación para redactar. |
| C-12 | Accuracy lesión 84,20 %, imagen 79,08 %, AUC macro lesión 96,87 %, macro-F1 68,55 %, balanced accuracy 75,67 %, recall melanoma 58,70 % | ZIP fase 6 y tabla final consolidada | Resumen; § 14, Tabla 3; § 19 | **Cubierto:** valores reales con unidades y denominadores. |
| C-13 | Análisis por categoría, matrices de confusión, ROC e intervalos | `test_lesion_clases.csv`, matrices, ROC y `bootstrap_lesion_95ci.json` | § 14, Tablas 4–5, Figuras 3–5 | **Cubierto:** análisis de melanoma y clases pequeñas; 500 bootstrap por lesión y semilla 42. |
| C-14 | Explicar diferencia validación/test e imagen/lesión | Plan maestro, código `aggregate_lesions`, ZIP fase 6 | §§ 7, 10, 14 | **Cubierto:** selección en validación, evaluación única en test, media de probabilidades antes de `argmax`. |
| C-15 | Demostración aleatoria 12/14 sólo ilustrativa | Notebook ejecutado `07_Demostracion_aleatoria.ipynb` | Resumen; §§ 15, 19 | **Cubierto:** semilla 1, dos fotos por clase de lesiones distintas, sin filtrar por acierto ni usarla como métrica oficial. |
| C-16 | Comparación crítica con artículo de referencia | `estado_del_arte.pdf`; decisión D-006; guía Kaggle | § 8; §§ 16–17; refs. [6], [8] | **Cubierto con límite:** EFFNet de Ma et al. descrito según informe local; no se afirma reproducción exacta ni comparabilidad directa. |
| C-17 | Ecuaciones, diagramas, tablas y figuras numeradas | Solicitud del usuario; artefactos y código | Ecs. (1)–(7), Tablas 1–5, Figuras 1–5 | **Cubierto en Markdown:** verificar representación de ecuaciones y Mermaid al maquetar PDF tras revisión de Luna. |
| C-18 | Límites, resultados negativos y ausencia de validez clínica | Plan maestro, revisiones de fases, cierre fase 6 | §§ 16–19 | **Cubierto:** meta no alcanzada, una semilla, soportes pequeños, ausencia de independencia por paciente y de validación externa. |
| C-19 | Bibliografía existente sin investigación nueva | Material oficial del curso, `estado_del_arte.pdf` y DOI ya consignados allí | § 20 | **Cubierto con límite:** las referencias externas [7]–[8] se toman del informe secundario y se declaran no auditadas contra texto completo. |

## Comprobaciones pendientes antes del PDF

1. Luna debe revisar la interpretación académica, en especial la comparación con EFFNet y las hipótesis de la discusión.
2. Completar los campos administrativos de portada con datos confirmados.
3. Si el profesor aporta una consigna o rúbrica específica, actualizar esta matriz y adaptar estructura, formato y citas.
4. Comprobar la representación de ecuaciones, tablas, Mermaid e imágenes en el futuro PDF. **Este paso no autoriza aún su generación.**

Las cifras y afirmaciones científicas del borrador se contrastaron con `PLAN_MAESTRO.md`, `ESTADO_PROYECTO.md`, `DECISIONES.md`, los 18 registros por lesión del consolidado, los CSV y JSON de los ZIP de fases 0–6, el código de inferencia/entrenamiento, las figuras archivadas y las salidas del notebook de demostración. No se modificaron esas fuentes.
