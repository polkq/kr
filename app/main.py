import os

from fastapi import FastAPI, Query, WebSocket, WebSocketDisconnect

from app.room_manager import room_manager
from app.routers import admin, tasks, users
from app.schemas import HealthResponse, RoomUsersResponse

app = FastAPI(title="Tasks & WebSocket API")

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", env=os.getenv("APP_ENV", "local"))


@app.get("/rooms/{room_id}/users", response_model=RoomUsersResponse)
def get_room_users(room_id: str) -> RoomUsersResponse:
    return RoomUsersResponse(room_id=room_id, users=room_manager.get_users(room_id))


@app.websocket("/ws/rooms/{room_id}")
async def websocket_room(
    websocket: WebSocket,
    room_id: str,
    username: str | None = Query(default=None),
) -> None:
    if username is None or not username.strip():
        await websocket.close(code=1008)
        return

    name = username.strip()
    await websocket.accept()
    room_manager.connect(room_id, name, websocket)

    await room_manager.broadcast(
        room_id,
        {"type": "connect", "room_id": room_id, "username": name},
    )

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")

            if msg_type == "message":
                text = data.get("text", "")
                if len(text) > 300:
                    await websocket.send_json(
                        {"type": "error", "detail": "Message is too long"}
                    )
                    continue

                await room_manager.broadcast(
                    room_id,
                    {
                        "type": "message",
                        "room_id": room_id,
                        "username": name,
                        "text": text,
                    },
                )
    except WebSocketDisconnect:
        room_manager.disconnect(room_id, name, websocket)
        await room_manager.broadcast(
            room_id,
            {"type": "disconnect", "room_id": room_id, "username": name},
        )
