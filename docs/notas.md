# Notas de diseño y memoria (pendientes de resolver o justificar)

## Fuga de información
- Sellar datos, modelos y predicciones con la configuración de la división temporal y comprobar que coincide al predecir y evaluar (RNF-12, RNF-06).
- Las predicciones de los agentes sobre validación se generan desde el origen de cada ventana (fin_train, fin_train + 28 y fin_train + 56) sin ver las ventas posteriores a ese origen, para reproducir la situación de test (origen en fin_validacion). Las ventas de validación anteriores al origen pueden usarse como entrada, pero nunca para entrenar los agentes ni para analizar (registro, N13).
- El conjunto de test se usa una sola vez (RNF-01). Durante el desarrollo, iterar con validación y no mirar test.

## Diseño de agentes y coordinador
- El contexto del coordinador se apoya en variables generales (existencia de evento y efecto histórico de cada evento, día de la semana, SNAP, variación de precio, tipo de demanda). El tipo de evento se usa solo para informar, porque National y Cultural mezclan eventos de signo opuesto (registro, C10).
- Entrenar un agente suelto deja al coordinador desfasado, porque sus pesos se aprendieron con la versión anterior de ese agente.
- Un sistema entrenado con agentes incompletos sirve para probar, no para evaluar.

## Datos y división
- Valores exactos de la división (fechas de corte, número de ventanas de validación): a la configuración y a la memoria. Con 3 ventanas de 28 días hay 8 series sin historial en entrenamiento y los cuatro tipos de evento aparecen en validación.
- Los eventos concretos de test no aparecen en validación con ninguna cantidad razonable de ventanas. Los tipos de test (cultural y religioso) tienen solo 3 días cada uno en validación.
- Ninguna serie vende antes de su primer precio y no hay huecos de precio intermedios. Se refiere a huecos de precio, no de ventas: sí hay rachas largas sin ventas con el producto a la venta (ver «Huecos intermedios largos» en el backlog del Sprint 2 de [pendientes.md](pendientes.md)).

## Evaluación
- Test de 28 días en un único periodo (abril-mayo de 2016) con solo 4 días de evento: las conclusiones por contexto, y sobre el agente de eventos, tienen baja confianza estadística.
- Imparcialidad de la comparación: el baseline predice el test con la misma información que el sistema multiagente, desde el mismo origen y con las ventas de validación como entrada (registro, N14). Falta decidir y documentar si se entrena también con validación.
- WRMSSE: la historia se cuenta desde el primer precio. El WRMSSE por segmento es una adaptación y no equivale al global.
- RMSE y MAE están dominados por las series de más volumen. Con demanda intermitente, predecir 0 minimiza el MAE.
- Stock de seguridad (CU-13): se calcula con el RMSE de cada serie en test, no con validación, para que ambos modelos se comparen con los mismos datos. Es retrospectivo, se ejecuta tras la evaluación final, y supone errores normales e independientes, lo que no se cumple con demanda intermitente.

## Decisiones aplazadas
- RF-20 (predictores simples de referencia): sin caso de uso por ahora. Si se implementa, será un caso de predicción similar a CU-06 que CU-10 incluya en la comparación.
- RF-17 (interfaz): sin caso de uso, porque es un canal de acceso y no una tarea. Los casos de uso asumen consola.
- Límite de filas de consola y carpeta `/output/consultas/`: parámetros comunes a CU-07 y CU-08, configurables.
- Ajuste de hiperparámetros de los agentes: solo con entrenamiento (validación cruzada temporal dentro de entrenamiento), reservando validación para el coordinador.
- RMSE y MAE por segmento siguen dependiendo de la escala: dentro de cada segmento mandan las series de más volumen.
