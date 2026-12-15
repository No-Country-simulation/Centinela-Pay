# MATRIZ RECTORA DE TRABAJO: CENTINELA PAY (V1.0)
**Proyecto:** Sistema de Detección de Fraude Transaccional con Explicabilidad (Sector Fintech)  
**Equipo:** S12-26 Equipo 7 | **Repositorio:** `No-Country-simulation/Centinela-Pay`  
**Vigencia:** Semanas 1 a 5 (Consolidación de Semana 1 como Línea Base)  
**Elaborado por:** Enrique (Project Manager) | **Fecha:** 14 de Diciembre de 2026  

---

## ÍNDICE
* [I. Gobernanza Técnica y Reglas del Repositorio](#i-gobernanza-técnica-y-reglas-del-repositorio)
* [II. Estructura de Células y Responsabilidades](#ii-estructura-de-células-y-responsabilidades)
* [III. Semana 1: Línea Base y Arquitectura Inicial](#iii-semana-1-consolidada-línea-base-y-arquitectura-inicial)
* [IV. Semana 2: Consolidación, Contratos y Modelo ML Base](#iv-semana-2-actual-consolidación-contratos-y-modelo-ml-base)
* [V. Semana 3: Motor Híbrido, Explicabilidad SHAP y Conexión Real](#v-semana-3-motor-híbrido-explicabilidad-shap-y-conexión-real)
* [VI. Semana 4: Blindaje QA, Pruebas de Estrés y Pulido UX](#vi-semana-4-blindaje-qa-pruebas-de-estrés-y-pulido-ux)
* [VII. Semana 5: Estabilización Final, Producción (main) y Demo Pitch 80/20](#vii-semana-5-estabilización-final-producción-main-y-demo-pitch-8020)

---

## I. Gobernanza Técnica y Reglas del Repositorio

### Flujo de Ramas (Git Flow Único)
* **`main`:** Rama de producción/entrega oficial (protegida, solo recibe merges desde `develop` en hitos aprobados).
* **`develop`:** **Única rama de integración** (protegida, exige Pull Request + 1 aprobación). Prohibido crear `develop2` o ramas de integración paralelas.
* **Ramas de trabajo:** `feature/<rol>-<modulo>` nacidas exclusivamente desde `develop` (ej. `feature/de-modelo-ml`, `feature/cy-api-hibrida`, `feature/fe-dashboard`).

### Convención de Commits
* Prefijos obligatorios: `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`.

### Arquitectura Híbrida Obligatoria (Para superar el MVP)
* **Capa 1 (Heurística & Perfilamiento):** Base de datos PostgreSQL de 10 tablas + reglas de historial sin *Data Leakage* + 5 reglas explicables.
* **Capa 2 (Machine Learning & SHAP):** Modelo supervisado (`LightGBM` / `XGBoost` / `Random Forest`) entrenado sobre **IEEE-CIS Fraud Detection** con manejo de desbalance (`Class Weights` / `SMOTE`), objetivo **`Recall > 70%`**, y valores **SHAP** para explicabilidad.
* **Capa 3 (API & Contratos):** FastAPI exponiendo exactamente los 5 endpoints de `docs/ENDPOINTS_BACKEND.md`, blindados bajo `docs/SEGURIDAD_CODIGO.md` (HMAC-SHA256, JWT/RBAC, Pydantic estricto, sin secretos en código).

---

## II. Estructura de Células y Responsabilidades

| Célula | Integrantes Activos | Responsabilidad Principal | Respaldo / Dinámica |
| :--- | :--- | :--- | :--- |
| **PM & Documentación** | **Enrique** y **Lisane** | Gobernanza Git, Matriz Rectora, auditoría de PRs, Documentación Ejecutiva y Pitch 80/20. | Seguimiento a miembros en reserva (Ignacio, Iván, Aristide). |
| **Datos & ML (DE)** | **Sebastián** | Pipeline ETL IEEE-CIS, PostgreSQL (`schema.sql`), Feature Engineering, Entrenamiento ML (`Recall > 70%`) y cálculo SHAP. | Entrega artefacto `.joblib` + motor de scoring a Backend. |
| **Backend & Sec (CY)** | **Ángel** | API REST FastAPI (`ENDPOINTS_BACKEND.md`), integración Motor Híbrido (ML + Reglas), seguridad HMAC/JWT/RBAC y logs auditables. | Apoyo en pruebas de integración y Docker. |
| **Frontend (FE)** | **Waner** | Dashboard analítico (Aprobadas / Revisión / Bloqueadas), panel de explicabilidad (Reglas + SHAP) y flujo de decisión del analista. | Inicia con datos *mock* del contrato JSON y conecta API en Semana 3. |

---

## III. SEMANA 1: Línea Base y Arquitectura Inicial
**Objetivo de Compuerta:** Establecer la estructura organizativa del equipo, diseñar el modelo relacional de datos, definir los contratos de interfaz (API) y fijar los estándares de ciberseguridad. *(Consolidado como punto de partida para la gobernanza en Semana 2).*

| Célula | Tareas Realizadas (Línea Base) | Artefacto Generado | Estado / Validación |
| :--- | :--- | :--- | :--- |
| **PM / CO** | • Reestructuración del equipo activo y onboarding de Project Management.<br>• Definición de visión general del producto en el repositorio inicial. | `README.md`<br>Estructura de equipo activo | Consolidado en `develop` como línea base de gobernanza. |
| **Datos & ML** | • Selección del dataset **IEEE-CIS Fraud Detection**.<br>• Diseño de esquema relacional normalizado (10 tablas) con prevención de *Data Leakage*.<br>• Codificación de script inicial de ingesta de transacciones. | `fraud_detection/db/schema.sql`<br>`fraud_detection/ingestion/load_transactions.py`<br>`PROPUESTA_DETECCION.pdf` | Integrado en `develop` como base de datos oficial del proyecto. |
| **Backend & Sec** | • Definición de estándares de ciberseguridad desde el diseño (HMAC, JWT, sanitización, prevención de fugas). | `SEGURIDAD_CODIGO.md` | Listo para versionarse en `docs/` y aplicarse en FastAPI. |
| **Frontend** | • Definición completa de los 5 endpoints REST, estructuras JSON y flujos de estados (`APPROVED`, `MANUAL_REVIEW`, `BLOCKED`). | `ENDPOINTS_BACKEND.md` | Contrato oficial congelado para integración Backend–Frontend. |

---

## IV. SEMANA 2: Consolidación, Contratos y Modelo ML Base
**Objetivo de Compuerta:** Repositorio blindado, contratos oficiales versionados, ETL operativo sobre IEEE-CIS y primer modelo ML entrenado superando `Recall > 70%`.

| Célula | Tareas y Límites Operativos (Reglas de Prompteo/Código) | Ruta Exacta del Entregable en `develop` | Criterio de Aceptación (Verificable) |
| :--- | :--- | :--- | :--- |
| **PM / CO** | • Subir contratos oficiales (`ENDPOINTS_BACKEND.md`, `SEGURIDAD_CODIGO.md`, `PROPUESTA_DETECCION.pdf`, `MATRIZ_RECTORA.md`).<br>• **Límite:** Todo cambio vía PR hacia `develop`. | `docs/MATRIZ_RECTORA.md`<br>`docs/ENDPOINTS_BACKEND.md`<br>`docs/SEGURIDAD_CODIGO.md` | Ruleset activo en GitHub y 100% de documentos base alojados en `docs/`. |
| **Datos & ML** | • Ejecutar ingesta limpia de IEEE-CIS (sin subir `.csv` al repo).<br>• Implementar Feature Engineering histórico (sin *Data Leakage*) y entrenar modelo base (XGBoost/LightGBM) con `class_weight`.<br>• **Límite:** Prohibido usar variables futuras o contaminar perfiles con fraudes confirmados. | `fraud_detection/features/build_features.py`<br>`fraud_detection/models/train_model.py`<br>`reports/metrics_v1.json` | PR aprobado en `develop`. Reporte JSON demuestra **`Recall > 0.70`** y `AUC-ROC > 0.80` en conjunto de validación temporal. |
| **Backend & Sec** | • Crear esqueleto FastAPI con Pydantic v2 respetando el esquema exacto de `ENDPOINTS_BACKEND.md`.<br>• Implementar middleware de seguridad (validación HMAC y manejo de errores sin *stack traces*).<br>• **Límite:** Cero credenciales hardcodeadas; usar `.env.example`. | `backend/app/main.py`<br>`backend/app/schemas/transaction.py`<br>`backend/app/core/security.py` | PR aprobado en `develop`. Endpoints `/health` y `/api/v1/transactions/evaluate` responden JSON válido (con mock interno mientras llega el modelo). |
| **Frontend** | • Construir estructura del Dashboard (KPIs de riesgo, tabla de transacciones en Revisión Manual y vista de detalle de alerta).<br>• **Límite:** Consumir estrictamente la estructura JSON de `ENDPOINTS_BACKEND.md`. | `frontend/src/...` *(o app Streamlit/React según stack elegido)* | PR aprobado en `develop`. Interfaz navegable renderizando los 3 estados (`APPROVED`, `MANUAL_REVIEW`, `BLOCKED`). |

---

## V. SEMANA 3: Motor Híbrido, Explicabilidad SHAP y Conexión Real
**Objetivo de Compuerta:** Unificación de ML + Reglas + SHAP dentro de FastAPI y conexión funcional con PostgreSQL y Frontend.

| Célula | Tareas y Límites Operativos | Ruta Exacta del Entregable en `develop` | Criterio de Aceptación (Verificable) |
| :--- | :--- | :--- | :--- |
| **Datos & ML** | • Exportar pipeline serializado (`.joblib`) y extractor de valores **SHAP** por transacción.<br>• Calibrar umbrales de decisión (`<40` Aprobada, `40-74` Revisión, `>=75` Bloqueada). | `fraud_detection/models/fraud_pipeline.joblib`<br>`fraud_detection/models/explainer.py` | Función `predict_with_explanation(tx)` devuelve probabilidad calibrada + top 3 factores SHAP en `< 150 ms`. |
| **Backend & Sec** | • Conectar FastAPI a PostgreSQL (`transactions`, `risk_assessments`, `risk_rule_hits`).<br>• Integrar `fraud_pipeline.joblib` + Motor de 5 Reglas + SHAP.<br>• Implementar endpoints de decisión del analista (`PATCH /decision`). | `backend/app/services/risk_engine.py`<br>`backend/app/api/v1/endpoints.py` | Flujo completo probado: POST transacción → guarda en BD → evalúa ML+Reglas → devuelve score y explicabilidad. |
| **Frontend** | • Reemplazar datos *mock* por llamadas reales a la API FastAPI.<br>• Visualizar barras de contribución de riesgo (Reglas activadas + factores SHAP) y botones de Aprobar/Bloquear. | `frontend/src/services/api.ts`<br>`frontend/src/components/AlertDetail.*` | Analista puede abrir una alerta en `MANUAL_REVIEW`, leer por qué fue marcada y cambiar su estado en BD. |
| **PM / CO** | • Auditar integración entre células y redactar borrador del Resumen Ejecutivo (1 página). | `docs/RESUMEN_EJECUTIVO.md` | Pruebas de integración cruzada exitosas antes del cierre de Semana 3. |

---

## VI. SEMANA 4: Blindaje QA, Pruebas de Estrés y Pulido UX
**Objetivo de Compuerta:** Sistema libre de fallos críticos, validado contra ataques básicos y listo para despliegue.

| Célula | Tareas y Límites Operativos | Ruta Exacta del Entregable en `develop` | Criterio de Aceptación (Verificable) |
| :--- | :--- | :--- | :--- |
| **Backend & Sec** | • Suite de pruebas automatizadas (`pytest`) cubriendo casos borde, payload malformado, firma HMAC inválida y simulación de lote.<br>• Dockerizar servicios (`Dockerfile` / `docker-compose.yml`). | `tests/test_api_security.py`<br>`tests/test_risk_engine.py`<br>`docker-compose.yml` | 100% de los tests pasan (`pytest` en verde) y el stack levanta con un solo comando. |
| **Datos & ML** | • Generar script de simulación de tráfico transaccional en tiempo real (batch de transacciones legítimas y fraudulentas de prueba). | `scripts/simulate_traffic.py` | Script inyecta transacciones al endpoint y alimenta el dashboard en vivo para el demo. |
| **Frontend** | • Añadir filtros por nivel de riesgo, búsqueda por ID de transacción y gráficas de distribución de fraude.<br>• Pulido visual responsivo. | `frontend/src/pages/Dashboard.*` | Cero errores en consola y tiempos de carga fluidos ante 500+ registros. |
| **PM / CO** | • Congelar alcance (*Feature Freeze* al cierre de Semana 4). Ninguna funcionalidad nueva entra en Semana 5 sin aislamiento por *Feature Flag*. | `docs/MATRIZ_RECTORA.md` *(Act. V2)* | Checklist de requisitos del *brief* de No Country al 100%. |

---

## VII. SEMANA 5: Estabilización Final, Producción (main) y Demo Pitch 80/20
**Período:** Del 04 al 07 de Enero de 2027  
**Objetivo de Compuerta:** Fusión limpia `develop` → `main`, despliegue funcional y presentación ejecutiva de alto impacto.

| Célula | Tareas y Límites Operativos | Ruta Exacta del Entregable | Criterio de Aceptación (Verificable) |
| :--- | :--- | :--- | :--- |
| **PM / CO** | • Ejecutar Merge final `develop` → `main` mediante PR auditado.<br>• Estructurar guion de Demo Pitch bajo **Regla 80/20** (80% impacto de negocio fintech y explicabilidad para el analista; 20% arquitectura híbrida ML+Sec). | `main` actualizado<br>`docs/PITCH_SCRIPT.md` | Ensayo cronometrado completado sin fallos técnicos. |
| **Todo el Equipo** | • **DE:** Muestra precisión/recall y cómo evitamos *Data Leakage*.<br>• **CY:** Muestra blindaje HMAC/JWT y auditoría.<br>• **FE:** Opera el dashboard en vivo resolviendo una alerta bloqueada. | Entorno de Demo en vivo | Presentación final exitosa ante No Country. |

