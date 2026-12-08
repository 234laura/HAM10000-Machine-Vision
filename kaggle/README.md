# Inputs y entorno de Kaggle

`VM_KAGGLE_INPUT.zip` es el paquete pequeño empleado en las ejecuciones originales. Contiene código y los tres manifiestos congelados de fase 0. Se conserva como ZIP **por debajo del límite de tamaño del repositorio** para que el notebook de demostración pueda encontrar `ham_project.py` y verificar los hashes de los manifiestos. Sus imágenes no están incluidas; se agregan desde `kmader/skin-cancer-mnist-ham10000` como Input separado.

`requirements_kaggle.txt` registra versiones observadas en Kaggle, no un mandato para instalar todo en un entorno distinto. La demostración necesita además los activos de Release de fases 5 y 6. Consulte la sección «Reproducir la demostración» del [README principal](../README.md).

El ZIP conserva el código que produjo los resultados; `../src/` documenta ese mismo código con comentarios añadidos y AST sin cambios. No sustituya el paquete por una versión reentrenada para comparar con las métricas archivadas.
