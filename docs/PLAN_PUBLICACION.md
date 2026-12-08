# Plan de publicación de GitHub — pendiente de decisión

**Se inicializó Git localmente en la rama `main`; no se ha creado un repositorio remoto ni una Release.** El usuario eligió publicar inicialmente un repositorio **privado** llamado `HAM10000-Machine-Vision`. La carpeta preparada es `10_Repositorio_GitHub/`; `09_Entrega_Profesor/` conserva los originales y no debe agregarse dentro de Git.

## Requisitos reales de la entrega

Los requisitos del profesor confirmados por el usuario son **código comentado, presentación PDF, video de demostración y exposición de aproximadamente 15 minutos**. El informe académico de `docs/INFORME_FINAL.md` se conserva sólo como documentación complementaria. La presentación y el video aún no existen; sus páginas de destino están en `presentation/` y `demo/`.

## Inventario y estrategia de almacenamiento

- Git contiene notebooks de consulta, código fuente comentado, tests sintéticos, tablas y figuras ligeras, documentación y `kaggle/VM_KAGGLE_INPUT.zip` (114.533 bytes). Este paquete pequeño es el Input técnico empleado por los notebooks, sin imágenes originales.
- Una Release `v1.0` **en borrador** contendría los **siete ZIP originales** de resultados y `final_model.pt`. La tabla de nombres, tamaños y SHA-256 está en [`../releases/README.md`](../releases/README.md). Estos activos no se copian al árbol Git y `.gitignore` los excluye si se colocan allí accidentalmente.
- Se verificó en la [documentación oficial de GitHub](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) el límite de **2 GiB por activo de Release**. El límite para archivos de Git convencional es **100 MiB** según la [documentación oficial sobre archivos grandes](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github). Los ocho activos caben individualmente en Releases; cinco se mantienen fuera de Git porque superan también 100 MiB.
- `docs/INVENTARIO_TAMANOS.md` documenta los bytes exactos de cada archivo y carpeta de la entrega fuente y del árbol preparado, sin contar los metadatos locales `.git/`. El checkpoint se duplica dentro del ZIP de fase 5 y como activo separado **sólo para facilitar la descarga directa**; no se incorpora dos veces al historial Git.

## Revisión de privacidad y permisos

Se revisaron 30 archivos textuales de `09_Entrega_Profesor` y las entradas textuales pequeñas (`.json`, `.md`, `.py`, `.txt`) de los ocho ZIP locales mediante patrones para claves privadas, tokens de GitHub/AWS, correos y rutas de usuario. No aparecieron credenciales ni correos. Una auditoría histórica contiene una ruta local de usuario y **no se copió** al repositorio. Este escaneo por patrones no sustituye una revisión humana ni detecta secretos codificados o dentro de binarios.

Los **PDF y notebooks oficiales del profesor** de `01_Material_Curso` no se copiaron: su autorización de redistribución no está documentada. Tampoco se copiaron los JPG originales de HAM10000. Dos notebooks ejecutados incluían 10 salidas `image/png` incrustadas; las **copias de Git** omiten esas imágenes y mantienen código, Markdown y resultados textuales. Los originales completos siguen intactos en `09_Entrega_Profesor/01_Notebooks_Ejecutados/`. Los ZIP de fase 0 y 3–4 incluyen figuras derivadas que muestran fotografías de train; si el repositorio o Release van a ser **públicos**, revisar primero la licencia y condiciones de redistribución del dataset y los permisos aplicables. La decisión de visibilidad está pendiente.

No se añadió un archivo `LICENSE` porque aún no se ha elegido una licencia para el código ni se han confirmado permisos sobre todos los materiales. El repositorio se publicará inicialmente **privado**. Hacerlo público o publicar la Release requiere una decisión posterior sobre derechos de redistribución de las figuras derivadas.

## Controles locales previos

Desde PowerShell, en la raíz del workspace que contiene `10_Repositorio_GitHub/`:

