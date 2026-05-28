"""
ETL Service para procesamiento de datos de sensores con Dask.
Implementa mejores prácticas de Big Data para limpieza y transformación.
"""
import dask.dataframe as dd
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ETLService:
    """Servicio ETL para procesamiento de datos de sensores eléctricos"""

    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self.costo_kwh = 0.15  # Costo por kWh en USD (ajustable)

    def extract_data(self) -> dd.DataFrame:
        """
        Extrae datos del CSV usando Dask para manejo eficiente de memoria.
        """
        logger.info(f"Extrayendo datos desde {self.csv_path}")

        # Leer CSV con Dask (lazy loading para grandes volúmenes)
        ddf = dd.read_csv(
            self.csv_path,
            names=['hora', 'minuto', 'segundo', 'corriente', 'voltaje', 'potencia'],
            dtype={
                'hora': 'float64',  # Usar float para permitir NA temporalmente
                'minuto': 'float64',
                'segundo': 'float64',
                'corriente': 'float64',
                'voltaje': 'float64',
                'potencia': 'float64'
            },
            blocksize='64MB',  # Procesar en bloques de 64MB
            na_values=['', 'NA', 'N/A', 'nan', 'NaN']  # Valores a considerar como NA
        )

        logger.info(f"Datos extraídos exitosamente")
        return ddf

    def transform_data(self, ddf: dd.DataFrame) -> pd.DataFrame:
        """
        Transforma y limpia los datos aplicando mejores prácticas de Big Data.

        Transformaciones:
        1. Limpieza de datos nulos/inválidos
        2. Creación de timestamp completo
        3. Cálculo de métricas derivadas (energía, factor de potencia, costo)
        4. Detección de anomalías
        5. Normalización de valores
        """
        logger.info("Iniciando transformación de datos...")

        # Convertir a Pandas para transformaciones complejas
        # (En producción con datasets masivos, mantener en Dask)
        df = ddf.compute()

        # 1. LIMPIEZA DE DATOS
        logger.info("Limpiando datos...")

        # Eliminar filas con valores nulos
        initial_count = len(df)
        df = df.dropna()
        logger.info(f"Filas eliminadas por valores nulos: {initial_count - len(df)}")

        # Convertir hora, minuto, segundo a int después de limpiar NA
        df['hora'] = df['hora'].astype(int)
        df['minuto'] = df['minuto'].astype(int)
        df['segundo'] = df['segundo'].astype(int)

        # Eliminar valores negativos (no físicamente posibles)
        df = df[
            (df['voltaje'] >= 0) &
            (df['corriente'] >= 0) &
            (df['potencia'] >= 0)
        ]

        # 2. CREACIÓN DE TIMESTAMP
        logger.info("Creando timestamps...")

        # Fecha base (hoy menos los días del dataset)
        base_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

        df['timestamp'] = df.apply(
            lambda row: base_date + timedelta(
                hours=int(row['hora']),
                minutes=int(row['minuto']),
                seconds=int(row['segundo'])
            ),
            axis=1
        )

        # 3. CÁLCULO DE MÉTRICAS DERIVADAS
        logger.info("Calculando métricas derivadas...")

        # Energía consumida (kWh) - asumiendo intervalos de 10 segundos
        # Energía (kWh) = Potencia (W) * Tiempo (h)
        df['energia_kwh'] = (df['potencia'] / 1000) * (10 / 3600)  # 10 seg a horas

        # Factor de potencia (Power Factor)
        # PF = Potencia Real / Potencia Aparente
        # Potencia Aparente = Voltaje * Corriente
        df['potencia_aparente'] = df['voltaje'] * df['corriente']
        df['factor_potencia'] = np.where(
            df['potencia_aparente'] > 0,
            df['potencia'] / df['potencia_aparente'],
            0
        )
        # Limitar factor de potencia entre 0 y 1
        df['factor_potencia'] = df['factor_potencia'].clip(0, 1)

        # Costo estimado (USD)
        df['costo_estimado'] = df['energia_kwh'] * self.costo_kwh

        # 4. DETECCIÓN DE ANOMALÍAS
        logger.info("Detectando anomalías...")
        df['is_anomaly'] = self._detect_anomalies(df)

        # 5. IDENTIFICADOR DE SENSOR
        df['sensor_id'] = 'sensor_01'

        # 6. ORDENAR POR TIMESTAMP
        df = df.sort_values('timestamp').reset_index(drop=True)

        # 7. ESTADÍSTICAS DE TRANSFORMACIÓN
        logger.info("=== ESTADÍSTICAS DE TRANSFORMACIÓN ===")
        logger.info(f"Total de registros procesados: {len(df)}")
        logger.info(f"Rango de fechas: {df['timestamp'].min()} a {df['timestamp'].max()}")
        logger.info(f"Voltaje promedio: {df['voltaje'].mean():.2f}V")
        logger.info(f"Corriente promedio: {df['corriente'].mean():.2f}A")
        logger.info(f"Potencia promedio: {df['potencia'].mean():.2f}W")
        logger.info(f"Energía total: {df['energia_kwh'].sum():.4f} kWh")
        logger.info(f"Costo total estimado: ${df['costo_estimado'].sum():.2f}")
        logger.info(f"Anomalías detectadas: {df['is_anomaly'].sum()}")
        logger.info(f"Factor de potencia promedio: {df['factor_potencia'].mean():.3f}")

        return df

    def _detect_anomalies(self, df: pd.DataFrame) -> pd.Series:
        """
        Detecta anomalías usando IQR (Interquartile Range) method.
        Más robusto que desviación estándar para datos con outliers.
        """
        anomalies = pd.Series([False] * len(df), index=df.index)

        for column in ['voltaje', 'corriente', 'potencia']:
            Q1 = df[column].quantile(0.25)
            Q3 = df[column].quantile(0.75)
            IQR = Q3 - Q1

            # Límites para detección de outliers (factor 1.5 es estándar)
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR

            # Marcar valores fuera de los límites
            column_anomalies = (df[column] < lower_bound) | (df[column] > upper_bound)
            anomalies = anomalies | column_anomalies

        return anomalies

    def load_to_dict(self, df: pd.DataFrame) -> List[Dict]:
        """
        Convierte DataFrame a lista de diccionarios para inserción en BD.
        """
        logger.info("Preparando datos para carga en base de datos...")

        # Seleccionar columnas relevantes
        columns = [
            'timestamp', 'voltaje', 'corriente', 'potencia',
            'energia_kwh', 'factor_potencia', 'costo_estimado',
            'is_anomaly', 'sensor_id'
        ]

        records = df[columns].to_dict('records')
        logger.info(f"Total de registros preparados: {len(records)}")

        return records

    def process_full_etl(self) -> List[Dict]:
        """
        Ejecuta el pipeline ETL completo: Extract -> Transform -> Load prep.
        """
        logger.info("=== INICIANDO PIPELINE ETL COMPLETO ===")

        # Extract
        ddf = self.extract_data()

        # Transform
        df = self.transform_data(ddf)

        # Load preparation
        records = self.load_to_dict(df)

        logger.info("=== PIPELINE ETL COMPLETADO EXITOSAMENTE ===")

        return records

    def get_data_quality_report(self, df: pd.DataFrame) -> Dict:
        """
        Genera reporte de calidad de datos.
        """
        return {
            'total_records': len(df),
            'null_values': df.isnull().sum().to_dict(),
            'duplicates': df.duplicated().sum(),
            'anomalies': int(df['is_anomaly'].sum()),
            'date_range': {
                'start': str(df['timestamp'].min()),
                'end': str(df['timestamp'].max())
            },
            'statistics': {
                'voltaje': {
                    'mean': float(df['voltaje'].mean()),
                    'std': float(df['voltaje'].std()),
                    'min': float(df['voltaje'].min()),
                    'max': float(df['voltaje'].max())
                },
                'corriente': {
                    'mean': float(df['corriente'].mean()),
                    'std': float(df['corriente'].std()),
                    'min': float(df['corriente'].min()),
                    'max': float(df['corriente'].max())
                },
                'potencia': {
                    'mean': float(df['potencia'].mean()),
                    'std': float(df['potencia'].std()),
                    'min': float(df['potencia'].min()),
                    'max': float(df['potencia'].max())
                }
            }
        }
