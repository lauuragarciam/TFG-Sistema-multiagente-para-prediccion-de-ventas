# Resumen de hallazgos del EDA: M5 (Sprint 1)

**Fecha:** 2026-11-19
**Analista:** autora del TFG
**Informe completo:** [eda_report_sprint1.md](eda_report_sprint1.md)
**Registro de supuestos:** [registro_supuestos.md](../registro_supuestos.md) · **Plan:** [plan_sprint1.md](plan_sprint1.md)

Plantilla: `.claude/skills/programmatic-eda/assets/findings_summary.md`, ampliada con las cuatro preguntas del plan. Todas las cifras son de train (d_1–d_1829) y llevan entre paréntesis el fichero del que salen (`output/eda/`, `output/eda/comprobaciones/`, `data/interim/`) o el supuesto del registro. Las comprobaciones de solo lectura del 2026-11-20 están en `output/eda/comprobaciones/` (`modules/eda/comprobaciones_sprint1.py`).

---

## Los datos de un vistazo

- **Ventas:** 30.490 series (producto × tienda) en formato ancho, una columna por día (`intermitencia_resumen_global.csv`). El EDA lee solo d_1–d_1829, del 2011-01-29 al 2016-01-31 (`calendar_perfil_train.csv`; N1, N2).
- **Calendario de train:** 1.829 días.
- **Precios de train:** 6.231.329 filas tienda × producto × semana, hasta la semana 11601 (`skill_perfilado/sell_prices_train_data_overview.txt`; N7).
- **Muestra larga del EDA:** 4.350.570 filas serie × día de 3.059 series con filas, de las 3.060 seleccionadas (`data/interim/metadatos_eda.json`; D4).
- **División:** train hasta d_1829, validación hasta d_1913 y test hasta d_1941. La firma es 9d6150930aea32ee (`metadatos_eda.json`; N1).

**Calidad general: buena.**
- No hay claves duplicadas (`sell_prices_estructura.csv`).
- No hay ventas antes del primer precio (`metadatos_eda.json`).
- Los tipos reducidos no pierden información (T1).

El problema principal es otro: muchos ceros de venta no son demanda nula, y hay que tratarlos por separado (ver Problema 1).

---

## Respuestas a las preguntas del plan

### P1. Intermitencia (ADI / CV²)

- **Tipo de demanda** (`intermitencia_resumen_global.csv`):

  | Tipo | % de series |
  |---|---|
  | suave | 6,14 |
  | errática | 2,84 |
  | intermitente | 72,75 |
  | irregular | 18,27 |

  **El 91,02 % de las series tiene ADI ≥ 1,32.**
- **Por categoría**, % con ADI ≥ 1,32, calculado con los conteos de `intermitencia_por_categoria.csv`: FOODS 87,31 %, HOBBIES 98,16 % y HOUSEHOLD 92,24 %.
- **Por tienda** (`intermitencia_por_tienda.csv`): entre el 82,32 % (CA_3) y el 95,15 % (CA_4).
- **Distribución del ADI** (`adi_cuantiles.csv`): mediana 2,760, p05 1,205 y p99 23,75.
- **Equivalencia con la frecuencia de venta:** ADI ≥ 1,32 equivale a vender en ≤ 75,76 % de los días. Se cumple en las 3.058 series de la muestra con ADI definido (N3; `muestra_dias_con_venta.csv`).
- **Consecuencia:** la clase discrimina poco, así que el coordinador usará también ADI y CV² continuos (C1).

### P2. Eventos y SNAP

- **Día de la semana:** sábado 1,207 y domingo 1,195, frente a 0,877-0,885 de martes a jueves. Es el índice normalizado por serie (`p2_dia_semana.csv`, TOTAL).
- **Eventos.** Índice dentro del mismo día de la semana (`p2_eventos_por_tipo.csv`):

  | Contexto | Índice |
  |---|---|
  | 2 días previos al evento | 1,035 |
  | Día de evento National | 0,855 |
  | National sin Navidad | 0,953 (mezcla festivos con efectos opuestos, ver abajo) |
  | Cultural | 0,933 |
  | Religious | 1,015 |
  | Sporting | 1,010 |

  El día del evento, el índice baja a 0,941 (`p2_eventos_dias_previos.csv`). La ventana previa es de 2 días (N5).
