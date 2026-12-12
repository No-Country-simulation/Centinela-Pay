# Documentación de Endpoints - Frontend Centinela Pay

## Resumen

El frontend de Centinela Pay requiere que el backend exponga los siguientes endpoints para funcionar. Estos endpoints permiten:

1. Obtener estadísticas del dashboard
2. Evaluar el riesgo de una transacción
3. Listar transacciones analizadas con filtros
4. Obtener detalles de una transacción específica
5. Actualizar el estado de una transacción

---

## 1. Dashboard - Obtener Estadísticas

### GET `/api/dashboard/stats`

**Descripción:** Obtiene las estadísticas generales para el dashboard.

**Parámetros de Query (opcional):**

- `date_from` (string, formato ISO 8601): Fecha inicial del período
- `date_to` (string, formato ISO 8601): Fecha final del período

**Respuesta (200 OK):**

```json
{
  "total_transactions": 150,
  "medium_risk_count": 25,
  "high_risk_count": 8,
  "low_risk_count": 117,
  "stats_by_date": {
    "2024-12-12": 42,
    "2024-12-11": 38,
    "2024-12-10": 70
  }
}
```

---

## 2. Análisis - Evaluar Transacción

### POST `/api/transactions/evaluate`

**Descripción:** Evalúa el riesgo de una nueva transacción basándose en los datos proporcionados.

**Body (application/json):**

```json
{
  "amount": 2500.0,
  "device_type": "Mobile",
  "address": "Calle Principal 123",
  "email_domain": "gmail.com",
  "card_hash": "abc123def456xxx",
  "transaction_dt": "2024-12-12T14:30:00Z"
}
```

**Respuesta (200 OK):**

```json
{
  "transaction_id": 125,
  "score": 65,
  "risk_level": "MEDIUM",
  "recommendation": "MANUAL_REVIEW",
  "rules_activated": [
    {
      "rule_code": "UNUSUAL_AMOUNT",
      "rule_name": "Importe inusual",
      "points": 30,
      "observed_value": 2500.0,
      "baseline_value": 800.0,
      "reason": "El importe es 3.2 desviaciones estándar por encima del promedio"
    },
    {
      "rule_code": "NEW_DEVICE",
      "rule_name": "Dispositivo nuevo",
      "points": 20,
      "observed_value": "Mobile",
      "baseline_value": "Desktop",
      "reason": "El dispositivo Mobile no aparece en el historial anterior"
    },
    {
      "rule_code": "NEW_EMAIL",
      "rule_name": "Email nuevo",
      "points": 10,
      "observed_value": "gmail.com",
      "baseline_value": "hotmail.com",
      "reason": "El dominio gmail.com no se había usado antes"
    }
  ],
  "created_at": "2024-12-12T14:30:00Z"
}
```

**Códigos de Respuesta:**

- `200 OK`: Evaluación completada exitosamente
- `400 Bad Request`: Datos incompletos o inválidos
- `500 Internal Server Error`: Error en el servidor

---

## 3. Casos - Listar Transacciones

### GET `/api/transactions`

**Descripción:** Obtiene un listado paginado de transacciones analizadas.

**Parámetros de Query:**

- `page` (integer, default: 1): Número de página
- `limit` (integer, default: 10): Cantidad de registros por página
- `status` (string, opcional): Filtrar por estado (`approved`, `review`, `blocked`, o `all`)
- `sort_by` (string, default: `date`): Campo para ordenar (`date`, `score`, `amount`)
- `sort_order` (string, default: `desc`): Orden (`asc`, `desc`)

**Ejemplo de Request:**

```
GET /api/transactions?page=1&limit=10&status=review&sort_by=score&sort_order=desc
```

**Respuesta (200 OK):**

```json
{
  "transactions": [
    {
      "id": 3,
      "amount": 5000.0,
      "score": 85,
      "status": "blocked",
      "risk_level": "HIGH",
      "device": "Desktop",
      "date": "2024-12-12T14:30:00Z",
      "address": "Calle Principal 123",
      "email_domain": "gmail.com"
    },
    {
      "id": 2,
      "amount": 2500.0,
      "score": 65,
      "status": "review",
      "risk_level": "MEDIUM",
      "device": "Mobile",
      "date": "2024-12-12T12:00:00Z",
      "address": "Calle Secundaria 456",
      "email_domain": "hotmail.com"
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 10,
    "total_records": 150,
    "total_pages": 15
  }
}
```

---

## 4. Detalle - Obtener Transacción Específica

