# Retrospectiva — Sprint 1

**Proyecto:** TFG — Sistema multiagente para la predicción de ventas (M5)
**Sprint:** 1 — Carga, división temporal y EDA
**Fecha:** 2026-12-12
**Formato:** retrospectiva individual
**Plan de referencia:** [plan_sprint1.md](plan_sprint1.md) · **Decisiones:** [registro_supuestos.md](../registro_supuestos.md) · **Resultados:** [findings_summary_sprint1.md](findings_summary_sprint1.md)

> **Sobre las horas:** son aproximadas y se estimaron a posteriori, el 2026-12-12. No se registraron durante el sprint, así que las desviaciones son orientativas.

---

## Resumen

**Valoración:** el sprint cumplió su objetivo: P1-P4 respondidas y conclusiones por agente escritas, con unas 15 h frente a las 16 h previstas, ampliaciones incluidas. A esas 15 h hay que sumar lo dedicado el 12-12 a completar las tareas 9 y 10, que no se estimó (ver «Horas frente al plan»).

**Entregado:** carga con memoria controlada, división temporal sin fuga con tests y EDA que responde a las cuatro preguntas del plan (intermitencia, eventos y SNAP, precio, estacionalidad).

**Completado al final, el 2026-12-12:**
- Tendencia anual agregada y por categoría (tarea 9); hasta entonces solo estaba por departamento.
- Conclusiones por agente (tarea 10).

**Fechas:** plan del 2026-11-18, trabajo previsto hecho el 18 y el 19-11, y ampliaciones el 20-11 y el 12-12. Entre el 20-11 y el 12-12 no se trabajó, por exámenes. La pausa no estaba prevista, pero el sprint tampoco tenía fecha de cierre.

---

## Horas frente al plan

| Bloque | Estimado | Real (aprox.) | Diferencia |
|---|---|---|---|
| A. Carga y división (tareas 1-2) | 3,5 h | 1 h | −2,5 h |
| B. EDA de los tres ficheros (tareas 3-5) | 3,5 h | 4,5 h | +1 h |
| C. Las cuatro preguntas (tareas 6-9) | 6,5 h | 6 h | −0,5 h |
| D. Cierre: registro y resumen (tarea 10) | 0,5 h | 0,5 h | 0 |
| **Trabajo previsto** | **14 h** | **12 h** | **−2 h** |
| E. Comprobaciones, documentos y refactor (20-11) | — | 2 h | +2 h |
| F. P2 por año y P4 normalizado (12-12) | — | 1 h | +1 h |
| **Total** | **16 h** (con 2 h de margen) | **15 h** | **−1 h** |

- **El total cuadra por compensación, no por precisión.** La carga costó menos de un tercio de lo previsto, y eso cubrió el EDA y las ampliaciones.
- **El ahorro en lo previsto es menor de lo que parece:** las tareas 9 y 10 se completaron el 2026-12-12, después de estimar estas horas, y ese tiempo no está incluido.
- **Las ampliaciones fueron 3 h, el 20 % del total.**

---

## Qué funcionó

1. **Documentar cada decisión.** Tras tres semanas de pausa bastó media hora para volver a estar al día.
2. **Aislar el test desde la carga.** El EDA solo lee los días de train, y unos tests comprueban que no se cuele ningún día posterior.
3. **Copiar y comparar antes de cambiar.** Permitió refactorizar sin alterar ninguna salida y saber qué cambiaba exactamente al modificar P4.
4. **Fijar la regla antes de mirar el resultado.** En precio llevó a concluir «efecto no atribuible» en lugar de forzar una interpretación.
5. **Tests y copias antes de cada cambio.** Permitieron comprobar que el refactor y los cambios de criterio (C2, E5) no alteraban las salidas de forma inesperada: lo que cambiaba se podía localizar y explicar fichero a fichero.
6. **El proceso detectó y corrigió errores propios antes de cerrar el sprint.** La explicación de National por años se revisó al calcularlo frente a los días sin evento de cada año, y se corrigió en el registro dejando la nota original como histórico.

## Qué no funcionó

