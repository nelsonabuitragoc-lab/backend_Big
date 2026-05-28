#!/usr/bin/env python3
"""
Script para actualizar los datos seed que tienen sensor_id='sensor_01_seed'
para que usen sensor_id='sensor_01' (mismo que el simulador).
"""
import sys
import os

# Agregar el directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.infrastructure.database import SessionLocal
from app.domain.models import SensorReading
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def update_sensor_ids():
    """
    Actualiza todos los registros con sensor_id='sensor_01_seed' a 'sensor_01'.
    """
    db = SessionLocal()

    try:
        # Contar registros con sensor_id_seed
        seed_count = db.query(SensorReading)\
            .filter(SensorReading.sensor_id == 'sensor_01_seed')\
            .count()

        if seed_count == 0:
            logger.info("No hay registros con sensor_id='sensor_01_seed'. No se requieren cambios.")
            return

        logger.info(f"Encontrados {seed_count} registros con sensor_id='sensor_01_seed'")
        logger.info("Actualizando a sensor_id='sensor_01'...")

        # Actualizar todos los registros
        updated = db.query(SensorReading)\
            .filter(SensorReading.sensor_id == 'sensor_01_seed')\
            .update({SensorReading.sensor_id: 'sensor_01'})

        db.commit()

        logger.info("="*50)
        logger.info(f"✓ Actualización completada!")
        logger.info(f"  Registros actualizados: {updated}")
        logger.info(f"  Nuevo sensor_id: sensor_01")
        logger.info("="*50)

        # Verificar
        total_sensor_01 = db.query(SensorReading)\
            .filter(SensorReading.sensor_id == 'sensor_01')\
            .count()

        logger.info(f"\nTotal de registros con sensor_id='sensor_01': {total_sensor_01}")

    except Exception as e:
        logger.error(f"Error durante la actualización: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    logger.info("Iniciando actualización de sensor_id...")
    update_sensor_ids()
