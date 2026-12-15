# MATRIZ RECTORA DE TRABAJO | V2.0

> **Proyecto:** Sistema de Detección de Fraude Transaccional - Ciberseguridad  
> **Equipo:** S12-26-equipo 7 - **Centinela Pay**  
> **Vigencia:** Semanas 1 a 5 (07 Diciembre 2026 - 07 Enero 2027)  
> **Elaborado por:** Célula Project Manager  
> **Fecha:** 15 de Diciembre de 2026  

---

## I. Gobernanza Técnica y Reglas del Repositorio

### Flujo de Ramas (Git Flow Único)
* **`main`:** Rama de producción/entrega oficial (protegida, solo recibe merges desde `develop` en hitos aprobados).
* **`develop`:** **Única rama de integración** (protegida, exige Pull Request + 1 aprobación). Prohibido crear `develop2` o ramas paralelas.
* **Ramas de trabajo:** `feature/<rol>-<modulo>` nacidas exclusivamente desde `develop` (ej. `feature/de-motor-reglas`, `feature/cy-api-rest`, `feature/fe-dashboard`).

### Convención de Commits
* Prefijos obligatorios: `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`.

---

## II. Arquitectura Oficial del Motor de Detección
El sistema evalúa cada transacción comparándola contra el comportamiento histórico aproximado de su medio de pago (`card1–card6`), generando un **Score de 0 a 100 puntos**, una decisión sugerida y una explicación clara sin cajas negras:

### II.1. Las 5 Reglas Explicables y Pesos Iniciales

| Código (`rule_code`) | Regla / Variable | Condición de Activación | Puntos |
| :--- | :--- | :--- | :---: |
| `UNUSUAL_AMOUNT` | **Importe inusual** | Compra supera significativamente el promedio habitual (ej. `> 3` desviaciones estándar con historial suficiente). | **+30** |
| `UNUSUAL_FREQUENCY` | **Frecuencia inusual** | Muchas más compras de lo normal en ventana de tiempo (ej. `> 3x` frecuencia habitual). | **+25** |
| `NEW_DEVICE` | **Dispositivo nuevo** | El dispositivo de la compra no aparece en el historial conocido del medio de pago. | **+20** |
| `UNUSUAL_ADDRESS` | **Dirección inusual** | La dirección de compra no coincide con las observadas anteriormente. | **+15** |
| `UNUSUAL_EMAIL` | **Correo inusual** | El dominio del correo no se había utilizado antes para ese medio de pago. | **+10** |
| — | **Tope Máximo** | La suma total nunca supera los 100 puntos. | **100** |

### II.2. Umbrales de Decisión Sugerida
* **0 – 29 puntos (Riesgo bajo):** `APPROVED` — Continuar normalmente.
* **30 – 69 puntos (Riesgo medio):** `MANUAL_REVIEW` — Enviar a revisión del analista.
* **70 – 100 puntos (Riesgo alto):** `BLOCKED` — Recomendar bloqueo según política de negocio.

### II.3. Reglas Estrictas de Confiabilidad del Historial (Anti Data-Leakage)
1. Toda compra se compara **únicamente con el historial pasado**; nunca con transacciones futuras.
2. Las compras marcadas como sospechosas o fraude (`isFraud = 1` o bloqueadas) **no contaminan** el perfil normal.
3. Medios de pago nuevos o con pocas operaciones se tratan como **historial insuficiente** (no penalizan automáticamente).
4. La falta de datos (valores nulos en dispositivo, dirección o correo) **no suma puntos por sí sola**.

---

## III. Estructura de Células y Responsabilidades

| Célula | Integrantes Activos | Responsabilidad Principal | Respaldo / Dinámica |
| :--- | :--- | :--- | :--- |
| **PM & Documentación** | **Enrique** y **Lisane** | Gobernanza Git, Matriz Rectora V2, auditoría de PRs, Documentación Ejecutiva y Pitch 80/20. | Seguimiento a miembros de soporte (Ignacio, Iván, Aristide). |
| **Datos & Motor** | **Sebastián** | Pipeline ETL IEEE-CIS, PostgreSQL (10 tablas), cálculo de perfiles históricos, Motor de 5 Reglas y evaluación de métricas (`Recall > 70%`). | Entrega datos procesados y motor de scoring a Backend. |
| **Backend & Seguridad** | **Ángel** | API REST FastAPI (`ENDPOINTS_BACKEND.md`), conexión a PostgreSQL, seguridad HMAC/JWT/RBAC, sanitización y logs auditables. | Apoyo en pruebas de integración y Docker. |
| **Frontend** | **Waner** | Dashboard analítico (`APPROVED` / `MANUAL_REVIEW` / `BLOCKED`), panel de explicación de reglas activadas y flujo de decisión del analista. | Inicia con datos *mock* del contrato JSON y conecta API en Semana 3. |

---

## IV. SEMANA 1 - Línea Base y Arquitectura Inicial
**Período:** Del 07 al 13 de Diciembre 2026  
**Objetivo Semanal (Compuerta 1):** Establecer estructura del equipo, modelo relacional de 10 tablas, contratos de API y estándares de ciberseguridad.

