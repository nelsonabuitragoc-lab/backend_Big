"""
Script para resetear la BD y empezar a recopilar datos con los nuevos patrones.
"""
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.infrastructure.database import SessionLocal
from app.domain.models import SensorReading, Alert


def reset_database():
    """
    Borra todos los datos antiguos para empezar de cero con los nuevos patrones.
    """
    print("=" * 80)
    print("RESETEO DE BASE DE DATOS PARA NUEVOS PATRONES")
    print("=" * 80)

    db = SessionLocal()

    try:
        # Contar datos actuales
        total_readings = db.query(SensorReading).count()
        total_alerts = db.query(Alert).count()

        print(f"\n📊 Datos actuales:")
        print(f"   - Lecturas: {total_readings}")
        print(f"   - Alertas: {total_alerts}")

        # Confirmar borrado
        print(f"\n⚠️  ADVERTENCIA: Se borrarán TODOS los datos actuales.")
        print("   Esto es necesario porque los datos antiguos tienen patrones aleatorios.")
        print("   Los nuevos datos tendrán patrones horarios realistas (>95% predecibles).")

        response = input("\n¿Continuar? (escribe 'SI' para confirmar): ")

        if response.strip().upper() != 'SI':
            print("\n❌ Operación cancelada.")
            return

        # Borrar todos los datos
        print(f"\n🗑️  Borrando {total_readings} lecturas...")
        db.query(SensorReading).delete()

        print(f"🗑️  Borrando {total_alerts} alertas...")
        db.query(Alert).delete()

        db.commit()

        print("\n✅ Base de datos limpiada exitosamente.")

        print("\n" + "=" * 80)
        print("PRÓXIMOS PASOS")
        print("=" * 80)
        print("\n1. El simulador ahora generará datos con patrones horarios:")
        print("   - 00:00-06:00: Bajo consumo (~150W)")
        print("   - 06:00-09:00: Pico matutino (~850W)")
        print("   - 12:00-14:00: Pico de almuerzo (~950W)")
        print("   - 18:00-22:00: Pico nocturno (~1100W)")

        print("\n2. Espera a que se acumulen al menos 200 lecturas (~33 minutos)")

        print("\n3. Re-entrena el modelo:")
        print("   python scripts/retrain_ml_model.py")

        print("\n4. Verifica las predicciones en el frontend:")
        print("   - Las líneas deberían estar mucho más cercanas")
        print("   - Error < 50W (vs 180W actual)")
        print("   - Precisión real > 85%")

        print("\n💡 El simulador está corriendo y generando datos cada 10 segundos.")
        print("   Puedes ver el progreso en el Dashboard del frontend.")

    finally:
        db.close()

    print("\n" + "=" * 80)


if __name__ == "__main__":
    reset_database()
