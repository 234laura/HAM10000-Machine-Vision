# Resultados experimentales HAM10000 — v1.0 (borrador)

Esta Release se propone para adjuntar los **siete ZIP originales de resultados** y el checkpoint `final_model.pt`, una vez aprobada la visibilidad del repositorio y la publicación. Las tablas y figuras ligeras se consultan directamente en Git. Los activos deben conservar exactamente los nombres, tamaños y SHA-256 de [`README.md`](README.md).

Modelo definitivo: EfficientNetV2-S + RGB raw + CE + Balanced Sampler, congelado antes del test. Test oficial por lesión: accuracy 84,20 % (1.120 lesiones), macro-F1 68,55 %, AUC macro OvR 96,87 % y recall de melanoma 58,70 %. La meta 90 % no se alcanzó. El notebook de demostración registró 12/14 aciertos en una muestra aleatoria ilustrativa.

No contiene imágenes originales del dataset ni materiales oficiales del curso. Antes de hacer pública la Release, confirmar la política de redistribución de los activos y la decisión del usuario sobre visibilidad.
