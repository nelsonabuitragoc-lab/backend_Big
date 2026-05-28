"""
Servicio de generación de reportes de consumo energético.
Genera análisis bajo demanda sin necesidad de procesos programados.
"""
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
import pandas as pd
import logging

from app.domain.models import SensorReading

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReportService:
    """
    Servicio para generar reportes de consumo energético bajo demanda.
    """

    def __init__(self, db: Session):
        self.db = db

    def generate_consumption_report(
        self,
        start_date: datetime,
        end_date: datetime,
        period_type: str = 'hourly',
        sensor_id: str = 'sensor_01'
    ) -> Dict:
        """
        Genera un reporte de consumo energético para un periodo específico.

        Args:
            start_date: Fecha de inicio del reporte
            end_date: Fecha de fin del reporte
            period_type: Tipo de agrupación: 'hourly', 'daily', 'weekly', 'monthly'
            sensor_id: ID del sensor (default: 'sensor_01')

        Returns:
            Dict con el reporte completo y estadísticas
        """
        logger.info(f"Generando reporte {period_type} desde {start_date} hasta {end_date}")

        # Obtener todas las lecturas del periodo
        readings = self.db.query(SensorReading)\
            .filter(
                SensorReading.timestamp.between(start_date, end_date),
                SensorReading.sensor_id == sensor_id
            )\
            .all()

        if not readings:
            # Generar diagnóstico detallado del por qué no hay datos
            error_details = self._diagnose_no_data_error(start_date, end_date, sensor_id)
            return {
                "error": "no_data",
                "error_code": "NO_DATA_IN_RANGE",
                "message": "No hay datos disponibles para el periodo seleccionado",
                "details": error_details,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "sensor_id": sensor_id
            }

        # Convertir a DataFrame para análisis
        df = pd.DataFrame([
            {
                'timestamp': r.timestamp,
                'voltaje': r.voltaje,
                'corriente': r.corriente,
                'potencia': r.potencia,
                'energia_kwh': r.energia_kwh,
                'costo_estimado': r.costo_estimado,
                'is_anomaly': r.is_anomaly
            }
            for r in readings
        ])

        # Generar agregaciones según el tipo de periodo
        aggregated_data = self._aggregate_by_period(df, period_type)

        # Calcular estadísticas generales del periodo
        general_stats = self._calculate_general_stats(df)

        return {
            "sensor_id": sensor_id,
            "period_type": period_type,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "total_readings": len(df),
            "general_statistics": general_stats,
            "aggregated_data": aggregated_data,
            "summary": self._generate_summary(df, period_type)
        }

    def _aggregate_by_period(
        self,
        df: pd.DataFrame,
        period_type: str
    ) -> List[Dict]:
        """
        Agrupa los datos según el tipo de periodo.
        """
        # Definir la frecuencia de agrupación
        freq_map = {
            'hourly': 'h',
            'daily': 'D',
            'weekly': 'W',
            'monthly': 'ME'
        }

        freq = freq_map.get(period_type, 'H')

        # Agrupar por periodo
        df['period'] = pd.to_datetime(df['timestamp']).dt.to_period(freq)

        aggregated = df.groupby('period').agg({
            'energia_kwh': 'sum',
            'costo_estimado': 'sum',
            'potencia': ['mean', 'max', 'min', 'std'],
            'voltaje': ['mean', 'std'],
            'corriente': ['mean', 'max'],
            'is_anomaly': 'sum',
            'timestamp': 'count'
        }).reset_index()

        # Aplanar las columnas del multiindex para facilitar el acceso
        aggregated.columns = ['_'.join(col).strip() if isinstance(col, tuple) else str(col) for col in aggregated.columns.values]

        # Convertir a lista de diccionarios
        result = []
        for _, row in aggregated.iterrows():
            # La columna 'period' debería estar como primera columna sin cambios
            period = row[aggregated.columns[0]]
            period_start = period.to_timestamp()
            period_end = period.to_timestamp(how='end')

            result.append({
                'period_start': period_start.isoformat(),
                'period_end': period_end.isoformat(),
                'period_label': str(period),
                'total_energia_kwh': float(row['energia_kwh_sum']),
                'total_costo': float(row['costo_estimado_sum']),
                'avg_potencia': float(row['potencia_mean']),
                'max_potencia': float(row['potencia_max']),
                'min_potencia': float(row['potencia_min']),
                'std_potencia': float(row['potencia_std']),
                'avg_voltaje': float(row['voltaje_mean']),
                'std_voltaje': float(row['voltaje_std']),
                'avg_corriente': float(row['corriente_mean']),
                'max_corriente': float(row['corriente_max']),
                'anomalies_count': int(row['is_anomaly_sum']),
                'readings_count': int(row['timestamp_count'])
            })

        return result

    def _calculate_general_stats(self, df: pd.DataFrame) -> Dict:
        """
        Calcula estadísticas generales del periodo completo.
        """
        # Obtener timestamps de picos de consumo de forma segura
        try:
            peak_idx = df['potencia'].idxmax()
            peak_time = df.loc[peak_idx]['timestamp']
            if isinstance(peak_time, str):
                peak_time_str = peak_time
            else:
                peak_time_str = peak_time.isoformat()
        except Exception:
            peak_time_str = "N/A"

        try:
            low_idx = df['potencia'].idxmin()
            low_time = df.loc[low_idx]['timestamp']
            if isinstance(low_time, str):
                low_time_str = low_time
            else:
                low_time_str = low_time.isoformat()
        except Exception:
            low_time_str = "N/A"

        return {
            'total_energia_kwh': float(df['energia_kwh'].sum()),
            'total_costo': float(df['costo_estimado'].sum()),
            'avg_potencia': float(df['potencia'].mean()),
            'max_potencia': float(df['potencia'].max()),
            'min_potencia': float(df['potencia'].min()),
            'std_potencia': float(df['potencia'].std()),
            'avg_voltaje': float(df['voltaje'].mean()),
            'avg_corriente': float(df['corriente'].mean()),
            'total_anomalies': int(df['is_anomaly'].sum()),
            'anomaly_percentage': float((df['is_anomaly'].sum() / len(df)) * 100),
            'peak_consumption_time': peak_time_str,
            'lowest_consumption_time': low_time_str
        }

    def _generate_summary(self, df: pd.DataFrame, period_type: str) -> Dict:
        """
        Genera un resumen ejecutivo del reporte.
        """
        total_energia = df['energia_kwh'].sum()
        total_costo = df['costo_estimado'].sum()
        avg_potencia = df['potencia'].mean()

        # Calcular tendencia (comparar primera mitad vs segunda mitad)
        mid_point = len(df) // 2
        first_half_avg = df.iloc[:mid_point]['potencia'].mean()
        second_half_avg = df.iloc[mid_point:]['potencia'].mean()
        trend = "creciente" if second_half_avg > first_half_avg else "decreciente"
        trend_percentage = ((second_half_avg - first_half_avg) / first_half_avg) * 100

        return {
            'total_energia_kwh': float(total_energia),
            'total_costo_usd': float(total_costo),
            'consumo_promedio_watts': float(avg_potencia),
            'tendencia': trend,
            'variacion_porcentual': float(trend_percentage),
            'eficiencia_energetica': self._calculate_efficiency(df),
            'recomendaciones': self._generate_recommendations(df)
        }

    def _calculate_efficiency(self, df: pd.DataFrame) -> str:
        """
        Calcula la eficiencia energética basada en el factor de potencia.
        """
        # Calcular potencia aparente (V * A) para cada lectura
        potencia_aparente_total = (df['voltaje'] * df['corriente']).sum()

        # Calcular factor de potencia promedio (Potencia Real / Potencia Aparente)
        if potencia_aparente_total > 0:
            avg_pf = df['potencia'].sum() / potencia_aparente_total
        else:
            avg_pf = 0

        if avg_pf > 0.95:
            return "Excelente"
        elif avg_pf > 0.85:
            return "Buena"
        elif avg_pf > 0.75:
            return "Regular"
        else:
            return "Baja"

    def _generate_recommendations(self, df: pd.DataFrame) -> List[str]:
        """
        Genera recomendaciones basadas en los datos.
        """
        recommendations = []

        # Analizar consumo promedio
        avg_potencia = df['potencia'].mean()
        if avg_potencia > 1000:
            recommendations.append("Consumo elevado detectado. Considere revisar equipos de alto consumo.")

        # Analizar anomalías
        anomaly_rate = (df['is_anomaly'].sum() / len(df)) * 100
        if anomaly_rate > 10:
            recommendations.append(f"Alto porcentaje de anomalías ({anomaly_rate:.1f}%). Revisar estabilidad eléctrica.")

        # Analizar variabilidad
        std_potencia = df['potencia'].std()
        if std_potencia > avg_potencia * 0.5:
            recommendations.append("Alta variabilidad en el consumo. Evaluar patrones de uso.")

        # Horarios pico
        df['hour'] = pd.to_datetime(df['timestamp']).dt.hour
        peak_hours = df.groupby('hour')['potencia'].mean().nlargest(3).index.tolist()
        recommendations.append(f"Horarios de mayor consumo: {', '.join([f'{h}:00' for h in peak_hours])}")

        if not recommendations:
            recommendations.append("El consumo está dentro de parámetros normales.")

        return recommendations

    def get_comparative_report(
        self,
        period1_start: datetime,
        period1_end: datetime,
        period2_start: datetime,
        period2_end: datetime,
        sensor_id: str = 'sensor_01'
    ) -> Dict:
        """
        Genera un reporte comparativo entre dos periodos.
        """
        logger.info("Generando reporte comparativo...")

        # Generar reporte para cada periodo
        report1 = self.generate_consumption_report(
            period1_start, period1_end, 'daily', sensor_id
        )
        report2 = self.generate_consumption_report(
            period2_start, period2_end, 'daily', sensor_id
        )

        if 'error' in report1 or 'error' in report2:
            return {"error": "Datos insuficientes para comparación"}

        stats1 = report1['general_statistics']
        stats2 = report2['general_statistics']

        # Calcular diferencias
        comparison = {
            'periodo_1': {
                'inicio': period1_start.isoformat(),
                'fin': period1_end.isoformat(),
                'estadisticas': stats1
            },
            'periodo_2': {
                'inicio': period2_start.isoformat(),
                'fin': period2_end.isoformat(),
                'estadisticas': stats2
            },
            'comparacion': {
                'variacion_energia_kwh': stats2['total_energia_kwh'] - stats1['total_energia_kwh'],
                'variacion_energia_porcentaje': ((stats2['total_energia_kwh'] - stats1['total_energia_kwh']) / stats1['total_energia_kwh'] * 100) if stats1['total_energia_kwh'] > 0 else 0,
                'variacion_costo': stats2['total_costo'] - stats1['total_costo'],
                'variacion_potencia_promedio': stats2['avg_potencia'] - stats1['avg_potencia'],
                'variacion_anomalias': stats2['total_anomalies'] - stats1['total_anomalies']
            },
            'conclusion': self._generate_comparison_conclusion(stats1, stats2)
        }

        return comparison

    def _generate_comparison_conclusion(self, stats1: Dict, stats2: Dict) -> str:
        """
        Genera una conclusión sobre la comparación de periodos.
        """
        energia_diff = stats2['total_energia_kwh'] - stats1['total_energia_kwh']
        energia_pct = (energia_diff / stats1['total_energia_kwh'] * 100) if stats1['total_energia_kwh'] > 0 else 0

        if abs(energia_pct) < 5:
            return f"El consumo se mantuvo estable con una variación de {energia_pct:.1f}%"
        elif energia_pct > 0:
            return f"El consumo aumentó un {energia_pct:.1f}% respecto al periodo anterior"
        else:
            return f"El consumo disminuyó un {abs(energia_pct):.1f}% respecto al periodo anterior"

    def _diagnose_no_data_error(
        self,
        start_date: datetime,
        end_date: datetime,
        sensor_id: str
    ) -> Dict:
        """
        Diagnostica por qué no hay datos disponibles y proporciona información útil.
        """
        # Verificar si hay datos en general para este sensor
        total_readings = self.db.query(SensorReading)\
            .filter(SensorReading.sensor_id == sensor_id)\
            .count()

        if total_readings == 0:
            return {
                "reason": "sensor_no_data",
                "explanation": f"No hay datos registrados para el sensor '{sensor_id}'",
                "suggestion": "Verifique que el sensor esté configurado correctamente y enviando datos",
                "total_readings_for_sensor": 0
            }

        # Verificar cuándo fue la última lectura
        last_reading = self.db.query(SensorReading)\
            .filter(SensorReading.sensor_id == sensor_id)\
            .order_by(SensorReading.timestamp.desc())\
            .first()

        first_reading = self.db.query(SensorReading)\
            .filter(SensorReading.sensor_id == sensor_id)\
            .order_by(SensorReading.timestamp)\
            .first()

        # Verificar si el rango solicitado está fuera del rango de datos disponibles
        if last_reading and start_date > last_reading.timestamp:
            days_diff = (start_date - last_reading.timestamp).days
            return {
                "reason": "future_range",
                "explanation": f"El rango seleccionado está en el futuro. Los datos más recientes son del {last_reading.timestamp.strftime('%Y-%m-%d %H:%M')}",
                "suggestion": f"Seleccione fechas hasta {last_reading.timestamp.strftime('%Y-%m-%d')}",
                "last_reading_date": last_reading.timestamp.isoformat(),
                "first_reading_date": first_reading.timestamp.isoformat() if first_reading else None,
                "total_readings_for_sensor": total_readings,
                "days_in_future": days_diff
            }

        if first_reading and end_date < first_reading.timestamp:
            days_diff = (first_reading.timestamp - end_date).days
            return {
                "reason": "past_range",
                "explanation": f"El rango seleccionado está antes de los primeros datos. Los datos comienzan el {first_reading.timestamp.strftime('%Y-%m-%d %H:%M')}",
                "suggestion": f"Seleccione fechas desde {first_reading.timestamp.strftime('%Y-%m-%d')}",
                "first_reading_date": first_reading.timestamp.isoformat(),
                "last_reading_date": last_reading.timestamp.isoformat() if last_reading else None,
                "total_readings_for_sensor": total_readings,
                "days_before_data": days_diff
            }

        # Verificar si hay muy pocos datos en el rango
        period_duration = (end_date - start_date).total_seconds() / 3600  # horas
        return {
            "reason": "gap_in_data",
            "explanation": f"Hay {total_readings} lecturas para el sensor '{sensor_id}', pero ninguna en el periodo seleccionado",
            "suggestion": "Intente ampliar el rango de fechas o verifique si hubo una interrupción en la recolección de datos",
            "first_reading_date": first_reading.timestamp.isoformat() if first_reading else None,
            "last_reading_date": last_reading.timestamp.isoformat() if last_reading else None,
            "total_readings_for_sensor": total_readings,
            "period_hours": round(period_duration, 2)
        }
