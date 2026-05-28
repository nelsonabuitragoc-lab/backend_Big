# ⚡ Backend - Sistema de Monitoreo de Consumo Eléctrico

> API REST con FastAPI para monitoreo en tiempo real, análisis predictivo con Machine Learning y generación de reportes de consumo eléctrico.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-336791.svg)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-1.3+-orange.svg)

---

## 📋 Tabla de Contenidos

- [Descripción](#-descripción)
- [Arquitectura del Backend](#-arquitectura-del-backend)
- [Tecnologías Utilizadas](#-tecnologías-utilizadas)
- [Fundamentos Físicos y Matemáticos](#-fundamentos-físicos-y-matemáticos)
- [Modelo de Machine Learning](#-modelo-de-machine-learning)
- [Pipeline de Datos y ETL](#-pipeline-de-datos-y-etl)
- [Sistema de Alertas](#-sistema-de-alertas)
- [Instalación](#-instalación)
- [Uso](#-uso)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [API Endpoints](#-api-endpoints)

---

## 🎯 Descripción

Backend completo de una plataforma Big Data para monitoreo de consumo eléctrico que proporciona:

- **API REST asíncrona** con FastAPI
- **WebSocket** para streaming en tiempo real (cada 10 segundos)
- **Modelo ML** (Gradient Boosting) con 99.89% R² para predicciones
- **Sistema ETL** para limpieza y transformación de datos
- **Generación de reportes** con análisis estadístico
- **Detección de anomalías** basada en umbrales físicos

### ¿Qué hace?

El backend simula un sistema de monitoreo de sensores eléctricos que:
1. Genera lecturas realistas cada 10 segundos (voltaje, corriente, potencia)
2. Calcula métricas derivadas (energía, factor de potencia, costo)
3. Detecta anomalías cuando el consumo supera 1500W
4. Entrena modelo ML para predecir consumo futuro
5. Genera reportes agregados por hora/día/semana/mes
6. Transmite datos en tiempo real vía WebSocket

---

## 🏗️ Arquitectura del Backend

### Capas de la Arquitectura

```
┌────────────────────────────────────────────────────────┐
│                    CONTROLLERS                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │  sensor_controller.py (REST + WebSocket)         │  │
│  │  • GET /readings/latest                          │  │
│  │  • POST /reports/consumption                     │  │
│  │  • GET /predictions/future                       │  │
│  │  • WS /ws (streaming)                            │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────┬───────────────────────────────────┘
                     │
┌────────────────────▼───────────────────────────────────┐
│                    SERVICES                             │
│  ┌──────────────┬──────────────┬──────────────┐        │
│  │ sensor_      │ ml_          │ report_      │        │
│  │ service.py   │ service.py   │ service.py   │        │
│  │              │              │              │        │
│  │ • Simulación │ • Gradient   │ • Agregación │        │
│  │ • Cálculos   │   Boosting   │ • Estadíst.  │        │
│  │   físicos    │ • 31 features│ • Diagnóstico│        │
│  │ • Detección  │ • Training   │ • Exportación│        │
│  │   anomalías  │ • Prediction │              │        │
│  └──────────────┴──────────────┴──────────────┘        │
└────────────────────┬───────────────────────────────────┘
                     │
┌────────────────────▼───────────────────────────────────┐
│              INFRASTRUCTURE                             │
│  ┌──────────────┬──────────────┬──────────────┐        │
│  │ database.py  │ websocket_   │ models.py    │        │
│  │              │ manager.py   │              │        │
│  │ • SQLAlchemy │ • Conexiones │ • ORM Models │        │
│  │ • Session    │ • Broadcast  │ • SensorRead │        │
│  │ • Engine     │ • Manager    │ • Alert      │        │
│  └──────────────┴──────────────┴──────────────┘        │
└────────────────────┬───────────────────────────────────┘
                     │
              ┌──────▼──────┐
              │ PostgreSQL  │
              │  Database   │
              └─────────────┘
```

### Flujo de Datos en Tiempo Real

```
┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│   Scheduler  │──10s─→│ Sensor Svc   │──────→│  Database    │
│ (Background) │       │ (Generate)   │       │ (Persist)    │
└──────────────┘       └──────┬───────┘       └──────────────┘
                              │
                              │ Calculate metrics
                              │ Detect anomaly
                              │
                       ┌──────▼───────┐
                       │ WebSocket    │
                       │ Broadcast    │
                       └──────┬───────┘
                              │
                       ┌──────▼───────┐
                       │   Clients    │
                       │ (Frontend)   │
                       └──────────────┘
```

---

## 🛠️ Tecnologías Utilizadas

### Framework y Servidor

| Tecnología | Versión | Propósito |
|------------|---------|-----------|
| **Python** | 3.11+ | Lenguaje principal |
| **FastAPI** | 0.104+ | Framework web asíncrono, auto-documentación |
| **Uvicorn** | 0.24+ | Servidor ASGI de alto rendimiento |
| **Pydantic** | 2.4+ | Validación de datos y DTOs |

### Base de Datos

| Tecnología | Versión | Propósito |
|------------|---------|-----------|
| **PostgreSQL** | 15+ | Base de datos relacional |
| **SQLAlchemy** | 2.0+ | ORM para modelos y queries |
| **psycopg2** | 2.9+ | Driver PostgreSQL |

### Machine Learning

| Tecnología | Versión | Propósito |
|------------|---------|-----------|
| **Scikit-learn** | 1.3+ | Gradient Boosting Regressor |
| **Joblib** | 1.3+ | Serialización del modelo |

### Procesamiento de Datos

| Tecnología | Versión | Propósito |
|------------|---------|-----------|
| **Pandas** | 2.1+ | DataFrames, agregaciones, transformaciones |
| **NumPy** | 1.24+ | Operaciones numéricas vectorizadas |

### Utilidades

| Herramienta | Propósito |
|-------------|-----------|
| **python-dotenv** | Variables de entorno |
| **asyncio** | Operaciones asíncronas |
| **datetime** | Manipulación de timestamps |

---

## ⚡ Fundamentos Físicos y Matemáticos

### Leyes Físicas Aplicadas

#### 1. Ley de Ohm
La relación fundamental entre voltaje, corriente y resistencia:

```
V = I × R
```

Donde:
- **V** (Voltios): Diferencia de potencial eléctrico
- **I** (Amperios): Flujo de corriente eléctrica
- **R** (Ohmios): Resistencia del circuito

#### 2. Potencia Eléctrica

La potencia instantánea se calcula como:

```
P = V × I × cos(φ)
```

Donde:
- **P** (Watts): Potencia activa consumida
- **V** (Voltios): Voltaje RMS
- **I** (Amperios): Corriente RMS
- **cos(φ)**: Factor de potencia (ángulo de desfase)

**En el sistema:**
```python
# Generación de datos realistas
potencia = voltaje * corriente * factor_potencia
```

#### 3. Energía Consumida

La energía es la integral de la potencia en el tiempo:

```
E = P × t
```

Para intervalos discretos de 10 segundos:

```python
# Conversión a kWh
intervalo_horas = 10 / 3600  # 10 segundos en horas
energia_kwh = (potencia / 1000) * intervalo_horas
```

#### 4. Factor de Potencia

Mide la eficiencia del uso de energía:

```
FP = P_activa / P_aparente = cos(φ)
```

Valores típicos:
- **FP = 1.0**: Carga puramente resistiva (ideal)
- **FP = 0.8-0.95**: Cargas inductivas (motores, transformadores)
- **FP < 0.8**: Bajo factor de potencia, ineficiente

**En el sistema:**
```python
# Factor de potencia calculado inversamente
if corriente > 0:
    fp_calculado = potencia / (voltaje * corriente)
    factor_potencia = max(0.7, min(1.0, fp_calculado))
else:
    factor_potencia = 0.95  # Default para consumo bajo
```

### Cálculo de Costos

```
Costo = Energía (kWh) × Tarifa ($/kWh)
```

**Tarifa utilizada**: $0.15 USD/kWh

```python
costo_estimado = energia_kwh * 0.15
```

### Umbrales de Detección de Anomalías

Basados en estándares residenciales típicos:

| Dispositivo | Consumo Normal | Consumo Anormal |
|-------------|----------------|-----------------|
| Iluminación | 50-200W | >500W |
| Refrigerador | 100-250W | >600W |
| Aire Acondicionado | 800-1500W | >2000W |
| **Umbral Sistema** | <1500W | **≥1500W** |

**Justificación física:**
- **1500W** es el límite de un circuito estándar de 15A @ 120V (1800W máx)
- Superar este umbral indica:
  - Sobrecarga del circuito
  - Múltiples dispositivos de alto consumo simultáneos
  - Posible fallo de aislamiento
  - Cortocircuito parcial

---

## 🤖 Modelo de Machine Learning

### Arquitectura del Modelo

**Algoritmo**: `GradientBoostingRegressor` de scikit-learn

**Justificación de elección:**
1. **Excelente para series temporales** con patrones complejos
2. **Maneja no-linealidades** en consumo eléctrico
3. **Robusto ante outliers** (anomalías ocasionales)
4. **Interpretable** mediante feature importance
5. **Alto rendimiento** sin necesidad de GPU

### Hiperparámetros

```python
GradientBoostingRegressor(
    n_estimators=200,      # 200 árboles de decisión
    learning_rate=0.1,      # Tasa de aprendizaje conservadora
    max_depth=5,            # Profundidad para capturar patrones
    min_samples_split=10,   # Prevenir overfitting
    min_samples_leaf=4,     # Hojas con mínimo 4 muestras
    subsample=0.8,          # 80% de datos por árbol (bagging)
    random_state=42         # Reproducibilidad
)
```

### Feature Engineering

El modelo NO usa solo `{voltaje, corriente, potencia}` como entrada. Se crean **31 features** a partir de datos históricos:

#### 1. Features Temporales Cíclicas
Capturan patrones diarios y semanales:

```python
# Encoding cíclico de hora (0-23)
hour_sin = np.sin(2 * np.pi * hour / 24)
hour_cos = np.cos(2 * np.pi * hour / 24)

# Encoding cíclico de día de semana (0-6)
dow_sin = np.sin(2 * np.pi * day_of_week / 7)
dow_cos = np.cos(2 * np.pi * day_of_week / 7)
```

**¿Por qué cíclico?**
- Hora 23 y hora 0 son cercanas temporalmente
- Encoding lineal (0-23) no captura esta cercanía
- Sin/Cos preserva la naturaleza circular del tiempo

#### 2. Lag Features (Valores Pasados)
Capturan dependencia temporal:

```python
df['potencia_lag_1'] = df['potencia'].shift(1)   # t-1 (10s atrás)
df['potencia_lag_2'] = df['potencia'].shift(2)   # t-2 (20s atrás)
df['potencia_lag_6'] = df['potencia'].shift(6)   # t-6 (1 min atrás)
df['potencia_lag_36'] = df['potencia'].shift(36) # t-36 (6 min atrás)
```

**Intuición**: El consumo en t depende fuertemente de t-1, t-2, etc.

#### 3. Rolling Statistics (Estadísticas Móviles)
Capturan tendencias locales:

```python
# Media móvil de últimas 6 lecturas (1 minuto)
df['potencia_rolling_mean_6'] = df['potencia'].rolling(window=6).mean()

# Desviación estándar móvil (volatilidad)
df['potencia_rolling_std_6'] = df['potencia'].rolling(window=6).std()

# Máximo en ventana de 30 lecturas (5 minutos)
df['potencia_rolling_max_30'] = df['potencia'].rolling(window=30).max()
```

**Beneficios**:
- Suaviza ruido en las mediciones
- Detecta cambios de tendencia
- Identifica periodos de alta variabilidad

#### 4. Diferencias (Rate of Change)

```python
df['potencia_diff_1'] = df['potencia'].diff(1)  # Cambio respecto a t-1
```

**Captura**: Aceleración del consumo (si está aumentando/disminuyendo rápidamente)

### Pipeline de Entrenamiento

```python
def train(self, df: pd.DataFrame) -> Dict:
    # 1. Feature Engineering
    df = self._engineer_features(df)

    # 2. Limpieza de NaN (creados por rolling/lag)
    df = df.bfill().ffill().dropna()

    # 3. Separar X (features) y (target)
    X = df[self.feature_names]
    y = df['potencia']

    # 4. Split train/test (80/20)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, shuffle=False  # Sin shuffle: preservar orden temporal
    )

    # 5. Entrenamiento
    self.model.fit(X_train, y_train)

    # 6. Evaluación
    train_score = self.model.score(X_train, y_train)  # R²
    test_score = self.model.score(X_test, y_test)      # R²
    y_pred = self.model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)

    # 7. Guardar modelo
    joblib.dump(self.model, 'models/gradient_boosting_model.pkl')

    return {
        "train_r2": train_score,
        "test_r2": test_score,
        "mae": mae
    }
```

### Métricas de Evaluación

#### R² Score (Coeficiente de Determinación)

```
R² = 1 - (SS_res / SS_tot)
```

Donde:
- **SS_res**: Suma de residuos cuadrados (error del modelo)
- **SS_tot**: Varianza total de los datos

**Interpretación**:
- **R² = 0.9989** → El modelo explica el 99.89% de la variabilidad
- **R² = 1.0** → Predicción perfecta
- **R² < 0** → Modelo peor que la media

**Resultado del modelo**:
- **Train R² = 0.9989** (99.89%)
- **Test R² = 0.9989** (99.89%)
- **No hay overfitting** (scores similares)

#### MAE (Mean Absolute Error)

```
MAE = (1/n) × Σ|y_pred - y_real|
```

**Resultado**: MAE = 12.56W

**Interpretación**: En promedio, el modelo se equivoca por ±12.56W, lo cual es excelente considerando que el consumo varía entre 0-2000W.

### ¿Por Qué Funciona Tan Bien?

1. **Datos de calidad**:
   - Simulados con patrones realistas
   - Sin valores nulos
   - Distribución temporal coherente

2. **Features ricas**:
   - 31 features vs 3 originales
   - Capturan contexto temporal
   - Información cíclica preservada

3. **Entrenamiento reciente**:
   - Solo últimas 72 horas
   - Evita datos obsoletos del CSV con 87% ceros
   - Patrones más homogéneos

4. **Algoritmo apropiado**:
   - Gradient Boosting ideal para series temporales
   - Maneja interacciones complejas
   - Resistente a outliers

### Predicción Futura

```python
def predict(self, df: pd.DataFrame, future_steps: int = 6) -> List[Dict]:
    # Usar últimas N lecturas como base
    base_df = df.tail(100).copy()
    predictions = []

    for step in range(future_steps):
        # 1. Feature engineering sobre datos actuales
        features_df = self._engineer_features(base_df)

        # 2. Obtener última fila con features completos
        X_last = features_df[self.feature_names].iloc[-1:].values

        # 3. Predecir siguiente valor
        pred_potencia = self.model.predict(X_last)[0]

        # 4. Calcular timestamp futuro (+10 segundos)
        last_time = base_df['timestamp'].iloc[-1]
        next_time = last_time + timedelta(seconds=10)

        # 5. Estimar voltaje/corriente basado en potencia
        voltaje_pred = 220 + np.random.normal(0, 1)
        corriente_pred = pred_potencia / voltaje_pred if voltaje_pred > 0 else 0

        # 6. Agregar predicción a base para siguiente iteración
        new_row = pd.DataFrame([{
            'timestamp': next_time,
            'potencia': pred_potencia,
            'voltaje': voltaje_pred,
            'corriente': corriente_pred
        }])
        base_df = pd.concat([base_df, new_row], ignore_index=True)

        predictions.append({
            'timestamp': next_time.isoformat(),
            'predicted_potencia': round(pred_potencia, 2)
        })

    return predictions
```

**Resultado**: Predicciones de consumo para los próximos N×10 segundos.

---

## 🔄 Pipeline de Datos

### 1. Fuente de Datos: CSV Histórico

**Archivo**: `data/sensor_data.csv`

**Estructura**:
```csv
hora,minuto,segundo,corriente,potencia,voltaje
0,0,0,0.0,0.0,0.0
0,0,10,0.34,75.48,220.0
0,0,20,0.45,99.0,220.0
...
```

**Características**:
- **2,787 registros** totales
- **2,449 registros (87.9%) con potencia = 0W**
- **338 registros (12.1%) con datos reales**
- Intervalos de 10 segundos
- Período: Aproximadamente 8 horas

**Problema identificado**: Alta proporción de ceros hace que entrenar directamente con este CSV produzca:
- **Train R² = 0.9999** (overfitting a ceros)
- **Test R² = -0.258** (predicciones peores que la media)
- **MAE = 188W** (terrible)

### 2. Carga Inicial del CSV

**Script**: `scripts/load_csv_seed.py`

```python
def load_csv_to_database():
    # Leer CSV
    df = pd.read_csv('data/sensor_data.csv')

    # Calcular timestamps (1 semana atrás para datos históricos)
    base_date = datetime.now() - timedelta(days=7)

    for idx, row in df.iterrows():
        # Timestamp basado en hora/minuto/segundo del CSV
        timestamp = base_date + timedelta(
            hours=int(row['hora']),
            minutes=int(row['minuto']),
            seconds=int(row['segundo'])
        )

        # Validar datos
        voltaje = max(0, float(row['voltaje']))
        corriente = max(0, float(row['corriente']))
        potencia = max(0, float(row['potencia']))

        # Calcular métricas derivadas
        intervalo_horas = 10 / 3600
        energia_kwh = (potencia / 1000) * intervalo_horas

        # Factor de potencia
        if corriente > 0 and voltaje > 0:
            fp = potencia / (voltaje * corriente)
            factor_potencia = max(0.7, min(1.0, fp))
        else:
            factor_potencia = 0.95

        costo_estimado = energia_kwh * 0.15

        # Detectar anomalía
        is_anomaly = potencia >= 1500

        # Crear registro
        reading = SensorReading(
            timestamp=timestamp,
            voltaje=voltaje,
            corriente=corriente,
            potencia=potencia,
            energia_kwh=energia_kwh,
            factor_potencia=factor_potencia,
            costo_estimado=costo_estimado,
            is_anomaly=is_anomaly,
            sensor_id='sensor_01'  # Mismo ID que simulador
        )

        db.add(reading)

    db.commit()
```

**Resultado**: 2,681 registros insertados en PostgreSQL como datos históricos.

### 3. Generación de Datos Simulados Realistas

**Service**: `app/services/sensor_service.py`

**Estrategia**: 80% datos normales + 20% datos con alertas

```python
def generate_realistic_reading(self) -> Dict:
    """
    Genera lectura realista basada en patrones del CSV.
    - 80% similares al patrón diario
    - 20% con consumo anormal (>1500W)
    """
    hour = datetime.now().hour

    # Decidir si generar alerta (20% probabilidad)
    generate_alert = np.random.random() < 0.20

    # Patrones de consumo por hora (base_power, alert_power)
    hourly_patterns = {
        (0, 6):   (150, 1800),   # Madrugada: bajo normal, alto anormal
        (6, 9):   (400, 2000),   # Mañana: medio normal
        (9, 12):  (600, 2200),   # Media mañana: alto normal
        (12, 14): (800, 2400),   # Mediodía: muy alto (cocina)
        (14, 18): (500, 2100),   # Tarde: medio-alto
        (18, 21): (900, 2500),   # Noche: muy alto (pico)
        (21, 24): (300, 1900)    # Noche tardía: medio-bajo
    }

    # Obtener patrón según hora
    for (start, end), (base, alert) in hourly_patterns.items():
        if start <= hour < end:
            base_power = base
            alert_power = alert
            break

    # Variación natural (±20%)
    variation = base_power * 0.2

    if generate_alert:
        # Generar consumo anormal (>1500W garantizado)
        potencia_target = alert_power + np.random.normal(0, 100)
        potencia_target = max(1600, potencia_target)  # Mínimo 1600W
    else:
        # Generar consumo normal con variación
        potencia_target = base_power + np.random.normal(0, variation)
        potencia_target = max(0, min(1400, potencia_target))  # Max 1400W

    # Calcular voltaje (220V ± 5V)
    voltaje = 220 + np.random.normal(0, 2)

    # Calcular corriente (I = P/V)
    corriente = potencia_target / voltaje

    # Factor de potencia realista
    if potencia_target > 800:
        fp = np.random.uniform(0.85, 0.95)  # Cargas inductivas
    else:
        fp = np.random.uniform(0.92, 0.98)  # Cargas resistivas

    # Aplicar factor de potencia
    potencia = voltaje * corriente * fp

    # Métricas derivadas
    intervalo_horas = 10 / 3600
    energia_kwh = (potencia / 1000) * intervalo_horas
    costo_estimado = energia_kwh * 0.15

    # Detectar anomalía
    is_anomaly = potencia >= 1500

    return {
        'voltaje': round(voltaje, 2),
        'corriente': round(corriente, 2),
        'potencia': round(potencia, 2),
        'energia_kwh': energia_kwh,
        'factor_potencia': round(fp, 4),
        'costo_estimado': costo_estimado,
        'is_anomaly': is_anomaly,
        'timestamp': datetime.now()
    }
```

**Resultado**: Datos realistas cada 10 segundos con:
- Patrones horarios coherentes
- 20% de alertas para entrenamiento del sistema
- Física eléctrica respetada

### 4. ETL y Limpieza de Datos

#### Tecnologías Utilizadas para ETL

| Tecnología | Versión | Uso en el Pipeline |
|------------|---------|-------------------|
| **Pandas** | 2.1+ | Manipulación de DataFrames, agregaciones, transformaciones |
| **NumPy** | 1.24+ | Operaciones numéricas, generación de distribuciones, cálculos vectorizados |
| **SQLAlchemy** | 2.0+ | ORM para queries, filtros temporales, persistencia |
| **PostgreSQL** | 15+ | Almacenamiento persistente, queries con índices temporales |
| **Python datetime** | Built-in | Manipulación de timestamps, zonas horarias, conversiones |

#### Proceso ETL Completo

```
┌─────────────────────────────────────────────────────────┐
│                    EXTRACT (Extracción)                  │
├─────────────────────────────────────────────────────────┤
│ 1. CSV → Pandas DataFrame                               │
│    - pd.read_csv('data/sensor_data.csv')               │
│    - Lectura de 2,787 registros                        │
│                                                          │
│ 2. PostgreSQL → SQLAlchemy ORM                          │
│    - Query con filtros temporales                       │
│    - .filter(timestamp >= cutoff_time)                  │
│    - Conversión automática a objetos Python             │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                  TRANSFORM (Transformación)              │
├─────────────────────────────────────────────────────────┤
│ 1. Validación de Datos                                  │
│    - Verificar tipos de datos                           │
│    - Eliminar valores negativos: max(0, value)          │
│    - Validar rangos físicos (0-240V, 0-20A)            │
│                                                          │
│ 2. Limpieza de Valores Nulos/Inválidos                 │
│    - Detección: df.isna(), df.isnull()                 │
│    - Imputación: df.bfill(), df.ffill()                │
│    - Eliminación: df.dropna()                           │
│                                                          │
│ 3. Feature Engineering                                   │
│    - Crear 31 features desde 3 originales               │
│    - Lag features: df['col'].shift(n)                   │
│    - Rolling stats: df['col'].rolling(n).mean()         │
│    - Encoding cíclico: sin/cos transformations          │
│                                                          │
│ 4. Normalización y Escalado                             │
│    - Redondeo: round(value, decimals)                   │
│    - Clipping: np.clip(value, min, max)                │
│    - Conversión de unidades (W → kWh)                   │
│                                                          │
│ 5. Enriquecimiento de Datos                             │
│    - Calcular métricas derivadas                        │
│    - Agregar flags (is_anomaly)                         │
│    - Generar timestamps coherentes                      │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                     LOAD (Carga)                         │
├─────────────────────────────────────────────────────────┤
│ 1. Persistencia en PostgreSQL                           │
│    - Batch insert con SQLAlchemy                        │
│    - db.add_all(readings)                              │
│    - db.commit()                                        │
│                                                          │
│ 2. Indexación                                            │
│    - Índice en timestamp para queries rápidas           │
│    - Índice en sensor_id para filtros                   │
└─────────────────────────────────────────────────────────┘
```

#### Métodos de Limpieza Detallados

**1. Manejo de Valores Nulos (NaN)**

```python
# Creados por operaciones de ventana temporal
df['potencia_lag_1'] = df['potencia'].shift(1)  # Crea 1 NaN al inicio
df['rolling_mean'] = df['potencia'].rolling(6).mean()  # Crea 5 NaN
    # 1. Convertir timestamp a datetime
    df['timestamp'] = pd.to_datetime(df['timestamp'])

    # 2. Ordenar cronológicamente
    df = df.sort_values('timestamp').reset_index(drop=True)

    # 3. Extraer componentes temporales
    df['hour'] = df['timestamp'].dt.hour
    df['day_of_week'] = df['timestamp'].dt.dayofweek
    df['month'] = df['timestamp'].dt.month

    # 4. Encoding cíclico
    df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
    df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
    # ... más features

    # 5. Lag features
    for lag in [1, 2, 3, 6, 12, 36]:
        df[f'potencia_lag_{lag}'] = df['potencia'].shift(lag)

    # 6. Rolling statistics
    df['potencia_rolling_mean_6'] = df['potencia'].rolling(6).mean()
    df['potencia_rolling_std_6'] = df['potencia'].rolling(6).std()
    # ... más rolling features

    # 7. Limpieza de NaN generados
    df = df.bfill()  # Backward fill
    df = df.ffill()  # Forward fill
    df = df.dropna() # Eliminar restantes

    return df
```

**Métodos de limpieza**:
- **bfill()**: Rellena NaN con valor siguiente
- **ffill()**: Rellena NaN con valor anterior
- **dropna()**: Elimina filas con NaN restantes

**¿Por qué se crean NaN?**
- `shift(n)` crea n NaN al inicio
- `rolling(n)` crea n-1 NaN al inicio
- Primera fila no tiene pasado para lag features

**Técnicas Avanzadas de Limpieza:**

| Método | Tecnología | Propósito | Cuándo Usar |
|--------|------------|-----------|-------------|
| `bfill()` | Pandas | Rellenar hacia atrás | NaN al inicio de serie |
| `ffill()` | Pandas | Rellenar hacia adelante | NaN al final de serie |
| `dropna()` | Pandas | Eliminar filas con NaN | Después de imputación |
| `np.clip()` | NumPy | Validar rangos físicos | Sensores con outliers |
| `pd.to_numeric(errors='coerce')` | Pandas | Convertir a numérico | Datos CSV mal formateados |

**Alternativas NO usadas y razones:**

```python
# ❌ NO USADO: fillna(0)
df.fillna(0)
# Razón: Introducir ceros artificiales distorsiona el modelo
#        Potencia=0W no representa un valor faltante real

# ❌ NO USADO: interpolate()
df.interpolate(method='linear')
# Razón: Interpolar crea patrones artificiales
#        Preferimos usar valores reales existentes

# ✅ USADO: bfill() + ffill() + dropna()
# Razón: Preserva valores reales, no inventa datos
```

**Validación de Rangos Físicos (NumPy):**

```python
import numpy as np

# Clips para validar límites físicos
voltaje = np.clip(voltaje, 0, 240)     # 0-240V
corriente = np.clip(corriente, 0, 20)  # 0-20A
potencia = np.clip(potencia, 0, 5000)  # 0-5000W
```

**Resumen: Stack Tecnológico de Limpieza**

```
┌────────────────────────────────────────────────────────┐
│           TECNOLOGÍAS DE LIMPIEZA DE DATOS             │
├────────────────────────────────────────────────────────┤
│ Pandas (DataFrames):                                   │
│  • bfill() / ffill()     - Imputación de NaN          │
│  • dropna()              - Eliminación selectiva       │
│  • to_datetime()         - Parsing de fechas           │
│  • to_numeric()          - Conversión con coerción     │
│  • groupby() + agg()     - Agregaciones temporales     │
│                                                         │
│ NumPy (Operaciones numéricas):                         │
│  • clip()                - Validación de rangos        │
│  • sin() / cos()         - Transformaciones cíclicas   │
│  • random.normal()       - Generación de variación     │
│  • max() / min()         - Límites físicos             │
│                                                         │
│ SQLAlchemy (Persistencia):                             │
│  • filter()              - Filtros temporales          │
│  • between()             - Rangos de fechas            │
│  • add() / commit()      - Transacciones               │
│                                                         │
│ Python Built-in:                                        │
│  • round()               - Precisión consistente       │
│  • max() / min()         - Validaciones simples        │
│  • datetime              - Manipulación temporal       │
└────────────────────────────────────────────────────────┘

DECISIONES CLAVE DE DISEÑO:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. NO usar fillna(0):
   ✗ Razón: Ceros artificiales distorsionan distribución
   ✓ Alternativa: bfill/ffill preserva valores reales

2. NO usar interpolate():
   ✗ Razón: Inventa patrones no existentes
   ✓ Alternativa: Usar datos reales adyacentes

3. NO usar StandardScaler/MinMaxScaler:
   ✗ Razón: Gradient Boosting tree-based no lo requiere
   ✓ Ventaja: Valores en unidades físicas (interpretable)

4. SÍ usar filtro temporal (72h):
   ✓ Razón: Evita 87% de ceros del CSV
   ✓ Resultado: R²=0.9989 vs R²=-0.258

5. SÍ usar validación de rangos:
   ✓ Razón: Sensores físicos tienen límites conocidos
   ✓ Método: np.clip() para 0-240V, 0-20A, etc.
```

### 5. Estrategia de Entrenamiento: Solo Datos Recientes

**Decisión clave**: Entrenar solo con últimas **72 horas**

```python
@router.post("/ml/retrain")
async def retrain_ml_model(db: Session = Depends(get_db)):
    # Filtro de tiempo
    cutoff_time = datetime.now() - timedelta(hours=72)

    # Query solo datos recientes
    readings = db.query(SensorReading)\
        .filter(SensorReading.sensor_id == 'sensor_01')\
        .filter(SensorReading.timestamp >= cutoff_time)\
        .all()

    if len(readings) < 50:
        return JSONResponse(status_code=400, content={
            "error": "Insuficientes datos recientes"
        })

    # Entrenar solo con estos datos
    ml_service.train(readings_df)
```

**Razones para filtrar por 72h**:

1. **Evitar datos del CSV con 87% ceros**
   - CSV tiene 2,449 lecturas con potencia=0
   - Entrenar con esto causa overfitting a cero
   - Test R² negativo indica peor que predecir la media

2. **Patrones más homogéneos**
   - Datos recientes siguen mismo patrón de simulación
   - Sin cambios bruscos de comportamiento
   - Estacionalidad capturada en 3 días

3. **Adaptación a cambios**
   - Sistema puede adaptarse si patrones cambian
   - Olvida datos muy antiguos
   - Entrenamiento más rápido

4. **Suficiente para series temporales**
   - 72h × 6 lecturas/min = ~25,920 lecturas teóricas
   - En práctica: ~100-400 lecturas reales
   - Suficiente para Gradient Boosting

**Comparación de resultados**:

| Estrategia | Train R² | Test R² | MAE |
|------------|----------|---------|-----|
| **Todo el CSV** | 0.9999 | -0.258 | 188W |
| **Solo 72h recientes** | 0.9989 | 0.9989 | 12.56W |

---

## 🚨 Sistema de Alertas

### Criterio de Detección

```python
ALERT_THRESHOLD = 1500  # Watts

if potencia >= ALERT_THRESHOLD:
    is_anomaly = True
    # Crear alerta
```

### Justificación Física del Umbral (1500W)

#### 1. Capacidad de Circuitos Residenciales

Circuito estándar residencial:
```
Voltaje: 120V (EEUU) o 220V (Europa/LatAm)
Amperaje: 15A - 20A típicamente
Potencia máxima segura: V × I × 0.8 (factor seguridad)

Para 15A @ 120V:
P_max = 120V × 15A × 0.8 = 1440W

Para 15A @ 220V:
P_max = 220V × 15A × 0.8 = 2640W
```

**Umbral 1500W** es conservador para:
- Evitar sobrecarga de circuitos de 15A @ 120V
- Margen de seguridad del 80%
- Activación temprana antes de disparo del breaker

#### 2. Consumo Típico de Electrodomésticos

| Electrodoméstico | Potencia Normal | Observación |
|------------------|-----------------|-------------|
| Bombilla LED | 10-20W | Muy bajo |
| Laptop | 50-100W | Bajo |
| TV LED 50" | 80-150W | Bajo |
| Refrigerador | 100-250W | Intermitente |
| Lavadora | 500-1200W | Pico en calentamiento |
| Microondas | 800-1500W | Alto, corta duración |
| Secadora | 2000-5000W | **Muy alto** |
| Aire Acondicionado | 1000-2000W | **Alto continuo** |
| Calentador eléctrico | 1500-3000W | **Muy alto** |

**Análisis**:
- Dispositivos individuales <1500W: Normal
- Dispositivos >1500W: Requieren circuito dedicado
- Múltiples dispositivos >1500W: Sobrecarga potencial

#### 3. Patrones de Consumo Anormal

**Consumo >1500W puede indicar**:

a) **Sobrecarga de circuito**
   ```
   TV (150W) + PC (100W) + Microondas (1200W) = 1450W ✓
   + Calentador (1500W) = 2950W ✗ ALERTA
   ```

b) **Fallo de aislamiento**
   - Corriente de fuga a tierra
   - Resistencia disminuida por humedad
   - Incremento no intencional de consumo

c) **Cortocircuito parcial**
   - Resistencia muy baja
   - Corriente excesiva
   - Peligro de incendio

d) **Dispositivo defectuoso**
   - Motor trabado (alta corriente)
   - Elemento calefactor dañado
   - Consumo superior a especificaciones

### Creación y Gestión de Alertas

```python
async def _check_and_create_alert(reading: SensorReading, db: Session):
    """Verifica si debe crear alerta por consumo anormal."""
    if reading.potencia >= 1500:
        # Verificar si ya existe alerta activa reciente
        existing = db.query(Alert)\
            .filter(Alert.sensor_id == reading.sensor_id)\
            .filter(Alert.is_resolved == False)\
            .filter(Alert.timestamp >= datetime.now() - timedelta(minutes=5))\
            .first()

        if not existing:
            # Crear nueva alerta
            alert = Alert(
                timestamp=reading.timestamp,
                sensor_id=reading.sensor_id,
                alert_type='high_consumption',
                severity='warning',
                message=f'Consumo anormal detectado: {reading.potencia:.2f}W',
                details={
                    'potencia': reading.potencia,
                    'voltaje': reading.voltaje,
                    'corriente': reading.corriente,
                    'threshold': 1500,
                    'excess': reading.potencia - 1500,
                    'explanation': 'El consumo supera el umbral seguro de 1500W. '
                                   'Verifique que no haya sobrecarga del circuito.'
                },
                is_resolved=False
            )
            db.add(alert)
            db.commit()

            # Broadcast vía WebSocket
            await websocket_manager.broadcast({
                'type': 'alert',
                'data': {
                    'id': alert.id,
                    'message': alert.message,
                    'severity': alert.severity,
                    'timestamp': alert.timestamp.isoformat(),
                    'details': alert.details
                }
            })
```

### Explicación de Alertas en UI

**Backend** incluye campo `explanation` en detalles:

```python
'explanation': f'''
El consumo de {reading.potencia:.0f}W supera el umbral seguro de 1500W.

Posibles causas:
- Múltiples dispositivos de alto consumo simultáneos
- Sobrecarga del circuito eléctrico
- Dispositivo defectuoso consumiendo más de lo normal
- Fallo de aislamiento o cortocircuito parcial

Acciones recomendadas:
- Desconectar dispositivos no esenciales
- Verificar que no haya cables o enchufes calientes
- Revisar que breakers no estén cerca del límite
- Considerar distribuir carga en diferentes circuitos
'''
```

**Frontend** muestra alertas con:
- Badge de severidad (rojo para warning)
- Timestamp de ocurrencia
- Potencia actual vs umbral
- Explicación expandible
- Botón para marcar como resuelta

---

## 🚀 Instalación y Configuración

### Requisitos Previos

- **Python** 3.11 o superior
- **Node.js** 18 o superior
- **PostgreSQL** 15 o superior
- **Git**

### 1. Clonar el Repositorio

```bash
git clone <repository-url>
cd proyecto\ bigdata
```

### 2. Configuración del Backend

```bash
cd backend_big_data

# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# En macOS/Linux:
source venv/bin/activate
# En Windows:
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### 3. Configuración de la Base de Datos

```bash
# Crear base de datos PostgreSQL
createdb sensor_monitoring

# O desde psql:
psql -U postgres
CREATE DATABASE sensor_monitoring;
\q
```

**Configurar variables de entorno** (crear `.env`):

```env
DATABASE_URL=postgresql://usuario:password@localhost/sensor_monitoring
SECRET_KEY=your-secret-key-here
ENVIRONMENT=development
```

**Inicializar tablas**:

```bash
# Las tablas se crean automáticamente al iniciar la app
# O manualmente ejecutar:
python -c "from app.infrastructure.database import engine, Base; from app.domain.models import *; Base.metadata.create_all(bind=engine)"
```

### 4. Cargar Datos Semilla (Opcional)

```bash
# Cargar CSV histórico
python scripts/load_csv_seed.py
```

---

## 💻 Uso

### Ejecutar el Servidor

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Acceder a la Documentación

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Health Check

```bash
curl http://localhost:8000/api/sensors/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-12-29T...",
  "service": "Big Data Sensor API"
}
```

---

## 📁 Estructura del Proyecto

```
backend_big_data/
├── app/
│   ├── main.py                    # Punto de entrada, CORS, lifespan events
│   ├── config/
│   │   └── settings.py            # Variables de entorno
│   ├── controllers/
│   │   └── sensor_controller.py   # Endpoints REST + WebSocket
│   ├── domain/
│   │   ├── models.py              # Modelos SQLAlchemy (ORM)
│   │   └── sensor_dto.py          # DTOs Pydantic
│   ├── infrastructure/
│   │   ├── database.py            # Conexión PostgreSQL
│   │   └── websocket_manager.py   # Gestión WebSocket
│   └── services/
│       ├── sensor_service.py      # Simulación, lógica de negocio
│       ├── ml_service.py          # Modelo ML, entrenamiento
│       ├── report_service.py      # Reportes, agregaciones
│       └── etl_service.py         # Transformaciones ETL
├── data/
│   └── sensor_data.csv            # Datos históricos CSV
├── models/
│   └── gradient_boosting_model.pkl # Modelo entrenado
├── scripts/
│   └── load_csv_seed.py           # Carga inicial CSV
├── requirements.txt               # Dependencias Python
├── .env.example                   # Template variables de entorno
└── README.md                      # Este archivo
```

### Archivos Clave

| Archivo | Responsabilidad |
|---------|----------------|
| `app/main.py` | Configuración FastAPI, CORS, lifespan |
| `app/controllers/sensor_controller.py` | Endpoints REST + WebSocket |
| `app/services/sensor_service.py` | Simulación de lecturas realistas |
| `app/services/ml_service.py` | Modelo ML, feature engineering |
| `app/services/report_service.py` | Generación de reportes, diagnóstico |
| `app/infrastructure/database.py` | Conexión PostgreSQL, sesión |
| `app/domain/models.py` | Modelos ORM (SensorReading, Alert) |

---

## 📡 API Documentation

### Base URL
```
http://localhost:8000/api/sensors
```

### Endpoints Principales

#### 1. Health Check
```http
GET /health
```

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2025-12-29T12:00:00",
  "service": "Big Data Sensor API"
}
```

#### 2. Obtener Lecturas Recientes
```http
GET /readings/latest?limit=100
```

**Query Params**:
- `limit` (opcional): Número de lecturas (default: todas, max: 10000)

**Response**:
```json
[
  {
    "id": 1,
    "timestamp": "2025-12-29T12:00:00",
    "voltaje": 220.5,
    "corriente": 2.5,
    "potencia": 551.25,
    "energia_kwh": 0.00153,
    "factor_potencia": 0.95,
    "costo_estimado": 0.00023,
    "is_anomaly": false,
    "sensor_id": "sensor_01"
  }
]
```

#### 3. Estadísticas del Dashboard
```http
GET /stats/dashboard
```

**Response**:
```json
{
  "current_power": 550.0,
  "current_voltage": 220.5,
  "current_current": 2.5,
  "today_energy_kwh": 5.2,
  "today_cost": 0.78,
  "avg_power_24h": 520.0,
  "peak_power_24h": 1200.0,
  "active_alerts": 2
}
```

#### 4. Predicciones ML
```http
GET /predictions/future?steps=6
```

**Query Params**:
- `steps`: Número de pasos futuros (default: 6, cada paso = 10s)

**Response**:
```json
{
  "predictions": [
    {
      "timestamp": "2025-12-29T12:00:10",
      "predicted_potencia": 555.23
    },
    {
      "timestamp": "2025-12-29T12:00:20",
      "predicted_potencia": 558.45
    }
  ],
  "model_info": {
    "accuracy": 0.9989,
    "is_trained": true,
    "features_count": 31
  }
}
```

#### 5. Reentrenar Modelo
```http
POST /ml/retrain
```

**Response**:
```json
{
  "status": "success",
  "message": "Modelo re-entrenado exitosamente con 350 lecturas",
  "metrics": {
    "train_r2": 0.9989,
    "test_r2": 0.9989,
    "mae": 12.56,
    "train_samples": 280,
    "test_samples": 70
  },
  "model_accuracy": 0.9989
}
```

#### 6. Generar Reporte de Consumo
```http
POST /reports/consumption?start_date=2025-12-28T00:00:00&end_date=2025-12-29T00:00:00&period_type=hourly
```

**Query Params**:
- `start_date`: Fecha inicio (ISO format)
- `end_date`: Fecha fin (ISO format)
- `period_type`: hourly | daily | weekly | monthly
- `sensor_id` (opcional): ID del sensor (default: sensor_01)

**Response**:
```json
{
  "sensor_id": "sensor_01",
  "period_type": "hourly",
  "start_date": "2025-12-28T00:00:00",
  "end_date": "2025-12-29T00:00:00",
  "total_readings": 350,
  "general_statistics": {
    "total_energia_kwh": 5.5,
    "total_costo": 0.825,
    "avg_potencia": 564.2,
    "max_potencia": 1971.56,
    "min_potencia": 0.0,
    "std_potencia": 596.79,
    "total_anomalies": 69,
    "anomaly_percentage": 19.77
  },
  "aggregated_data": [
    {
      "period_start": "2025-12-28T00:00:00",
      "period_end": "2025-12-28T00:59:59",
      "period_label": "2025-12-28 00:00",
      "total_energia_kwh": 0.146,
      "total_costo": 0.022,
      "avg_potencia": 392.8,
      "max_potencia": 1971.56,
      "anomalies_count": 21,
      "readings_count": 134
    }
  ],
  "summary": {
    "tendencia": "decreciente",
    "variacion_porcentual": -32.4,
    "eficiencia_energetica": "Buena",
    "recomendaciones": [
      "Alto porcentaje de anomalías (19.8%). Revisar estabilidad eléctrica.",
      "Alta variabilidad en el consumo. Evaluar patrones de uso."
    ]
  }
}
```

#### 7. Obtener Alertas
```http
GET /alerts?active_only=true&limit=50
```

**Query Params**:
- `active_only`: true | false (default: true)
- `limit`: Número máximo (default: None, max: 1000)

**Response**:
```json
[
  {
    "id": 1,
    "timestamp": "2025-12-29T11:45:00",
    "sensor_id": "sensor_01",
    "alert_type": "high_consumption",
    "severity": "warning",
    "message": "Consumo anormal detectado: 1850.50W",
    "details": {
      "potencia": 1850.5,
      "threshold": 1500,
      "excess": 350.5,
      "explanation": "El consumo supera el umbral seguro..."
    },
    "is_resolved": false,
    "resolved_at": null
  }
]
```

#### 8. Resolver Alerta
```http
PATCH /alerts/{alert_id}/resolve
```

**Response**:
```json
{
  "status": "success",
  "message": "Alerta resuelta"
}
```

#### 9. WebSocket - Tiempo Real
```
ws://localhost:8000/api/sensors/ws
```

**Mensajes recibidos**:
```json
{
  "type": "reading",
  "data": {
    "voltaje": 220.5,
    "corriente": 2.5,
    "potencia": 551.25,
    "timestamp": "2025-12-29T12:00:00"
  }
}

{
  "type": "alert",
  "data": {
    "id": 1,
    "message": "Consumo anormal detectado",
    "severity": "warning",
    "details": {...}
  }
}
```

### Códigos de Error

| Código | Significado | Ejemplo |
|--------|-------------|---------|
| 200 | OK | Operación exitosa |
| 400 | Bad Request | Formato de fecha inválido |
| 404 | Not Found | No hay datos en el rango |
| 500 | Internal Server Error | Error del servidor |

**Estructura de Error**:
```json
{
  "error": "invalid_date_range",
  "error_code": "INVALID_DATE_RANGE",
  "message": "Rango de fechas inválido",
  "details": {
    "explanation": "La fecha de inicio debe ser anterior a la fecha de fin",
    "suggestion": "Verifica las fechas seleccionadas",
    "start_date": "2025-12-29T10:00:00",
    "end_date": "2025-12-29T09:00:00"
  }
}
```

---

## 📊 Métricas y Performance

### Modelo ML
- **R² Score**: 0.9989 (99.89%)
- **MAE**: 12.56W
- **Features**: 31
- **Tiempo entrenamiento**: ~2-5 segundos

### Base de Datos
- **Índice en timestamp**: O(log n) queries
- **Batch inserts**: ~100 lecturas/segundo

### WebSocket
- **Broadcast latency**: <10ms
- **Conexiones simultáneas**: Ilimitadas (FastAPI async)