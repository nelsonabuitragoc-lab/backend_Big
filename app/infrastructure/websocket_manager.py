"""
WebSocket Manager para streaming de datos en tiempo real.
Maneja múltiples conexiones y broadcasting de datos de sensores.
"""
from fastapi import WebSocket, WebSocketDisconnect
from typing import List, Dict
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WebSocketManager:
    """
    Gestor de conexiones WebSocket para transmisión de datos en tiempo real.
    Soporta múltiples clientes conectados simultáneamente.
    """

    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """Acepta y registra una nueva conexión WebSocket"""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Nueva conexión WebSocket. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        """Elimina una conexión WebSocket cerrada"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"Conexión WebSocket cerrada. Total: {len(self.active_connections)}")

    async def send_personal_message(self, message: Dict, websocket: WebSocket):
        """Envía mensaje a un cliente específico"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error enviando mensaje personal: {e}")
            self.disconnect(websocket)

    async def broadcast(self, message: Dict):
        """
        Transmite un mensaje a todos los clientes conectados.
        Elimina conexiones cerradas automáticamente.
        """
        disconnected = []

        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except WebSocketDisconnect:
                disconnected.append(connection)
                logger.warning("Cliente desconectado durante broadcast")
            except Exception as e:
                logger.error(f"Error en broadcast: {e}")
                disconnected.append(connection)

        # Limpiar conexiones cerradas
        for connection in disconnected:
            self.disconnect(connection)

    async def send_to_all(self, message: dict):
        """Alias para broadcast (compatibilidad)"""
        await self.broadcast(message)

    def get_connections_count(self) -> int:
        """Retorna el número de conexiones activas"""
        return len(self.active_connections)
