"""
Script para actualizar alertas antiguas que no tienen explicaciones.
Agrega explicaciones a todas las alertas que tienen why, what_it_means o recommendations NULL.
"""
import sys
import os

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.infrastructure.database import SessionLocal

def update_old_alerts():
    """Actualiza alertas antiguas agregando explicaciones"""

    db = SessionLocal()

    try:
        # Obtener alertas sin explicaciones
        result = db.execute(text("""
            SELECT id, alert_type, current_value, message
            FROM alerts
            WHERE why IS NULL OR what_it_means IS NULL OR recommendations IS NULL
        """))

        alerts_to_update = result.fetchall()

        if not alerts_to_update:
            print("✓ No hay alertas antiguas para actualizar")
            return True

        print(f"📝 Actualizando {len(alerts_to_update)} alertas antiguas...")

        for alert in alerts_to_update:
            alert_id, alert_type, current_value, message = alert

            # Definir explicaciones según el tipo
            if alert_type == 'anomaly' or current_value > 1500:
                why = f'El consumo de {current_value}W se desvía significativamente del patrón normal histórico.'
                what_it_means = 'Una anomalía indica un comportamiento eléctrico atípico que podría deberse a: equipos defectuosos, picos de arranque, cortocircuitos o manipulación no autorizada del sistema.'
                recommendations = '1. Revisar el estado de los equipos conectados. 2. Verificar conexiones eléctricas. 3. Inspeccionar el panel de control. 4. Considerar apagar equipos no esenciales temporalmente. 5. Si persiste, contactar un electricista certificado.'
            else:
                why = 'El sistema ha detectado una condición que requiere atención preventiva.'
                what_it_means = 'Esta es una alerta informativa para mantenerlo informado sobre el estado del sistema eléctrico.'
                recommendations = 'Continuar monitoreando el sistema. No se requiere acción inmediata.'

            # Actualizar alerta
            db.execute(text("""
                UPDATE alerts
                SET why = :why,
                    what_it_means = :what_it_means,
                    recommendations = :recommendations
                WHERE id = :alert_id
            """), {
                'why': why,
                'what_it_means': what_it_means,
                'recommendations': recommendations,
                'alert_id': alert_id
            })

        db.commit()
        print(f"✅ Actualizadas {len(alerts_to_update)} alertas exitosamente!")

    except Exception as e:
        db.rollback()
        print(f"❌ Error actualizando alertas: {e}")
        return False
    finally:
        db.close()

    return True

if __name__ == "__main__":
    success = update_old_alerts()
    sys.exit(0 if success else 1)
