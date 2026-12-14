# Pendientes y preguntas abiertas tras el Sprint 1

**Fecha:** 2026-11-20 · **Última actualización:** 2026-12-14
**Qué es:** lista de trabajo para no perder nada entre el cierre del Sprint 1 y el arranque del Sprint 2. No sustituye al plan ni al registro de supuestos: cuando un punto se resuelva, se tacha aquí y, si procede, se anota en el registro.

---

## 1. Antes de cerrar el Sprint 1

- [x] ~~Actualización de documentos (registro, checklist, resumen y informe) con los resultados de las comprobaciones de `output/eda/comprobaciones/`.~~ **Resuelto (2026-12-12):** registro, resumen e informe recogen las comprobaciones del 2026-11-20.
- [x] ~~Refactor para eliminar duplicación y código sin uso, comprobando que todas las salidas salen idénticas.~~ **Resuelto (2026-12-12):** todas las salidas salieron idénticas y pasan los 18 tests (trabajo del 2026-11-20).
- [x] ~~Pasos 7–8 del mensaje de cierre: retrospectiva con `analysis-retrospective` (horas reales, desviaciones respecto al plan y reflexión) y actualización de `sprint1/plan_sprint1.md` (estados, hitos, quitar «Borrador»).~~ **Resuelto (2026-12-12):** `sprint1/retrospectiva_sprint1.md` y plan actualizado.
- [x] ~~**Conclusiones por agente (tarea 10 del plan):** escribir qué implica el EDA para cada agente y para el coordinador.~~ **Resuelto (2026-12-12):** sección «Conclusiones por agente» de `sprint1/findings_summary_sprint1.md`.
- [x] ~~**Tendencia anual (tarea 9 del plan):** falta el total y por categoría; solo está por departamento. Completarla o descartarla por escrito.~~ **Resuelto (2026-12-12):** `p4_nivel_por_anio_categoria.csv` (registro, E6).
- [x] ~~Confirmar el siguiente paso del EDA (punto 43 del checklist).~~ **Resuelto (2026-12-12):** el siguiente paso es el Sprint 2.
- [x] ~~Revisar «Files changed» antes de fusionar: sin `data/`, `output/`, CSV ni parquet, y con `docs/notas.md` solo si el cambio es intencionado.~~ **Resuelto (2026-12-12):** commit `4acaef1`.
- [x] ~~Fusionar `sprint1-eda` en `main`; después `git switch main` y `git pull`.~~ **Resuelto (2026-12-12):** commit `4acaef1`.
- [x] ~~Ver si el texto propuesto para `notas.md` sigue haciendo falta: «Ninguna serie vende antes de su primer precio y no hay huecos de precio intermedios. Con solo train (d_1–d_1829): 8 series sin precio, 2 a la venta sin ninguna venta y 5 con una sola venta (registro, N3).»~~ **Descartado (2026-12-12):** las cifras ya están en el registro (N3; las 8 series sin precio, en D2 y C1).

## 2. Decisiones abiertas (registro de supuestos)

