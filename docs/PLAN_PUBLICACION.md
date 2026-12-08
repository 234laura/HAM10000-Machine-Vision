# Publicación privada y preparación de Release

El repositorio [`234laura/HAM10000-Machine-Vision`](https://github.com/234laura/HAM10000-Machine-Vision) está publicado como **privado** en la rama `main`. La carpeta de trabajo es `10_Repositorio_GitHub/`; `09_Entrega_Profesor/` conserva los originales y no debe agregarse dentro de Git. La Release privada `v1.0` contiene los ZIP de fases 0, 1 y 6 y el manifiesto. Los otros cinco activos permanecen pendientes de verificar la licencia de los checkpoints; consulte [`LICENCIAS_DATOS_Y_MODELOS.md`](LICENCIAS_DATOS_Y_MODELOS.md).

## Requisitos reales de la entrega

Los requisitos del profesor confirmados por el usuario son **código comentado, presentación PDF, video de demostración y exposición de aproximadamente 15 minutos**. El informe académico de `docs/INFORME_FINAL.md` se conserva sólo como documentación complementaria. La presentación y el video aún no existen; sus páginas de destino están en `presentation/` y `demo/`.

## Inventario y estrategia de almacenamiento

- Git contiene notebooks de consulta, código fuente comentado, tests sintéticos, tablas y figuras ligeras, documentación y `kaggle/VM_KAGGLE_INPUT.zip` (114.533 bytes). Este paquete pequeño es el Input técnico empleado por los notebooks, sin imágenes originales.
- La Release `v1.0` contiene **tres ZIP originales** de resultados y [`SHA256SUMS_RELEASE.txt`](../releases/SHA256SUMS_RELEASE.txt). Los cuatro ZIP restantes y `final_model.pt` no se publican todavía. La tabla de nombres, tamaños, estados y SHA-256 está en [`../releases/README.md`](../releases/README.md). Los ZIP y el checkpoint no se copian al árbol Git y `.gitignore` los excluye si se colocan allí accidentalmente.
- Se verificó en la [documentación oficial de GitHub](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) el límite de **2 GiB por activo de Release**. El límite para archivos de Git convencional es **100 MiB** según la [documentación oficial sobre archivos grandes](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github). Los ocho activos caben individualmente en Releases; cinco se mantienen fuera de Git porque superan también 100 MiB.
- `docs/INVENTARIO_TAMANOS.md` documenta los bytes exactos de cada archivo y carpeta de la entrega fuente y del árbol preparado, sin contar los metadatos locales `.git/`. El checkpoint se duplica dentro del ZIP de fase 5 y como activo separado **sólo para facilitar la descarga directa**; no se incorpora dos veces al historial Git.

## Revisión de privacidad y permisos

Se revisaron 30 archivos textuales de `09_Entrega_Profesor` y las entradas textuales pequeñas (`.json`, `.md`, `.py`, `.txt`) de los ocho ZIP locales mediante patrones para claves privadas, tokens de GitHub/AWS, correos y rutas de usuario. No aparecieron credenciales ni correos. Una auditoría histórica contiene una ruta local de usuario y **no se copió** al repositorio. Este escaneo por patrones no sustituye una revisión humana ni detecta secretos codificados o dentro de binarios.

Los **PDF y notebooks oficiales del profesor** de `01_Material_Curso` no se copiaron: su autorización de redistribución no está documentada. Tampoco se copiaron los JPG originales de HAM10000. Dos notebooks ejecutados incluían 10 salidas `image/png` incrustadas; las **copias de Git** omiten esas imágenes y mantienen código, Markdown y resultados textuales. Los originales completos siguen intactos en `09_Entrega_Profesor/01_Notebooks_Ejecutados/`. Los ZIP de fase 0 y 3–4 incluyen figuras derivadas que muestran fotografías de train. La revisión de las condiciones de HAM10000 y de los pesos preentrenados está en [`LICENCIAS_DATOS_Y_MODELOS.md`](LICENCIAS_DATOS_Y_MODELOS.md).

No se añadió un archivo `LICENSE` porque aún no se ha elegido una licencia para el código propio. El repositorio está **privado**. Las imágenes adaptadas incluidas en fase 0 se comparten conforme a CC BY-NC-SA 4.0. La publicación futura de los cinco activos pendientes requiere aclarar primero los derechos de los checkpoints.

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

## Activos locales y posibles ampliaciones de Release

Para verificar nuevamente los ocho archivos originales locales y el manifiesto, sin adjuntar los cinco activos pendientes:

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

La [Release v1.0](https://github.com/234laura/HAM10000-Machine-Vision/releases/tag/v1.0) es privada y sólo incluye los tres ZIP autorizados y el manifiesto. Si más adelante se confirma el permiso de los checkpoints, editar la Release, adjuntar **únicamente** los cinco archivos todavía pendientes y comprobar sus nombres, tamaños y SHA-256 contra [`../releases/README.md`](../releases/README.md). GitHub permite hasta 2 GiB por activo y no fija límite total de tamaño de la Release según su [documentación oficial](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases). Cuando existan la presentación y el video, sustituir sus marcadores por enlaces reales.

## Puntos de decisión pendientes

1. Repositorio y Release `v1.0` **privados** y publicados con tres ZIP y el manifiesto.
2. Aclarar el permiso de redistribución de los checkpoints derivados de pesos preentrenados de TorchVision antes de adjuntar los cuatro ZIP que los contienen y el checkpoint separado. Esta condición no impide descargar los tres ZIP ya publicados.
3. ¿Qué licencia, si alguna, se aplicará al **código propio**? No asumir que cubre dataset, pesos preentrenados o materiales del curso.
4. Cuando existan la presentación y el video, añadir sus enlaces reales; no publicar marcadores como si fueran archivos entregados.