- **Eventos por año, sin Navidad** (`p2_eventos_por_anio.csv` y `.png`, TOTAL; años completos 2012-2015). El índice arrastra el nivel general de cada año: los días sin evento van de 1,069 (2012) a 0,905 (2014). Por eso se compara con los días sin evento del mismo año (`ratio_sin_evento`):

  | Contexto | 2012 | 2013 | 2014 | 2015 |
  |---|---|---|---|---|
  | 2 días previos | 1,026 | 1,041 | 1,041 | 1,039 |
  | Cultural | 0,919 | 0,930 | 0,928 | 0,943 |
  | National | 0,971 | 0,982 | 0,943 | 0,935 |
  | Religious | 1,001 | 1,052 | 1,023 | 0,996 |
  | Sporting | 1,084 | 1,052 | 0,961 | 0,938 |

  - Los días previos (por encima) y Cultural y National (por debajo) mantienen el signo los cuatro años. Religious y Sporting, no; Sporting tiene solo 3 días al año.
  - National esconde festivos con efectos opuestos: Thanksgiving 0,567, New Year 0,771 y Labor Day 1,247 (`p2_eventos_por_nombre.csv`, `indice_dow`). Conviene modelar el festivo concreto o su signo, no solo el tipo.
- **SNAP.** Comparando dentro de los días 1-15 del mes y del mismo día de la semana, el efecto solo aparece en FOODS: CA ×1,062, TX ×1,129 y WI ×1,174 (`p2_snap.csv`; E3). En HOBBIES y HOUSEHOLD va de ×0,970 a ×1,046.

### P3. Precio

- **Efecto no atribuible en el EDA (E1).**
  - **Estudio de eventos** (`p3_eventos_precio.csv`). Se analizaron 1.592 bajadas y 1.864 subidas ≥ 5 %.
    - Semana del cambio: las bajadas dan 1,079, con un IC 95 % de 0,976 a 1,212. Las subidas dan 0,871.
    - La semana anterior hay una caída común en los dos tipos de cambio (0,876 y 0,819): es una tendencia previa descendente desde la semana −4, no explicada por las fiestas. Sin los eventos con el 25-dic, el 1-ene o un cierre en la ventana, la semana −1 sigue en 0,893 y 0,816 (`comprobaciones/p3_eventos_sin_fiestas.csv`). Su causa es desconocida.
  - **Correlación dentro de cada serie:** la mediana de Spearman es −0,009, y el 31,06 % de las series no tiene ningún cambio de precio (`p3_correlacion_resumen.csv`).
  - **Los dos controles se contradicen** (`p3_precio_por_tramo.csv`, TOTAL). En el tramo ≤ −15 %, el índice por día de la semana es 1,230, pero el índice local es 0,962.
- **Señal indirecta:** los días outlier se concentran en semanas con descuento ≥ 5 %, con un lift de 2,320 (`outliers_contexto.csv`; T9).

### P4. Estacionalidad

Perfiles con el índice normalizado por serie, igual que P2 (E5): describen la serie típica, no las unidades totales.

- **Semanal**, índice del sábado por departamento (`p4_semanal_departamento.csv`): entre 1,123 (HOBBIES_2) y 1,270 (HOUSEHOLD_1). En el total, sábado 1,207 y domingo 1,195 (`p4_semanal_categoria.csv`).
- **Anual**, índice mensual normalizado por año con 2012-2015 (`p4_anual_ajustado_departamento.csv`; E4):
  - Es moderada: entre 0,894 (HOUSEHOLD_2, enero) y 1,129 (FOODS_2, enero). En el total, entre 0,942 (diciembre) y 1,057 (febrero) (`p4_anual_ajustado_categoria.csv`).
  - La excepción es HOBBIES_2: octubre 1,281, diciembre 1,146 y julio 0,782. Su pico depende de la ponderación: por volumen estaba en febrero (1,320).
- **Tendencia anual**, cambio de 2012 a 2015 (`p4_nivel_por_anio_categoria.csv` y `.png`; E6). El volumen total crece, pero la serie típica vende menos:

  | Grupo | Volumen | Índice por serie | Series a la venta | Volumen, solo series desde 2012 |
  |---|---|---|---|---|
  | **Total** | **+16,7 %** | **−8,4 %** | 2.204 → 3.058 (+38,7 %) | **−18,4 %** |
  | FOODS | +6,0 % | −12,0 % | +41,2 % | −22,5 % |
  | HOBBIES | +55,4 % | −0,1 % | +39,0 % | +7,5 % |
  | HOUSEHOLD | +37,9 % | −8,0 % | +35,4 % | −13,2 % |

  - **La diferencia se explica por la entrada de productos.** Sin las series que entran después, el volumen total también baja. HOBBIES es la excepción: sus series antiguas venden un 7,5 % más en volumen, aunque su índice baja un 2,3 %.
  - **No es una caída continua:** el índice total toca fondo en 2014 (0,907) y se recupera en 2015 (0,978).

