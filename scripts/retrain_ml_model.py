"""
Script para re-entrenar el modelo ML con los datos actuales de la base de datos.
Optimiza el modelo para que funcione de la mejor manera posible.
"""
import sys
import os

# Añadir el directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.infrastructure.database import SessionLocal
from app.domain.models import SensorReading
from app.services.ml_service import MLPredictionService
import pandas as pd


def retrain_model():
    """
    Re-entrena el modelo ML con los datos actuales de la BD.
    """
    print("=" * 80)
    print("RE-ENTRENAMIENTO DEL MODELO DE MACHINE LEARNING")
    print("=" * 80)

    # 1. Cargar datos de la BD
    print("\n1. Cargando datos desde la base de datos...")
    db = SessionLocal()
    try:
        readings = db.query(SensorReading).order_by(SensorReading.timestamp).all()

        if len(readings) < 100:
            print(f"⚠️  ERROR: Solo hay {len(readings)} lecturas en la BD.")
            print("   Se necesitan al menos 100 lecturas para entrenar el modelo.")
            return

        print(f"✓ Cargadas {len(readings)} lecturas")

        # Convertir a DataFrame
        data = {
            'timestamp': [r.timestamp for r in readings],
            'voltaje': [r.voltaje for r in readings],
            'corriente': [r.corriente for r in readings],
            'potencia': [r.potencia for r in readings]
        }
        df = pd.DataFrame(data)

    finally:
        db.close()

    # 2. Mostrar estadísticas
    print("\n2. Estadísticas de los datos:")
    print(f"   - Total de registros: {len(df)}")
    print(f"   - Rango temporal: {df['timestamp'].min()} a {df['timestamp'].max()}")
    print(f"   - Potencia promedio: {df['potencia'].mean():.2f} W")
    print(f"   - Potencia min/max: {df['potencia'].min():.2f} W / {df['potencia'].max():.2f} W")
    print(f"   - Desviación estándar: {df['potencia'].std():.2f} W")

    # 3. Entrenar el modelo
    print("\n3. Entrenando modelo con Gradient Boosting optimizado...")
    ml_service = MLPredictionService()

    metrics = ml_service.train(df)

    # 4. Mostrar resultados
    print("\n" + "=" * 80)
    print("RESULTADOS DEL ENTRENAMIENTO")
    print("=" * 80)

    print("\n📊 Métricas en conjunto de ENTRENAMIENTO:")
    train_metrics = metrics['train_metrics']
    print(f"   - MAE (Error Absoluto Medio): {train_metrics['mae']:.2f} W")
    print(f"   - RMSE (Error Cuadrático Medio): {train_metrics['rmse']:.2f} W")
    print(f"   - R² Score: {train_metrics['r2']:.4f} ({train_metrics['r2']*100:.2f}%)")
    print(f"   - MAPE (Error Porcentual): {train_metrics['mape']:.2f}%")

    print("\n📊 Métricas en conjunto de PRUEBA (datos no vistos):")
    test_metrics = metrics['test_metrics']
    print(f"   - MAE (Error Absoluto Medio): {test_metrics['mae']:.2f} W")
    print(f"   - RMSE (Error Cuadrático Medio): {test_metrics['rmse']:.2f} W")
    print(f"   - R² Score: {test_metrics['r2']:.4f} ({test_metrics['r2']*100:.2f}%)")
    print(f"   - MAPE (Error Porcentual): {test_metrics['mape']:.2f}%")

    print(f"\n📈 Información del modelo:")
    print(f"   - Features utilizados: {metrics['feature_count']}")
    print(f"   - Muestras de entrenamiento: {metrics['training_samples']}")
    print(f"   - Muestras de prueba: {metrics['test_samples']}")

    # 5. Evaluación de calidad
    print("\n" + "=" * 80)
    print("EVALUACIÓN DE CALIDAD")
    print("=" * 80)

    r2_test = test_metrics['r2']

    if r2_test >= 0.90:
        print("✅ EXCELENTE: El modelo tiene una precisión muy alta (R² >= 90%)")
    elif r2_test >= 0.75:
        print("✅ BUENO: El modelo tiene una precisión aceptable (R² >= 75%)")
    elif r2_test >= 0.50:
        print("⚠️  REGULAR: El modelo funciona pero tiene margen de mejora (R² >= 50%)")
    else:
        print("❌ BAJO: El modelo necesita más datos o mejor configuración (R² < 50%)")

    mae_percentage = (test_metrics['mae'] / df['potencia'].mean()) * 100
    print(f"\nError relativo al promedio: {mae_percentage:.2f}%")

    if mae_percentage < 10:
        print("✅ Error muy bajo (< 10% del valor promedio)")
    elif mae_percentage < 20:
        print("✅ Error aceptable (< 20% del valor promedio)")
    else:
        print("⚠️  Error alto (>= 20% del valor promedio)")

    print("\n" + "=" * 80)
    print("✓ MODELO RE-ENTRENADO Y GUARDADO EXITOSAMENTE")
    print("=" * 80)
    print("\nEl modelo está listo para hacer predicciones con los datos actuales.")
    print("Las predicciones ahora estarán basadas en los patrones reales del sistema.")


if __name__ == "__main__":
    retrain_model()
