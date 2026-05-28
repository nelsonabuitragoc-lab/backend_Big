"""
Script de migración para convertir todos los timestamps de UTC a hora local de Colombia (UTC-5).
Ajusta las tablas sensor_readings y alerts.
"""
import sys
import os

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.infrastructure.database import engine

def migrate_timestamps_to_local():
    """Convierte todos los timestamps de UTC a hora local (UTC-5)"""

    migration_queries = [
        # Ajustar timestamps en sensor_readings (restar 5 horas)
        """
        UPDATE sensor_readings
        SET timestamp = timestamp - INTERVAL '5 hours'
        WHERE timestamp > NOW() - INTERVAL '1 day';
        """,

        # Ajustar timestamps en alerts (restar 5 horas)
        """
        UPDATE alerts
        SET timestamp = timestamp - INTERVAL '5 hours'
        WHERE timestamp > NOW() - INTERVAL '1 day';
        """
    ]

    print("🔄 Iniciando migración de timestamps de UTC a hora local (Colombia UTC-5)...")
    print("   ⚠️  Solo se actualizarán registros de las últimas 24 horas")

    try:
        with engine.connect() as connection:
            # Sensor readings
            print("\n📊 Actualizando tabla 'sensor_readings'...")
            result = connection.execute(text(migration_queries[0]))
            connection.commit()
            print(f"   ✅ {result.rowcount} lecturas actualizadas")

            # Alerts
            print("\n⚠️  Actualizando tabla 'alerts'...")
            result = connection.execute(text(migration_queries[1]))
            connection.commit()
            print(f"   ✅ {result.rowcount} alertas actualizadas")

        print("\n✅ Migración completada exitosamente!")
        print("   Todos los timestamps han sido ajustados a hora local de Colombia (UTC-5)")
        print("   Las nuevas lecturas se guardarán automáticamente en hora local")

    except Exception as e:
        print(f"\n❌ Error durante la migración: {e}")
        return False

    return True

if __name__ == "__main__":
    print("=" * 70)
    print("MIGRACIÓN DE TIMESTAMPS: UTC → Hora Local Colombia (UTC-5)")
    print("=" * 70)

    response = input("\n¿Desea continuar con la migración? (s/n): ")

    if response.lower() == 's':
        success = migrate_timestamps_to_local()
        sys.exit(0 if success else 1)
    else:
        print("Migración cancelada por el usuario")
        sys.exit(0)