### GET `/api/transactions/{id}`

**Descripción:** Obtiene los detalles completos de una transacción específica incluyendo todas las reglas que se activaron.

**Parámetros de Path:**

- `id` (integer): ID de la transacción

**Ejemplo de Request:**

```
GET /api/transactions/125
```

**Respuesta (200 OK):**

```json
{
  "id": 125,
  "amount": 2500.0,
  "score": 65,
  "status": "review",
  "risk_level": "MEDIUM",
  "recommendation": "MANUAL_REVIEW",
  "device": "Mobile",
  "address": "Calle Principal 123",
  "email_domain": "gmail.com",
  "card_hash": "abc123def456xxx",
  "created_at": "2024-12-12T14:30:00Z",
  "last_updated": "2024-12-12T14:35:00Z",
  "rules_activated": [
    {
      "rule_code": "UNUSUAL_AMOUNT",
      "rule_name": "Importe inusual",
      "points": 30,
      "observed_value": 2500.0,
      "baseline_value": 800.0,
      "reason": "El importe es 3.2 desviaciones estándar por encima del promedio"
    },
    {
      "rule_code": "NEW_DEVICE",
      "rule_name": "Dispositivo nuevo",
      "points": 20,
      "observed_value": "Mobile",
      "baseline_value": "Desktop",
      "reason": "El dispositivo Mobile no aparece en el historial anterior"
    },
    {
      "rule_code": "NEW_EMAIL",
      "rule_name": "Email nuevo",
      "points": 10,
      "observed_value": "gmail.com",
      "baseline_value": "hotmail.com",
      "reason": "El dominio gmail.com no se había usado antes"
    }
  ]
}
```

**Códigos de Respuesta:**

- `200 OK`: Transacción encontrada
- `404 Not Found`: La transacción no existe

---

## 5. Actualizar Estado de Transacción

### PATCH `/api/transactions/{id}/status`

**Descripción:** Actualiza el estado de una transacción después de revisión manual.

**Parámetros de Path:**

- `id` (integer): ID de la transacción

**Body (application/json):**

```json
{
  "status": "approved",
  "notes": "Verificado manualmente - cliente conocido"
}
```

**Respuesta (200 OK):**

```json
{
  "id": 125,
  "status": "approved",
  "last_updated": "2024-12-12T15:00:00Z",
  "message": "Estado actualizado exitosamente"
}
```

**Valores válidos para `status`:**

- `approved`: Transacción aprobada
- `review`: Transacción en revisión
- `blocked`: Transacción bloqueada

**Códigos de Respuesta:**

- `200 OK`: Estado actualizado exitosamente
- `400 Bad Request`: Status inválido
- `404 Not Found`: La transacción no existe
- `409 Conflict`: No se puede cambiar el estado (razón en mensaje)

---

## Notas Importantes

### Autenticación

Por ahora no hay autenticación. Se recomienda agregarlo en futuras versiones.

### Validación de Datos

El backend debe validar:

- El `amount` debe ser un número positivo
- El `device_type` debe estar en la lista: Desktop, Mobile, Tablet
- El `email_domain` debe ser un dominio válido (formato básico)
- El `card_hash` debe tener al menos 8 caracteres

### Paginación

La paginación por defecto es 10 registros por página. El máximo debe ser 100.

### Rate Limiting

Se recomienda limitar a 100 evaluaciones por minuto por IP.

### Códigos de Error

Todos los errores deben seguir este formato:

```json
{
  "error": "Error code",
  "message": "Descripción del error",
  "timestamp": "2024-12-12T15:00:00Z"
}
```

---

## Integración con el Frontend

El frontend utilizará **axios** para hacer las llamadas HTTP. Las llamadas se harán a:

```javascript
const API_BASE_URL =
  process.env.REACT_APP_API_URL || "http://localhost:5000/api";
```

Ejemplo de llamada:

```javascript
import axios from "axios";

const evaluateTransaction = async (data) => {
  const response = await axios.post("/api/transactions/evaluate", data);
  return response.data;
};
```

---

## Prioridad de Implementación

1. **Fase 1 (MVP):** GET `/api/transactions/evaluate`, GET `/api/dashboard/stats`
2. **Fase 2:** GET `/api/transactions`, GET `/api/transactions/{id}`
3. **Fase 3:** PATCH `/api/transactions/{id}/status`

---

**Documento generado para:** Centinela Pay
**Versión:** 0.1.0
**Fecha:** 2024-12-12