| Célula | Tareas Realizadas (Línea Base) | Artefacto Generado | Estado / Validación |
| :--- | :--- | :--- | :--- |
| **PM / CO** | • Reestructuración del equipo activo y onboarding de Project Management.<br>• Definición de visión general del producto en el repositorio inicial. | `README.md`<br>Estructura de equipo activo | Consolidado en `develop` como línea base de gobernanza. |
| **Datos & Motor** | • Selección del dataset **IEEE-CIS Fraud Detection**.<br>• Diseño de esquema relacional normalizado (10 tablas) y reglas anti *Data Leakage*.<br>• Codificación de script inicial de ingesta (`load_transactions.py`). | `fraud_detection/db/schema.sql`<br>`fraud_detection/ingestion/load_transactions.py`<br>`PROPUESTA_DETECCION.pdf` | Integrado en `develop` como base de datos oficial del proyecto. |
| **Backend & Seguridad** | • Definición de estándares de ciberseguridad desde el diseño (HMAC, JWT, sanitización, prevención de fugas). | `SEGURIDAD_CODIGO.md` | Listo para versionarse en `docs/` y aplicarse en FastAPI. |
| **Frontend** | • Definición completa de los 5 endpoints REST, estructuras JSON y flujos de estados (`APPROVED`, `MANUAL_REVIEW`, `BLOCKED`). | `ENDPOINTS_BACKEND.md` | Contrato oficial congelado para integración Backend–Frontend. |

---

## V. SEMANA 2 - Ingesta IEEE-CIS, Perfilamiento y Motor de 5 Reglas
**Período:** Del 14 al 20 de Diciembre 2026  
**Objetivo Semanal (Compuerta 2):** Contratos versionados en `docs/`, pipeline ETL operativo sobre IEEE-CIS, construcción de perfiles históricos y motor determinístico de 5 reglas funcionando.

| Célula | Tareas y Límites Operativos | Ruta Exacta del Entregable en `develop` | Criterio de Aceptación (Verificable) |
| :--- | :--- | :--- | :--- |
| **PM / CO** | • Subir contratos oficiales y Matriz Rectora V2.0 a `docs/` vía PR hacia `develop`. | `docs/MATRIZ_RECTORA.md`<br>`docs/ENDPOINTS_BACKEND.md`<br>`docs/SEGURIDAD_CODIGO.md` | Ruleset activo en GitHub y 100% de documentos base alojados en `docs/`. |
| **Datos & Motor** | • Ejecutar carga limpia de IEEE-CIS en PostgreSQL (`transactions`, `transaction_identity`, `payment_instruments`, `fraud_labels`).<br>• Implementar actualización segura de perfiles (`payment_instrument_profiles`) y cálculo de variables (`transaction_features`).<br>• Codificar motor determinístico de 5 reglas (`+30, +25, +20, +15, +10`).<br>• **Límite:** Respetar orden cronológico estricto (`TransactionDT`); valores nulos no suman puntos. | `fraud_detection/features/profile_builder.py`<br>`fraud_detection/rules/scoring_engine.py`<br>`fraud_detection/evaluation/metrics.py` | PR aprobado en `develop`. El motor procesa transacciones históricas, guarda resultados en `risk_assessments` y `risk_rule_hits`, y genera reporte inicial de `Recall`, `Precision` y `F1`. |
| **Backend & Seguridad** | • Crear esqueleto FastAPI con Pydantic v2 respetando el esquema exacto de `ENDPOINTS_BACKEND.md`.<br>• Implementar seguridad base (HMAC, JWT/RBAC, manejo seguro de errores sin *stack traces*).<br>• **Límite:** Cero credenciales hardcodeadas; usar `.env.example`. | `backend/app/main.py`<br>`backend/app/schemas/transaction.py`<br>`backend/app/core/security.py` | PR aprobado en `develop`. Endpoints `/health` y `/api/v1/transactions/evaluate` responden JSON válido (con mock interno mientras se conecta PostgreSQL). |
| **Frontend** | • Construir estructura del Dashboard (KPIs de riesgo, tabla de transacciones en `MANUAL_REVIEW` y detalle de reglas activadas).<br>• **Límite:** Consumir estrictamente la estructura JSON de `ENDPOINTS_BACKEND.md`. | `frontend/src/...` | PR aprobado en `develop`. Interfaz navegable renderizando los 3 niveles de riesgo (`0-29`, `30-69`, `70-100`). |

---

## VI. SEMANA 3 - Integración API FastAPI, PostgreSQL y Dashboard
**Período:** Del 21 al 27 de Diciembre 2026  
**Objetivo Semanal (Compuerta 3):** Conexión real punta a punta entre PostgreSQL, el Motor de 5 Reglas, la API FastAPI y el Dashboard del analista.

