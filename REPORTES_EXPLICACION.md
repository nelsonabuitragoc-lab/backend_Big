# 📊 SISTEMA DE REPORTES DE CONSUMO ENERGÉTICO

## 🎯 ¿Qué hace este sistema?

El sistema de reportes genera análisis **bajo demanda** (on-demand) del consumo energético sin necesidad de procesos programados (cron jobs). El frontend puede solicitar un reporte en cualquier momento especificando:

- **Periodo de tiempo** (fecha inicio y fin)
- **Tipo de agrupación** (por hora, día, semana o mes)

## 🚀 ENDPOINTS DISPONIBLES

### 1. **Generar Reporte de Consumo**

```http
POST /api/sensors/reports/consumption
```

**Genera un reporte completo de consumo para un periodo específico.**

#### Parámetros:

| Parámetro | Tipo | Descripción | Ejemplo |
|-----------|------|-------------|---------|
| `start_date` | string (ISO) | Fecha y hora de inicio | `2025-12-27T00:00:00` |
| `end_date` | string (ISO) | Fecha y hora de fin | `2025-12-27T23:59:59` |
| `period_type` | string | hourly, daily, weekly, monthly | `hourly` |
| `sensor_id` | string | ID del sensor | `sensor_01` |

#### Ejemplo de llamada:

```bash
curl -X POST "http://localhost:8000/api/sensors/reports/consumption?start_date=2025-12-27T00:00:00&end_date=2025-12-27T23:59:59&period_type=hourly"
```

#### Respuesta:

```json
{
  "sensor_id": "sensor_01",
  "period_type": "hourly",
  "start_date": "2025-12-27T00:00:00",
  "end_date": "2025-12-27T23:59:59",
  "total_readings": 2692,

  "general_statistics": {
    "total_energia_kwh": 0.9153,
    "total_costo": 0.1373,
    "avg_potencia": 122.91,
    "max_potencia": 2095.35,
    "min_potencia": 0.0,
    "std_potencia": 145.23,
    "avg_voltaje": 15.77,
    "avg_corriente": 0.14,
    "total_anomalies": 398,
    "anomaly_percentage": 14.78,
    "peak_consumption_time": "2025-12-27T14:26:36",
    "lowest_consumption_time": "2025-12-27T15:43:10"
  },

  "aggregated_data": [
    {
      "period_start": "2025-12-27T15:00:00",
      "period_end": "2025-12-27T15:59:59",
      "period_label": "2025-12-27 15",
      "total_energia_kwh": 0.0412,
      "total_costo": 0.0062,
      "avg_potencia": 123.45,
      "max_potencia": 150.2,
      "min_potencia": 98.5,
      "std_potencia": 12.3,
      "avg_voltaje": 15.8,
      "std_voltaje": 0.5,
      "avg_corriente": 0.15,
      "max_corriente": 0.24,
      "anomalies_count": 12,
      "readings_count": 360
    },
    // ... más horas
  ],

  "summary": {
    "total_energia_kwh": 0.9153,
    "total_costo_usd": 0.1373,
    "consumo_promedio_watts": 122.91,
    "tendencia": "creciente",
    "variacion_porcentual": 5.3,
    "eficiencia_energetica": "Buena",
    "recomendaciones": [
      "Horarios de mayor consumo: 14:00, 15:00, 16:00",
      "El consumo está dentro de parámetros normales."
    ]
  }
}
```

---

### 2. **Generar Reporte Comparativo**

```http
POST /api/sensors/reports/comparative
```

**Compara el consumo entre dos periodos de tiempo.**

#### Parámetros:

| Parámetro | Descripción | Ejemplo |
|-----------|-------------|---------|
| `period1_start` | Inicio periodo 1 | `2025-12-20T00:00:00` |
| `period1_end` | Fin periodo 1 | `2025-12-26T23:59:59` |
| `period2_start` | Inicio periodo 2 | `2025-12-27T00:00:00` |
| `period2_end` | Fin periodo 2 | `2026-01-02T23:59:59` |
| `sensor_id` | ID del sensor | `sensor_01` |

#### Ejemplo de llamada:

```bash
curl -X POST "http://localhost:8000/api/sensors/reports/comparative?period1_start=2025-12-20T00:00:00&period1_end=2025-12-20T23:59:59&period2_start=2025-12-27T00:00:00&period2_end=2025-12-27T23:59:59"
```

#### Respuesta:

```json
{
  "periodo_1": {
    "inicio": "2025-12-20T00:00:00",
    "fin": "2025-12-20T23:59:59",
    "estadisticas": {
      "total_energia_kwh": 0.85,
      "avg_potencia": 118.5
    }
  },
  "periodo_2": {
    "inicio": "2025-12-27T00:00:00",
    "fin": "2025-12-27T23:59:59",
    "estadisticas": {
      "total_energia_kwh": 0.92,
      "avg_potencia": 122.9
    }
  },
  "comparacion": {
    "variacion_energia_kwh": 0.07,
    "variacion_energia_porcentaje": 8.24,
    "variacion_costo": 0.0105,
    "variacion_potencia_promedio": 4.4,
    "variacion_anomalias": 15
  },
  "conclusion": "El consumo aumentó un 8.2% respecto al periodo anterior"
}
```