- [x] ~~**C3:** fuga suave dentro de train si ADI, CV² y L se calculan con todo train y se usan como contexto. Elegir entre calcularlos en el origen de cada predicción o aceptarlos como propiedad casi estática de la serie.~~ **Resuelto (2026-12-14):** se calculan en el origen de cada predicción (registro, C3 y C11).
- [x] ~~**T8:** quitar o no la columna `date` (8 bytes por fila) de la tabla procesada de CU-01.~~ **Resuelto (2026-12-14):** se quita (registro, T8); la tabla se particiona por tienda (T13).
- [ ] ~~**N4:** precio respecto a la mediana de la serie, propuesto como adoptado solo para el EDA~~ **Resuelto (2026-12-14):** N4 solo para el EDA; el agente usa N12. **E4** (sesgo residual de la estacionalidad anual): valorar la media móvil centrada 2×12.
- [x] **Resuelto (2026-12-14), sustituido por C7 (detector general de cierres):** ~~**C4 (nueva):** Navidad está cerrada en la práctica en las 10 tiendas los 5 años (24 tienda-días a cero y 26 con 1 a 11 unidades). Mantener C2 para la clasificación y decidir en el Sprint 2 qué hacer en la tabla procesada de CU-01 con las filas de tienda cerrada, las 24 a cero y las 26 casi a cero: mantenerlas con una marca o excluirlas.~~
- [x] ~~**C5 (nueva, 2026-12-12):** unificar el tratamiento de los tienda-días cerrados. Se excluyen en el ADI, el CV² y la tendencia anual (E6), pero no en P2 ni en el resto de P4. El efecto en el índice anual es menor de 0,003; no está medido en los demás perfiles.~~ **Resuelto (2026-12-14):** desde el Sprint 2 se excluyen los cierres de C7 (registro, C5); la medición en P2 y P4 pasa al backlog.
- [x] **Resuelto (2026-12-14), sustituido por C8 (columna `motivo_dia`):** ~~**D8 (nueva):** caídas parciales sin evento (WI_1 del 19 al 25 de octubre de 2012, TX_2 el 24-03-2015, WI_1 el 02-02-2011) y 44 departamentos a cero con la tienda abierta fuera de Navidad, sobre todo HOBBIES_2. Solo anotar, sin modificar; decidir si se marcan como anomalías para la evaluación.~~
- [x] ~~**E2/P4 (ponderación):** el P4 vigente pondera por volumen. Diferencias con el índice normalizado por serie: 0,008 (semanal total), 0,021 (mensual total), 0,043 y 0,138 (semanal y mensual por departamento; máximo en HOBBIES_2, febrero). Decidir cuál se usa en la memoria.~~ **Resuelto (2026-12-12):** E5 adoptado, P4 usa el índice normalizado por serie.
- [x] ~~**D7:** sensibilidad del umbral de probabilidad (0,01). Bajarlo marcaría más series.~~ **Resuelto (2026-12-14):** los agentes usan la probabilidad continua calculada en el origen y el umbral queda solo para la marca de evaluación (registro, D7); la tabla de sensibilidad pasa al backlog.
- [x] ~~**P2, National sin Navidad:** reescribir como «sin efecto consistente» (0,85 a 1,12 según el año). Opcional: repetirlo con `indice_local` por año.~~ **Resuelto (2026-12-12):** calculado por año en `p2_eventos_por_anio.csv`. La lectura «sin efecto consistente» se corrigió: la variación entre años era sobre todo el nivel general de cada año (registro, P2).
- [x] **Resuelto (2026-12-14), con el efecto histórico de cada evento (registro, C10):** ~~**Contexto de eventos del coordinador (nueva, 2026-12-12):** usar el tipo de evento, como dice `notas.md`, o el festivo concreto o su signo. El tipo National mezcla festivos con efectos opuestos (Thanksgiving 0,567, New Year 0,771 y Labor Day 1,247; `p2_eventos_por_nombre.csv`, `indice_dow`). En contra del festivo concreto: los eventos de test no aparecen en validación (`notas.md`) y en train hay 5 días de cada festivo.~~
- [ ] **E1:** la tendencia previa descendente desde la semana −4 no la explican las fiestas. La causa es desconocida (hipótesis sin comprobar: los precios se tocan en productos cuyas ventas ya van bajando).

## 3. Backlog de los Sprints 2 y 3 (propuesta de alcance)

**Propuesta de alcance**, que se confirmará al planificar cada sprint con `analysis-planning`. El baseline se separa de la construcción de la tabla porque necesita las métricas para evaluarse y tiene decisiones de modelado propias; juntarlo con la tabla repetiría el problema de alcance que señala la retrospectiva del Sprint 1 (el sprint creció sin revisar el plazo).

### 3.1. Sprint 2: Datos listos para modelar

