from sqlalchemy import Column, Integer, Float, DateTime, String, Index, Boolean
from sqlalchemy.sql import func
from datetime import datetime
from app.infrastructure.database import Base


class SensorReading(Base):
    """
    Modelo para almacenar lecturas de sensores eléctricos.
    Optimizado para series temporales con índices en timestamp.
    """
    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    timestamp = Column(DateTime, nullable=False, index=True, default=datetime.now)

    # Mediciones eléctricas
    voltaje = Column(Float, nullable=False)  # Voltios (V)
    corriente = Column(Float, nullable=False)  # Amperios (A)
    potencia = Column(Float, nullable=False)  # Watts (W)

    # Métricas calculadas
    energia_kwh = Column(Float, nullable=True)  # kWh acumulado
    factor_potencia = Column(Float, nullable=True)  # Power Factor
    costo_estimado = Column(Float, nullable=True)  # Costo en moneda local

    # Metadata
    is_anomaly = Column(Boolean, default=False)  # Detección de anomalías
    sensor_id = Column(String(50), default="sensor_01", index=True)
    created_at = Column(DateTime, server_default=func.now())

    # Índices compuestos para optimizar consultas por rango de tiempo
    __table_args__ = (
        Index('idx_sensor_timestamp', 'sensor_id', 'timestamp'),
        Index('idx_timestamp_desc', timestamp.desc()),
    )

    def __repr__(self):
        return f"<SensorReading(id={self.id}, timestamp={self.timestamp}, potencia={self.potencia}W)>"


class PredictionModel(Base):
    """
    Modelo para almacenar predicciones de consumo futuro.
    """
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    sensor_id = Column(String(50), nullable=False, index=True)

    # Tiempo de predicción
    prediction_timestamp = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, server_default=func.now())

    # Predicciones
    predicted_potencia = Column(Float, nullable=False)  # Watts predichos
    predicted_energia_kwh = Column(Float, nullable=True)  # kWh predicho
    confidence_interval_lower = Column(Float, nullable=True)
    confidence_interval_upper = Column(Float, nullable=True)

    # Metadata del modelo
    model_version = Column(String(50), nullable=True)
    model_accuracy = Column(Float, nullable=True)

    __table_args__ = (
        Index('idx_prediction_time', 'sensor_id', 'prediction_timestamp'),
    )

    def __repr__(self):
        return f"<Prediction(timestamp={self.prediction_timestamp}, potencia={self.predicted_potencia}W)>"


class Alert(Base):
    """
    Modelo para almacenar alertas de consumo anormal.
    """
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    sensor_id = Column(String(50), nullable=False, index=True)

    timestamp = Column(DateTime, nullable=False, default=datetime.now)
    alert_type = Column(String(50), nullable=False)  # 'high_consumption', 'anomaly', 'voltage_spike'
    severity = Column(String(20), nullable=False)  # 'low', 'medium', 'high', 'critical'

    # Detalles
    message = Column(String(500), nullable=False)
    current_value = Column(Float, nullable=True)
    threshold_value = Column(Float, nullable=True)

    # Explicaciones detalladas
    why = Column(String(1000), nullable=True)  # Por qué ocurrió
    what_it_means = Column(String(1000), nullable=True)  # Qué significa
    recommendations = Column(String(2000), nullable=True)  # Recomendaciones

    # Estado
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        Index('idx_alerts_unresolved', 'sensor_id', 'is_resolved', 'severity'),
    )

    def __repr__(self):
        return f"<Alert(type={self.alert_type}, severity={self.severity}, resolved={self.is_resolved})>"