| Célula | Tareas y Límites Operativos | Ruta Exacta del Entregable en `develop` | Criterio de Aceptación (Verificable) |
| :--- | :--- | :--- | :--- |
| **Datos & Motor** | • Ajustar pesos y parámetros de las 5 reglas (`rule_catalog`) con base en los resultados del conjunto de entrenamiento.<br>• Optimizar consultas de historial en PostgreSQL para respuesta rápida. | `fraud_detection/rules/rule_catalog_seed.sql`<br>`reports/evaluation_v1.json` | Evaluación temporal demuestra mejora hacia la meta **`Recall > 70%`** controlando falsas alarmas. |
| **Backend & Sec** | • Conectar FastAPI a las 10 tablas de PostgreSQL.<br>• Integrar el motor de scoring de Sebastián dentro del endpoint de evaluación.<br>• Implementar endpoints de decisión del analista (`PATCH /decision` para aprobar/bloquear manualmente). | `backend/app/services/risk_engine.py`<br>`backend/app/api/v1/endpoints.py` | Flujo completo probado: POST compra → consulta perfil en BD → evalúa 5 reglas → guarda alerta → devuelve JSON con razones explicables. |
| **Frontend** | • Reemplazar datos *mock* por llamadas reales a la API FastAPI.<br>• Mostrar desglose claro de puntos por regla (ej. `+30 Importe inusual`, `+20 Dispositivo nuevo`) y botones de acción del analista. | `frontend/src/services/api.ts`<br>`frontend/src/components/AlertDetail.*` | Analista puede revisar una compra en `MANUAL_REVIEW`, ver qué reglas sumaron puntos y registrar su decisión en BD. |
| **PM / CO** | • Auditar integración entre células y redactar borrador del Resumen Ejecutivo (1 página). | `docs/RESUMEN_EJECUTIVO.md` | Pruebas de integración cruzada exitosas antes del cierre de Semana 3. |

---

## VII. SEMANA 4 - Calibración de Umbrales (Recall > 70%), QA y Docker
**Período:** Del 28 de Diciembre 2026 al 03 de Enero 2027  
**Objetivo Semanal (Compuerta 4):** Sistema calibrado con métricas validadas, blindado contra fallos y empaquetado para despliegue.

| Célula | Tareas y Límites Operativos | Ruta Exacta del Entregable en `develop` | Criterio de Aceptación (Verificable) |
| :--- | :--- | :--- | :--- |
| **Backend & Sec** | • Suite de pruebas automatizadas (`pytest`) cubriendo casos borde, datos nulos, payload malformado y firma HMAC inválida.<br>• Dockerizar servicios (`Dockerfile` / `docker-compose.yml`). | `tests/test_api_security.py`<br>`tests/test_rules_engine.py`<br>`docker-compose.yml` | 100% de los tests pasan (`pytest` en verde) y el entorno completo levanta con un solo comando. |
| **Datos & Motor** | • Crear script de simulación de flujo transaccional (inyecta compras normales y sospechosas de IEEE-CIS en orden temporal para demo en vivo). | `scripts/simulate_traffic.py` | Script alimenta la API y actualiza el dashboard en tiempo real sin errores. |
| **Frontend** | • Añadir filtros por nivel de riesgo (`APPROVED`, `MANUAL_REVIEW`, `BLOCKED`), búsqueda por ID y métricas visuales de precisión/alertas.<br>• Pulido visual responsivo. | `frontend/src/pages/Dashboard.*` | Cero errores en consola y navegación fluida con cientos de transacciones cargadas. |
| **PM / CO** | • Congelar alcance (*Feature Freeze* al cierre de Semana 4). Ninguna funcionalidad nueva entra en Semana 5 sin aislamiento por *Feature Flag*. | `docs/MATRIZ_RECTORA.md` *(Act. V2.1)* | Checklist de entregables al 100%. |

---

## VIII. SEMANA 5 - Estabilización Final, Producción y Demo Pitch
**Período:** Del 04 al 07 de Enero 2027  
**Objetivo Semanal (Compuerta 5):** Fusión limpia `develop` → `main`, despliegue funcional y presentación ejecutiva de alto impacto.

| Célula | Tareas y Límites Operativos | Ruta Exacta del Entregable | Criterio de Aceptación (Verificable) |
| :--- | :--- | :--- | :--- |
| **PM / CO** | • Ejecutar Merge final `develop` → `main` mediante PR auditado.<br>• Estructurar guion de Demo Pitch bajo **Regla 80/20** (80% valor para el negocio fintech, transparencia y prevención de pérdidas; 20% arquitectura de datos y seguridad). | `main` actualizado<br>`docs/PITCH_SCRIPT.md` | Ensayo cronometrado completado sin fallos técnicos. |
| **Todo el Equipo** | • **DE:** Presenta el perfilamiento histórico sin *Data Leakage* y el cumplimiento de **`Recall > 70%`**. <br>• **CY:** Demuestra blindaje HMAC/JWT y trazabilidad en PostgreSQL.<br>• **FE:** Opera el dashboard en vivo resolviendo una alerta marcada como `MANUAL_REVIEW`. | Entorno de Demo en vivo | Presentación final exitosa ante No Country. |