---

## Conclusiones por agente

Responden a la pregunta principal del [plan](plan_sprint1.md): qué justifica que haya cuatro agentes y cómo orienta el EDA sus variables. La evidencia sale de las secciones P1-P4; las implicaciones son propuestas de diseño para el Sprint 2, sin validar con modelos.

| Agente | ¿Lo respalda el EDA? |
|---|---|
| Temporal | Sí: patrón semanal claro y nivel que cambia con los años |
| Precios | No por ahora: no se ha podido atribuir un efecto al precio |
| Eventos | Sí, con un matiz: muchos eventos bajan las ventas en lugar de subirlas |
| Intermitente | Sí, pero no es un caso especial: cubre a la mayoría de las series |

### Agente temporal (RF-06)

- **Evidencia:**
  - El día de la semana es la señal más clara: sábado 1,207 y domingo 1,195, frente a 0,877-0,885 de martes a jueves (P2).
  - La estacionalidad anual es moderada: de 0,942 (diciembre) a 1,057 (febrero) en el total. HOBBIES_2 se aparta, con octubre en 1,281 y julio en 0,782 (P4).
  - La serie típica vende un 8,4 % menos en 2015 que en 2012, con el mínimo en 2014 (0,907), aunque el volumen total sube un 16,7 % por la entrada de productos (E6).
- **Implicación:**
  - Incluir el día de la semana y el mes, y dejar que el efecto del mes varíe por departamento.
  - Apoyarse en el nivel reciente de cada serie (retardos y medias móviles), no en su media histórica, porque el nivel cambia de un año a otro.
  - No trasladar el crecimiento del total a cada serie.
- **Abierto:**
  - Cómo predecir las series nuevas: las series a la venta crecen un 38,7 % de 2012 a 2015, y las que entran tarde no tienen un año completo de historia.
  - Si conviene la media móvil de 2×12 meses (E4) y si el fin de semana va aquí o en eventos.

### Agente de precios (RF-07)

- **Evidencia:**
  - El efecto no es atribuible (E1). La semana de una bajada da 1,079, con un IC 95 % de 0,976 a 1,212; la de una subida, 0,871. En los dos casos las ventas ya venían bajando desde la semana −4.
  - La correlación dentro de cada serie es casi nula (mediana de Spearman −0,009), y el 31,06 % de las series no cambia nunca de precio.
  - **A favor:** los días con ventas muy altas (outliers) son entre 1,84 y 2,32 veces más frecuentes en semanas con descuento ≥ 5 % que en el conjunto de días con venta, según se use k = 3 o k = 5. El IC 95 % queda por encima de 1 en todos los casos (T9; `comprobaciones/outliers_contexto_sensibilidad_k.csv`). Es una asociación, no un efecto causal.
- **Implicación:**
  - Es el agente con menos respaldo. Hay que medir en validación si mejora la predicción, y no darlo por hecho.
  - Usar la variación respecto a un precio de referencia calculado solo con el pasado; la mediana de todo train vale para el EDA, pero no para predecir (N4).
  - Incluir la tendencia reciente de ventas, para no atribuir al precio una caída anterior.
  - Definir qué predice en las series sin cambios de precio, donde no tiene información propia.
- **Abierto:**
  - El precio de M5 es una media semanal, que se supone conocida de antemano (N11). Una promoción de pocos días queda diluida, así que su efecto puede ser mayor de lo que se ve aquí.
  - La causa de la caída previa, el precio de referencia (N4) y repetir P3 con las 30.490 series.

### Agente de eventos (RF-08)

- **Evidencia:**
  - Frente a los días sin evento del mismo año (2012-2015), Cultural queda en 0,919-0,943 y National en 0,935-0,982. Los 2 días previos suben a 1,026-1,041.
  - El tipo National mezcla efectos opuestos: Labor Day 1,247, New Year 0,771 y Thanksgiving 0,567.
  - SNAP solo tiene efecto en FOODS, y depende del estado: CA ×1,062, TX ×1,129 y WI ×1,174 (E3).
  - Navidad está cerrada en la práctica en las 10 tiendas (C4).
- **Implicación:**
  - Debe predecir tanto subidas como bajadas. RF-08 se ha ajustado en ese sentido (N10).
  - Incluir los 2 días previos (N5) y el cruce de SNAP con estado y categoría.
  - Tratar Navidad aparte, como cierre y no como un evento más.
