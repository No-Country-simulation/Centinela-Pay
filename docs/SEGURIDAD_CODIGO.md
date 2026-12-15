# Prácticas de Ciberseguridad desde el Código

> **Autoría técnica:** Ángel (`@Arcanalyra`) — Célula de Ciberseguridad y Backend  
> **Estandarización y formato documental:** Enrique (`@HenryH11`) — Project Manager
> **Proyecto:** Centinela Pay

---

## 1. Acceso a la base de datos (PostgreSQL)
* **Consultas parametrizadas siempre** (nunca concatenar *strings* con datos del CSV o de la API). Es la defensa principal contra inyección SQL.
* **Usuarios de BD con mínimo privilegio:** el proceso de carga puede escribir, el dashboard solo lee.
* **Gestión de secretos:** Credenciales en variables de entorno o gestor de secretos, nunca en el repositorio.
* **Transporte seguro:** Conexión con TLS.

## 2. Validación de entradas
* **Esquemas estrictos:** Validar tipos, rangos y longitudes de cada campo (importe no negativo, fechas coherentes, `card1–card6` con formato esperado).
* **Cuarentena:** Rechazar o poner en cuarentena filas malformadas en lugar de cargarlas.
* **Tipado:** Con `Pydantic` (Python) o equivalente, el esquema queda explícito.

## 3. Seguridad de los archivos cargados
* **Tratamiento de fuentes externas:** Los CSV de IEEE-CIS son datos externos; tratarlos como no confiables (límite de tamaño, codificación esperada, evitar *CSV injection* si luego se exportan a Excel: celdas que empiezan con `=`, `+`, `-`, `@`).
* **Integridad:** Verificar integridad del origen (hash del archivo descargado de Kaggle).

## 4. Protección de datos sensibles
* **Hashing robusto:** Aunque IEEE-CIS está anonimizado, el diseño debe asumir datos reales: la tabla `payment_instruments` ya usa `instrument_key_hash`, lo cual es buena práctica. Usar un hash con sal/pepper (**HMAC**) y no un hash simple, para evitar ataques por diccionario.
* **Minimización de datos:** Nunca guardar PAN completo ni CVV.
* **Ofuscación:** Enmascarar datos en logs y en el dashboard.
* **Cifrado:** Cifrado en reposo para la BD y los backups.

## 5. Dependencias y cadena de suministro
* **Versiones fijas:** Fijar versiones (`requirements.txt` con hashes o `poetry.lock`).
* **Auditoría de dependencias:** Escaneo automático con `pip-audit`, Dependabot o Snyk.
* **Análisis estático (SAST):** `Bandit` (Python), `Semgrep`.
* **Detección de secretos en commits:** `gitleaks` o `trufflehog`.

## 6. Dashboard y API (si los hay)
* **Control de acceso:** Autenticación y autorización por roles (`analista`, `administrador`).
* **Protección web:** Protección CSRF/XSS, cabeceras de seguridad, *rate limiting*.
* **Aislamiento de tablas críticas:** Nunca exponer la tabla `fraud_labels` ni `risk_rule_hits` sin control de acceso.

## 7. Registro y auditoría
* Logs estructurados sin datos sensibles.
* Registro de quién cambió reglas y cuándo.
* Alertas ante comportamientos anómalos del propio sistema.

## 8. Pruebas de seguridad
* Tests unitarios de casos límite y entradas hostiles.
* Pruebas de regresión cuando cambia el `rule_set_version`.

---

## Cómo interactúa con lo que propone el documento de detección

### Puntos donde ya encaja bien
* **Trazabilidad:** `risk_assessments`, `risk_rule_hits`, `pipeline_runs` y las versiones (`profile_version`, `rule_set_version`) ya dan auditoría. Es una base excelente para forensia.
* **Separación de `fraud_labels`:** Evita fuga de información y es un buen principio de aislamiento. Reforzarlo con permisos de BD, no solo con diseño.
* **Hash de la clave del instrumento:** Alineado con minimización de datos.
* **Reglas de historial confiable (no incorporar fraude al perfil, no usar datos futuros):** Son también defensa contra envenenamiento del perfil. Un atacante no puede "entrenar" al sistema con compras fraudulentas para que se vuelvan normales.
* **`rule_catalog` con `enabled` y `version`:** Permite desactivar reglas rápido ante abuso.
* **Sin ML:** Reduce la superficie de ataque (no hay evasión adversarial de modelos ni robo de modelo).

### Riesgos que el documento no cubre y conviene añadir
* **Quién puede editar `rule_catalog`:** Cambiar un umbral o puntos equivale a cambiar la política de seguridad. Necesita control de acceso, aprobación y registro de cambios.
* **Evasión conocida de las reglas:** Al ser reglas fijas y explicables, un atacante que las descubra puede mantenerse bajo los umbrales (ej. compras justo bajo 3 desviaciones, o mantener dispositivo y correo conocidos). Considerar no exponer las razones detalladas fuera del equipo interno.
* **Un score bajo no es garantía:** Reforzar que `APPROVED` no sustituye otros controles.
* **Perfil de *cold start*:** El "historial insuficiente" se trata como no fraude. Un atacante puede abusar de medios de pago nuevos; valorar una regla o política específica para ese caso.
* **Condiciones de carrera:** Si se procesan compras concurrentes del mismo instrumento, el perfil puede actualizarse mal. Usar transacciones y bloqueo adecuado.
* **Privacidad y cumplimiento:** Si se manejan datos reales, aplicar la **LFPDPPP** (México) y **PCI DSS** si hay datos de tarjeta.
* **Explicaciones como fuga de información:** El campo `reason` en `risk_rule_hits` podría revelar demasiado si se muestra a usuarios finales.
