# Sistema de Detección de Fraude Transaccional
## Ciberseguridad | Sector Fintech

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Machine Learning](https://img.shields.io/badge/Machine%20Learning-Fraud%20Detection-orange)
![Cybersecurity](https://img.shields.io/badge/Area-Cybersecurity-red)
![Status](https://img.shields.io/badge/Status-MVP%20en%20desarrollo-yellow)

---

## 1. Descripción del proyecto

El proyecto **Sistema de Detección de Fraude Transaccional** tiene como0 objetivo desarrollar una solución inteligente para identificar y clasificar transacciones financieras potencialmente fraudulentas en una fintech de pagos digitales que opera en América Latina.

Con el crecimiento del volumen de transacciones entre usuarios, comercios y billeteras digitales, también aumenta el riesgo de fraude. La revisión manual de todas las operaciones se vuelve cada vez menos eficiente, generando desafíos operativos y de seguridad.

La solución propuesta utiliza técnicas de Machine Learning para analizar patrones transaccionales, identificar comportamientos sospechosos y apoyar la toma de decisiones del equipo de prevención de fraudes.

El sistema deberá clasificar las transacciones en tres categorías:

- **Aprobada:** transacción considerada de bajo riesgo.
- **Revisión manual:** transacción que requiere análisis adicional.
- **Bloqueada:** transacción identificada con alto riesgo de fraude.

Además, cada alerta deberá presentar una explicación comprensible sobre los principales factores que llevaron a la clasificación.

## 2. Estructura del Proyecto

```
centinela-pay/
├── frontend/                    # Frontend React (UI de análisis)
│   ├── src/
│   │   ├── components/         # Componentes reutilizables
│   │   ├── pages/             # Páginas principales
│   │   ├── App.jsx            # Rutas
│   │   └── index.css          # Estilos Tailwind
│   ├── package.json
│   ├── tailwind.config.js
│   └── README.md              # Instrucciones del frontend
│
├── API_ENDPOINTS.md            # Especificación de endpoints (para backend)
├── FRONTEND.md                 # Documentación del frontend
├── RESUMEN_ESTRUCTURA.md       # Resumen técnico
└── README.md                   # Este archivo
```

### Carpetas principales:

- **`frontend/`** - Aplicación React con:
  - Dashboard con estadísticas
  - Análisis de nuevas transacciones
  - Listado y detalle de casos
  - Interfaz con Tailwind CSS

- **`API_ENDPOINTS.md`** - Especificación completa de los endpoints que el backend debe exponer

### Para ejecutar el frontend:

```bash
cd frontend
npm install
npm start
```

## 2. Integrantes del equipo

| Integrante | Usuario / contacto | Acceso solicitado |
|---|---|---|
| Angel De La Rosa | [@Arcanalyra](https://github.com/Arcanalyra) | Admin |
| Ivan Joel Rovner | rovnerivan@gmail.com | Admin |
| Sebastián Campo | [@scamposul](https://github.com/scamposul) | Admin |
| Waner Acosta | Wanersalvadora@gmail.com | Admin |
| Lisane Lucia Zanatta | [@laisallz](https://github.com/laisallz) | Admin |


**Permisos solicitados:** se solicita el nivel de acceso **Admin** para los cinco integrantes del equipo.

> Importante: esta lista documenta la solicitud de permisos. El nivel Admin debe ser concedido por una persona propietaria o administradora de la organización o del repositorio, mediante la configuración de acceso de GitHub. La inclusión de un integrante en este README no concede permisos automáticamente.

## 3. Contexto y problema

La empresa fintech procesa un volumen creciente de pagos digitales. Este escenario genera dos desafíos principales:

### 3.1. Desbalance de clases

Las transacciones fraudulentas representan una proporción muy pequeña del total de operaciones, pudiendo ser inferiores al 1%.

Por este motivo, un modelo con alta exactitud (*accuracy*) puede no ser eficiente para detectar fraudes.

### 3.2. Explicabilidad

El equipo de cumplimiento y prevención de fraudes necesita comprender por qué una transacción fue identificada como sospechosa.

No basta con señalar una operación como fraudulenta: el sistema debe presentar los factores que contribuyeron a esa decisión.

## 4. Objetivos del proyecto

### Objetivo general

Desarrollar un MVP de detección de fraude transaccional basado en Machine Learning, capaz de identificar operaciones sospechosas, evaluar su nivel de riesgo y explicar los principales factores asociados a cada alerta.

### Objetivos específicos

- Procesar y preparar un conjunto de datos financieros.
- Realizar ingeniería de características (*Feature Engineering*).
- Entrenar y evaluar modelos de Machine Learning.
- Tratar el desbalance entre transacciones legítimas y fraudulentas.
- Medir el rendimiento mediante Precision, Recall y AUC-ROC.
- Crear un mecanismo de clasificación de riesgo.
- Implementar explicabilidad de las predicciones.
- Desarrollar un dashboard para visualizar los resultados.
- Facilitar la interpretación de las alertas por analistas no técnicos.

## 5. Fuentes de datos

Para el desarrollo y entrenamiento del modelo, se propone utilizar conjuntos de datos públicos de transacciones financieras.

Fuentes recomendadas:

- **PaySim:** conjunto de datos sintéticos de operaciones financieras.
- **IEEE-CIS Fraud Detection:** conjunto de datos utilizado en investigaciones y competiciones de detección de fraude.

Los datos deberán ser utilizados con fines académicos y de desarrollo del MVP, respetando las condiciones de uso de sus respectivas fuentes.

## 6. Arquitectura de la solución

La arquitectura propuesta contempla el flujo completo desde la entrada de los datos hasta la visualización y explicación de las alertas.

```mermaid
flowchart TD
    A["Dataset financiero<br/>PaySim / IEEE-CIS"] --> B["Ingestión de datos<br/>Python / Pandas"]
    B --> C["Preprocesamiento<br/>Limpieza y validación"]
    C --> D["Feature Engineering<br/>Creación de variables"]
    D --> E["Tratamiento del desbalance<br/>Class Weights / SMOTE"]
    E --> F["Modelo de Machine Learning<br/>Random Forest / XGBoost"]
    F --> G["Evaluación<br/>Precision / Recall / AUC-ROC"]
    G --> H["Motor de decisión<br/>Clasificación de riesgo"]
    H --> I["Explicabilidad<br/>SHAP"]
    I --> J["Dashboard<br/>Streamlit"]
    J --> K["Analista de prevención<br/>de fraudes"]
```

### 6.1. Componentes de la arquitectura

| Componente | Función |
|---|---|
| Ingestión de datos | Recibir y cargar los datos transaccionales. |
| Preprocesamiento | Limpiar, transformar y validar los datos. |
| Feature Engineering | Crear variables
