# CLAUDE.md

Contexto permanente para Claude Code en este repositorio. Léelo al empezar cada sesión.

## El proyecto

TFG de Laura García Medina (Doble Grado en Ingeniería Informática y Matemáticas, UMA): sistema multiagente para predecir la demanda diaria por producto y tienda con el dataset M5 de Walmart. Hay cuatro agentes especializados (temporal, precios, eventos y demanda intermitente) y un coordinador que combina sus predicciones según el contexto. El sistema se compara con un baseline LightGBM.

La autora toma todas las decisiones de análisis y diseño. Tu papel es proponer, implementar y comprobar, no decidir.

## Estructura

- `config/config.toml`: rutas, fechas de corte y umbrales. Ninguna fecha ni umbral va escrito en el código.
- `modules/datos/`: carga, división temporal y clasificación de series. Lo reutiliza la tabla de CU-01.
- `modules/eda/`: scripts del análisis exploratorio del Sprint 1.
- `tests/`: pruebas unitarias. Se ejecutan con `python -m unittest discover tests`.
- `data/raw/`: ficheros originales del M5. **No se modifican nunca.**
- `data/interim/`, `data/processed/` y `output/`: datos y salidas generados. No se suben a git.
- `docs/`: documentos comunes a todo el proyecto (`requisitos.md`, `casos_de_uso.md`, `notas.md`, `registro_supuestos.md`, `pendientes.md`, `horas.md`, `Diagramas/`).
- `docs/sprintN/`: documentos de cada sprint (plan, informe, resumen de hallazgos y retrospectiva).
- `.claude/skills/` y `.claude/agents/`: skills y agentes de terceros. No se modifican.
- `privado/`: notas personales de la autora. **No lo leas, no lo cites y no muevas nada ahí salvo que te lo pida.** Única excepción: el material de la skill `teach`, en `privado/aprendizaje/`.

## Reglas de datos (RNF-01, RNF-12)

- División temporal: entrenamiento hasta `fin_train`, validación hasta `fin_validacion` y test hasta `fin_test`, siempre leídas de `config.toml`.
- Las **ventas** de validación y test no se usan para analizar ni para entrenar los agentes. El coordinador se entrena con predicciones sobre validación.
- Las ventas de validación sí pueden usarse como **entrada** al predecir: cada ventana de validación (orígenes en fin_train, fin_train + 28 y fin_train + 56) y el test (origen en fin_validacion) usan las ventas anteriores a su origen (registro, N13). El baseline predice el test con esa misma información (N14).
- El **test** se usa una sola vez, en la evaluación final. Nunca para ajustar nada.
- El calendario (eventos y SNAP) y los precios se conocen de antemano y pueden usarse para cualquier día (N11). Solo las ventas quedan limitadas a cada conjunto.
- Las variables de ventas se calculan en el origen de cada predicción, solo con ventas ≤ origen; el horizonte es de 1 a 28 días (registro, C11). Nada de medias centradas ni datos posteriores. Las marcas de calidad (C7, C8) solo sirven para filtrar, nunca como variable de entrada, porque dependen de las ventas del propio día o de días posteriores.

## Forma de trabajar

- **No hagas commit ni push.** Los hace la autora tras revisar.
- Antes de regenerar salidas, copia `output/eda/` a `output/_copia_antes_<motivo>/`. Después, compara y di qué ficheros y cifras han cambiado.
- Ejecuta los tests después de cada cambio de código y di si pasan.
- No cambies un criterio, umbral o supuesto por tu cuenta: propón el cambio con su motivo y espera la decisión.
- Cada decisión adoptada va a `docs/registro_supuestos.md` con su ID, motivo, fecha y estado. No reutilices IDs.
- Cada cifra que escribas en un documento debe salir de un fichero de `output/` que puedas citar. Si algo es una interpretación o una propuesta, dilo.
- Antes de fiarte de una cifra, explica qué la limita y descarta con pruebas qué otra cosa podría estar midiendo.
- Verifica contra el resultado real (ejecutar, leer el valor, comparar ficheros), no con indicios.
- Al terminar una tarea, resume qué ficheros has cambiado y recuerda a la autora anotar las horas de la sesión en `docs/horas.md`.

## Documentación

- En español, con redacción formal.
- Los cambios se presentan como decisiones de la autora, con su motivo real (un requisito o una razón de diseño). No menciones prompts, conversaciones ni listas de preguntas.
- Lo abierto va a `docs/pendientes.md`. Los documentos de un sprint cerrado no se modifican salvo que se pida.
- Los `.md` usan saltos de línea CRLF: consérvalos al editar.

## Skills

Análisis (nimrodfisher/data-analytics-skills):

- `analysis-planning`: al empezar un sprint (plan en `docs/sprintN/`).
- `analysis-assumptions-log`: durante el sprint, sobre el registro único `docs/registro_supuestos.md`.
- `analysis-retrospective`: al cerrar un sprint.
- `programmatic-eda`: análisis exploratorio (usada en el Sprint 1).
- `data-dictionary`: al crear o cambiar una tabla generada (p. ej. la tabla procesada de CU-01), para documentar sus columnas, su origen y su cálculo.
- `analysis-qa`: antes de dar por buenas las cifras de un informe o un resumen de hallazgos.

Código y diseño (mattpocock/skills):

- `tdd`: al escribir código nuevo, con los tests primero (p. ej. los tests de no-fuga de la tabla de CU-01).
- `codebase-design`: al diseñar la interfaz de un módulo (agentes, coordinador, preparación de datos).
- `improve-codebase-architecture`: solo a petición de la autora; revisa la arquitectura del código y genera un informe HTML.
- `grilling`: para poner a prueba un plan o una propuesta de decisión antes de que la autora la adopte.
- `teach`: solo a petición de la autora, para aprender un concepto. Guarda su material (misión, lecciones, referencias y registros de aprendizaje) en `privado/aprendizaje/`, nunca en la raíz del repositorio.
- `wait-what`: solo a petición de la autora, cuando una explicación no se ha entendido y hay que replantearla.

Agente (nimrodfisher/data-analytics-skills):

- `analysis-reviewer` (`.claude/agents/`): revisión independiente al cerrar cada sprint, antes de la retrospectiva. Recalcula las cifras clave y emite un veredicto.

## Entorno

Windows, PowerShell, Python 3.13, 8 GB de RAM. El pico de memoria no debe superar 5 GB (RNF-07): procesa por bloques de tienda.

## Git

- Una rama por sprint (`sprint2`, `sprint3`...), creada desde `main`. Se fusiona en
  `main` con `--no-ff` al cerrar el sprint, y el cierre se marca con una etiqueta
  (`sprint2`...). Los retoques entre sprints pueden ir directamente a `main`.
- Los commits los hace la autora. Sin líneas de coautoría ni «Generated with
  Claude Code».
- Antes de un commit, revisa `git status`: no deben entrar `data/`, `output/`, CSV,
  parquet ni nada de `privado/`. Avisa de los ficheros nuevos sin seguimiento.
- Nada que reescriba el historial (`--amend`, `push --force`, `rebase`).
