"""
Script para carga inicial de datos desde CSV a PostgreSQL.
Ejecutar al iniciar el proyecto por primera vez.
"""
import sys
import os

# Agregar el directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.infrastructure.database import engine, init_db, Base
from app.domain.models import SensorReading
from app.services.etl_service import ETLService
from app.config.settings import get_settings
from sqlalchemy.orm import sessionmaker
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

settings = get_settings()


def load_data():
    """Carga inicial de datos desde CSV a PostgreSQL"""

    try:
        # 1. Crear todas las tablas
        logger.info("Creando tablas en la base de datos...")
        Base.metadata.create_all(bind=engine)
        logger.info("Tablas creadas exitosamente")

        # 2. Procesar datos con ETL
        logger.info("Iniciando proceso ETL...")
        etl_service = ETLService(csv_path=settings.CSV_DATA_PATH)
        records = etl_service.process_full_etl()

        # 3. Insertar datos en la base de datos
        logger.info("Insertando datos en PostgreSQL...")
        Session = sessionmaker(bind=engine)
        session = Session()

        try:
            # Insertar en lotes para mejor performance
            batch_size = 1000
            total_inserted = 0

            for i in range(0, len(records), batch_size):
                batch = records[i:i + batch_size]

                sensor_readings = [
                    SensorReading(**record) for record in batch
                ]

                session.bulk_save_objects(sensor_readings)
                session.commit()

                total_inserted += len(batch)
                logger.info(f"Insertados {total_inserted}/{len(records)} registros...")

            logger.info(f"✓ Total de {total_inserted} registros insertados exitosamente")

            # 4. Verificar la carga
            count = session.query(SensorReading).count()
            logger.info(f"✓ Verificación: {count} registros en la base de datos")

            # 5. Mostrar estadísticas
            first_record = session.query(SensorReading).first()
            last_record = session.query(SensorReading).order_by(
                SensorReading.timestamp.desc()
            ).first()

            logger.info("=== ESTADÍSTICAS DE CARGA ===")
            logger.info(f"Primer registro: {first_record.timestamp}")
            logger.info(f"Último registro: {last_record.timestamp}")

            avg_potencia = session.query(
                SensorReading
            ).with_entities(
                SensorReading.potencia
            ).all()

            if avg_potencia:
                potencias = [p[0] for p in avg_potencia]
                logger.info(f"Potencia promedio: {sum(potencias)/len(potencias):.2f}W")

        except Exception as e:
            session.rollback()
            logger.error(f"Error al insertar datos: {e}")
            raise
        finally:
            session.close()

        logger.info("=== CARGA INICIAL COMPLETADA EXITOSAMENTE ===")

    except Exception as e:
        logger.error(f"Error en la carga inicial: {e}")
        raise


if __name__ == "__main__":
    logger.info("=== INICIANDO CARGA INICIAL DE DATOS ===")
    load_data()
