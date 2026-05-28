"""
Script para monitorear el progreso de acumulación de datos.
"""
import sys
import os
import time

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.infrastructure.database import SessionLocal
from app.domain.models import SensorReading


def monitor_progress():
    """
    Monitorea el progreso hasta llegar a 200 lecturas.
    """
    target = 200

    print("=" * 80)
    print("MONITOR DE PROGRESO - Acumulación de Datos con Patrones")
    print("=" * 80)
    print(f"\nObjetivo: {target} lecturas (mínimo para entrenar el modelo)")
    print("Frecuencia: 1 lectura cada 10 segundos")
    print(f"Tiempo estimado: {target * 10 / 60:.1f} minutos\n")
    print("Presiona Ctrl+C para salir\n")

    try:
        while True:
            db = SessionLocal()
            try:
                count = db.query(SensorReading).count()

                if count == 0:
                    print("⏳ Esperando primera lectura...")
                else:
                    percentage = (count / target) * 100
                    bar_length = 50
                    filled_length = int(bar_length * count // target)
                    bar = '█' * filled_length + '░' * (bar_length - filled_length)

                    # Obtener última lectura
                    last_reading = db.query(SensorReading).order_by(
                        SensorReading.timestamp.desc()
                    ).first()

                    last_power = last_reading.potencia if last_reading else 0

                    print(f"\r[{bar}] {count}/{target} lecturas ({percentage:.1f}%) | Última: {last_power:.1f}W", end='', flush=True)

                    if count >= target:
                        print("\n\n✅ ¡OBJETIVO ALCANZADO!")
                        print(f"\nSe han acumulado {count} lecturas.")
                        print("\n📋 PRÓXIMO PASO:")
                        print("   python scripts/retrain_ml_model.py")
                        print("\nEsto re-entrenará el modelo con los nuevos datos con patrones.")
                        break

            finally:
                db.close()

            time.sleep(2)  # Actualizar cada 2 segundos

    except KeyboardInterrupt:
        print("\n\n⏸️  Monitoreo detenido.")
        print(f"Progreso actual: {count}/{target} lecturas")


if __name__ == "__main__":
    monitor_progress()
