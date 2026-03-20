# Proyecto Premier League - Machine Learning I

Este proyecto tiene como objetivo aplicar técnicas de **Regresión Lineal y Logística** utilizando datos en tiempo real de la Premier League 2025-26, siguiendo las directrices del curso ML1-2026I.

## 📋 Resumen de Actividades Realizadas

### 1. Análisis de Documentación
Se procesaron y analizaron los dos documentos base del proyecto:
- **`guia-api-premier-league.pdf`**: Guía técnica de la API REST. Se identificaron los endpoints clave (`/players`, `/matches`, `/events`, `/standings`) y el sistema de coordenadas (0-100) para eventos espaciales.
- **`taller2-regresion-pl.pdf`**: Hoja de ruta para el desarrollo de los modelos. Define los objetivos de predecir goles (lineal) y resultados del partido (logística).

### 2. Configuración del Entorno Técnico
- **Entorno Virtual**: Se utiliza el entorno `.venv` detectado en el proyecto.
- **Dependencias Instaladas**:
  - `pypdf`: Para la extracción automatizada de texto desde los PDFs de guía.
  - `requests`: Para el consumo de la API REST.
  - `pandas` y `numpy`: Para la manipulación de datos y creación de DataFrames.
  - `matplotlib`: Para visualizaciones (Shot Maps, análisis de residuos).

### 3. Herramientas Desarrolladas
Se crearon scripts de utilidad en la carpeta `scripts/`:
- **`read_pdf.py`**: Automatiza la lectura de documentos PDF para facilitar la extracción de instrucciones y parámetros técnicos sin depender de visores externos.
- **`test_api.py`**: Script de validación de conectividad. Confirma que la API está `healthy` y permite visualizar muestras de datos (standings y partidos) sin necesidad de almacenamiento local.

### 4. Conexión a la API
Se estableció una conexión exitosa con la API base: `https://premier.72-60-245-2.sslip.io`. 
- **Estado actual**: 291 partidos y 822 jugadores disponibles.
- **Política de datos**: Siguiendo las instrucciones del usuario, **no se mantienen copias locales** de los datos masivos; la información se consume "on-the-fly" para garantizar que siempre se trabaje con la versión más reciente.

## 🛠️ Próximos Pasos
1. **Fase 2 del Taller**: Implementación de la Regresión Lineal para predecir goles del equipo local (`fthg`).
2. **Análisis de Coeficientes**: Evaluación del impacto de variables como tiros al arco (`hst`) y corners (`hc`).
3. **Fase 3 del Taller**: Implementación del modelo de clasificación (Regresión Logística) comparando el rendimiento contra el baseline de Bet365.

---
*Documentación generada automáticamente el 16 de marzo de 2026.*
