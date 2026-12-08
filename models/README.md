# Modelo definitivo

La configuración `FROZEN_MODEL.json` fija EfficientNetV2-S, método RGB raw, brazo `balanced_sampler`, entrada 224×224, siete clases y agregación por media de probabilidades. `config_entrenamiento.json` conserva la configuración experimental.

El checkpoint **`final_model.pt`** (243.418.333 bytes; SHA-256 `2ee042e50b604ef5e2fd066e370351cb0ab11019830d83c22daf001e237a0340`) permanece en `09_Entrega_Profesor/04_Modelo_Definitivo/` y en el ZIP de fase 5. Se propone adjuntarlo a la Release, **fuera del historial Git**. No se ha publicado ni vuelto a entrenar. La demostración de Kaggle puede obtenerlo directamente del ZIP de fase 5.
