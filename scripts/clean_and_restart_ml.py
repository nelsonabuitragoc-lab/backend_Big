"""
Script para limpiar datos antiguos del CSV y dejar que el modelo aprenda
SOLO de los datos del simulador en tiempo real.

El problema: Los datos del CSV semilla son diferentes a los del simulador,
entonces el modelo aprende patrones incorrectos y no puede predecir.

La solución: Borrar datos del CSV, dejar solo los del simulador en tiempo real,
y re-entrenar el modelo con esos datos.
"""
import sys
import os

# Añadir el directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.infrastructure.database import SessionLocal
from app.domain.models import SensorReading, Alert
from app.services.ml_service import MLPredictionService
import pandas as pd
from datetime import datetime, timedelta


def clean_and_restart():
    """
    Limpia datos antiguos y prepara el sistema para usar solo datos del simulador.
    """
    print("=" * 80)
    print("LIMPIEZA DE DATOS Y REINICIO DEL MODELO ML")
    print("=" * 80)

    db = SessionLocal()

    try:
        # 1. Verificar datos actuales
        print("\n1. Verificando datos actuales...")
        total_readings = db.query(SensorReading).count()
        total_alerts = db.query(Alert).count()

        print(f"   Total de lecturas actuales: {total_readings}")
        print(f"   Total de alertas actuales: {total_alerts}")

        if total_readings == 0:
            print("\n⚠️  No hay datos en la base de datos.")
            print("   Por favor, ejecuta el simulador primero para generar datos.")
            return

        # 2. Analizar origen de los datos
        print("\n2. Analizando origen de los datos...")

        # Los datos del CSV son antiguos (más de 1 día)
        one_day_ago = datetime.now() - timedelta(days=1)
        old_readings = db.query(SensorReading).filter(SensorReading.timestamp < one_day_ago).count()
        new_readings = db.query(SensorReading).filter(SensorReading.timestamp >= one_day_ago).count()

        print(f"   Lecturas antiguas (CSV, >1 día): {old_readings}")
        print(f"   Lecturas nuevas (simulador, <1 día): {new_readings}")

        # 3. Decisión: ¿Borrar datos antiguos?
        if old_readings > 0:
            print(f"\n3. Decisión: Borrar {old_readings} lecturas antiguas del CSV")
            print("   Estas lecturas tienen patrones diferentes al simulador actual.")

            # Borrar lecturas antiguas
            deleted_readings = db.query(SensorReading).filter(SensorReading.timestamp < one_day_ago).delete()
            db.commit()
            print(f"   ✓ Borradas {deleted_readings} lecturas antiguas")

            # Borrar alertas antiguas
            deleted_alerts = db.query(Alert).filter(Alert.timestamp < one_day_ago).delete()
            db.commit()
            print(f"   ✓ Borradas {deleted_alerts} alertas antiguas")

        # 4. Verificar datos restantes
        print("\n4. Verificando datos restantes...")
        remaining_readings = db.query(SensorReading).count()
        print(f"   Lecturas restantes (solo del simulador): {remaining_readings}")

        if remaining_readings < 100:
            print(f"\n⚠️  ADVERTENCIA: Solo hay {remaining_readings} lecturas.")
            print("   Se necesitan al menos 100 lecturas para entrenar el modelo.")
            print("\n📋 INSTRUCCIONES:")
            print("   1. Mantén el simulador corriendo")
            print("   2. Espera a que se acumulen al menos 100 lecturas (~17 minutos)")
            print("   3. Vuelve a ejecutar este script para re-entrenar el modelo")
            return

        # 5. Re-entrenar modelo con datos del simulador
        print("\n5. Re-entrenando modelo con datos SOLO del simulador...")

        # Obtener todos los datos restantes
        all_readings = db.query(SensorReading).order_by(SensorReading.timestamp).all()

        df = pd.DataFrame([
            {
                'timestamp': r.timestamp,
                'voltaje': r.voltaje,
                'corriente': r.corriente,
                'potencia': r.potencia
            }
            for r in all_readings
        ])

        # Estadísticas de los datos
        print(f"\n   📊 Estadísticas de los datos del simulador:")
        print(f"   - Potencia promedio: {df['potencia'].mean():.2f} W")
        print(f"   - Potencia min/max: {df['potencia'].min():.2f} W / {df['potencia'].max():.2f} W")
        print(f"   - Desviación estándar: {df['potencia'].std():.2f} W")

        # Entrenar modelo
        ml_service = MLPredictionService()
        metrics = ml_service.train(df)

        print("\n   ✓ Modelo re-entrenado exitosamente")
        print(f"\n   📈 Métricas del nuevo modelo:")
        print(f"   - R² Score (Test): {metrics['test_metrics']['r2']:.4f} ({metrics['test_metrics']['r2']*100:.2f}%)")
        print(f"   - MAE (Test): {metrics['test_metrics']['mae']:.2f} W")
        print(f"   - RMSE (Test): {metrics['test_metrics']['rmse']:.2f} W")

        # 6. Evaluación de calidad
        print("\n" + "=" * 80)
        print("RESULTADO")
        print("=" * 80)

        r2_test = metrics['test_metrics']['r2']
        mae_test = metrics['test_metrics']['mae']

        if r2_test >= 0.80:
            print("✅ ÉXITO: El modelo ahora funciona correctamente")
            print(f"   Precisión: {r2_test*100:.2f}%")
            print(f"   Error promedio: ±{mae_test:.2f} W")
        elif r2_test >= 0.50:
            print("⚠️  REGULAR: El modelo funciona pero necesita más datos")
            print(f"   Precisión: {r2_test*100:.2f}%")
            print("   Recomendación: Espera a tener más datos del simulador (500+ lecturas)")
        else:
            print("❌ BAJO: Los datos del simulador aún tienen poca correlación")
            print(f"   Precisión: {r2_test*100:.2f}%")
            print("   Esto es normal si el simulador genera datos muy aleatorios")

        print("\n💡 IMPORTANTE:")
        print("   El modelo ahora aprende SOLO de los datos del simulador.")
        print("   A medida que se acumulen más datos, la precisión mejorará.")
        print("   Re-entrena el modelo cada 500-1000 lecturas nuevas.")

    finally:
        db.close()

    print("\n" + "=" * 80)


if __name__ == "__main__":
    clean_and_restart()
