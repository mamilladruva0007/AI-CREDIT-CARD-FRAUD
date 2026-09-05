from fastapi import (
    APIRouter,
    WebSocket,
    WebSocketDisconnect,
    status,
)

from app.core.security import decode_access_token
from app.database.connection import SessionLocal
from app.models.user import User
from app.services.websocket_service import manager


router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
):
    token = websocket.query_params.get("token")

    if not token:
        await websocket.close(
            code=status.WS_1008_POLICY_VIOLATION
        )
        return

    try:
        payload = decode_access_token(token)

    except Exception:
        await websocket.close(
            code=status.WS_1008_POLICY_VIOLATION
        )
        return

    if payload is None:
        await websocket.close(
            code=status.WS_1008_POLICY_VIOLATION
        )
        return

    user_id = payload.get("sub")

    if user_id is None:
        await websocket.close(
            code=status.WS_1008_POLICY_VIOLATION
        )
        return

    db = SessionLocal()

    try:
        user = db.get(
            User,
            int(user_id),
        )

        if user is None:
            await websocket.close(
                code=status.WS_1008_POLICY_VIOLATION
            )
            return

        await manager.connect(websocket)

        while True:
            message = await websocket.receive_text()

            if message == "ping":
                await websocket.send_text("pong")

            else:
                await websocket.send_json(
                    {
                        "event": "message",
                        "data": {
                            "message": message,
                        },
                    }
                )

    except WebSocketDisconnect:
        manager.disconnect(websocket)

    except Exception:
        manager.disconnect(websocket)

    finally:
        db.close()