import json
from typing import Dict, List
from fastapi import WebSocket

class ConnectionManager:
    """
    Gestor de conexiones WebSocket con soporte para múltiples tipos de salas:
    - Sucursal: Para notificaciones administrativas (encargados).
    - Solicitud: Para seguimiento en tiempo real del progreso y tracking (clientes/encargados).
    """
    def __init__(self):
        # Salas de sucursal: sucursal_id -> [WebSockets]
        self.sucursal_rooms: Dict[int, List[WebSocket]] = {}
        # Salas de solicitud: solicitud_id -> [WebSockets]
        self.solicitud_rooms: Dict[int, List[WebSocket]] = {}

    # --- Gestión de Sucursales ---
    async def connect_sucursal(self, websocket: WebSocket, sucursal_id: int):
        await websocket.accept()
        if sucursal_id not in self.sucursal_rooms:
            self.sucursal_rooms[sucursal_id] = []
        self.sucursal_rooms[sucursal_id].append(websocket)
        print(f"[WS] Conectado a sucursal {sucursal_id}. Total: {len(self.sucursal_rooms[sucursal_id])}")

    def disconnect_sucursal(self, websocket: WebSocket, sucursal_id: int):
        if sucursal_id in self.sucursal_rooms:
            if websocket in self.sucursal_rooms[sucursal_id]:
                self.sucursal_rooms[sucursal_id].remove(websocket)
            if not self.sucursal_rooms[sucursal_id]:
                del self.sucursal_rooms[sucursal_id]

    # --- Gestión de Solicitudes (Tracking/Progreso) ---
    async def connect_solicitud(self, websocket: WebSocket, solicitud_id: int):
        await websocket.accept()
        if solicitud_id not in self.solicitud_rooms:
            self.solicitud_rooms[solicitud_id] = []
        self.solicitud_rooms[solicitud_id].append(websocket)
        print(f"[WS] Conectado a solicitud {solicitud_id}. Total: {len(self.solicitud_rooms[solicitud_id])}")

    def disconnect_solicitud(self, websocket: WebSocket, solicitud_id: int):
        if solicitud_id in self.solicitud_rooms:
            if websocket in self.solicitud_rooms[solicitud_id]:
                self.solicitud_rooms[solicitud_id].remove(websocket)
            if not self.solicitud_rooms[solicitud_id]:
                del self.solicitud_rooms[solicitud_id]

    # --- Broadcasts ---
    async def broadcast_to_sucursal(self, sucursal_id: int, message: dict):
        connections = self.sucursal_rooms.get(sucursal_id, [])
        await self._send_broadcast(connections, message, "sucursal", sucursal_id)

    async def broadcast_to_solicitud(self, solicitud_id: int, message: dict):
        connections = self.solicitud_rooms.get(solicitud_id, [])
        await self._send_broadcast(connections, message, "solicitud", solicitud_id)

    async def _send_broadcast(self, connections: List[WebSocket], message: dict, room_type: str, room_id: int):
        if not connections:
            return
        
        json_message = json.dumps(message, default=str)
        disconnected = []
        
        for connection in connections:
            try:
                await connection.send_text(json_message)
            except Exception as e:
                print(f"[WS] Error de envío en {room_type} {room_id}: {e}")
                disconnected.append(connection)
        
        # Limpiar conexiones muertas detectadas durante el envío
        for conn in disconnected:
            if room_type == "sucursal":
                self.disconnect_sucursal(conn, room_id)
            else:
                self.disconnect_solicitud(conn, room_id)

# Instancia única para el backend
manager = ConnectionManager()
