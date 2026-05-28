import csv
from pathlib import Path

class SensorRepository:

    @staticmethod
    def load_csv_records():
        # Ruta al CSV dentro de /data/
        path = Path(__file__).resolve().parents[2] / "data" / "sensor_data.csv"

        records = []

        with open(path, newline="") as f:
            reader = csv.reader(f)

            for row in reader:
                if len(row) < 6:
                    continue  # Evitar filas corruptas o vacías

                record = {
                    "hora": int(row[0]),
                    "minuto": int(row[1]),
                    "segundo": int(row[2]),
                    "potencia": float(row[3]),
                    "corriente": float(row[4]),
                    "voltaje": float(row[5]),
                }

                records.append(record)

        return records
