#!/usr/bin/env python3
"""
Script para cargar datos del CSV original como datos seed en la base de datos.
Mantiene los datos del CSV junto con los datos simulados en tiempo real.
"""
import sys
import os
import pandas as pd
from datetime import datetime, timedelta

# Agregar el directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.infrastructure.database import SessionLocal
from app.domain.models import SensorReading
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_csv_data():
    """
    Carga los datos del CSV en la base de datos como datos históricos seed.
    """
    csv_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        'data',
        'sensor_data.csv'
    )

    if not os.path.exists(csv_path):
        logger.error(f"Archivo CSV no encontrado: {csv_path}")
        return

    logger.info(f"Cargando datos desde: {csv_path}")

    # Leer CSV (formato: hora,minuto,segundo,corriente,potencia,voltaje)
    df = pd.read_csv(csv_path, header=None,
                     names=['hora', 'minuto', 'segundo', 'corriente', 'potencia', 'voltaje'])

    logger.info(f"Total de registros en CSV: {len(df)}")

    # Crear sesión de base de datos
    db = SessionLocal()

    try:
        # Verificar cuántos registros totales existen
        total_count = db.query(SensorReading).count()

        logger.info(f"Registros actuales en la base de datos: {total_count}")

        # Buscar si ya hay datos del CSV cargados (verificando por fecha antigua)
        from datetime import datetime, timedelta
        one_week_ago = datetime.now() - timedelta(days=8)
        old_data_count = db.query(SensorReading)\
            .filter(SensorReading.timestamp < one_week_ago)\
            .count()

        if old_data_count > 1000:  # Si ya hay muchos datos antiguos, probablemente el CSV ya fue cargado
            logger.info(f"Ya existen {old_data_count} registros antiguos (probablemente del CSV). Manteniendo...")
            logger.info("Saliendo sin cambios.")
            return

        # Fecha base: una semana atrás desde hoy
        base_date = datetime.now() - timedelta(days=7)

        # Convertir y cargar datos
        inserted = 0
        errors = 0

        for idx, row in df.iterrows():
            try:
                # Crear timestamp basado en hora:minuto:segundo del CSV
                timestamp = base_date.replace(
                    hour=int(row['hora']),
                    minute=int(row['minuto']),
                    second=int(row['segundo']),
                    microsecond=0
                )

                # Avanzar días si es necesario
                if idx > 0 and row['hora'] < df.iloc[idx-1]['hora']:
                    base_date += timedelta(days=1)
                    timestamp = base_date.replace(
                        hour=int(row['hora']),
                        minute=int(row['minuto']),
                        second=int(row['segundo']),
                        microsecond=0
                    )

                # Calcular métricas derivadas
                voltaje = float(row['voltaje'])
                corriente = float(row['corriente'])
                potencia = float(row['potencia'])

                # Energía en kWh (asumiendo 10 segundos entre lecturas)
                energia_kwh = (potencia / 1000) * (10 / 3600)

                # Factor de potencia
                potencia_aparente = voltaje * corriente
                if potencia_aparente > 0:
                    factor_potencia = potencia / potencia_aparente
                else:
                    factor_potencia = 0.0

                # Costo estimado ($0.15 por kWh)
                costo_estimado = energia_kwh * 0.15

                # Detección de anomalía simple
                is_anomaly = potencia > 1500

                # Crear registro
                reading = SensorReading(
                    timestamp=timestamp,
                    voltaje=voltaje,
                    corriente=corriente,
                    potencia=potencia,
                    energia_kwh=energia_kwh,
                    factor_potencia=factor_potencia,
                    costo_estimado=costo_estimado,
                    is_anomaly=is_anomaly,
                    sensor_id='sensor_01'  # Mismo sensor que el simulador
                )

                db.add(reading)
                inserted += 1

                # Commit cada 100 registros para optimizar
                if inserted % 100 == 0:
                    db.commit()
                    logger.info(f"Progreso: {inserted}/{len(df)} registros insertados...")

            except Exception as e:
                logger.error(f"Error procesando registro {idx}: {e}")
                errors += 1
                continue

        # Commit final
        db.commit()

        logger.info("="*50)
        logger.info(f"✓ Carga de datos seed completada!")
        logger.info(f"  Total CSV: {len(df)}")
        logger.info(f"  Insertados: {inserted}")
        logger.info(f"  Errores: {errors}")
        logger.info(f"  Sensor ID: sensor_01")
        logger.info("="*50)

        # Mostrar estadísticas
        total_readings = db.query(SensorReading)\
            .filter(SensorReading.sensor_id == 'sensor_01')\
            .count()

        # Contar datos antiguos (del CSV) vs recientes (simulados)
        one_week_ago = datetime.now() - timedelta(days=8)
        csv_readings = db.query(SensorReading)\
            .filter(SensorReading.sensor_id == 'sensor_01')\
            .filter(SensorReading.timestamp < one_week_ago)\
            .count()
        simulated_readings = db.query(SensorReading)\
            .filter(SensorReading.sensor_id == 'sensor_01')\
            .filter(SensorReading.timestamp >= one_week_ago)\
            .count()

        logger.info(f"\nEstadísticas de la base de datos (sensor_01):")
        logger.info(f"  Total lecturas: {total_readings}")
        logger.info(f"  Datos históricos (CSV): {csv_readings}")
        logger.info(f"  Datos recientes (simulados): {simulated_readings}")

    except Exception as e:
        logger.error(f"Error durante la carga: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    logger.info("Iniciando carga de datos seed desde CSV...")
    load_csv_data()
