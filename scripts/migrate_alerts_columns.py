"""
Script de migración para actualizar las columnas de explicaciones en la tabla alerts.
Aumenta el tamaño de las columnas why, what_it_means y recommendations.
"""
import sys
import os

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.infrastructure.database import engine

def migrate_alerts_table():
    """Actualiza las columnas de la tabla alerts"""

    migration_queries = [
        # Aumentar tamaño de columna 'why' de 500 a 1000 caracteres
        "ALTER TABLE alerts ALTER COLUMN why TYPE VARCHAR(1000);",

        # Aumentar tamaño de columna 'what_it_means' de 500 a 1000 caracteres
        "ALTER TABLE alerts ALTER COLUMN what_it_means TYPE VARCHAR(1000);",

        # Aumentar tamaño de columna 'recommendations' de 1000 a 2000 caracteres
        "ALTER TABLE alerts ALTER COLUMN recommendations TYPE VARCHAR(2000);"
    ]

    print("🔄 Iniciando migración de tabla 'alerts'...")

    try:
        with engine.connect() as connection:
            for query in migration_queries:
                print(f"   Ejecutando: {query}")
                connection.execute(text(query))
                connection.commit()

        print("✅ Migración completada exitosamente!")
        print("   - why: VARCHAR(500) -> VARCHAR(1000)")
        print("   - what_it_means: VARCHAR(500) -> VARCHAR(1000)")
        print("   - recommendations: VARCHAR(1000) -> VARCHAR(2000)")

    except Exception as e:
        print(f"❌ Error durante la migración: {e}")
        print("   Si el error indica que las columnas ya tienen el tamaño correcto, puedes ignorarlo.")
        return False

    return True

if __name__ == "__main__":
    success = migrate_alerts_table()
    sys.exit(0 if success else 1)
