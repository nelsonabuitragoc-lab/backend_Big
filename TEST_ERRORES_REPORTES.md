# Pruebas del Sistema de Errores de Reportes

## ✅ Backend - Mensajes de Error Mejorados

### Implementaciones Completadas:

1. **`report_service.py`**: Agregado método `_diagnose_no_data_error()` que detecta:
   - ❌ Sensor sin datos (`sensor_no_data`)
   - 📅 Fechas en el futuro (`future_range`)
   - 📅 Fechas antes de los datos (`past_range`)
   - 🔍 Brecha en los datos (`gap_in_data`)

2. **`sensor_controller.py`**: Mejorados endpoints de reportes con:
   - Códigos HTTP apropiados (404 para no data, 400 para bad request, 500 para errores)
   - Mensajes estructurados con `error_code`, `message` y `details`
   - Información detallada de diagnóstico
   - **NUEVAS VALIDACIONES**:
     - ⚠️ Formato de fecha inválido (`INVALID_DATE_FORMAT`)
     - ⚠️ Rango de fechas inválido - inicio >= fin (`INVALID_DATE_RANGE`)
     - ⚠️ Tipo de periodo inválido (`INVALID_PERIOD_TYPE`)
     - ⚠️ Validaciones por periodo en comparativas (`INVALID_PERIOD1_RANGE`, `INVALID_PERIOD2_RANGE`)

### Ejemplos de Respuestas de Error:

#### Error: Rango de Fechas Inválido (400)
```json
{
  "error": "invalid_date_range",
  "error_code": "INVALID_DATE_RANGE",
  "message": "Rango de fechas inválido",
  "details": {
    "explanation": "La fecha de inicio (2025-12-29 10:00) debe ser anterior a la fecha de fin (2025-12-29 09:00)",
    "suggestion": "Verifica que la fecha de inicio sea menor que la fecha de fin",
    "start_date": "2025-12-29T10:00:00",
    "end_date": "2025-12-29T09:00:00"
  }
}
```

#### Error: Formato de Fecha Inválido (400)
```json
{
  "error": "invalid_date_format",
  "error_code": "INVALID_DATE_FORMAT",
  "message": "Formato de fecha inválido",
  "details": {
    "explanation": "Las fechas deben estar en formato ISO: YYYY-MM-DDTHH:MM:SS",
    "suggestion": "Ejemplo válido: 2025-12-28T23:00:00",
    "received_start": "2025-13-45T99:99:99",
    "received_end": "2025-12-29T09:00:00",
    "error": "month must be in 1..12"
  }
}
```

#### Error: Tipo de Periodo Inválido (400)
```json
{
  "error": "invalid_period_type",
  "error_code": "INVALID_PERIOD_TYPE",
  "message": "Tipo de periodo inválido",
  "details": {
    "explanation": "El tipo de periodo 'segundos' no es válido",
    "suggestion": "Use uno de los siguientes: hourly, daily, weekly, monthly",
    "valid_options": ["hourly", "daily", "weekly", "monthly"],
    "received": "segundos"
  }
}
```

#### Error: Fechas en el Pasado (404)
```json
{
  "error": "no_data",
  "error_code": "NO_DATA_IN_RANGE",
  "message": "No hay datos disponibles para el periodo seleccionado",
  "details": {
    "reason": "past_range",
    "explanation": "El rango seleccionado está antes de los primeros datos. Los datos comienzan el 2025-12-28 23:18",
    "suggestion": "Seleccione fechas desde 2025-12-28",
    "first_reading_date": "2025-12-28T23:18:41.028488",
    "last_reading_date": "2025-12-29T00:24:19.353554",
    "total_readings_for_sensor": 346,
    "days_before_data": 2187
  }
}
```

#### Error: Fechas en el Futuro (404)
```json
{
  "error": "no_data",
  "error_code": "NO_DATA_IN_RANGE",
  "message": "No hay datos disponibles para el periodo seleccionado",
  "details": {
    "reason": "future_range",
    "explanation": "El rango seleccionado está en el futuro. Los datos más recientes son del 2025-12-29 00:24",
    "suggestion": "Seleccione fechas hasta 2025-12-29",
    "last_reading_date": "2025-12-29T00:24:49.381712",
    "first_reading_date": "2025-12-28T23:18:41.028488",
    "total_readings_for_sensor": 349,
    "days_in_future": 2
  }
}
```

