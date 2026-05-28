#!/usr/bin/env python3
"""Script de prueba para generar un reporte"""
import requests
from datetime import datetime, timedelta

# Calcular fechas
end_date = datetime.now()
start_date = end_date - timedelta(hours=3)

# Formatear fechas a ISO
start_str = start_date.strftime('%Y-%m-%dT%H:%M:%S')
end_str = end_date.strftime('%Y-%m-%dT%H:%M:%S')

url = f"http://localhost:8000/api/sensors/reports/consumption"
params = {
    'start_date': start_str,
    'end_date': end_str,
    'period_type': 'hourly'
}

print(f"Llamando a: {url}")
print(f"Parámetros: {params}")

try:
    response = requests.post(url, params=params)
    print(f"\nStatus Code: {response.status_code}")
    print(f"Response: {response.text[:500]}")

    if response.status_code == 200:
        data = response.json()
        print("\n✓ Reporte generado exitosamente!")
        print(f"Total readings: {data.get('total_readings', 'N/A')}")
    else:
        print(f"\n✗ Error: {response.status_code}")

except Exception as e:
    print(f"\n✗ Exception: {e}")
