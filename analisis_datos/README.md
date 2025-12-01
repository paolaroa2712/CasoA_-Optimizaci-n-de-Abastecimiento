# Análisis de Datos

Proyecto de análisis de datos siguiendo las mejores prácticas.

## Estructura del Proyecto

```
analisis_datos/
│
├── data/                    # Datos crudos y procesados
│   ├── raw/                 # Datos sin procesar (inmutables)
│   └── processed/           # Datos limpios y transformados
│
├── notebooks/               # Jupyter notebooks para análisis exploratorio
│
├── src/                     # Código fuente
│   ├── data/                # Scripts para procesamiento de datos
│   ├── features/            # Scripts para crear características
│   └── visualization/       # Scripts para crear visualizaciones
│
└── tests/                   # Tests unitarios
```

## Configuración del Entorno

1. Crear un entorno virtual:
```bash
python -m venv venv
venv\Scripts\activate
```

2. Instalar dependencias:
```bash
pip install -r requirements.txt
```

## Uso

1. Colocar los datos en `data/raw/`
2. Ejecutar los notebooks en `notebooks/` para análisis exploratorio
3. Usar los scripts en `src/` para procesamiento y análisis

## Desarrollo

- Formatear código: `black .`
- Verificar estilo: `flake8`
- Ejecutar tests: `pytest`