- [ ] Planificar con `analysis-planning`.
- [ ] **Huecos intermedios largos (previa a la tabla de CU-01).** Al graficar series concretas (12-12) aparecen rachas de varios meses a cero en mitad de la serie, con el producto a la venta según los precios (p. ej. HOUSEHOLD_2_257_TX_2, FOODS_1_076_WI_2, HOBBIES_1_354_TX_3). D7 solo marca rachas finales, así que estos ceros cuentan como demanda nula en el ADI y en el entrenamiento. Analizar: cuántas series los tienen y de qué longitud; si se repiten en los mismos meses cada año (estacionalidad, como en un producto de temporada) o no (posible rotura de stock o retirada temporal); y decidir si se marcan, se excluyen o se dejan. Relacionado con D7, C2/C5, la tarea de estacionalidad y clasificación de este backlog y el aprendizaje de la retrospectiva sobre cerrar qué días son válidos. **Forma decidida (2026-12-14, registro C9):** se marcan los huecos estacionales y los no estacionales en `motivo_dia`, sin excluir filas; falta fijar el criterio y si el ADI de la clasificación los excluye.
  - **Ejemplos comprobados en train** (los tres con precio todas las semanas del hueco):
    - HOUSEHOLD_2_257_TX_2, posible estacionalidad: se repite cada otoño (22-09-2012 a 02-01-2013, 103 días; 17-09 a 11-12-2013, 86; 06-10-2014 a 11-02-2015, 129).
    - FOODS_1_076_WI_2, sin patrón claro: 24-11-2014 a 01-08-2015 (251 días) y 28-09 a 14-11-2015 (48).
    - HOBBIES_1_354_TX_3, hueco único: 03-05 a 28-12-2014 (240 días); el siguiente más largo es de 5.
  - **Idea 1, qué hueco es anómalo:** la longitud sola no basta, porque depende de cuánto vende la serie. Reutilizar el criterio de D7, que compara la duración con el ADI de la serie.
  - **Idea 2, efecto en la clase:** los huecos inflan el ADI y pueden cambiar la clase. En HOBBIES_1_354_TX_3, sin el hueco de 240 días el ADI pasa de 1,62 a 1,05 y la serie, de intermitente a suave. Como el criterio de D7 usa ese mismo ADI, conviene calcularlo sin el hueco que se evalúa.
- [ ] **Tabla de CU-01 con las variables de los agentes** (CU-01 completo: tabla procesada).
- [ ] **Regla de fuga para la tabla de CU-01.** El calendario completo (eventos, SNAP) y los precios (N11) se conocen de antemano y pueden usarse para cualquier día; solo las ventas quedan limitadas a cada conjunto. En el EDA se usó solo calendar_train (N9); con la ventana de N5 (2 días) no afecta a ningún día de train, porque el primer evento tras el corte es la Super Bowl (07-02-2016). Solo el perfil de 7 días previos pierde el 31-01. En CU-01, «días hasta el próximo evento» debe calcularse con el calendario completo. **Concretada (2026-12-14):** las variables de ventas se calculan en el origen de cada predicción (registro, C11), con los orígenes de N13.
- [ ] **Tests de no-fuga y de esquema de la tabla de CU-01** (RNF-12): ninguna variable de ventas usa días posteriores al día que describe, y la tabla tiene las columnas y los tipos previstos.
- [ ] **Diccionario de datos de la tabla de CU-01** (skill `data-dictionary`): significado, origen y cálculo de cada columna.
- [ ] **Medir C5:** efecto de excluir los 50 cierres de C7 en P2 y en los perfiles semanal y mensual de P4, con un script de comprobación.
- [ ] **Sensibilidad de D7:** marcas con umbral 0,05, 0,01 y 0,001 (con L ≥ 28).
- [ ] **IC de `efecto_historico_evento`** por evento y categoría (C10), para documentar el contexto del coordinador.
- [ ] **Parámetros nuevos en `config.toml`** al implementar la tabla: `umbral_cierre` (0,01), semanas de referencia (8) y mínimo de referencias (2) del detector de cierres (C7); `umbral_caida_tienda` (0,5, C8); ventana del precio de referencia (52 semanas) y su mínimo (4, N12); horizonte (28 días, C11).
- [x] ~~**Script de `cierres_solo_pasado_*.csv`:** las cuatro salidas de C7 y C8 salen de un script de comprobación que aún no está en el repositorio; incorporarlo a `comprobaciones_sprint1.py` o a un script del Sprint 2 para que sean reproducibles.~~ **Resuelto (2026-12-14):** `modules/eda/cierres_solo_pasado.py`; las cuatro salidas se regeneran idénticas.
- [ ] **Probar el bucle Ralph (técnica de Geoffrey Huntley; plugin oficial Ralph Loop de Claude Code), recomendado por el tutor como uso avanzado de IA.** Pendiente de confirmar con el tutor que se refería a esto. Plan: (1) instalar el plugin y probarlo con una tarea trivial en una rama desechable, comprobando que funciona en Windows; (2) usarlo en una tarea de código del Sprint 2 cuyo éxito definan tests escritos o aprobados por la autora (p. ej. la tabla de CU-01 con los tests de no-fuga), con `--max-iterations` bajo y en su propia rama; (3) documentar en la memoria cómo se usó, cuántas iteraciones hizo y qué hubo que corregir. No se usa para decisiones de análisis.
- [ ] Tratamiento de las 10 series sin historial en train (Problema 2 del resumen).
- [ ] Estacionalidad y clasificación: comprobar si los productos de temporada salen como intermitentes solo por sus meses sin ventas. Opciones: ADI en la ventana activa o indicador de concentración estacional, con un punto de comparación aleatorio (reordenar los días) para separar estacionalidad de ruido. Indicio débil del Sprint 1: solo el 3,85 % de las series con al menos dos años completos concentra más del 50 % de sus ventas en tres meses (`comprobaciones/concentracion_estacional_departamento.csv`).
- [ ] Fin de semana: decidir si va como variable de estacionalidad semanal o como evento.
- [ ] P3 con todo el conjunto por bloques de tienda: en el Sprint 1 se hizo solo con la muestra de 3.059 series.
- [ ] Media móvil centrada 2×12 (E4) a nivel de departamento. La skill `time-series-analysis` se retiró de `.claude/skills/`; si hace falta para series agregadas, se puede reinstalar desde `nimrodfisher/data-analytics-skills` (carpeta `03-data-analysis-investigation/time-series-analysis`).
- [ ] RF-01 / CU-02: comando de EDA automático (hoy cubierto solo en parte).
- [ ] **Prueba de humo de la tabla (opcional):** predictor ingenuo estacional (con C11: repetir la última semana anterior al origen) evaluado con RMSE sobre validación. No se ajusta nada con validación ni se usa el test (RNF-01). Es el caso más simple de RF-20.

