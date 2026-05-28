from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class SensorRecordDTO(BaseModel):
    """DTO para lecturas de sensores eléctricos"""
    hora: int
    minuto: int
    segundo: int
    voltaje: float
    corriente: float
    potencia: float


class SensorReadingResponse(BaseModel):
    """Response DTO para lecturas individuales"""
    id: int
    timestamp: datetime
    voltaje: float
    corriente: float
    potencia: float
    energia_kwh: Optional[float] = None
    factor_potencia: Optional[float] = None
    costo_estimado: Optional[float] = None
    is_anomaly: bool = False
    sensor_id: str

    class Config:
        from_attributes = True


class EnergyConsumptionResponse(BaseModel):
    """Response DTO para consumo agregado"""
    id: int
    sensor_id: str
    period_start: datetime
    period_end: datetime
    period_type: str
    total_energia_kwh: float
    avg_potencia: float
    max_potencia: float
    min_potencia: float
    total_costo: Optional[float] = None
    readings_count: int

    class Config:
        from_attributes = True


class PredictionResponse(BaseModel):
    """Response DTO para predicciones"""
    prediction_timestamp: datetime
    predicted_potencia: float
    predicted_energia_kwh: Optional[float] = None
    confidence_interval_lower: Optional[float] = None
    confidence_interval_upper: Optional[float] = None
    model_accuracy: Optional[float] = None

    class Config:
        from_attributes = True


class AlertResponse(BaseModel):
    """Response DTO para alertas"""
    id: int
    sensor_id: str
    timestamp: datetime
    alert_type: str
    severity: str
    message: str
    current_value: Optional[float] = None
    threshold_value: Optional[float] = None
    why: Optional[str] = None
    what_it_means: Optional[str] = None
    recommendations: Optional[str] = None
    is_resolved: bool

    class Config:
        from_attributes = True


class DashboardStatsResponse(BaseModel):
    """Response DTO para estadísticas del dashboard"""
    current_potencia: float
    current_voltaje: float
    current_corriente: float
    energia_hora_actual: float
    energia_dia_actual: float
    costo_dia_actual: float
    total_lecturas: int
    alertas_activas: int
    consumo_promedio_24h: float
    pico_consumo_24h: float


class AggregatedPeriodData(BaseModel):
    """DTO para datos agregados por periodo"""
    period_start: str
    period_end: str
    period_label: str
    total_energia_kwh: float
    total_costo: float
    avg_potencia: float
    max_potencia: float
    min_potencia: float
    std_potencia: float
    avg_voltaje: float
    std_voltaje: float
    avg_corriente: float
    max_corriente: float
    anomalies_count: int
    readings_count: int


class GeneralStatsData(BaseModel):
    """DTO para estadísticas generales"""
    total_energia_kwh: float
    total_costo: float
    avg_potencia: float
    max_potencia: float
    min_potencia: float
    std_potencia: float
    avg_voltaje: float
    avg_corriente: float
    total_anomalies: int
    anomaly_percentage: float
    peak_consumption_time: str
    lowest_consumption_time: str


class ReportSummary(BaseModel):
    """DTO para resumen ejecutivo del reporte"""
    total_energia_kwh: float
    total_costo_usd: float
    consumo_promedio_watts: float
    tendencia: str
    variacion_porcentual: float
    eficiencia_energetica: str
    recomendaciones: List[str]


class ConsumptionReportResponse(BaseModel):
    """Response DTO para reporte de consumo completo"""
    sensor_id: str
    period_type: str
    start_date: str
    end_date: str
    total_readings: int
    general_statistics: GeneralStatsData
    aggregated_data: List[AggregatedPeriodData]
    summary: ReportSummary