- **Abierto:**
  - Tipo de evento o festivo concreto: el tipo pierde información, pero en train hay solo 5 días de cada festivo National.
  - Qué hacer con Navidad en la tabla de entrenamiento (C4).

### Agente intermitente (RF-09)

- **Evidencia:**
  - El 91,02 % de las series tiene ADI ≥ 1,32: FOODS 87,31 %, HOUSEHOLD 92,24 % y HOBBIES 98,16 %. La mediana del ADI es 2,760, es decir, una venta cada 2,8 días.
  - El 59,79 % de los días a la venta no tiene ventas (D4).
  - No todos los ceros son falta de demanda: 2.762 series tienen una racha final compatible con una salida de venta (D7).
- **Implicación:**
  - La demanda intermitente es el caso general, no la excepción. Los otros tres agentes también tienen que funcionar con muchos ceros.
  - Su aportación tiene que ser distinta, por ejemplo separar la probabilidad de vender de la cantidad vendida.
  - Excluir los días anteriores al primer precio y probar la marca de D7 como variable.
- **Abierto:**
  - La función de pérdida y la métrica: las ventas son muy asimétricas (D4) y, con tantos ceros, predecir siempre 0 puede parecer un buen resultado.
  - Las 10 series sin ventas en train, el umbral de D7 y si la estacionalidad infla el ADI de algunas series.

### Agente coordinador (RF-10)

- **Evidencia:**
  - Los efectos dependen del contexto: SNAP solo importa en FOODS y los eventos tienen signos distintos.
  - La clase de demanda discrimina poco, porque el 72,75 % de las series es intermitente.
- **Implicación:**
  - Contexto propuesto: ADI y CV² continuos además de la clase (C1), categoría y estado, SNAP, día de la semana, evento y variación de precio.
  - Se entrena solo con validación, que son 84 días (N1). El límite no es el número de filas, unos 2,5 millones (30.490 series × 84 días), sino lo que cubren: una sola época del año, del 1 de febrero al 24 de abril de 2016, y 8 días de evento (3 Cultural, 3 Religious, 1 National y 1 Sporting; `data/interim/calendar.parquet`). Todas las series comparten esos días, así que más filas no aportan más eventos.
  - Por eso los pesos por evento y por época del año serán poco fiables: conviene un modelo sencillo y revisar cuántos días distintos, y no solo cuántas filas, hay detrás de cada peso (RF-24).
- **Abierto:**
  - Si el evento entra como tipo o como festivo concreto.
  - Si ADI, CV² y los días desde la última venta se calculan en el origen de cada predicción o con todo train (C3).
  - Qué hacer con las caídas sin evento en la evaluación (D8).

---

## Principales problemas de calidad

### Problema 1: ceros que no son demanda
- **Qué:**
  - Días anteriores al primer precio: 1.246.170 filas excluidas en la muestra, con 0 unidades vendidas (`metadatos_eda.json`; D2).
  - 24 tienda-días cerrados, todos en Navidad (`ceros_tiendas_cerradas.csv`; C2).
  - 2.762 series con una racha final sin ventas compatible con una salida de venta (`salida_venta_resumen.csv`; D7).
- **Impacto:** inflan el ADI y el número de ceros que los agentes deben aprender.
- **Acción:**
  - Los días antes del primer precio y los de tienda cerrada se excluyen del ADI y del CV² (N3, C2).
  - La posible salida de venta **solo se marca** (D7).
- **Responsable:** analista (CU-01).

### Problema 2: series sin historial en train
- **Qué:** 8 series sin ningún precio en train y 2 a la venta sin ninguna venta. En las 10, ADI y CV² están indefinidos y se clasifican como intermitentes con aviso (`clasificacion_series_train.parquet`; C1).
- **Impacto:** no tienen contexto para el coordinador.
- **Acción:** el tratamiento queda para el modelado (C1).
- **Responsable:** analista (Sprint 2).

### Problema 3: nulos estructurales de eventos
- **Qué:** `event_name_1` y `event_type_1` tienen un 92,02 % de nulos, y `event_name_2` y `event_type_2` un 99,78 % (`skill_perfilado/calendar_train_null_profiler.csv`). Superan el umbral FAIL del 30 % de la skill.
- **Impacto:** ninguno. Un nulo significa que ese día no hay evento.
- **Acción:** riesgo aceptado; no se imputan (D1).
- **Responsable:** analista.

