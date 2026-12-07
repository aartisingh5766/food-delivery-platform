"""In-memory WebSocket hub used to push live order-status updates to clients."""
import asyncio
from collections import defaultdict

from fastapi import WebSocket

ADMIN_CHANNEL = "admin"


class ConnectionManager:
    def __init__(self) -> None:
        self._channels: dict[str, set[WebSocket]] = defaultdict(set)
        self._lock = asyncio.Lock()

    async def connect(self, channel: str, ws: WebSocket) -> None:
        await ws.accept()
        async with self._lock:
            self._channels[channel].add(ws)

    async def disconnect(self, channel: str, ws: WebSocket) -> None:
        async with self._lock:
            self._channels[channel].discard(ws)
            if not self._channels[channel]:
                self._channels.pop(channel, None)

    async def broadcast(self, channel: str, message: dict) -> None:
        async with self._lock:
            sockets = list(self._channels.get(channel, ()))
        dead = []
        for ws in sockets:
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            await self.disconnect(channel, ws)


manager = ConnectionManager()


def order_channel(order_id: str) -> str:
    return f"order:{order_id}"
