# Centinela Pay - Frontend

Sistema de detección de fraude en transacciones en línea. Este repositorio contiene el frontend de la aplicación, construido con React y Tailwind CSS.

## 🎯 Objetivo

Centinela Pay es un sistema que analiza transacciones en línea para detectar patrones de fraude. El frontend permite a los revisores:
- Ver un dashboard con estadísticas de riesgo
- Analizar nuevas transacciones manualmente
- Revisar un histórico de casos
- Tomar decisiones sobre cada transacción

## 📋 Requisitos

- Node.js 16+
- npm o yarn

## 🚀 Instalación

1. Clona el repositorio:
```bash
git clone <repo-url>
cd centinela-pay
```

2. Instala las dependencias:
```bash
npm install
```

3. Crea un archivo `.env` en la raíz del proyecto:
```bash
REACT_APP_API_URL=http://localhost:5000/api
```

## ▶️ Ejecutar el Proyecto

Inicia el servidor de desarrollo:
```bash
npm start
```

La aplicación se abrirá en `http://localhost:3000`

## 📁 Estructura del Proyecto

```
centinela-pay/
├── public/
├── src/
│   ├── components/        # Componentes reutilizables
│   │   ├── Layout.jsx     # Navegación y estructura general
│   │   ├── StatCard.jsx   # Tarjeta de estadísticas
│   │   ├── TransactionTable.jsx  # Tabla de transacciones
│   │   └── RiskResult.jsx # Resultado del análisis de riesgo
│   ├── pages/            # Páginas principales
│   │   ├── Dashboard.jsx  # Pantalla principal con estadísticas
│   │   ├── Analizar.jsx   # Análisis de nueva transacción
│   │   ├── Casos.jsx      # Listado de transacciones
│   │   └── DetalleCaso.jsx # Detalle de una transacción
│   ├── App.jsx           # Configuración de rutas
│   ├── main.jsx          # Punto de entrada
│   └── index.css         # Estilos globales
├── package.json
├── tailwind.config.js
├── postcss.config.js
└── API_ENDPOINTS.md      # Documentación de endpoints del backend
```

## 📄 Archivos Principales

### `App.jsx`
Define todas las rutas de la aplicación:
- `/` - Dashboard (estadísticas)
- `/analizar` - Análisis de nueva transacción
- `/casos` - Listado de casos
- `/casos/:id` - Detalle de un caso

### `components/Layout.jsx`
Componente contenedor con:
- Barra de navegación superior
- Footer
- Outlet para páginas

### `pages/Dashboard.jsx`
Pantalla principal con:
- Tarjetas de estadísticas (total, riesgo medio, riesgo alto)
- Tabla de las últimas transacciones
- Botón para acceder al análisis

### `pages/Analizar.jsx`
Formulario para evaluar una nueva transacción:
- Inputs: importe, dispositivo, dirección, email, hash de tarjeta
- Botón para enviar al backend
- Muestra resultado con score y reglas activadas

### `pages/Casos.jsx`
Listado paginado y filtrable de transacciones:
- Filtrar por estado (aprobado, revisión, bloqueado)
- Paginación
- Tabla con datos básicos
- Link a detalle de cada caso

### `pages/DetalleCaso.jsx`
Vista detallada de una transacción:
- Resumen con score y datos principales
- Tabla de reglas activadas con explicación
- Panel lateral con estado y acciones
- Botones para aprobar, revisar o bloquear

## 🎨 Estilos

La aplicación usa **Tailwind CSS** para estilos. Los colores principales son:
- Azul (`blue-600`) - Color primario
- Verde (`green-600`) - Riesgo bajo / Aprobado
- Amarillo (`yellow-600`) - Riesgo medio / Revisión
- Rojo (`red-600`) - Riesgo alto / Bloqueado

## 🔌 Integración con Backend

El frontend se comunica con el backend a través de endpoints REST. 

**Archivo de referencia:** `API_ENDPOINTS.md`

Endpoints necesarios (prioritario):
1. `POST /api/transactions/evaluate` - Evaluar una transacción
2. `GET /api/dashboard/stats` - Obtener estadísticas
3. `GET /api/transactions` - Listar transacciones
4. `GET /api/transactions/{id}` - Obtener detalle de transacción
5. `PATCH /api/transactions/{id}/status` - Actualizar estado

## 📊 Datos Simulados

Actualmente, el frontend usa datos simulados en las páginas. Cuando el backend esté listo:
1. Reemplazar las llamadas a datos estáticos
2. Usar axios para hacer peticiones HTTP
3. Manejar loading y errores
4. Actualizar el estado con datos reales

## 🧪 Testing

Por ahora no hay tests. Se recomienda agregar:
- Tests unitarios con Jest
- Tests de integración con React Testing Library

## 📚 Componentes

### `StatCard`
Muestra una métrica en formato de tarjeta.

Props:
- `title` (string): Título de la métrica
- `value` (number): Valor a mostrar
- `color` (string): Color ('blue', 'yellow', 'red')
- `subtitle` (string, opcional): Subtítulo

### `TransactionTable`
Tabla de transacciones con columnas: ID, importe, score, riesgo, estado, dispositivo, fecha.

Props:
- `transactions` (array): Lista de transacciones

### `RiskResult`
Muestra el resultado del análisis de riesgo.

Props:
- `result` (object): Objeto con score, rules, datos de transacción

## 🔐 Consideraciones de Seguridad

- No almacenar tokens en localStorage (implementar cuando haya autenticación)
- Validar datos en el cliente antes de enviar
- Usar HTTPS en producción
- Implementar CORS correctamente

## 📝 Notas de Desarrollo

- El código está escrito para ser legible y educativo
- Se evitan abstracciones innecesarias
- Cada componente tiene una responsabilidad clara
- Los datos se simulan con objetos JS simples

## 🛠️ Próximos Pasos

1. Conectar con endpoints reales del backend
2. Agregar autenticación de usuario
3. Implementar carga de archivos CSV
4. Agregar gráficos en el dashboard
5. Mejorar UX con notificaciones y confirmaciones
6. Tests automatizados
7. Documentación de componentes con Storybook

## 📞 Contacto

Para consultas técnicas sobre el backend, contactar a Sebastián.
Para el frontend: Revisar `API_ENDPOINTS.md` para la especificación completa.

---

**Versión:** 0.1.0  
**Última actualización:** 2024-12-12  
**Estado:** MVP - En desarrollo