### Problema 4: semana de precios a caballo del corte
- **Qué:** la semana 11601 va del 30-01 al 05-02-2016, y su precio es la media de los 7 días, así que incluye cinco de validación (N7).
- **Impacto:** mínimo en el EDA, porque solo afecta a los dos últimos días de train. En el modelado pasa lo mismo con todas las semanas: el precio de un día incluye días posteriores (RNF-12).
- **Acción:** se supone que los precios se planifican y se conocen de antemano, como en el concurso M5 (N11). La unión con las ventas verifica que no hay días > d_1829 (N7; `test_division.py`).
- **Responsable:** analista.

---

## Lo que está bien

- 0 claves duplicadas tienda-producto-semana en sell_prices completo, que tiene 6.841.121 filas (`sell_prices_estructura.csv`).
- Calendario de train continuo: 1.829 fechas distintas, del 2011-01-29 al 2016-01-31 (`skill_perfilado/calendar_train_data_overview.txt`, `calendar_perfil_train.csv`).
- Sin nulos en sell_prices_train (`skill_perfilado/sell_prices_train_null_profiler.csv`).
- La muestra es representativa: 60,08 % de días sin venta frente a 59,79 % en el total, y 1,394 frente a 1,432 ventas por serie-día (`muestra_vs_total.csv`; D4).
- Picos de memoria de 883 MB en `preparar_eda` y de 791 MB en `intermitencia_global`, frente al límite de 5 GB (T2; `metadatos_eda.json`).

---

## Salvedades

- **E1, precio:** el efecto no es atribuible en el EDA. Las cifras de P3 son asociaciones, no efectos causales.
- **E4, estacionalidad anual:** la normalización por año sube enero y baja diciembre en los departamentos con tendencia dentro del año (FOODS_3: diciembre 0,897). Queda por valorar una media móvil centrada de 2×12 meses.
- **D7, posible salida de venta:** es solo una marca. La clasificación vigente no cambia. Además, M5 no distingue la retirada del producto de la falta de stock.
- **Muestra:** P2, P3, P4 y los outliers se calculan con la muestra de 3.059 series (D4). P1 y D7 usan las 30.490.
- **E5 (E2/P4), ponderación de la estacionalidad:** adoptado el índice normalizado por serie. Frente a la ponderación por volumen, la estacionalidad mensual cambia hasta 0,138 por departamento (HOBBIES_2, febrero) y 0,021 en el total (`comprobaciones/p4_indice_normalizado.csv`). Para planificar unidades totales haría falta la versión por volumen.
- **C4, Navidad:** está cerrada en la práctica en las 10 tiendas los 5 años: 24 tienda-días a cero y 26 con 1 a 11 unidades (`comprobaciones/tiendas_cerradas_lista.csv`, `caidas_parciales.csv`). C2 solo excluye los 24 primeros.

## Decisiones pendientes

- **C3:** fuga suave dentro de train si ADI, CV² y L se calculan con todo train y se usan como contexto. Hay que elegir entre (a) calcularlos en el origen de cada predicción y (b) aceptarlos como propiedad casi estática de la serie. Se decide en el Sprint 2 (CU-01).
- **T8:** la tabla larga ocupa 22,114 bytes por fila, lo que supone 916,7 MB para las 30.490 series y 43.466.893 filas (`memoria_tabla_larga.csv`). La columna `date` ocupa 8 bytes y se puede derivar de `dia_num`. Falta decidir si se quita en la tabla procesada de CU-01.
- **C4:** se propone mantener C2 para la clasificación (afecta a 5 de 1.829 días por serie). En el Sprint 2 hay que decidir si Navidad se mantiene en la tabla de entrenamiento con una marca o se excluye.
- **D8:** hay 11 caídas parciales de tienda sin evento (entre ellas, WI_1 del 19 al 25-10-2012) y 44 departamento-días a cero con la tienda abierta fuera de Navidad, 31 de ellos de HOBBIES_2 (`comprobaciones/caidas_parciales.csv`, `departamentos_a_cero.csv`). Solo están anotados. Falta decidir si se marcan como anomalías para la evaluación.

---

## Siguiente paso

- [x] Los datos están listos para el análisis. Siguiente paso, confirmado el 2026-12-12: Sprint 2, con la tabla procesada de CU-01 y las variables de los agentes.
- [ ] Hace falta corregir datos antes de continuar: no.
- [ ] Hace falta investigar más: C3 y T8 antes de fijar el esquema de CU-01.
