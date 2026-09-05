import json
from typing import Any

from fastapi import WebSocket


class ConnectionManager:

    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(
        self,
        websocket: WebSocket,
    ) -> None:

        await websocket.accept()

        if websocket not in self.active_connections:
            self.active_connections.append(websocket)

    def disconnect(
        self,
        websocket: WebSocket,
    ) -> None:

        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def send_personal_message(
        self,
        message: str,
        websocket: WebSocket,
    ) -> None:

        try:
            await websocket.send_text(message)

        except Exception:
            self.disconnect(websocket)

    async def send_json(
        self,
        data: dict[str, Any],
        websocket: WebSocket,
    ) -> None:

        try:
            await websocket.send_json(data)

        except Exception:
            self.disconnect(websocket)

    async def broadcast(
        self,
        event: str,
        data: dict[str, Any] | None = None,
    ) -> None:

        payload = {
            "event": event,
            "data": data or {},
        }

        disconnected: list[WebSocket] = []

        for connection in list(
            self.active_connections
        ):

            try:

                await connection.send_text(
                    json.dumps(
                        payload,
                        default=str,
                    )
                )

            except Exception:

                disconnected.append(
                    connection
                )

        for connection in disconnected:
            self.disconnect(connection)

    async def broadcast_json(
        self,
        data: dict[str, Any],
    ) -> None:

        disconnected: list[WebSocket] = []

        for connection in list(
            self.active_connections
        ):

            try:

                await connection.send_json(
                    data
                )

            except Exception:

                disconnected.append(
                    connection
                )

        for connection in disconnected:
            self.disconnect(connection)

    def get_connection_count(self) -> int:

        return len(
            self.active_connections
        )


manager = ConnectionManager()


class WebSocketService:

    @staticmethod
    async def broadcast(
        event: str,
        data: dict[str, Any] | None = None,
    ) -> None:

        await manager.broadcast(
            event=event,
            data=data,
        )

    @staticmethod
    async def broadcast_json(
        data: dict[str, Any],
    ) -> None:

        await manager.broadcast_json(
            data=data,
        )

    @staticmethod
    async def send_personal_message(
        message: str,
        websocket: WebSocket,
    ) -> None:

        await manager.send_personal_message(
            message=message,
            websocket=websocket,
        )

    @staticmethod
    async def send_json(
        data: dict[str, Any],
        websocket: WebSocket,
    ) -> None:

        await manager.send_json(
            data=data,
            websocket=websocket,
        )

    @staticmethod
    def disconnect(
        websocket: WebSocket,
    ) -> None:

        manager.disconnect(websocket)

    @staticmethod
    def get_connection_count() -> int:

        return manager.get_connection_count()