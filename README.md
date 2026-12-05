# Diagnóstico inteligente de fallas informáticas

Aplicación académica basada en una red bayesiana discreta para estimar causas probables a partir de síntomas observables.

## Contenido

- `app.py`: interfaz web y API JSON.
- `knowledge.py`: causas, síntomas, relaciones iniciales y recomendaciones.
- `model.py`: entrenamiento por frecuencias e inferencia bayesiana.
- `train_model.py`: generación del dataset sintético de 500 registros y modelo JSON.
- `evaluate.py`: evaluación de 30 escenarios y generación de métricas/matriz de confusión.
- `additional_checks.py`: verificación de las 833 combinaciones de uno a tres síntomas.
- `test_prototipo.py`: siete pruebas unitarias del modelo.
- `test_http.py`: seis verificaciones HTTP.
- `data/`: dataset, matriz inicial y modelo entrenado.
- `outputs/`: métricas, escenarios, matriz de confusión, verificaciones HTTP, pruebas adicionales y figuras.

## Requisitos

Python 3.10 o posterior. La aplicación utiliza la biblioteca estándar de Python; no necesita instalar paquetes externos.

## Ejecución local

Desde la carpeta del proyecto:

```bash
python app.py
```

Abre `http://127.0.0.1:7860`.

El puerto se toma de la variable de entorno `PORT` cuando el servicio de alojamiento la proporciona.

## API

Solicitud:

```http
POST /api/diagnostico
Content-Type: application/json

{"sintomas": ["S2", "S3", "S11"]}
```

La respuesta incluye las tres causas con mayor probabilidad relativa y las recomendaciones de cada una.

## Pruebas

```bash
python -m unittest -v test_prototipo.py
python -m unittest -v test_http.py
python additional_checks.py
```

- Pruebas unitarias del modelo: 7.
- Verificaciones HTTP: 6.
- Combinaciones adicionales: 833 (17 de un síntoma, 136 de dos y 680 de tres).

Para regenerar el dataset, el modelo y las métricas:

```bash
python train_model.py
python evaluate.py
```

Los tiempos de inferencia varían según el equipo y el entorno de ejecución.

## Despliegue en Render

El archivo `render.yaml` configura el servicio web:

- Runtime: Python.
- Build command: `python -m compileall .`
- Start command: `python app.py`
- Health check: `/health`.

Pasos:
1. Crea un repositorio en GitHub y sube el contenido de esta carpeta, manteniendo la estructura de archivos.
2. En Render, selecciona **New + Blueprint** y conecta el repositorio.
3. Render leerá `render.yaml` y creará el servicio.
4. Espera a que el despliegue termine y abre la URL HTTPS asignada.
5. Comprueba que la página principal cargue y que `/health` responda `{"status":"ok","model_loaded":true}`.
6. Prueba una consulta desde la interfaz y otra mediante `POST /api/diagnostico`.

La publicación en GitHub y Render requiere iniciar sesión y autorizar las cuentas del equipo. Este paquete no contiene una URL pública inventada: el enlace real se incorpora al informe después de completar y verificar el despliegue.

## Interpretación y limitaciones

La clase C representa una única causa principal entre diez causas modeladas. Los síntomas seleccionados se consideran presentes; los no seleccionados se tratan como no observados. Las probabilidades son relativas al universo de causas incluidas y no equivalen a prevalencias reales.

Los 500 registros fueron generados de manera sintética a partir de parámetros hipotéticos. Los 30 escenarios de evaluación son académicos y están relacionados conceptualmente con la base de conocimiento. Los resultados comprueban consistencia interna y funcionamiento del prototipo, no exactitud en equipos reales ni sustitución de un diagnóstico técnico.

Ante olor a quemado, chispas, batería hinchada o sobrecalentamiento severo, se debe suspender el uso del equipo y acudir a soporte técnico.
