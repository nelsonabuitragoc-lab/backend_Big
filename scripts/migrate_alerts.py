"""
Script para migrar la tabla de alertas añadiendo campos de explicación detallada.
"""
from sqlalchemy import text
from app.infrastructure.database import engine
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def migrate():
    """Añade columnas de explicación a la tabla alerts"""
    logger.info("Iniciando migración de tabla alerts...")

    with engine.connect() as connection:
        try:
            # Añadir columnas si no existen
            logger.info("Añadiendo columna 'why'...")
            connection.execute(text("""
                ALTER TABLE alerts
                ADD COLUMN IF NOT EXISTS why VARCHAR(500);
            """))
            connection.commit()

            logger.info("Añadiendo columna 'what_it_means'...")
            connection.execute(text("""
                ALTER TABLE alerts
                ADD COLUMN IF NOT EXISTS what_it_means VARCHAR(500);
            """))
            connection.commit()

            logger.info("Añadiendo columna 'recommendations'...")
            connection.execute(text("""
                ALTER TABLE alerts
                ADD COLUMN IF NOT EXISTS recommendations VARCHAR(1000);
            """))
            connection.commit()

            logger.info("✅ Migración completada exitosamente")

        except Exception as e:
            logger.error(f"❌ Error durante la migración: {e}")
            raise


if __name__ == "__main__":
    migrate()
