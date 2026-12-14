# Sistema multiagente para la predicción de ventas

## Descripción

Trabajo Fin de Grado de Laura García Medina (Doble Grado en Ingeniería Informática y Matemáticas, Universidad de Málaga). El proyecto desarrolla un sistema multiagente para predecir la demanda diaria por producto y tienda con el dataset M5 de Walmart. Cuatro agentes especializados (temporal, precios, eventos y demanda intermitente) generan predicciones que un coordinador combina según el contexto de cada día. El sistema se compara con un modelo de referencia (baseline) basado en LightGBM.

## Estado

El Sprint 1 (carga de datos, división temporal y análisis exploratorio) está cerrado. El Sprint 2 está en preparación.

## Estructura del repositorio

- `config/config.toml`: rutas, fechas de corte de la división temporal y umbrales.
- `modules/datos/`: carga de los ficheros, división temporal y clasificación de las series.
- `modules/eda/`: scripts del análisis exploratorio.
- `tests/`: pruebas unitarias.
- `docs/`: requisitos, casos de uso, registro de supuestos, diagramas y documentos de cada sprint.
- `.claude/skills/` y `.claude/agents/`: skills y agentes utilizados con Claude Code.
- `data/` y `output/`: datos intermedios y resultados generados. No se incluyen en el repositorio.

## Instalación

Se requiere Python 3.13. Las dependencias se instalan con:

```
pip install -r requirements.txt
```

## Datos

Los datos proceden de la competición *M5 Forecasting - Accuracy* de Kaggle. Deben descargarse desde la página de la competición y colocarse en `data/raw/` los ficheros:

- `calendar.csv`
- `sell_prices.csv`
- `sales_train_evaluation.csv`

Conforme al requisito RNF-09, los datos originales no se incluyen en el repositorio.

## Ejecución

Todos los comandos se ejecutan desde la raíz del repositorio.

1. Preparación de los datos (genera los ficheros de `data/interim/`):

   ```
   python -m modules.eda.preparar_eda
   python -m modules.eda.intermitencia_global
   ```

2. Análisis exploratorio (escribe sus resultados en `output/eda/`; requiere el paso 1):

   ```
   python -m modules.eda.preguntas_eda
   python -m modules.eda.distribucion_adi
   python -m modules.eda.validar_muestra
   python -m modules.eda.sensibilidad_ceros
   python -m modules.eda.salida_venta
   python -m modules.eda.outliers_series
   python -m modules.eda.precio_eventos
   python -m modules.eda.comprobaciones_sprint1
   ```

3. Pruebas unitarias:

   ```
   python -m unittest discover tests
   ```

## Documentación

- [Requisitos](docs/requisitos.md)
- [Casos de uso](docs/casos_de_uso.md)
- [Registro de supuestos](docs/registro_supuestos.md)
- [Pendientes](docs/pendientes.md)
- [Documentos del Sprint 1](docs/sprint1/) (plan, informe del análisis exploratorio, resumen de hallazgos y retrospectiva)

## Uso de inteligencia artificial

El desarrollo se apoya en Claude Code con skills de análisis; las reglas de uso se recogen en [CLAUDE.md](CLAUDE.md).

Las skills de `.claude/skills/` y el agente de `.claude/agents/` proceden de los repositorios [nimrodfisher/data-analytics-skills](https://github.com/nimrodfisher/data-analytics-skills) y [mattpocock/skills](https://github.com/mattpocock/skills), ambos con licencia MIT, y se utilizan sin modificaciones.