```powershell
Set-Location '10_Repositorio_GitHub'
python -c 'import ast; from pathlib import Path; [ast.parse(p.read_text(encoding="utf-8")) for p in Path("src").glob("*.py")]; [ast.parse(p.read_text(encoding="utf-8")) for p in Path("tests").glob("*.py")]; print("Sintaxis Python: OK")'
git status --short
git status --short
```

Antes de publicar, inspeccionar `git ls-files` y confirmar que no incluye `*.pt`, los siete ZIP grandes, archivos `.env`, credenciales, imágenes originales ni materiales del curso. Las verificaciones de tamaño, sintaxis, enlaces y comentarios están realizadas. No hay `gh` instalado en este Windows; **Git y Git Credential Manager sí están disponibles**.

## Autenticación y publicación privada, paso a paso

1. En el navegador, iniciar sesión en [GitHub](https://github.com/) con la cuenta correcta y completar 2FA si se solicita. No enviar contraseña ni códigos a este chat.
2. Crear un repositorio nuevo llamado **`HAM10000-Machine-Vision`**, seleccionar **Private** y dejar desmarcadas las opciones de inicializar README, `.gitignore` o licencia. GitHub recomienda crear el remoto vacío antes de subir un repositorio local existente. Copiar la URL HTTPS que aparece en *Quick setup*, con forma `https://github.com/OWNER/HAM10000-Machine-Vision.git`.
3. Desde PowerShell, en la raíz del workspace, ejecutar:

```powershell
Set-Location '10_Repositorio_GitHub'
git remote add origin https://github.com/OWNER/HAM10000-Machine-Vision.git
git remote -v
git push -u origin main
```

Sustituir `OWNER` por la cuenta elegida. En el primer `git push`, **Git Credential Manager** abrirá el navegador para autorizar el acceso HTTPS y completar 2FA si procede. No es necesario crear ni copiar un token personal. Git for Windows 2.52.0 y GCM 2.6.1 están presentes; `credential.helper=manager` está configurado. La [guía oficial de GitHub para GCM](https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git?platform=windows) describe este flujo. Después del push, verificar en GitHub que el repositorio indica **Private** y contiene README, ocho notebooks, código, docs, resultados ligeros y figuras, sin ZIP grandes ni `.pt`.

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
foreach ($asset in $assets) { Get-FileHash -LiteralPath $asset -Algorithm SHA256 }
```

En la página del repositorio privado: **Releases → Draft a new release → crear etiqueta `v1.0` sobre `main` → título `Resultados HAM10000 v1.0` → pegar el contenido de `releases/NOTAS_v1.0.md`**. Confirmar primero los permisos de redistribución de los ZIP y el checkpoint; después arrastrar los ocho archivos de `$assets` al área de binarios, esperar a que cada carga termine y elegir **Save draft**. No pulsar **Publish release** hasta verificar los ocho nombres, tamaños y SHA-256 de [`../releases/README.md`](../releases/README.md). GitHub permite hasta 2 GiB por activo y no fija límite total de tamaño de la Release según su [documentación oficial](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases); la interfaz de borradores está descrita [aquí](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository). Si un activo falla, reintentar sólo ese activo, sin modificar el original. Al terminar, sustituir `OWNER` y los marcadores de presentación/video en el README por enlaces reales.

## Puntos de decisión pendientes

1. Repositorio **privado** elegido; falta iniciar sesión en GitHub y crear el remoto.
2. Confirmar permisos de redistribución de las figuras derivadas de HAM10000 presentes en algunos ZIP y del checkpoint antes de adjuntar esos activos, incluso en un repositorio privado compartido.
3. ¿Qué licencia, si alguna, se aplicará al **código propio**? No asumir que cubre dataset, pesos preentrenados o materiales del curso.
4. Cuando existan la presentación y el video, añadir sus enlaces reales; no publicar marcadores como si fueran archivos entregados.