---

## 🎨 CASOS DE USO PARA EL FRONTEND

### Caso 1: Dashboard de hoy

**Ver consumo del día actual agrupado por hora**

```javascript
const response = await fetch(
  'http://localhost:8000/api/sensors/reports/consumption?' +
  new URLSearchParams({
    start_date: '2025-12-27T00:00:00',
    end_date: '2025-12-27T23:59:59',
    period_type: 'hourly'
  }),
  { method: 'POST' }
);

const report = await response.json();

// Usar aggregated_data para gráficos por hora
report.aggregated_data.forEach(hour => {
  chart.addData(hour.period_label, hour.avg_potencia);
});

// Mostrar resumen
document.getElementById('total-energia').textContent =
  report.summary.total_energia_kwh + ' kWh';
document.getElementById('costo').textContent =
  '$' + report.summary.total_costo_usd;
```

### Caso 2: Reporte mensual

**Generar reporte del mes**

```javascript
const response = await fetch(
  'http://localhost:8000/api/sensors/reports/consumption?' +
  new URLSearchParams({
    start_date: '2025-12-01T00:00:00',
    end_date: '2025-12-31T23:59:59',
    period_type: 'daily'
  }),
  { method: 'POST' }
);

const report = await response.json();

// Mostrar gráfico de consumo diario del mes
report.aggregated_data.forEach(day => {
  monthChart.addData(day.period_label, day.total_energia_kwh);
});
```

### Caso 3: Comparar semanas

**Comparar esta semana vs semana pasada**

```javascript
const response = await fetch(
  'http://localhost:8000/api/sensors/reports/comparative?' +
  new URLSearchParams({
    period1_start: '2025-12-20T00:00:00',
    period1_end: '2025-12-26T23:59:59',
    period2_start: '2025-12-27T00:00:00',
    period2_end: '2026-01-02T23:59:59'
  }),
  { method: 'POST' }
);

const comparison = await response.json();

// Mostrar variación
document.getElementById('variacion').textContent =
  comparison.comparacion.variacion_energia_porcentaje + '%';
document.getElementById('conclusion').textContent =
  comparison.conclusion;
```

### Caso 4: Selector de rango personalizado

**Usuario selecciona fechas en el frontend**

```javascript
// Usuario selecciona en un date picker
const startDate = datePicker.startDate; // "2025-12-01"
const endDate = datePicker.endDate;     // "2025-12-15"

const response = await fetch(
  'http://localhost:8000/api/sensors/reports/consumption?' +
  new URLSearchParams({
    start_date: startDate + 'T00:00:00',
    end_date: endDate + 'T23:59:59',
    period_type: 'daily'
  }),
  { method: 'POST' }
);

const report = await response.json();
renderCustomReport(report);
```

---

## 📊 TIPOS DE AGRUPACIÓN

### `hourly` - Por Hora
- **Útil para**: Dashboard del día, análisis intradiario
- **Genera**: Un dato por cada hora
- **Ejemplo**: 24 registros para un día completo

### `daily` - Por Día
- **Útil para**: Reportes semanales/mensuales
- **Genera**: Un dato por cada día
- **Ejemplo**: 30 registros para un mes

### `weekly` - Por Semana
- **Útil para**: Análisis trimestral/anual
- **Genera**: Un dato por cada semana
- **Ejemplo**: 52 registros para un año

### `monthly` - Por Mes
- **Útil para**: Reportes anuales, tendencias
- **Genera**: Un dato por cada mes
- **Ejemplo**: 12 registros para un año

---

## 💡 RECOMENDACIONES

### Ejemplos de uso:

```javascript
// Dashboard diario
async function dashboardHoy() {
  const hoy = new Date().toISOString().split('T')[0];

  const response = await fetch(
    '/api/sensors/reports/consumption?' +
    new URLSearchParams({
      start_date: hoy + 'T00:00:00',
      end_date: hoy + 'T23:59:59',
      period_type: 'hourly'
    }),
    { method: 'POST' }
  );

  const report = await response.json();
  actualizarGraficos(report);
}

// Reporte mensual
async function reporteMensual() {
  const response = await fetch(
    '/api/sensors/reports/consumption?' +
    new URLSearchParams({
      start_date: '2025-12-01T00:00:00',
      end_date: '2025-12-31T23:59:59',
      period_type: 'daily'
    }),
    { method: 'POST' }
  );

  const report = await response.json();
  mostrarReporteMensual(report);
}
```

---

## 🎯 RESUMEN

### Ventajas del sistema:

1. **Flexibilidad total**: El usuario elige las fechas que necesita analizar
2. **Sin procesos en background**: El servidor solo calcula cuando se solicita
3. **Reportes bajo demanda**: Solo cuando se necesitan
4. **Comparaciones dinámicas**: Entre cualquier periodo de tiempo
5. **Simple y directo**: No necesita almacenamiento adicional

### Endpoints disponibles:

- `POST /api/sensors/reports/consumption` - Generar reporte para cualquier periodo
- `POST /api/sensors/reports/comparative` - Comparar dos periodos

Todos los reportes se generan en tiempo real desde la tabla `sensor_readings` 📊
