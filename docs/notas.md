# Notas de diseño y memoria (pendientes de resolver o justificar)

## Fuga de información
- Sellar datos, modelos y predicciones con la configuración de la división temporal y comprobar que coincide al predecir y evaluar (RNF-12, RNF-06).
- Las predicciones de los agentes sobre validación deben generarse sin ver las ventas del propio periodo de validación, para reproducir la situación de test. 
- El conjunto de test se usa una sola vez (RNF-01). Durante el desarrollo, iterar con validación y no mirar test.

## Diseño de agentes y coordinador
- El contexto del coordinador se apoya en variables generales (existencia y tipo de evento, día de la semana, SNAP, variación de precio, tipo de demanda) y no en el nombre concreto del evento.
- Entrenar un agente suelto deja al coordinador desfasado, porque sus pesos se aprendieron con la versión anterior de ese agente.
- Un sistema entrenado con agentes incompletos sirve para probar, no para evaluar.

## Datos y división
- Valores exactos de la división (fechas de corte, número de ventanas de validación): a la configuración y a la memoria. Con 3 ventanas de 28 días hay 8 series sin historial en entrenamiento y los cuatro tipos de evento aparecen en validación.
- Los eventos concretos de test no aparecen en validación con ninguna cantidad razonable de ventanas. Los tipos de test (cultural y religioso) tienen solo 3 días cada uno en validación.
- Ninguna serie vende antes de su primer precio y no hay huecos de precio intermedios.

## Evaluación
- Test de 28 días en un único periodo (abril-mayo de 2016) con solo 4 días de evento: las conclusiones por contexto, y sobre el agente de eventos, tienen baja confianza estadística.
- Imparcialidad de la comparación: decidir y documentar si el baseline usa o no el conjunto de validación.
- WRMSSE: la historia se cuenta desde el primer precio. El WRMSSE por segmento es una adaptación y no equivale al global.
- RMSE y MAE están dominados por las series de más volumen. Con demanda intermitente, predecir 0 minimiza el MAE.
- Stock de seguridad (CU-13): se calcula con el RMSE de cada serie en test, no con validación, para que ambos modelos se comparen con los mismos datos. Es retrospectivo, se ejecuta tras la evaluación final, y supone errores normales e independientes, lo que no se cumple con demanda intermitente.

## Decisiones aplazadas
- RF-20 (predictores simples de referencia): sin caso de uso por ahora. Si se implementa, será un caso de predicción similar a CU-06 que CU-10 incluya en la comparación.
- RF-17 (interfaz): sin caso de uso, porque es un canal de acceso y no una tarea. Los casos de uso asumen consola.
- Límite de filas de consola y carpeta `/output/consultas/`: parámetros comunes a CU-07 y CU-08, configurables.
- Ajuste de hiperparámetros de los agentes: solo con entrenamiento (validación cruzada temporal dentro de entrenamiento), reservando validación para el coordinador.
- RMSE y MAE por segmento siguen dependiendo de la escala: dentro de cada segmento mandan las series de más volumen.


## Dudas a raíz del sprint 1
- ¿Hay productos que se venden estacionalmente y se cargan la clasificación por intermitencia? ¿Y si calcularamos la clasificación con días previos? Imagina por ejemplo que los bikinis solo se venden en verano y en invierno no hay stock.
- ¿Por qué snap va con eventos y no con precios? Se supone que las promociones las lleva el agente de precios. ¿Se ha mirado la relación entre bajada de precios y snap?
- Tema de la media móvil en estacionalidad. Para qué sirve y si debemos implementarla.
- ¿Porque el problema 2 dice algo del sprint 2?
- En p2_eventos.png uso media de la serie en ese dia de la semana pero realmente no haces caso a años diferentes o cosas asi. ¿No queda sesgado el resultado?
- ¿Las subidas de precio pueden ser despues de unas fiestas o dias de tienda cerrada y por eso caen las ventas la semana de antes de subir el precio y luego vuelve a subir? Mirame en que fechas son las subidas de precio. Tal vez conviene quitar todos los dias de tienda cerrada, que creo que solo se han detectado en Navidad
- ¿Puede haber días que cierren por ejemplo todos los comercios menos los de comida? ¿Cuando abre o cierra walmart? 
- Comprobar (id, dia_num) aparezca una sola vez en la muestra larga. Eso cerraría los puntos 6, 14 y 15 del checklist.
- Comprobar nulos y duplicados de ficha C
- ¿Las filas de dias de tienda cerrada se excluyen solo de ADI? Deberíamos tenerla en cuenta para medias y demás.
- Es una distribución con muchos ceros. Por eso no se resume con media y desviación típica globales (T11). ¿Para estas cosas queremos la media móvil?
- Tal vez esta bien mirar que pasa los fines de semana que hay descuentos
- De donde salen las tres de más de references/eda_checklist.md
- Mirar que falta de la checklist, proponerme cambios.
- ¿Puedo ver que días son los que no están abiertas? ¿Los productos que suponemos como fuera de stock que hacesmos con ellos y que no?
- Con D7 realmente que cambia. ¿Solo estoy marcando los datos o estoy haciendoa algo a la hora del calculo? Tal vez bajar algo el umbral no estaria mal y pillaria mas supuestas salidas de venta.
- Solucionar: Dónde sí puede notarse: en P2 (eventos), con Navidad. Navidad es un evento de tipo National, y esas filas de ceros entran en su promedio. Por eso el índice de los eventos National sale en 0,855 y sube a 0,953 al quitar Navidad. El registro además dice que, aunque la tienda esté abierta, el índice de Navidad es casi 0 en todas las tiendas. Es decir, Navidad actúa casi como un día de tienda cerrada en todas partes. Por eso conviene leer ese 0,855 como “efecto de Navidad”, no como “efecto de los eventos nacionales en general”. Para eso ya se da la cifra sin Navidad. Una decisión que sigue abierta. Para la tabla procesada de CU-01 hay que decidir si esas filas se mantienen (con una marca) o se excluyen del entrenamiento. Que yo sepa, el registro no lo recoge todavía. Es un buen candidato para el backlog del Sprint 2, junto con C3 y T8. Como ni validación ni test (abril-mayo) incluyen Navidad, el riesgo es sobre todo cómo se entrena, no cómo se evalúa.
- Dejar k = 5 como vigente y pedirle a Claude Code una ampliación de solo lectura: calcular el lift por contexto también con k = 3,5 y k = 3. Es la comprobación más útil para la memoria, porque demuestra que la conclusión no depende del umbral.
- Mirar p3 por tienda
- Pendiente opcional (P4, ponderación): P2 usa el índice normalizado por serie, de modo que todas las series pesan igual, mientras que P4 usa medias de ventas del grupo, de modo que las series de más volumen pesan más. Ninguna de las dos es incorrecta, porque responden a preguntas distintas, y por eso las cifras de P2 y P4 no son directamente comparables. Queda pendiente, como comprobación opcional de solo lectura, recalcular el perfil semanal y mensual de P4 con el índice normalizado de P2, a nivel total y por categoría. Los resultados irían a un fichero nuevo, sin tocar lo vigente. Si la diferencia máxima entre ambas formas es menor de 0,02 en el índice, se anota “sin diferencia relevante”. Si es mayor, se reportan las dos y se añade una línea al registro de supuestos.
- ¿Crees que el codigo es óptimo? ¿Hay cosas repetidas?