| Problema | Causa de fondo | Categoría |
|---|---|---|
| Dos tareas incompletas pasaron por cerradas hasta el 12-12 | El plan no se actualizó desde el 18-11: las tareas seguían en «Pendiente» y el cierre se dio por bueno sin contrastarlo con él | Planificación |
| El sprint creció sin revisar el plazo, aunque el plan lo exigía | Las revisiones y comprobaciones adicionales que planteé durante el análisis se atendieron según surgían, sin separar las necesarias de las que podían esperar | Alcance |
| La nota «National sin efecto consistente» tenía mal la explicación y se corrigió el 12-12 | Se compararon años con un índice que arrastra el nivel general de cada año, sin mirar antes los días sin evento | Técnica |
| Hubo que regenerar las salidas de cuatro scripts al excluir los días de tienda cerrada (C2) | La definición de «día válido» se cambió cuando ya había resultados que dependían de ella. El cambio quedó documentado, con copia de las salidas anteriores y comparación fichero a fichero | Calidad de datos |
| El refactor y las comprobaciones del 20-11 estuvieron sin commit hasta el 12-12 | No había un criterio de cuándo hacer commit, y llegó la pausa | Técnica |

## Sorpresas

1. **Navidad está cerrada en la práctica en las 10 tiendas los 5 años,** aunque solo 24 de los 50 tienda-días suman 0 ventas (C4).
2. **Las ventas bajan desde cuatro semanas antes de un cambio de precio,** y las fiestas no lo explican. La causa sigue sin conocerse (E1).
3. **El tipo National mezcla festivos con efectos opuestos:** Labor Day sube y Thanksgiving baja.

---

## Reflexión de la autora

- **Lo más difícil** fue entender los datos: ver la cantidad de ventas anómalas y pensar por qué salía cada cosa así.
- **Las revisiones y comprobaciones adicionales que planteé durante el análisis** ayudaron a asentar el sprint, pero lo alargaron bastante.
- **Al retomar el trabajo** costó ubicarse, pero en media hora estaba otra vez al día gracias a los documentos del sprint.

---

## Aprendizajes

| Aprendizaje | Dónde se aplica | Estado |
|---|---|---|
| En este proyecto, entender los datos cuesta más que cargarlos: hay que estimar al alza la exploración y a la baja la carga | Plan del Sprint 2 | Abierto |
| Antes de comparar años, medir el nivel de los días sin evento de cada año | `p2_eventos_por_anio.csv`, columna `ratio_sin_evento` | Aplicado |
| Cerrar qué días son válidos (alta, cierres, huecos) antes de calcular métricas que dependan de ellos | Diseño de la tabla de CU-01 | Abierto |

## Acciones

Responsable: la autora.

| Acción | Cuándo | Cómo se sabe que está hecha |
|---|---|---|
| ~~Escribir las conclusiones por agente~~ **Cumplida (2026-12-12)** | Antes de planificar el Sprint 2 | Sección en `findings_summary_sprint1.md` con los cuatro agentes y el coordinador |
| ~~Completar la tendencia anual (total y categorías) o descartarla por escrito~~ **Cumplida (2026-12-12)** | Antes de planificar el Sprint 2 | Salida nueva, o nota en el plan: `p4_nivel_por_anio_categoria.csv` |
| ~~Hacer commit del trabajo posterior al 19-11~~ **Cumplida (2026-12-12):** commits `aff8515` y `4acaef1`; el cierre del sprint lleva la etiqueta `sprint1` (en `1d8d45c`) | Al revisar estos documentos | `git status` limpio |
| Anotar las horas al terminar cada sesión, en [horas.md](../horas.md) | Desde la primera sesión del Sprint 2 | Columna de horas reales rellena en el plan |
| Actualizar el estado de las tareas al acabar cada sesión y contrastarlo antes de cerrar | Desde la primera sesión del Sprint 2 | Ninguna tarea hecha sigue en «Pendiente» |
| Clasificar cada cuestión nueva: bloquea el sprint o va a `../pendientes.md` | Durante el Sprint 2 | Las ampliaciones aparecen en el plan con sus horas |

**Próxima revisión:** al cerrar el Sprint 2, para comprobar si estas acciones se cumplieron.
