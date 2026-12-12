# Endpoints para el Backend - Centinela Pay

Hola Sebastián,

Acá están los endpoints que el frontend necesita. Es importante que sigan exactamente estos formatos en requests y responses para que todo conecte sin problemas.

---

## 1. Evaluar una Transacción

**Endpoint:** `POST /api/transactions/evaluate`

Este es el principal. El usuario ingresa datos de una transacción y el sistema debe devolver un score de riesgo entre 0 y 100 con la explicación de por qué se le asignó ese score.

**Request:**
```json
{
  "amount": 2500.00,
  "device_type": "Mobile",
  "address": "Calle Principal 123",
  "email_domain": "gmail.com",
  "card_hash": "abc123def456xxx",
  "transaction_dt": "2024-12-12T14:30:00Z"
}
```

**Response (200 OK):**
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
      "observed_value": 2500.00,
      "baseline_value": 800.00,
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

**Notas:**
- El `score` debe estar entre 0 y 100
- `risk_level` puede ser: `LOW` (0-29), `MEDIUM` (30-69), `HIGH` (70-100)
- `recommendation` siempre debe ser: `APPROVED`, `MANUAL_REVIEW` o `BLOCKED`
- Las reglas que se devuelven son las que sumaron puntos
- El `card_hash` es un identificador aproximado del medio de pago (puede ser el hash de los últimos 4 dígitos)

---

## 2. Dashboard - Obtener Estadísticas

**Endpoint:** `GET /api/dashboard/stats`

El dashboard necesita saber cuántas transacciones hay en total, cuántas tienen riesgo medio y cuántas tienen riesgo alto.

**Query parameters (opcional):**
- `date_from=2024-12-01`
- `date_to=2024-12-31`

**Response (200 OK):**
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

**Notas:**
- Si no se envían fechas, devolver las estadísticas de todos los tiempos
- Los conteos deben sumar al `total_transactions`
- `stats_by_date` es opcional pero útil para gráficos

---

## 3. Listar Transacciones

**Endpoint:** `GET /api/transactions`

Devuelve un listado paginable de todas las transacciones analizadas. El frontend lo usa para mostrar el histórico.

**Query parameters:**
- `page=1` (default: 1)
- `limit=10` (default: 10, máximo: 100)
- `status=review` (opcional: `approved`, `review`, `blocked`, o `all`)
- `sort_by=date` (opcional: `date`, `score`, `amount`)
- `sort_order=desc` (default: `desc`, puede ser `asc`)

**Ejemplo completo:**
```
GET /api/transactions?page=1&limit=10&status=review&sort_by=score&sort_order=desc
```

**Response (200 OK):**
```json
{
  "transactions": [
    {
      "id": 3,
      "amount": 5000.00,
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
      "amount": 2500.00,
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

**Notas:**
- Si no se especifica `status`, devolver todas
- La paginación es importante porque puede haber cientos de transacciones
- El `date` debe ser en formato ISO 8601

---

## 4. Obtener Detalle de Transacción

**Endpoint:** `GET /api/transactions/{id}`

Cuando el usuario hace click en una transacción, necesita toda la información detallada incluyendo todas las reglas que se activaron.

**Request:**
```
GET /api/transactions/125
```

**Response (200 OK):**
```json
{
  "id": 125,
  "amount": 2500.00,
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
      "observed_value": 2500.00,
      "baseline_value": 800.00,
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

**Error responses:**
- `404 Not Found`: La transacción no existe

**Notas:**
- Devolver exactamente los mismos datos que en evaluate, pero con más detalles
- El `last_updated` es cuando se cambió el estado por última vez

---

## 5. Actualizar Estado de Transacción

**Endpoint:** `PATCH /api/transactions/{id}/status`

Después de revisar una transacción, el analista puede aprobarla, enviarla de vuelta a revisión, o bloquearla.

**Request:**
```json
{
  "status": "approved",
  "notes": "Verificado manualmente - cliente conocido"
}
```

**Response (200 OK):**
```json
{
  "id": 125,
  "status": "approved",
  "last_updated": "2024-12-12T15:00:00Z",
  "message": "Estado actualizado exitosamente"
}
```

**Valores válidos para `status`:**
- `approved` - Transacción aprobada
- `review` - Enviar a revisión de nuevo
- `blocked` - Bloquear la transacción

**Error responses:**
- `400 Bad Request`: Status inválido
- `404 Not Found`: La transacción no existe
- `409 Conflict`: No se puede cambiar el estado (por ejemplo, si ya fue procesada)

---

## Validaciones del Backend

Cuando recibas datos, valida:

1. **amount:** Debe ser un número positivo
   ```
   amount > 0
   ```

2. **device_type:** Solo acepta estos valores:
   ```
   Desktop, Mobile, Tablet
   ```

3. **email_domain:** Debe ser un dominio válido
   ```
   gmail.com, hotmail.com, etc.
   ```

4. **card_hash:** Mínimo 8 caracteres
   ```
   length >= 8
   ```

5. **status:** Solo estos valores:
   ```
   approved, review, blocked
   ```

---

## Manejo de Errores

Todos los errores deben seguir este formato:

```json
{
  "error": "INVALID_AMOUNT",
  "message": "El importe debe ser un número positivo",
  "timestamp": "2024-12-12T15:00:00Z"
}
```

**Códigos de error comunes:**
- `INVALID_AMOUNT` - El importe no es válido
- `INVALID_DEVICE` - Dispositivo no reconocido
- `MISSING_REQUIRED_FIELD` - Falta un campo obligatorio
- `TRANSACTION_NOT_FOUND` - ID de transacción no existe
- `INVALID_STATUS` - Status no válido

---

## Prioridad de Implementación

**Fase 1 (MVP mínimo):**
1. POST `/api/transactions/evaluate`
2. GET `/api/dashboard/stats`

**Fase 2 (Funcionalidad completa):**
3. GET `/api/transactions`
4. GET `/api/transactions/{id}`

**Fase 3 (Acciones):**
5. PATCH `/api/transactions/{id}/status`

---

## Notas Generales

- No hay autenticación de momento (lo agregamos después)
- Los timestamps deben ser en formato ISO 8601 (`YYYY-MM-DDTHH:mm:ssZ`)
- El score siempre debe estar entre 0 y 100 (máximo 100)
- Cuando una transacción no tiene historial, tratar como historial insuficiente (no es fraude automáticamente)

---

**Cualquier duda con los endpoints, pregunta. Esto es importante que conecte bien con el frontend.**

Gracias,
Waner
