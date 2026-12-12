# Pendientes y preguntas abiertas tras el Sprint 1

**Fecha:** 2026-11-20 · **Última actualización:** 2026-12-12
**Qué es:** lista de trabajo para no perder nada entre el cierre del Sprint 1 y el arranque del Sprint 2. No sustituye al plan ni al registro de supuestos: cuando un punto se resuelva, se tacha aquí y, si procede, se anota en el registro.

---

## 1. Antes de cerrar el Sprint 1

- [x] ~~Prompt de actualización de documentos (registro, checklist, resumen y informe) con los resultados de las comprobaciones de `output/eda/comprobaciones/`.~~ **Resuelto (2026-12-12):** registro, resumen e informe recogen las comprobaciones del 2026-11-20.
- [x] ~~Refactor para eliminar duplicación y código sin uso, comprobando que todas las salidas salen idénticas (duda 25).~~ **Resuelto (2026-12-12):** todas las salidas salieron idénticas y pasan los 18 tests (trabajo del 2026-11-20).
- [x] ~~Pasos 7–8 del mensaje de cierre: retrospectiva con `analysis-retrospective` (horas reales, desviaciones respecto al plan y reflexión) y actualización de `sprint1/plan_sprint1.md` (estados, hitos, quitar «Borrador»).~~ **Resuelto (2026-12-12):** `sprint1/retrospectiva_sprint1.md` y plan actualizado.
- [x] ~~**Conclusiones por agente (tarea 10 del plan):** escribir qué implica el EDA para cada agente y para el coordinador.~~ **Resuelto (2026-12-12):** sección «Conclusiones por agente» de `sprint1/findings_summary_sprint1.md`.
- [x] ~~**Tendencia anual (tarea 9 del plan):** falta el total y por categoría; solo está por departamento. Completarla o descartarla por escrito.~~ **Resuelto (2026-12-12):** `p4_nivel_por_anio_categoria.csv` (registro, E6).
- [x] ~~Confirmar el siguiente paso del EDA (punto 43 del checklist).~~ **Resuelto (2026-12-12):** el siguiente paso es el Sprint 2.
- [ ] Revisar «Files changed» antes de fusionar: sin `data/`, `output/`, CSV ni parquet, y con `docs/notas.md` solo si el cambio es intencionado.
- [x] ~~Decidir si se quita la coautoría de Claude del commit (`git commit --amend` y `git push --force-with-lease`).~~ **Resuelto (2026-12-12):** sin coautoría; ningún commit la lleva.
- [ ] Fusionar `sprint1-eda` en `main`; después `git switch main` y `git pull`.
- [ ] Ver si el texto propuesto para `notas.md` sigue haciendo falta: «Ninguna serie vende antes de su primer precio y no hay huecos de precio intermedios. Con solo train (d_1–d_1829): 8 series sin precio, 2 a la venta sin ninguna venta y 5 con una sola venta (registro, N3).»

## 2. Decisiones abiertas (registro de supuestos)

- [ ] **C3:** fuga suave dentro de train si ADI, CV² y L se calculan con todo train y se usan como contexto. Elegir entre calcularlos en el origen de cada predicción o aceptarlos como propiedad casi estática de la serie.
- [ ] **T8:** quitar o no la columna `date` (8 bytes por fila) de la tabla procesada de CU-01.
- [ ] **N4 y E4:** N4 (precio respecto a la mediana de la serie) propuesto como adoptado solo para el EDA; E4 (sesgo residual de la estacionalidad anual): valorar la media móvil centrada 2×12.
- [ ] **C4 (nueva):** Navidad está cerrada en la práctica en las 10 tiendas los 5 años (24 tienda-días a cero y 26 con 1 a 11 unidades). Mantener C2 para la clasificación y decidir en el Sprint 2 qué hacer en la tabla de entrenamiento (mantener con marca o excluir).
- [ ] **D8 (nueva):** caídas parciales sin evento (WI_1 del 19 al 25 de octubre de 2012, TX_2 el 24-03-2015, WI_1 el 02-02-2011) y 44 departamentos a cero con la tienda abierta fuera de Navidad, sobre todo HOBBIES_2. Solo anotar, sin modificar; decidir si se marcan como anomalías para la evaluación.
- [x] ~~**E2/P4 (ponderación):** el P4 vigente pondera por volumen. Diferencias con el índice normalizado por serie: 0,008 (semanal total), 0,021 (mensual total), 0,043 y 0,138 (semanal y mensual por departamento; máximo en HOBBIES_2, febrero). Decidir cuál se usa en la memoria.~~ **Resuelto (2026-12-12):** E5 adoptado, P4 usa el índice normalizado por serie.
- [ ] **D7:** sensibilidad del umbral de probabilidad (0,01). Bajarlo marcaría más series.
- [ ] **CU-01:** qué hacer con las filas de tienda cerrada en la tabla procesada (mantener con marca o excluir).
- [x] ~~**P2, National sin Navidad:** reescribir como «sin efecto consistente» (0,85 a 1,12 según el año). Opcional: repetirlo con `indice_local` por año.~~ **Resuelto (2026-12-12):** calculado por año en `p2_eventos_por_anio.csv`. La lectura «sin efecto consistente» se corrigió: la variación entre años era sobre todo el nivel general de cada año (registro, P2).
- [ ] **Contexto de eventos del coordinador (nueva, 2026-12-12):** usar el tipo de evento, como dice `notas.md`, o el festivo concreto o su signo. El tipo National mezcla festivos con efectos opuestos (Thanksgiving 0,567, New Year 0,771 y Labor Day 1,247; `p2_eventos_por_nombre.csv`, `indice_dow`). En contra del festivo concreto: los eventos de test no aparecen en validación (`notas.md`) y en train hay 5 días de cada festivo.
- [ ] **E1:** la tendencia previa descendente desde la semana −4 no la explican las fiestas. La causa es desconocida (hipótesis sin comprobar: los precios se tocan en productos cuyas ventas ya van bajando).