#### Error: Sensor sin Datos (404)
```json
{
  "error": "no_data",
  "error_code": "NO_DATA_IN_RANGE",
  "message": "No hay datos disponibles para el periodo seleccionado",
  "details": {
    "reason": "sensor_no_data",
    "explanation": "No hay datos registrados para el sensor 'sensor_XX'",
    "suggestion": "Verifique que el sensor esté configurado correctamente y enviando datos",
    "total_readings_for_sensor": 0
  }
}
```

---

## ✅ Frontend - Toast Notifications Hermosas

### Implementaciones Completadas:

1. **`Toast.jsx`**: Componente de notificación con:
   - ✨ Animación de entrada suave (slide-in-right)
   - 🎨 Colores por tipo (success=verde, error=rojo, warning=amarillo, info=azul)
   - ⏱️ Barra de progreso animada
   - 📝 Soporte para detalles expandidos
   - 🔄 Auto-cierre configurable

2. **`Reports.jsx`**: Integrado manejo de errores con:
   - Detección de errores del backend
   - Mostrar detalles específicos del error
   - **VALIDACIONES FRONTEND (pre-envío)**:
     - ✅ Fechas requeridas
     - ✅ Fecha inicio < fecha fin (ambos reportes)
     - ✅ Rango muy amplio (advertencia si >30 días)
     - ✅ Periodos solapados (en modo comparación)
     - ✅ Validaciones separadas para Periodo 1 y Periodo 2
   - Notificaciones de éxito con estadísticas

3. **`index.css`**: Agregadas animaciones CSS:
   - `slide-in-right`: Entrada suave desde la derecha
   - `shrink-width`: Barra de progreso decreciente

### Tipos de Toast Implementados:

#### 🟢 Success (Verde)
- Reporte generado exitosamente
- Muestra número de lecturas procesadas
- Sugiere descargar el reporte

#### 🔴 Error (Rojo)
- Errores del servidor (404, 500)
- No hay datos en el rango
- Muestra explicación detallada
- Muestra sugerencias de solución
- Muestra rangos de datos disponibles

#### 🟡 Warning (Amarillo)
- **Validaciones de frontend**:
  - Fechas faltantes
  - Fecha inicio >= fecha fin
  - Periodos solapados
  - Campos incompletos

#### 🔵 Info (Azul)
- Información general
- Advertencias (ej: rango muy amplio >30 días)
- Estados del proceso

### Ejemplos de Validaciones Frontend:

#### Validación: Fecha Inicio >= Fecha Fin
```javascript
// Toast amarillo (warning)
{
  message: "Rango de fechas inválido",
  type: "warning",
  details: {
    explanation: "La fecha de inicio debe ser anterior a la fecha de fin",
    suggestion: "Inicio: 29/12/2025 10:00 - Fin: 29/12/2025 09:00. Ajusta las fechas correctamente."
  }
}
```

#### Validación: Periodos Solapados (Comparación)
```javascript
// Toast amarillo (warning)
{
  message: "Periodos solapados",
  type: "warning",
  details: {
    explanation: "Los dos periodos se solapan en el tiempo. Para una comparación válida, deben ser rangos separados",
    suggestion: "Ajusta las fechas para que un periodo termine antes de que comience el otro"
  }
}
```

#### Validación: Rango Muy Amplio
```javascript
// Toast azul (info)
{
  message: "Rango muy amplio",
  type: "info",
  details: {
    explanation: "Has seleccionado un rango de 45 días",
    suggestion: "Para reportes grandes, considera usar agrupación 'Por Día' o 'Por Mes' para mejor rendimiento"
  }
}
```

---

## �� Comandos de Prueba

### Backend (desde terminal):

