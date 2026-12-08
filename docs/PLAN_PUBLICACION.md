# Publicación privada y preparación de Release

El repositorio [`234laura/HAM10000-Machine-Vision`](https://github.com/234laura/HAM10000-Machine-Vision) está publicado como **privado** en la rama `main`. La carpeta de trabajo es `10_Repositorio_GitHub/`; `09_Entrega_Profesor/` conserva los originales y no debe agregarse dentro de Git. La Release `v1.0` sigue en borrador sin activos mientras se aclara el permiso para redistribuir checkpoints basados en pesos preentrenados; consulte [`LICENCIAS_DATOS_Y_MODELOS.md`](LICENCIAS_DATOS_Y_MODELOS.md).

## Requisitos reales de la entrega

Los requisitos del profesor confirmados por el usuario son **código comentado, presentación PDF, video de demostración y exposición de aproximadamente 15 minutos**. El informe académico de `docs/INFORME_FINAL.md` se conserva sólo como documentación complementaria. La presentación y el video aún no existen; sus páginas de destino están en `presentation/` y `demo/`.

## Inventario y estrategia de almacenamiento

- Git contiene notebooks de consulta, código fuente comentado, tests sintéticos, tablas y figuras ligeras, documentación y `kaggle/VM_KAGGLE_INPUT.zip` (114.533 bytes). Este paquete pequeño es el Input técnico empleado por los notebooks, sin imágenes originales.
- Una Release `v1.0` **en borrador** contendría los **siete ZIP originales** de resultados, `final_model.pt` y [`SHA256SUMS_RELEASE.txt`](../releases/SHA256SUMS_RELEASE.txt). La tabla de nombres, tamaños y SHA-256 está en [`../releases/README.md`](../releases/README.md). Los ZIP y el checkpoint no se copian al árbol Git y `.gitignore` los excluye si se colocan allí accidentalmente.
- Se verificó en la [documentación oficial de GitHub](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) el límite de **2 GiB por activo de Release**. El límite para archivos de Git convencional es **100 MiB** según la [documentación oficial sobre archivos grandes](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github). Los ocho activos caben individualmente en Releases; cinco se mantienen fuera de Git porque superan también 100 MiB.
- `docs/INVENTARIO_TAMANOS.md` documenta los bytes exactos de cada archivo y carpeta de la entrega fuente y del árbol preparado, sin contar los metadatos locales `.git/`. El checkpoint se duplica dentro del ZIP de fase 5 y como activo separado **sólo para facilitar la descarga directa**; no se incorpora dos veces al historial Git.

## Revisión de privacidad y permisos

Se revisaron 30 archivos textuales de `09_Entrega_Profesor` y las entradas textuales pequeñas (`.json`, `.md`, `.py`, `.txt`) de los ocho ZIP locales mediante patrones para claves privadas, tokens de GitHub/AWS, correos y rutas de usuario. No aparecieron credenciales ni correos. Una auditoría histórica contiene una ruta local de usuario y **no se copió** al repositorio. Este escaneo por patrones no sustituye una revisión humana ni detecta secretos codificados o dentro de binarios.

Los **PDF y notebooks oficiales del profesor** de `01_Material_Curso` no se copiaron: su autorización de redistribución no está documentada. Tampoco se copiaron los JPG originales de HAM10000. Dos notebooks ejecutados incluían 10 salidas `image/png` incrustadas; las **copias de Git** omiten esas imágenes y mantienen código, Markdown y resultados textuales. Los originales completos siguen intactos en `09_Entrega_Profesor/01_Notebooks_Ejecutados/`. Los ZIP de fase 0 y 3–4 incluyen figuras derivadas que muestran fotografías de train. La revisión de las condiciones de HAM10000 y de los pesos preentrenados está en [`LICENCIAS_DATOS_Y_MODELOS.md`](LICENCIAS_DATOS_Y_MODELOS.md).

No se añadió un archivo `LICENSE` porque aún no se ha elegido una licencia para el código ni se han confirmado permisos sobre todos los materiales. El repositorio está **privado**. Hacerlo público o publicar los activos de la Release requiere una decisión posterior sobre derechos de redistribución de las figuras derivadas.

## Controles locales previos

Desde PowerShell, en la raíz del workspace que contiene `10_Repositorio_GitHub/`:

```powershell
Set-Location '10_Repositorio_GitHub'
python -c 'import ast; from pathlib import Path; [ast.parse(p.read_text(encoding="utf-8")) for p in Path("src").glob("*.py")]; [ast.parse(p.read_text(encoding="utf-8")) for p in Path("tests").glob("*.py")]; print("Sintaxis Python: OK")'
git status --short
```

Antes de publicar, inspeccionar `git ls-files` y confirmar que no incluye `*.pt`, los siete ZIP grandes, archivos `.env`, credenciales, imágenes originales ni materiales del curso. Las verificaciones de tamaño, sintaxis, enlaces y comentarios están realizadas. No hay `gh` instalado en este Windows; **Git y Git Credential Manager sí están disponibles**.

## Autenticación y publicación privada realizadas

La cuenta ya está autenticada mediante Git Credential Manager y `main` se subió correctamente. La API de GitHub confirmó `private=true` y `default_branch=main`. Para consultar o actualizar el repositorio desde PowerShell:

```powershell
Set-Location '10_Repositorio_GitHub'
git remote -v
git status --short
git push -u origin main
```

Git Credential Manager abrirá el navegador sólo si GitHub solicita renovar la sesión; no hay que enviar contraseñas ni códigos a este chat. La [guía oficial de GitHub para GCM](https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git?platform=windows) describe este flujo. En GitHub, comprobar que la insignia **Private** sigue visible y que `main` contiene README, ocho notebooks, código, docs, resultados ligeros y figuras, sin ZIP grandes ni `.pt`.

## Release posterior al repositorio

Tras confirmar los hashes de los activos con `Get-FileHash -Algorithm SHA256`, preparar una Release **en borrador**, todavía sin hacerla pública a colaboradores, desde los originales de `09_Entrega_Profesor`:

```powershell
Set-Location '10_Repositorio_GitHub'
$base = '..\09_Entrega_Profesor'
$assets = @(
  "$base\02_ZIP_Resultados\Fase_00_Datos_y_split.zip",
  "$base\02_ZIP_Resultados\Fase_01_Baseline_clasico.zip",
  "$base\02_ZIP_Resultados\Fase_02_CNN_transfer_learning.zip",
  "$base\02_ZIP_Resultados\Fases_03_04_Preprocesamiento_y_fusion.zip",
  "$base\02_ZIP_Resultados\Fase_05_Optimizacion_y_modelo_congelado.zip",
  "$base\02_ZIP_Resultados\Fase_05B_CLAHE_balanced_sampler.zip",
  "$base\02_ZIP_Resultados\Fase_06_Evaluacion_final_test.zip",
  "$base\04_Modelo_Definitivo\final_model.pt"
)
$assets += 'releases\SHA256SUMS_RELEASE.txt'
foreach ($asset in $assets) { Get-FileHash -LiteralPath $asset -Algorithm SHA256 }
```

El borrador [v1.0](https://github.com/234laura/HAM10000-Machine-Vision/releases/tag/untagged-50b89c2276f830b4fe1e) se reserva sin activos. GitHub utiliza una URL temporal `untagged-…` mientras siga en borrador; al publicarlo, la URL de la etiqueta será `/releases/tag/v1.0`. Una vez aclarados los permisos de redistribución de los checkpoints, abrirlo en GitHub, seleccionar **Edit release**, arrastrar los nueve archivos de `$assets` al área de binarios y esperar a que cada carga termine. Guardar el borrador y verificar los nombres, tamaños y SHA-256 de [`../releases/README.md`](../releases/README.md) y del manifiesto antes de considerar su publicación. GitHub permite hasta 2 GiB por activo y no fija límite total de tamaño de la Release según su [documentación oficial](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases); la interfaz de borradores está descrita [aquí](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository). Si un activo falla, reintentar sólo ese activo, sin modificar el original. Cuando existan la presentación y el video, sustituir sus marcadores por enlaces reales.

## Puntos de decisión pendientes

1. Repositorio **privado** creado, autenticado y publicado; la Release queda en borrador sin activos.
2. Aclarar el permiso de redistribución de los checkpoints derivados de pesos preentrenados de TorchVision antes de adjuntar los cuatro ZIP que los contienen y el checkpoint separado. Las figuras derivadas de HAM10000 pueden compartirse con atribución, uso no comercial y licencia CC BY-NC-SA 4.0 para las adaptaciones.
3. ¿Qué licencia, si alguna, se aplicará al **código propio**? No asumir que cubre dataset, pesos preentrenados o materiales del curso.
4. Cuando existan la presentación y el video, añadir sus enlaces reales; no publicar marcadores como si fueran archivos entregados.