## 3. Backlog del Sprint 2

- [ ] CU-01 completo: tabla procesada con las variables de los agentes.
- [ ] RF-01 / CU-02: comando de EDA automático (hoy cubierto solo en parte).
- [ ] Baseline LightGBM con RMSE en validación y el test intacto.
- [ ] P3 con todo el conjunto por bloques de tienda (duda 23).
- [ ] **Sensibilidad del precio (opcional, N11):** comparar en validación el agente de precios con el precio de la semana actual frente al de la semana anterior.
- [ ] Estacionalidad y clasificación (duda 1): ADI en la ventana activa o indicador de concentración estacional, con un punto de comparación aleatorio (reordenar los días) para separar estacionalidad de ruido.
- [ ] Media móvil centrada 2×12 (E4) a nivel de departamento.
- [ ] Ventas muy asimétricas (asimetría 13,44 global; 60,6 % de las series con |asimetría| > 2): valorar la pérdida y la métrica del modelo.
- [ ] Tratamiento de las 10 series sin historial en train (Problema 2 del resumen).
- [ ] Fin de semana: decidir si va como variable de estacionalidad semanal o como evento (duda 4).
- [ ] Planificar con `analysis-planning`.
- [ ] Capítulo de LaTeX por sprint (preguntar por la plantilla oficial).
- [ ] Citar `nimrodfisher/data-analytics-skills` (MIT) y sustituir «brief» como fuente en el registro.

## 4. Preguntas de autocomprobación sin revisar

- [ ] `precio_eventos.py`: condiciones de un evento; cociente de sumas frente a media de cocientes; regla fijada y resultado para bajadas y subidas.
- [ ] `salida_venta.py`: qué son L y prob y por qué hace falta L ≥ 28; ADI = 8 con L = 40 (0,875⁴⁰); por qué el ADI vigente hace la marca conservadora; qué hace con el ADI acotado.
- [ ] P4, ponderación: peso de cada serie en P2 y en P4; ejemplo con la serie B a 10 de media y 15 en fin de semana.
- [ ] Las seis preguntas del paso 6: `config.toml`, módulo de datos, firma de la división, tests, ADI/CV² y registro.
- [ ] Ejercicio práctico opcional: copiar `config.toml`, poner `fin_train` posterior a `fin_validacion`, ejecutar los tests y restaurar el archivo.
- [ ] Paso 5: abrir los gráficos y tablas citados en el resumen (`adi_histograma.png`, `p2_dia_semana.png`, `p2_snap.png`, `p4_semanal.png`, `outliers_contexto.png`, `muestra_vs_total.csv`, `ceros_sensibilidad_global.csv`, `p3_eventos_precio.png`, `salida_venta_L.png`).

## 5. Estado de las 25 dudas de la lista

| # | Duda | Estado |
|---|---|---|
| 1 | Productos estacionales y clasificación por intermitencia | Respondida. Indicio débil: solo el 3,85 % de las series concentra más del 50 % de las ventas en tres meses. Sprint 2 |
| 2 | ADI y CV² continuos frente a clases | Respondida |
| 3 | Dónde están P1–P4 | Respondida (`sprint1/plan_sprint1.md`, tareas 6 a 9) |
| 4 | Fin de semana: evento o estacionalidad | Respondida; decisión de diseño pendiente |
| 5 | SNAP y precios | Comprobada: el SNAP no se confunde con los descuentos |
| 6 | Media móvil en estacionalidad | Respondida; decisión pendiente (E4) |
| 7 | Por qué el Problema 2 habla del Sprint 2 | Respondida |
| 8 | Sesgo por años en `p2_eventos.png` | Comprobada: hay sesgo por años |
| 9 | SNAP solo en FOODS | Respondida |
| 10 | Subidas de precio tras fiestas | Comprobada: las fiestas no explican la caída de la semana −1 |
| 11 | Cierres y horarios | Respondida; los horarios no están en los datos |
| 12 | Unicidad de (`id`, `dia_num`) | Comprobada: 0 duplicados |
| 13 | Nulos y duplicados de la ficha C | Comprobada: 0 |
| 14 | Filas cerradas solo fuera del ADI | Respondida; decisión en C4 |
| 15 | Media móvil con muchos ceros | Respondida |
| 16 | Fin de semana con descuentos | Comprobada: sin interacción relevante |
| 17 | Las «tres de más» del checklist | Respondida: son 43 puntos y el título dice 40 |
| 18 | Qué falta del checklist | Respondida: quedan cerrados 6, 9, 14, 15, 24 y 34; ~~falta el 43~~ el 43 se cerró el 2026-12-12 |
| 19 | Días de tienda cerrada | Comprobada: lista de 24 + 26 de Navidad |
| 20 | Qué cambia con D7 | Respondida: solo marca; umbral pendiente |
| 21 | Navidad como día cerrado | Comprobada; decisión en C4 |
| 22 | Lift con k = 3,5 y k = 3 | Comprobada: 2,32 / 1,92 / 1,84 |
| 23 | P3 por tienda | Pendiente (Sprint 2) |
| 24 | P4 con índice normalizado | ~~Comprobada; decisión pendiente~~ Resuelta (2026-12-12): E5 adoptado |
| 25 | Código repetido o de más | ~~En curso (refactor)~~ Resuelta (2026-12-12): salidas idénticas |