```bash
# Prueba 1: Rango de fechas inválido (inicio > fin) → 400
curl -X POST "http://localhost:8000/api/sensors/reports/consumption?start_date=2025-12-29T10:00:00&end_date=2025-12-29T09:00:00&period_type=hourly"

# Prueba 2: Formato de fecha inválido → 400
curl -X POST "http://localhost:8000/api/sensors/reports/consumption?start_date=2025-13-45T99:99:99&end_date=2025-12-29T09:00:00&period_type=hourly"

# Prueba 3: Tipo de periodo inválido → 400
curl -X POST "http://localhost:8000/api/sensors/reports/consumption?start_date=2025-12-28T23:00:00&end_date=2025-12-29T01:00:00&period_type=segundos"

# Prueba 4: Fechas en el pasado → 404
curl -X POST "http://localhost:8000/api/sensors/reports/consumption?start_date=2020-01-01T00:00:00&end_date=2020-01-02T00:00:00&period_type=hourly"

# Prueba 5: Fechas en el futuro → 404
curl -X POST "http://localhost:8000/api/sensors/reports/consumption?start_date=2026-01-01T00:00:00&end_date=2026-01-02T00:00:00&period_type=hourly"

# Prueba 6: Reporte exitoso → 200 (ajustar fechas según tus datos)
curl -X POST "http://localhost:8000/api/sensors/reports/consumption?start_date=2025-12-28T23:00:00&end_date=2025-12-29T01:00:00&period_type=hourly"

# Prueba 7: Sensor inexistente → 404
curl -X POST "http://localhost:8000/api/sensors/reports/consumption?start_date=2025-12-28T00:00:00&end_date=2025-12-29T00:00:00&period_type=hourly&sensor_id=sensor_99"
```

### Frontend (desde navegador):

**Validaciones Frontend (Toast Amarillo - Warning):**
1. Ir a la página de Reportes
2. Intentar generar sin fechas → Toast amarillo: "Fechas requeridas"
3. Fecha inicio > fecha fin → Toast amarillo: "Rango de fechas inválido" + fechas mostradas
4. Modo comparación sin todas las fechas → Toast amarillo: "Fechas requeridas"
5. Periodo 1 con inicio > fin → Toast amarillo: "Periodo 1 inválido"
6. Periodo 2 con inicio > fin → Toast amarillo: "Periodo 2 inválido"
7. Periodos solapados → Toast amarillo: "Periodos solapados"

**Validaciones Backend (Toast Rojo - Error):**
8. Fechas en el pasado (antes de datos) → Toast rojo con detalles de rangos disponibles
9. Fechas en el futuro → Toast rojo con detalles de última lectura
10. Sensor sin datos → Toast rojo explicando que no hay datos para ese sensor

**Caso exitoso (Toast Verde - Success):**
11. Seleccionar fechas válidas → Toast verde: "¡Reporte generado exitosamente!" + número de lecturas

---

## 📊 Características del Sistema

### 🎯 Ventajas:

1. **Mensajes Claros**: El usuario sabe exactamente por qué falló
2. **Información Útil**: Se muestran rangos de datos disponibles
3. **Sugerencias**: Se indica cómo solucionar el problema
4. **Diseño Atractivo**: Notificaciones hermosas y profesionales
5. **Auto-cierre**: No interrumpen permanentemente la UI
6. **Detallado**: Muestra fechas disponibles, total de lecturas, etc.

### 📋 Información que se Muestra:

- ✅ Mensaje principal del error
- ✅ Explicación de por qué ocurrió
- ✅ Sugerencia de cómo resolverlo
- ✅ Rango de fechas disponibles
- ✅ Total de lecturas del sensor
- ✅ Días de diferencia (si aplica)

---

## 🎨 Ejemplo Visual del Toast

```
┌────────────────────────────────────────────┐
│ [🔴]  No hay datos disponibles             │
│                                            │
│  El rango seleccionado está en el futuro.  │
│  Los datos más recientes son del           │
│  2025-12-29 00:24                          │
│                                            │
│  💡 Seleccione fechas hasta 2025-12-29     │
│                                            │
│  📅 Datos disponibles:                     │
│     2025-12-28 23:18 - 2025-12-29 00:24    │
│                                            │
│  📊 Total lecturas del sensor: 349         │
│                                            │
│  [━━━━━━━━━━━━━━━░░░░] 60% (barra)        │
└────────────────────────────────────────────┘
```

---

## ✨ Estado Final

✅ Backend: Errores descriptivos con códigos HTTP apropiados
✅ Frontend: Toast notifications hermosas con detalles
✅ UX: Usuario comprende por qué falló y cómo solucionarlo
✅ Código: Limpio, mantenible y extensible

¡Sistema completo y "bien bonito"! 🎉
