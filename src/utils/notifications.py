import asyncio
import json

class NotificationManager:
    _connections = set()

    @classmethod
    async def connect(cls, websocket):
        await websocket.accept()
        cls._connections.add(websocket)

    @classmethod
    def disconnect(cls, websocket):
        cls._connections.remove(websocket)

    @classmethod
    async def broadcast(cls, message_dict):
        if not cls._connections:
            return
        
        message = json.dumps(message_dict)
        # Cria cópia para evitar erro de mudança de tamanho durante iteração
        disconnected = set()
        for ws in list(cls._connections):
            try:
                await ws.send_text(message)
            except Exception:
                disconnected.add(ws)
        
        for ws in disconnected:
            cls._connections.remove(ws)

# Instância global para facilitar o acesso
notifier = NotificationManager()