### 3.2. Sprint 3: Baseline y evaluación

- [ ] **Métricas de RF-21:** RMSE, MAE, sesgo medio y WRMSSE.
- [ ] **Baseline LightGBM (RF-19)**, con RMSE en validación y el test intacto. Decisiones de modelado:
  - [ ] Función de pérdida para demanda intermitente. Ventas muy asimétricas (asimetría 13,44 global; 60,6 % de las series con |asimetría| > 2): valorar la pérdida y la métrica del modelo.
  - [ ] Memoria con 8 GB (RNF-07): entrenar por tienda, con una submuestra o en Kaggle/Colab.
  - [ ] Si el baseline se entrena o no con el conjunto de validación (abierto en `notas.md`, imparcialidad de la comparación). Para predecir el test, decidido (2026-12-14): misma información que el sistema multiagente (registro, N14).
- [ ] **Predictores simples de RF-20** (p. ej. la media móvil), además del ingenuo estacional del Sprint 2 si se hace.

### 3.3. Transversales (memoria)

- [ ] Capítulo de LaTeX por sprint (preguntar por la plantilla oficial).
- [ ] Citar en la memoria las fuentes de terceros, todas con licencia MIT: `nimrodfisher/data-analytics-skills` (skills de análisis y agente `analysis-reviewer`), `mattpocock/skills` (skills de código, diseño y aprendizaje) y `cursor/plugins` (pstack: principios de verificación recogidos en `CLAUDE.md`). ~~Sustituir las referencias informales como fuente en el registro.~~ **Hecho (2026-12-13):** cada supuesto cita su motivo (requisito o decisión de diseño). Las skills se citan ya en `README.md` (2026-12-14).

### 3.4. Para el sprint de los agentes

- [ ] **Sensibilidad del precio (opcional, N11):** comparar en validación el agente de precios con el precio de la semana actual frente al de la semana anterior.

## 4. Backlog del sprint de diseño de la arquitectura de los agentes

- [ ] **Diagramas de arquitectura con el modelo C4 (Simon Brown), recomendado por el tutor.** Niveles: contexto (analista, sistema, dataset M5), contenedores (aplicación Python, datos, modelos guardados, salidas) y componentes de la aplicación (preparación de datos, cuatro agentes, coordinador, baseline, evaluación, consultas). El nivel de código no se dibuja. Herramienta: C4-PlantUML, en `docs/Diagramas/`, junto al diagrama de casos de uso. Irán al capítulo de diseño de la memoria. El diagrama de contexto puede hacerse antes, porque no depende del diseño de los agentes.
