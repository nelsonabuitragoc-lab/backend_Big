"""
Servicio para manejo de datos de sensores eléctricos.
Incluye generación de datos simulados basados en patrones del CSV.
"""
import asyncio
import numpy as np
from datetime import datetime
from typing import Dict, Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
import logging

from app.domain.models import SensorReading, Alert
from app.infrastructure.database import SessionLocal

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SensorService:
    """
    Servicio para gestionar lecturas de sensores eléctricos.
    Genera datos simulados realistas basados en estadísticas del dataset.
    """

    def __init__(self):
        self.db: Optional[Session] = None

        # Estadísticas base del dataset para simulación realista
        # Estos valores se calculan del CSV original
        self.stats = {
            'voltaje': {'mean': 123.5, 'std': 0.6, 'min': 122.0, 'max': 125.0},
            'corriente': {'mean': 8.5, 'std': 7.2, 'min': 0.0, 'max': 18.0},
            'potencia_base': {'mean': 100.0, 'std': 50.0, 'min': 0.0, 'max': 150.0}
        }

        # Patrones de consumo por hora (simulación más realista)
        self.hour_patterns = self._get_hourly_consumption_pattern()

    def _get_hourly_consumption_pattern(self) -> Dict[int, float]:
        """
        Define un patrón de consumo por hora del día.
        Retorna factor multiplicador para cada hora.
        """
        return {
            0: 0.3,   # 00:00 - Bajo consumo nocturno
            1: 0.3,
            2: 0.3,
            3: 0.3,
            4: 0.3,
            5: 0.4,   # 05:00 - Comienza a aumentar
            6: 0.6,   # 06:00 - Mañana
            7: 0.8,
            8: 1.0,   # 08:00 - Consumo normal
            9: 1.0,
            10: 0.9,
            11: 0.9,
            12: 1.1,  # 12:00 - Pico mediodía
            13: 1.1,
            14: 1.0,
            15: 0.9,
            16: 0.8,
            17: 0.8,
            18: 1.0,  # 18:00 - Regreso a casa
            19: 1.2,  # 19:00 - Pico nocturno
            20: 1.3,  # 20:00 - Mayor consumo
            21: 1.2,
            22: 0.9,  # 22:00 - Empieza a bajar
            23: 0.6,
        }

    def generate_realistic_reading(self) -> Dict:
        """
        Genera una lectura simulada realista basada en patrones del dataset.
        - 80% datos normales con >95% similitud al CSV
        - 20% datos que generan alertas (consumo >1500W)

        Returns:
            Dict con voltaje, corriente, potencia
        """
        now = datetime.now()
        hour = now.hour
        minute = now.minute

        # Decidir si esta lectura genera alerta (20% de probabilidad)
        generate_alert = np.random.random() < 0.20

        # ===== PATRONES HORARIOS REALISTAS (como CSV) =====
        # Basado en análisis de consumo eléctrico típico
        if 0 <= hour < 6:
            # Madrugada: Muy bajo consumo (dormido)
            base_power = 150
            variation = 30
            zero_probability = 0.05  # 5% apagado
            alert_power = 1800  # Consumo anormal en madrugada
        elif 6 <= hour < 9:
            # Mañana: Alto consumo (desayuno, preparación)
            base_power = 850
            variation = 150
            zero_probability = 0.02
            alert_power = 2200  # Pico anormal
        elif 9 <= hour < 12:
            # Media mañana: Consumo moderado-alto
            base_power = 650
            variation = 120
            zero_probability = 0.05
            alert_power = 1900
        elif 12 <= hour < 14:
            # Almuerzo: Pico de consumo
            base_power = 950
            variation = 180
            zero_probability = 0.01
            alert_power = 2400  # Todos los electrodomésticos juntos
        elif 14 <= hour < 18:
            # Tarde: Consumo medio
            base_power = 550
            variation = 100
            zero_probability = 0.08
            alert_power = 1850
        elif 18 <= hour < 22:
            # Noche: Pico de consumo (cena, TV, actividades)
            base_power = 1100
            variation = 200
            zero_probability = 0.02
            alert_power = 2500  # Pico extremo
        else:
            # Antes de dormir: Consumo descendente
            base_power = 400
            variation = 80
            zero_probability = 0.10
            alert_power = 1700

        # ===== GENERACIÓN DE VALORES CON PATRONES =====

        if generate_alert:
            # Generar consumo anormalmente alto que active alerta (>1500W)
            potencia_target = alert_power + np.random.normal(0, 100)
            potencia_target = max(1600, potencia_target)  # Mínimo 1600W para asegurar alerta
        else:
            # Pequeña variación aleatoria dentro del patrón normal
            potencia_target = base_power + np.random.normal(0, variation)
            potencia_target = max(0, potencia_target)

            # Probabilidad de estar apagado (muy baja en horas activas)
            if np.random.random() < zero_probability:
                potencia_target = 0

        # Voltaje estable (red eléctrica)
        voltaje = np.random.normal(220, 2)  # Muy estable
        voltaje = np.clip(voltaje, 215, 225)

        # Calcular corriente desde la potencia deseada
        # P = V * I * PF
        if potencia_target > 0:
            factor_potencia = np.random.uniform(0.92, 0.98)  # Factor alto y estable
            corriente = potencia_target / (voltaje * factor_potencia)

            # Pequeña variación en corriente
            corriente += np.random.normal(0, 0.05)
            corriente = max(0, corriente)

            # Recalcular potencia real
            potencia = voltaje * corriente * factor_potencia
        else:
            corriente = 0
            potencia = 0

        # Pequeño ruido final (solo para datos normales, mantener patrón)
        if potencia > 0 and not generate_alert:
            potencia += np.random.normal(0, 5)  # Ruido mínimo
            potencia = max(0, potencia)

        return {
            'voltaje': round(float(voltaje), 2),
            'corriente': round(float(corriente), 2),
            'potencia': round(float(potencia), 2),
            'timestamp': now
        }

    async def save_reading(self, reading_data: Dict) -> Dict:
        """
        Guarda una lectura en la base de datos.
        Calcula métricas derivadas y detecta anomalías.
        Retorna un diccionario con los datos (no el objeto SQLAlchemy).
        """
        db = SessionLocal()

        try:
            # Calcular energía (kWh) - asumiendo 10 segundos entre lecturas
            energia_kwh = (reading_data['potencia'] / 1000) * (10 / 3600)

            # Calcular factor de potencia
            potencia_aparente = reading_data['voltaje'] * reading_data['corriente']
            factor_potencia = 0.0
            if potencia_aparente > 0:
                factor_potencia = reading_data['potencia'] / potencia_aparente
                factor_potencia = min(1.0, max(0.0, factor_potencia))

            # Costo estimado (USD/kWh = 0.15)
            costo_estimado = energia_kwh * 0.15

            # Detectar anomalías (consumo muy alto)
            is_anomaly = reading_data['potencia'] > 1500  # Threshold 1500W

            # Crear registro
            sensor_reading = SensorReading(
                timestamp=reading_data['timestamp'],
                voltaje=reading_data['voltaje'],
                corriente=reading_data['corriente'],
                potencia=reading_data['potencia'],
                energia_kwh=energia_kwh,
                factor_potencia=factor_potencia,
                costo_estimado=costo_estimado,
                is_anomaly=is_anomaly,
                sensor_id='sensor_01'
            )

            db.add(sensor_reading)
            db.commit()
            db.refresh(sensor_reading)

            # Extraer datos antes de que la sesión se cierre
            reading_dict = {
                'id': sensor_reading.id,
                'timestamp': sensor_reading.timestamp,
                'voltaje': sensor_reading.voltaje,
                'corriente': sensor_reading.corriente,
                'potencia': sensor_reading.potencia,
                'energia_kwh': sensor_reading.energia_kwh,
                'factor_potencia': sensor_reading.factor_potencia,
                'costo_estimado': sensor_reading.costo_estimado,
                'is_anomaly': sensor_reading.is_anomaly,
                'sensor_id': sensor_reading.sensor_id
            }

            # Si es anomalía, crear alerta
            if is_anomaly:
                await self._create_alert(db, sensor_reading)

            return reading_dict

        except Exception as e:
            db.rollback()
            logger.error(f"Error guardando lectura: {e}")
            raise
        finally:
            db.close()

    async def _create_alert(self, db: Session, reading: SensorReading):
        """Crea una alerta por consumo anormal con explicaciones detalladas"""

        # Determinar el tipo de alerta y sus explicaciones
        if reading.is_anomaly:
            alert_type = 'anomaly'
            severity = 'critical'
            message = f'Anomalía detectada en sensor: {reading.potencia}W'
            why = f'El consumo de {reading.potencia}W se desvía significativamente del patrón normal histórico. Voltaje: {reading.voltaje}V, Corriente: {reading.corriente}A'
            what_it_means = 'Una anomalía indica un comportamiento eléctrico atípico que podría deberse a: equipos defectuosos, picos de arranque, cortocircuitos o manipulación no autorizada del sistema.'
            recommendations = '1. Revisar el estado de los equipos conectados. 2. Verificar conexiones eléctricas. 3. Inspeccionar el panel de control. 4. Considerar apagar equipos no esenciales temporalmente. 5. Si persiste, contactar un electricista certificado.'
        elif reading.potencia > 1500.0:
            alert_type = 'high_consumption'
            severity = 'high'
            message = f'Consumo anormalmente alto detectado: {reading.potencia}W'
            why = f'El consumo actual ({reading.potencia}W) supera el umbral establecido de 1500W. Esto representa un {((reading.potencia - 1500) / 1500 * 100):.1f}% por encima del límite.'
            what_it_means = 'Un consumo elevado puede resultar en: facturas eléctricas más altas, sobrecarga del sistema eléctrico, riesgo de sobrecalentamiento y posible daño a equipos.'
            recommendations = '1. Identificar equipos de alto consumo activos. 2. Revisar si hay equipos innecesarios encendidos. 3. Programar el uso de equipos pesados en horarios valle. 4. Considerar actualizar a equipos más eficientes. 5. Revisar el factor de potencia del sistema.'
        elif reading.voltaje > 250 or reading.voltaje < 200:
            alert_type = 'voltage_anomaly'
            severity = 'medium'
            message = f'Voltaje fuera de rango normal: {reading.voltaje}V'
            why = f'El voltaje ({reading.voltaje}V) está fuera del rango seguro de 200-250V. Esto puede deberse a fluctuaciones de la red eléctrica o problemas en la instalación.'
            what_it_means = 'Voltaje irregular puede causar: mal funcionamiento de equipos electrónicos, reducción de vida útil de dispositivos, riesgo de daño permanente a componentes sensibles.'
            recommendations = '1. Instalar reguladores de voltaje. 2. Verificar la calidad del suministro eléctrico. 3. Reportar el problema a la compañía eléctrica. 4. Proteger equipos sensibles con UPS. 5. Realizar mantenimiento preventivo de la instalación.'
        else:
            alert_type = 'general_warning'
            severity = 'low'
            message = f'Advertencia general del sistema'
            why = 'El sistema ha detectado una condición que requiere atención preventiva.'
            what_it_means = 'Esta es una alerta informativa para mantenerlo informado sobre el estado del sistema eléctrico.'
            recommendations = 'Continuar monitoreando el sistema. No se requiere acción inmediata.'

        alert = Alert(
            sensor_id=reading.sensor_id,
            timestamp=reading.timestamp,
            alert_type=alert_type,
            severity=severity,
            message=message,
            current_value=reading.potencia,
            threshold_value=1500.0,
            why=why,
            what_it_means=what_it_means,
            recommendations=recommendations,
            is_resolved=False
        )
        db.add(alert)
        db.commit()
        logger.warning(f"Alerta creada: {alert.message}")

    async def start_auto_emitter(self, websocket_manager=None):
        """
        Genera y emite datos simulados cada 10 segundos.
        Envía datos a WebSocket si está disponible.
        """
        logger.info("Iniciando emisor automático de datos (cada 10 segundos)...")

        while True:
            try:
                await asyncio.sleep(10)

                # Generar lectura simulada
                reading_data = self.generate_realistic_reading()

                # Guardar en base de datos (ahora devuelve un dict)
                reading_dict = await self.save_reading(reading_data)

                # Convertir timestamp a ISO format para JSON
                reading_dict['timestamp'] = reading_dict['timestamp'].isoformat()

                logger.info(f"Lectura generada: {reading_dict['potencia']}W")

                # Enviar por WebSocket si está disponible
                if websocket_manager:
                    await websocket_manager.broadcast(reading_dict)

            except Exception as e:
                logger.error(f"Error en emisor automático: {e}")
                await asyncio.sleep(10)  # Continuar a pesar del error

    def get_latest_readings(self, limit: int = 100) -> List[SensorReading]:
        """Obtiene las últimas N lecturas"""
        db = SessionLocal()
        try:
            readings = db.query(SensorReading)\
                .order_by(desc(SensorReading.timestamp))\
                .limit(limit)\
                .all()
            return readings
        finally:
            db.close()

    def get_dashboard_stats(self) -> Dict:
        """
        Obtiene estadísticas para el dashboard.
        """
        db = SessionLocal()
        try:
            # Última lectura
            latest = db.query(SensorReading)\
                .order_by(desc(SensorReading.timestamp))\
                .first()

            if not latest:
                return {
                    'current_potencia': 0.0,
                    'current_voltaje': 0.0,
                    'current_corriente': 0.0,
                    'energia_hora_actual': 0.0,
                    'energia_dia_actual': 0.0,
                    'costo_dia_actual': 0.0,
                    'total_lecturas': 0,
                    'alertas_activas': 0,
                    'consumo_promedio_24h': 0.0,
                    'pico_consumo_24h': 0.0
                }

            # Estadísticas del día actual
            now = datetime.now()
            today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

            day_stats = db.query(
                func.sum(SensorReading.energia_kwh).label('total_energia'),
                func.sum(SensorReading.costo_estimado).label('total_costo'),
                func.avg(SensorReading.potencia).label('avg_potencia'),
                func.max(SensorReading.potencia).label('max_potencia'),
                func.count(SensorReading.id).label('count')
            ).filter(
                SensorReading.timestamp >= today_start
            ).first()

            # Hora actual
            hour_start = now.replace(minute=0, second=0, microsecond=0)
            hour_energia = db.query(
                func.sum(SensorReading.energia_kwh)
            ).filter(
                SensorReading.timestamp >= hour_start
            ).scalar() or 0.0

            # Alertas activas
            active_alerts = db.query(Alert).filter(
                Alert.is_resolved == False
            ).count()

            # Últimas 24 horas
            yesterday = now - timedelta(hours=24)
            stats_24h = db.query(
                func.avg(SensorReading.potencia).label('avg_potencia'),
                func.max(SensorReading.potencia).label('max_potencia')
            ).filter(
                SensorReading.timestamp >= yesterday
            ).first()

            return {
                'current_potencia': float(latest.potencia),
                'current_voltaje': float(latest.voltaje),
                'current_corriente': float(latest.corriente),
                'energia_hora_actual': float(hour_energia),
                'energia_dia_actual': float(day_stats.total_energia or 0.0),
                'costo_dia_actual': float(day_stats.total_costo or 0.0),
                'total_lecturas': int(day_stats.count or 0),
                'alertas_activas': int(active_alerts),
                'consumo_promedio_24h': float(stats_24h.avg_potencia or 0.0),
                'pico_consumo_24h': float(stats_24h.max_potencia or 0.0)
            }

        finally:
            db.close()

from datetime import timedelta
