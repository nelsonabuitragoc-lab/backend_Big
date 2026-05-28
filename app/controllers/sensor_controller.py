"""
Controladores REST API para datos de sensores eléctricos.
Endpoints para lecturas, estadísticas, predicciones y WebSocket.
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from typing import List, Optional
from datetime import datetime, timedelta
import logging
import pandas as pd

from app.domain.sensor_dto import (
    SensorReadingResponse,
    DashboardStatsResponse,
    PredictionResponse,
    AlertResponse,
    ConsumptionReportResponse
)
from app.domain.models import SensorReading, Alert, PredictionModel
from app.infrastructure.database import get_db
from app.infrastructure.websocket_manager import WebSocketManager
from app.services.sensor_service import SensorService
from app.services.ml_service import MLPredictionService
from app.services.report_service import ReportService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/sensors", tags=["Sensors"])

# Instancias globales
websocket_manager = WebSocketManager()
sensor_service = SensorService()
ml_service = MLPredictionService()


# ========== ENDPOINTS REST ==========

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Big Data Sensor API"
    }


@router.get("/readings/latest", response_model=List[SensorReadingResponse])
async def get_latest_readings(
    limit: Optional[int] = Query(default=None, le=10000, description="Número de registros a retornar (None = todos)"),
    db: Session = Depends(get_db)
):
    """
    Obtiene las últimas N lecturas de sensores.

    - **limit**: Número máximo de registros (default: None = todos los registros, max: 10000)
    """
    query = db.query(SensorReading).order_by(desc(SensorReading.timestamp))

    if limit is not None:
        query = query.limit(limit)

    readings = query.all()

    return readings


@router.get("/readings/range")
async def get_readings_by_date_range(
    start_date: str = Query(..., description="Fecha inicio (ISO format: 2024-01-01T00:00:00)"),
    end_date: str = Query(..., description="Fecha fin (ISO format: 2024-01-01T23:59:59)"),
    db: Session = Depends(get_db)
):
    """
    Obtiene lecturas en un rango de fechas.

    - **start_date**: Fecha y hora de inicio (formato ISO)
    - **end_date**: Fecha y hora de fin (formato ISO)
    """
    try:
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
    except ValueError:
        return JSONResponse(
            status_code=400,
            content={"error": "Formato de fecha inválido. Use formato ISO: 2024-01-01T00:00:00"}
        )

    readings = db.query(SensorReading)\
        .filter(SensorReading.timestamp.between(start, end))\
        .order_by(SensorReading.timestamp)\
        .all()

    return readings


@router.get("/stats/dashboard", response_model=DashboardStatsResponse)
async def get_dashboard_stats():
    """
    Obtiene estadísticas agregadas para el dashboard.

    Retorna:
    - Valores actuales (potencia, voltaje, corriente)
    - Energía y costo del día
    - Consumo promedio y pico de últimas 24h
    - Alertas activas
    """
    stats = sensor_service.get_dashboard_stats()
    return stats


@router.get("/stats/hourly")
async def get_hourly_statistics(
    hours: int = Query(default=24, le=168, description="Número de horas atrás"),
    db: Session = Depends(get_db)
):
    """
    Obtiene estadísticas agregadas por hora.

    - **hours**: Número de horas hacia atrás (default: 24, max: 168)
    """
    start_time = datetime.now() - timedelta(hours=hours)

    # Agregar por hora usando SQL
    results = db.query(
        func.date_trunc('hour', SensorReading.timestamp).label('hour'),
        func.avg(SensorReading.potencia).label('avg_potencia'),
        func.max(SensorReading.potencia).label('max_potencia'),
        func.min(SensorReading.potencia).label('min_potencia'),
        func.sum(SensorReading.energia_kwh).label('total_energia'),
        func.sum(SensorReading.costo_estimado).label('total_costo'),
        func.count(SensorReading.id).label('count')
    ).filter(
        SensorReading.timestamp >= start_time
    ).group_by(
        func.date_trunc('hour', SensorReading.timestamp)
    ).order_by(
        func.date_trunc('hour', SensorReading.timestamp)
    ).all()

    return [
        {
            'hour': r.hour.isoformat(),
            'avg_potencia': float(r.avg_potencia or 0),
            'max_potencia': float(r.max_potencia or 0),
            'min_potencia': float(r.min_potencia or 0),
            'total_energia_kwh': float(r.total_energia or 0),
            'total_costo': float(r.total_costo or 0),
            'readings_count': int(r.count)
        }
        for r in results
    ]


@router.get("/stats/daily")
async def get_daily_statistics(
    days: int = Query(default=7, le=30, description="Número de días atrás"),
    db: Session = Depends(get_db)
):
    """
    Obtiene estadísticas agregadas por día.

    - **days**: Número de días hacia atrás (default: 7, max: 30)
    """
    start_time = datetime.now() - timedelta(days=days)

    results = db.query(
        func.date_trunc('day', SensorReading.timestamp).label('day'),
        func.avg(SensorReading.potencia).label('avg_potencia'),
        func.max(SensorReading.potencia).label('max_potencia'),
        func.sum(SensorReading.energia_kwh).label('total_energia'),
        func.sum(SensorReading.costo_estimado).label('total_costo'),
        func.count(SensorReading.id).label('count')
    ).filter(
        SensorReading.timestamp >= start_time
    ).group_by(
        func.date_trunc('day', SensorReading.timestamp)
    ).order_by(
        func.date_trunc('day', SensorReading.timestamp)
    ).all()

    return [
        {
            'day': r.day.isoformat(),
            'avg_potencia': float(r.avg_potencia or 0),
            'max_potencia': float(r.max_potencia or 0),
            'total_energia_kwh': float(r.total_energia or 0),
            'total_costo': float(r.total_costo or 0),
            'readings_count': int(r.count)
        }
        for r in results
    ]


@router.get("/predictions/future")
async def get_future_predictions(
    steps: int = Query(default=6, le=60, description="Número de pasos futuros (10 seg c/u)"),
    db: Session = Depends(get_db)
):
    """
    Genera predicciones de consumo futuro usando ML.

    - **steps**: Número de pasos a predecir (cada paso = 10 segundos)

    Ejemplo: steps=6 predice 1 minuto hacia adelante
    """
    # Obtener datos históricos recientes para el modelo
    recent_readings = db.query(SensorReading)\
        .order_by(desc(SensorReading.timestamp))\
        .limit(1000)\
        .all()

    if len(recent_readings) < 100:
        return JSONResponse(
            status_code=400,
            content={"error": "Datos insuficientes para predicción. Mínimo 100 lecturas requeridas."}
        )

    # Convertir a DataFrame
    df = pd.DataFrame([
        {
            'timestamp': r.timestamp,
            'voltaje': r.voltaje,
            'corriente': r.corriente,
            'potencia': r.potencia
        }
        for r in reversed(recent_readings)
    ])

    # Intentar cargar modelo entrenado o entrenar nuevo
    if not ml_service.is_trained:
        if not ml_service.load_model():
            logger.info("Entrenando modelo ML...")
            ml_service.train(df)

    # Generar predicciones
    predictions = ml_service.predict(df, future_steps=steps)

    return {
        'predictions': predictions,
        'model_info': {
            'accuracy': ml_service.model_accuracy,
            'is_trained': ml_service.is_trained,
            'features_count': len(ml_service.feature_names) if hasattr(ml_service, 'feature_names') else 0
        }
    }


@router.get("/predictions/validation")
async def get_prediction_validation(
    db: Session = Depends(get_db)
):
    """
    Obtiene predicciones vs valores reales para mostrar la precisión del modelo.
    Usa datos históricos recientes para validar qué tan bien predice el modelo.
    """
    # Obtener últimos 100 registros
    recent_readings = db.query(SensorReading)\
        .order_by(desc(SensorReading.timestamp))\
        .limit(100)\
        .all()

    if len(recent_readings) < 50:
        return JSONResponse(
            status_code=400,
            content={"error": "Datos insuficientes para validación."}
        )

    # Invertir para orden cronológico
    recent_readings = list(reversed(recent_readings))

    # Intentar cargar modelo
    if not ml_service.is_trained:
        if not ml_service.load_model():
            return JSONResponse(
                status_code=400,
                content={"error": "Modelo no entrenado. Ejecute /api/sensors/ml/train primero."}
            )

    # Generar comparación de predicciones vs valores reales
    validation_data = []

    # Usar los primeros 60 registros para predecir los siguientes 30
    for i in range(60, min(90, len(recent_readings))):
        # Datos históricos hasta el punto i
        historical_df = pd.DataFrame([
            {
                'timestamp': r.timestamp,
                'voltaje': r.voltaje,
                'corriente': r.corriente,
                'potencia': r.potencia
            }
            for r in recent_readings[:i]
        ])

        try:
            # Predecir 1 paso adelante
            pred = ml_service.predict(historical_df, future_steps=1)[0]

            # Valor real
            real_value = recent_readings[i].potencia

            validation_data.append({
                'timestamp': recent_readings[i].timestamp,
                'predicted_potencia': pred['predicted_potencia'],
                'real_potencia': real_value,
                'error': abs(pred['predicted_potencia'] - real_value),
                'error_percentage': abs((pred['predicted_potencia'] - real_value) / (real_value + 0.1)) * 100
            })
        except Exception as e:
            logger.error(f"Error en validación: {e}")
            continue

    if not validation_data:
        return JSONResponse(
            status_code=500,
            content={"error": "No se pudieron generar predicciones de validación."}
        )

    # Calcular métricas generales
    errors = [d['error'] for d in validation_data]
    mae = sum(errors) / len(errors)

    real_values = [d['real_potencia'] for d in validation_data]
    mean_real = sum(real_values) / len(real_values)

    return {
        'validation_data': validation_data,
        'metrics': {
            'mae': mae,
            'mae_percentage': (mae / mean_real) * 100,
            'samples': len(validation_data),
            'model_accuracy': ml_service.model_accuracy
        }
    }


@router.post("/ml/retrain")
async def retrain_ml_model(
    db: Session = Depends(get_db)
):
    """
    Re-entrena el modelo ML con todos los datos actuales de la base de datos.
    Útil cuando se han acumulado suficientes datos nuevos.
    """
    try:
        # Obtener datos recientes (últimas 72 horas) para entrenamiento
        # Esto asegura que el modelo entrene con datos actuales y realistas
        cutoff_time = datetime.now() - timedelta(days=30)

        all_readings = db.query(SensorReading)\
            .filter(SensorReading.sensor_id == 'sensor_01')\
            .filter(SensorReading.timestamp >= cutoff_time).filter(SensorReading.voltaje < 150)\
            .order_by(SensorReading.timestamp)\
            .all()

        if len(all_readings) < 50:
            return JSONResponse(
                status_code=400,
                content={"error": f"Datos insuficientes en las últimas 72h. Mínimo 50 lecturas, actual: {len(all_readings)}"}
            )

        # Convertir a DataFrame
        df = pd.DataFrame([
            {
                'timestamp': r.timestamp,
                'voltaje': r.voltaje,
                'corriente': r.corriente,
                'potencia': r.potencia
            }
            for r in all_readings
        ])

        logger.info(f"Re-entrenando modelo con {len(df)} lecturas...")
        metrics = ml_service.train(df)

        return {
            'status': 'success',
            'message': f'Modelo re-entrenado exitosamente con {len(df)} lecturas',
            'metrics': metrics,
            'model_accuracy': ml_service.model_accuracy
        }

    except Exception as e:
        logger.error(f"Error re-entrenando modelo: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )


@router.post("/ml/train")
async def train_ml_model(
    db: Session = Depends(get_db)
):
    """
    Entrena o re-entrena el modelo de Machine Learning con todos los datos disponibles.

    Este proceso puede tardar varios segundos dependiendo del volumen de datos.
    """
    # Obtener todos los datos
    all_readings = db.query(SensorReading)\
        .order_by(SensorReading.timestamp)\
        .all()

    if len(all_readings) < 100:
        return JSONResponse(
            status_code=400,
            content={"error": "Datos insuficientes. Mínimo 100 lecturas requeridas."}
        )

    # Convertir a DataFrame
    df = pd.DataFrame([
        {
            'timestamp': r.timestamp,
            'voltaje': r.voltaje,
            'corriente': r.corriente,
            'potencia': r.potencia
        }
        for r in all_readings
    ])

    # Entrenar modelo
    logger.info("Iniciando entrenamiento del modelo...")
    training_results = ml_service.train(df)

    return {
        "status": "success",
        "message": "Modelo entrenado exitosamente",
        "metrics": training_results
    }


@router.get("/alerts", response_model=List[AlertResponse])
async def get_alerts(
    active_only: bool = Query(default=True, description="Solo alertas activas"),
    limit: Optional[int] = Query(default=None, le=1000, description="Número máximo de alertas (None = todas)"),
    db: Session = Depends(get_db)
):
    """
    Obtiene alertas de consumo anormal.

    - **active_only**: Si es True, solo retorna alertas no resueltas
    - **limit**: Número máximo de alertas (default: None = todas las alertas, max: 1000)
    """
    query = db.query(Alert)

    if active_only:
        query = query.filter(Alert.is_resolved == False)

    query = query.order_by(desc(Alert.timestamp))

    if limit is not None:
        query = query.limit(limit)

    alerts = query.all()

    return alerts


@router.patch("/alerts/{alert_id}/resolve")
async def resolve_alert(
    alert_id: int,
    db: Session = Depends(get_db)
):
    """
    Marca una alerta como resuelta.
    """
    alert = db.query(Alert).filter(Alert.id == alert_id).first()

    if not alert:
        return JSONResponse(
            status_code=404,
            content={"error": "Alerta no encontrada"}
        )

    alert.is_resolved = True
    alert.resolved_at = datetime.now()
    db.commit()

    return {"status": "success", "message": "Alerta resuelta"}


@router.get("/anomalies")
async def get_anomalies(
    limit: int = Query(default=50, le=200),
    db: Session = Depends(get_db)
):
    """
    Obtiene lecturas detectadas como anomalías.
    """
    anomalies = db.query(SensorReading)\
        .filter(SensorReading.is_anomaly == True)\
        .order_by(desc(SensorReading.timestamp))\
        .limit(limit)\
        .all()

    return anomalies


# ========== REPORTES DE CONSUMO ==========

@router.post("/reports/consumption")
async def generate_consumption_report(
    start_date: str = Query(..., description="Fecha inicio (ISO: 2025-12-27T00:00:00)"),
    end_date: str = Query(..., description="Fecha fin (ISO: 2025-12-27T23:59:59)"),
    period_type: str = Query(default="hourly", description="Tipo: hourly, daily, weekly, monthly"),
    sensor_id: str = Query(default="sensor_01", description="ID del sensor"),
    db: Session = Depends(get_db)
):
    """
    Genera un reporte de consumo energético para un periodo específico.

    **Tipos de periodo:**
    - `hourly`: Agrupa por hora
    - `daily`: Agrupa por día
    - `weekly`: Agrupa por semana
    - `monthly`: Agrupa por mes

    **Parámetros:**
    - `start_date`: Fecha de inicio en formato ISO (ej: 2025-12-27T00:00:00)
    - `end_date`: Fecha de fin en formato ISO (ej: 2025-12-27T23:59:59)
    - `period_type`: Tipo de agrupación (hourly, daily, weekly, monthly)
    - `sensor_id`: ID del sensor (default: sensor_01)

    **Retorna:**
    - Estadísticas generales del periodo
    - Datos agregados por periodo
    - Resumen ejecutivo con recomendaciones
    - Análisis de tendencias

    **Ejemplo de uso:**
    ```
    POST /api/sensors/reports/consumption?start_date=2025-12-27T00:00:00&end_date=2025-12-27T23:59:59&period_type=hourly
    ```
    """
    try:
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
    except ValueError as e:
        return JSONResponse(
            status_code=400,
            content={
                "error": "invalid_date_format",
                "error_code": "INVALID_DATE_FORMAT",
                "message": "Formato de fecha inválido",
                "details": {
                    "explanation": f"Las fechas deben estar en formato ISO: YYYY-MM-DDTHH:MM:SS",
                    "suggestion": "Ejemplo válido: 2025-12-28T23:00:00",
                    "received_start": start_date,
                    "received_end": end_date,
                    "error": str(e)
                }
            }
        )

    # Validar que el periodo sea válido
    if start >= end:
        return JSONResponse(
            status_code=400,
            content={
                "error": "invalid_date_range",
                "error_code": "INVALID_DATE_RANGE",
                "message": "Rango de fechas inválido",
                "details": {
                    "explanation": f"La fecha de inicio ({start.strftime('%Y-%m-%d %H:%M')}) debe ser anterior a la fecha de fin ({end.strftime('%Y-%m-%d %H:%M')})",
                    "suggestion": "Verifica que la fecha de inicio sea menor que la fecha de fin",
                    "start_date": start.isoformat(),
                    "end_date": end.isoformat()
                }
            }
        )

    # Validar tipo de periodo
    valid_periods = ['hourly', 'daily', 'weekly', 'monthly']
    if period_type not in valid_periods:
        return JSONResponse(
            status_code=400,
            content={
                "error": "invalid_period_type",
                "error_code": "INVALID_PERIOD_TYPE",
                "message": "Tipo de periodo inválido",
                "details": {
                    "explanation": f"El tipo de periodo '{period_type}' no es válido",
                    "suggestion": f"Use uno de los siguientes: {', '.join(valid_periods)}",
                    "valid_options": valid_periods,
                    "received": period_type
                }
            }
        )

    # Generar reporte
    try:
        report_service = ReportService(db)
        report = report_service.generate_consumption_report(
            start_date=start,
            end_date=end,
            period_type=period_type,
            sensor_id=sensor_id
        )

        if 'error' in report:
            # Determinar código HTTP según el tipo de error
            if report.get('error_code') == 'NO_DATA_IN_RANGE':
                status_code = 404
            else:
                status_code = 400

            return JSONResponse(status_code=status_code, content=report)

        return report
    except Exception as e:
        logger.error(f"Error generando reporte: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "error": "internal_error",
                "error_code": "INTERNAL_SERVER_ERROR",
                "message": "Error interno al generar el reporte",
                "details": {
                    "exception": str(e),
                    "type": type(e).__name__,
                    "explanation": "Ocurrió un error inesperado en el servidor",
                    "suggestion": "Intente nuevamente. Si el problema persiste, contacte al administrador"
                }
            }
        )


@router.post("/reports/comparative")
async def generate_comparative_report(
    period1_start: str = Query(..., description="Periodo 1 - Inicio"),
    period1_end: str = Query(..., description="Periodo 1 - Fin"),
    period2_start: str = Query(..., description="Periodo 2 - Inicio"),
    period2_end: str = Query(..., description="Periodo 2 - Fin"),
    sensor_id: str = Query(default="sensor_01"),
    db: Session = Depends(get_db)
):
    """
    Genera un reporte comparativo entre dos periodos de tiempo.

    Útil para:
    - Comparar consumo entre semanas/meses
    - Analizar impacto de cambios
    - Identificar patrones estacionales

    **Ejemplo:**
    Comparar semana actual vs semana pasada:
    ```
    POST /api/sensors/reports/comparative?
        period1_start=2025-12-20T00:00:00&period1_end=2025-12-26T23:59:59&
        period2_start=2025-12-27T00:00:00&period2_end=2026-01-02T23:59:59
    ```
    """
    try:
        p1_start = datetime.fromisoformat(period1_start)
        p1_end = datetime.fromisoformat(period1_end)
        p2_start = datetime.fromisoformat(period2_start)
        p2_end = datetime.fromisoformat(period2_end)
    except ValueError as e:
        return JSONResponse(
            status_code=400,
            content={
                "error": "invalid_date_format",
                "error_code": "INVALID_DATE_FORMAT",
                "message": "Formato de fecha inválido en uno de los periodos",
                "details": {
                    "explanation": "Las fechas deben estar en formato ISO: YYYY-MM-DDTHH:MM:SS",
                    "suggestion": "Ejemplo válido: 2025-12-28T23:00:00",
                    "error": str(e)
                }
            }
        )

    # Validar rangos de fechas
    if p1_start >= p1_end:
        return JSONResponse(
            status_code=400,
            content={
                "error": "invalid_date_range",
                "error_code": "INVALID_PERIOD1_RANGE",
                "message": "Periodo 1 tiene un rango inválido",
                "details": {
                    "explanation": f"En el Periodo 1, la fecha de inicio ({p1_start.strftime('%Y-%m-%d %H:%M')}) debe ser anterior a la fecha de fin ({p1_end.strftime('%Y-%m-%d %H:%M')})",
                    "suggestion": "Ajusta las fechas del Periodo 1"
                }
            }
        )

    if p2_start >= p2_end:
        return JSONResponse(
            status_code=400,
            content={
                "error": "invalid_date_range",
                "error_code": "INVALID_PERIOD2_RANGE",
                "message": "Periodo 2 tiene un rango inválido",
                "details": {
                    "explanation": f"En el Periodo 2, la fecha de inicio ({p2_start.strftime('%Y-%m-%d %H:%M')}) debe ser anterior a la fecha de fin ({p2_end.strftime('%Y-%m-%d %H:%M')})",
                    "suggestion": "Ajusta las fechas del Periodo 2"
                }
            }
        )

    try:
        report_service = ReportService(db)
        comparison = report_service.get_comparative_report(
            period1_start=p1_start,
            period1_end=p1_end,
            period2_start=p2_start,
            period2_end=p2_end,
            sensor_id=sensor_id
        )

        if 'error' in comparison:
            return JSONResponse(
                status_code=404,
                content={
                    "error": "no_data",
                    "error_code": "INSUFFICIENT_DATA_FOR_COMPARISON",
                    "message": comparison.get('error', 'Datos insuficientes para comparación'),
                    "details": {
                        "explanation": "No hay suficientes datos en uno o ambos periodos para generar una comparación",
                        "suggestion": "Verifique que ambos periodos tengan datos disponibles"
                    }
                }
            )

        return comparison
    except Exception as e:
        logger.error(f"Error generando reporte comparativo: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "error": "internal_error",
                "error_code": "INTERNAL_SERVER_ERROR",
                "message": "Error interno al generar el reporte comparativo",
                "details": {
                    "exception": str(e),
                    "type": type(e).__name__,
                    "explanation": "Ocurrió un error inesperado en el servidor",
                    "suggestion": "Intente nuevamente. Si el problema persiste, contacte al administrador"
                }
            }
        )


# ========== WEBSOCKET ==========

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint para streaming de datos en tiempo real.

    Conectarse a: ws://localhost:8000/api/sensors/ws

    Los datos se envían automáticamente cada 10 segundos.
    """
    await websocket_manager.connect(websocket)

    try:
        while True:
            # Mantener conexión viva
            # Los datos se envían desde sensor_service.start_auto_emitter()
            data = await websocket.receive_text()

            # Echo de mensajes del cliente (opcional)
            if data:
                await websocket_manager.send_personal_message(
                    {"type": "echo", "message": data},
                    websocket
                )

    except WebSocketDisconnect:
        websocket_manager.disconnect(websocket)
        logger.info("Cliente WebSocket desconectado")


@router.get("/ws/stats")
async def get_websocket_stats():
    """
    Obtiene estadísticas de conexiones WebSocket activas.
    """
    return {
        "active_connections": websocket_manager.get_connections_count(),
        "timestamp": datetime.now().isoformat()
    }


# Hacer websocket_manager accesible globalmente
def get_websocket_manager():
    return websocket_manager
