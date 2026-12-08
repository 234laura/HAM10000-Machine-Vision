# Resultados experimentales HAM10000 — v1.0 (borrador)

Este borrador reserva la etiqueta `v1.0` para los **siete ZIP originales de resultados** y el checkpoint `final_model.pt`. Aún no se adjuntan activos: sus permisos de redistribución están pendientes de confirmación. Las tablas y figuras ligeras se consultan directamente en Git. Al adjuntar los activos deberán conservar exactamente los nombres, tamaños y SHA-256 del manifiesto `releases/README.md`.

Modelo definitivo: EfficientNetV2-S + RGB raw + CE + Balanced Sampler, congelado antes del test. Test oficial por lesión: accuracy 84,20 % (1.120 lesiones), macro-F1 68,55 %, AUC macro OvR 96,87 % y recall de melanoma 58,70 %. La meta 90 % no se alcanzó. El notebook de demostración registró 12/14 aciertos en una muestra aleatoria ilustrativa.

El repositorio es privado y no contiene imágenes originales del dataset ni materiales oficiales del curso. Antes de compartir los activos o publicar la Release, confirmar sus permisos de redistribución.
