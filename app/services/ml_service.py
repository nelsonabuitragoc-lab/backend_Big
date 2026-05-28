"""
Servicio de Machine Learning para predicción de consumo eléctrico.
Utiliza modelos de series temporales y regresión.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from datetime import datetime, timedelta
import joblib
import logging
from typing import List, Dict, Tuple, Optional
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MLPredictionService:
    """
    Servicio de predicción de consumo eléctrico usando Machine Learning.

    Características:
    - Predicción de potencia futura
    - Detección de patrones temporales (hora del día, día de la semana)
    - Cálculo de intervalos de confianza
    - Entrenamiento incremental
    """

    def __init__(self, model_path: str = "models/"):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        self.model_accuracy = 0.0

        # Crear directorio de modelos si no existe
        os.makedirs(model_path, exist_ok=True)

    def create_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Crea features de ingeniería para el modelo.

        Features temporales:
        - Hora del día
        - Día de la semana
        - Fin de semana (boolean)
        - Features cíclicas (sin/cos para hora y día)

        Features de serie temporal:
        - Lag features (valores anteriores)
        - Rolling statistics (media móvil, desviación)
        """
        df = df.copy()

        # Asegurar que timestamp es datetime
        if not pd.api.types.is_datetime64_any_dtype(df['timestamp']):
            df['timestamp'] = pd.to_datetime(df['timestamp'])

        # Features temporales básicas
        df['hour'] = df['timestamp'].dt.hour
        df['minute'] = df['timestamp'].dt.minute
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)

        # Features cíclicas (importante para capturar periodicidad)
        df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
        df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
        df['day_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
        df['day_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)

        # Lag features (valores históricos)
        for lag in [1, 2, 3, 6, 12]:  # 10seg, 20seg, 30seg, 1min, 2min
            df[f'potencia_lag_{lag}'] = df['potencia'].shift(lag)
            df[f'corriente_lag_{lag}'] = df['corriente'].shift(lag)

        # Rolling statistics (ventanas móviles)
        for window in [6, 12, 36]:  # 1min, 2min, 6min
            df[f'potencia_rolling_mean_{window}'] = df['potencia'].rolling(
                window=window, min_periods=1
            ).mean()
            df[f'potencia_rolling_std_{window}'] = df['potencia'].rolling(
                window=window, min_periods=1
            ).std()

        # Features de interacción
        df['voltaje_corriente_interaction'] = df['voltaje'] * df['corriente']

        # Eliminar filas con NaN generados por lag/rolling
        # Usar bfill() y ffill() en lugar de fillna(method=...)
        df = df.bfill().ffill()

        # Si aún quedan NaN, eliminar esas filas
        df = df.dropna()

        return df

    def prepare_data(
        self,
        df: pd.DataFrame,
        target_col: str = 'potencia'
    ) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """
        Prepara datos para entrenamiento: crea features y separa X, y.
        """
        logger.info("Preparando datos para entrenamiento...")

        # Crear features
        df_features = self.create_features(df)

        # Definir columnas de features
        feature_cols = [
            'voltaje', 'corriente',
            'hour', 'minute', 'day_of_week', 'is_weekend',
            'hour_sin', 'hour_cos', 'day_sin', 'day_cos',
            'voltaje_corriente_interaction'
        ]

        # Agregar lag y rolling features
        feature_cols.extend([col for col in df_features.columns if 'lag' in col])
        feature_cols.extend([col for col in df_features.columns if 'rolling' in col])

        X = df_features[feature_cols].values
        y = df_features[target_col].values

        logger.info(f"Features creados: {len(feature_cols)}")
        logger.info(f"Tamaño del dataset: {X.shape}")

        return X, y, feature_cols

    def train(self, df: pd.DataFrame) -> Dict:
        """
        Entrena el modelo de predicción.

        Returns:
            Dict con métricas de entrenamiento
        """
        logger.info("=== INICIANDO ENTRENAMIENTO DEL MODELO ===")

        # Preparar datos
        X, y, feature_names = self.prepare_data(df)

        # Split train/test
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, shuffle=False  # No shuffle para series temporales
        )

        # Escalar features
        logger.info("Escalando features...")
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        # Entrenar modelo (Gradient Boosting es excelente para series temporales)
        logger.info("Entrenando Gradient Boosting Regressor...")
        self.model = GradientBoostingRegressor(
            n_estimators=200,
            learning_rate=0.1,
            max_depth=5,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            verbose=0
        )

        self.model.fit(X_train_scaled, y_train)

        # Predicciones
        y_pred_train = self.model.predict(X_train_scaled)
        y_pred_test = self.model.predict(X_test_scaled)

        # Calcular métricas
        train_metrics = self._calculate_metrics(y_train, y_pred_train, "Train")
        test_metrics = self._calculate_metrics(y_test, y_pred_test, "Test")

        self.model_accuracy = test_metrics['r2']
        self.is_trained = True
        self.feature_names = feature_names

        # Guardar modelo
        self.save_model()

        logger.info("=== ENTRENAMIENTO COMPLETADO ===")

        return {
            'train_metrics': train_metrics,
            'test_metrics': test_metrics,
            'feature_count': len(feature_names),
            'training_samples': len(X_train),
            'test_samples': len(X_test)
        }

    def _calculate_metrics(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        dataset_name: str
    ) -> Dict:
        """Calcula métricas de evaluación"""
        mae = mean_absolute_error(y_true, y_pred)
        mse = mean_squared_error(y_true, y_pred)
        rmse = np.sqrt(mse)
        r2 = r2_score(y_true, y_pred)

        # MAPE (Mean Absolute Percentage Error)
        mape = np.mean(np.abs((y_true - y_pred) / (y_true + 1e-10))) * 100

        logger.info(f"=== {dataset_name} Metrics ===")
        logger.info(f"MAE: {mae:.2f}W")
        logger.info(f"RMSE: {rmse:.2f}W")
        logger.info(f"R²: {r2:.4f}")
        logger.info(f"MAPE: {mape:.2f}%")

        return {
            'mae': float(mae),
            'mse': float(mse),
            'rmse': float(rmse),
            'r2': float(r2),
            'mape': float(mape)
        }

    def predict(
            self,
        df: pd.DataFrame,
        future_steps: int = 1
        ) -> List[Dict]:
        if not self.is_trained:
            raise ValueError("El modelo no ha sido entrenado. Ejecutar train() primero.")

        logger.info(f"Realizando predicciones para {future_steps} pasos futuros...")

        # Mantener una ventana deslizante de valores reales + predichos
        # Necesitamos al menos 36 valores para el rolling window más grande
        window_size = 50
        potencia_history = df['potencia'].values[-window_size:].tolist()
        corriente_history = df['corriente'].values[-window_size:].tolist()
        voltaje_history = df['voltaje'].values[-window_size:].tolist()

        # Tomar el último registro para features temporales base
        df_features = self.create_features(df)
        last_record = df_features.iloc[-1:].copy()
        last_timestamp = pd.to_datetime(df['timestamp'].values[-1])

        predictions = []

        for step in range(future_steps):
            future_timestamp = last_timestamp + timedelta(seconds=10 * (step + 1))
            current_record = last_record.copy()
            current_record['timestamp'] = future_timestamp

            # Actualizar features temporales con el nuevo timestamp
            current_record['hour'] = future_timestamp.hour
            current_record['minute'] = future_timestamp.minute
            current_record['day_of_week'] = future_timestamp.dayofweek
            current_record['is_weekend'] = int(future_timestamp.dayofweek >= 5)
            current_record['hour_sin'] = np.sin(2 * np.pi * future_timestamp.hour / 24)
            current_record['hour_cos'] = np.cos(2 * np.pi * future_timestamp.hour / 24)
            current_record['day_sin'] = np.sin(2 * np.pi * future_timestamp.dayofweek / 7)
            current_record['day_cos'] = np.cos(2 * np.pi * future_timestamp.dayofweek / 7)

            # Actualizar lag features desde el historial real
            potencia_arr = potencia_history
            corriente_arr = corriente_history

            for lag in [1, 2, 3, 6, 12]:
                if len(potencia_arr) >= lag:
                    current_record[f'potencia_lag_{lag}'] = potencia_arr[-lag]
                if len(corriente_arr) >= lag:
                    current_record[f'corriente_lag_{lag}'] = corriente_arr[-lag]

            # Calcular rolling statistics desde el historial real
            for window in [6, 12, 36]:
                if len(potencia_arr) >= window:
                    window_data = potencia_arr[-window:]
                else:
                    window_data = potencia_arr

                current_record[f'potencia_rolling_mean_{window}'] = float(np.mean(window_data))
                std_val = float(np.std(window_data))
                current_record[f'potencia_rolling_std_{window}'] = std_val if not np.isnan(std_val) else 0.0

            # Voltaje e interacción
            current_voltaje = float(np.mean(voltaje_history[-6:]))
            current_record['voltaje'] = current_voltaje
            current_record['corriente'] = potencia_arr[-1] / (current_voltaje * 0.95) if current_voltaje > 0 else 0
            current_record['voltaje_corriente_interaction'] = current_record['voltaje'] * current_record['corriente']

            # Predecir
            X = current_record[self.feature_names].values
            X_scaled = self.scaler.transform(X)
            y_pred = self.model.predict(X_scaled)[0]
            y_pred = max(0, float(y_pred))

            # Intervalo de confianza
            confidence_interval = y_pred * 0.1
            lower_bound = max(0, y_pred - confidence_interval)
            upper_bound = y_pred + confidence_interval

            predictions.append({
                'prediction_timestamp': future_timestamp,
                'predicted_potencia': y_pred,
                'confidence_interval_lower': float(lower_bound),
                'confidence_interval_upper': float(upper_bound),
                'model_accuracy': float(self.model_accuracy)
            })

            # Agregar predicción al historial para que los siguientes pasos la usen como contexto
            potencia_history.append(y_pred)
            estimated_corriente = y_pred / (current_voltaje * 0.95) if current_voltaje > 0 else 0
            corriente_history.append(estimated_corriente)
            voltaje_history.append(current_voltaje)

            # Mantener la ventana deslizante
            if len(potencia_history) > window_size:
                potencia_history = potencia_history[-window_size:]
                corriente_history = corriente_history[-window_size:]
                voltaje_history = voltaje_history[-window_size:]

        return predictions

    def save_model(self):
        """Guarda el modelo y scaler entrenados"""
        model_file = os.path.join(self.model_path, 'energy_model.pkl')
        scaler_file = os.path.join(self.model_path, 'scaler.pkl')
        features_file = os.path.join(self.model_path, 'features.pkl')
        accuracy_file = os.path.join(self.model_path, 'accuracy.pkl')

        joblib.dump(self.model, model_file)
        joblib.dump(self.scaler, scaler_file)
        joblib.dump(self.feature_names, features_file)
        joblib.dump(self.model_accuracy, accuracy_file)

        logger.info(f"Modelo guardado en {model_file}")

    def load_model(self) -> bool:
        """Carga el modelo previamente entrenado"""
        model_file = os.path.join(self.model_path, 'energy_model.pkl')
        scaler_file = os.path.join(self.model_path, 'scaler.pkl')
        features_file = os.path.join(self.model_path, 'features.pkl')
        accuracy_file = os.path.join(self.model_path, 'accuracy.pkl')

        try:
            self.model = joblib.load(model_file)
            self.scaler = joblib.load(scaler_file)
            self.feature_names = joblib.load(features_file)

            # Cargar accuracy si existe, sino usar 0.0
            try:
                self.model_accuracy = joblib.load(accuracy_file)
            except FileNotFoundError:
                self.model_accuracy = 0.0
                logger.warning("Archivo de accuracy no encontrado, usando 0.0")

            self.is_trained = True
            logger.info(f"Modelo cargado exitosamente (accuracy: {self.model_accuracy:.4f})")
            return True
        except FileNotFoundError:
            logger.warning("No se encontró modelo entrenado")
            return False
