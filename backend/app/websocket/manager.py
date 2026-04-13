import json
import asyncio
import logging
from fastapi import WebSocket
from collections import defaultdict

logger = logging.getLogger("roomio")


class ConnectionManager:
    def __init__(self):
        self.rooms: dict[str, list[WebSocket]] = defaultdict(list)

    async def connect(self, websocket: WebSocket, room: str):
        await websocket.accept()
        self.rooms[room].append(websocket)
        logger.info(f"WS connected room={room} total={len(self.rooms[room])}")

    def disconnect(self, websocket: WebSocket, room: str):
        try:
            self.rooms[room].remove(websocket)
        except ValueError:
            pass
        logger.info(f"WS disconnected room={room} remaining={len(self.rooms[room])}")

    async def broadcast(self, room: str, data: dict):
        message = json.dumps(data)
        dead = []
        for ws in self.rooms[room]:
            try:
                await ws.send_text(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws, room)

    async def ping(self, websocket: WebSocket) -> bool:
        """Send a ping and return False if connection is dead."""
        try:
            await websocket.send_text(json.dumps({"type": "ping"}))
            return True
        except Exception:
            return False

    async def heartbeat(self, websocket: WebSocket, room: str, interval: int = 30):
        """Periodically ping the client to detect dead connections."""
        while True:
            await asyncio.sleep(interval)
            alive = await self.ping(websocket)
            if not alive:
                self.disconnect(websocket, room)
                break


manager = ConnectionManager()
