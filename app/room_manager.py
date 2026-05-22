from fastapi import WebSocket


class RoomManager:
    def __init__(self) -> None:
        self._rooms: dict[str, dict[str, list[WebSocket]]] = {}

    def reset(self) -> None:
        self._rooms.clear()

    def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        room = self._rooms.setdefault(room_id, {})
        room.setdefault(username, []).append(websocket)

    def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        room = self._rooms.get(room_id)
        if not room:
            return
        connections = room.get(username, [])
        if websocket in connections:
            connections.remove(websocket)
        if not connections:
            room.pop(username, None)
        if not room:
            self._rooms.pop(room_id, None)

    async def broadcast(self, room_id: str, payload: dict) -> None:
        room = self._rooms.get(room_id, {})
        dead: list[tuple[str, WebSocket]] = []
        for username, connections in room.items():
            for ws in connections:
                try:
                    await ws.send_json(payload)
                except Exception:
                    dead.append((username, ws))
        for username, ws in dead:
            self.disconnect(room_id, username, ws)

    def get_users(self, room_id: str) -> list[str]:
        room = self._rooms.get(room_id, {})
        return sorted(room.keys())


room_manager = RoomManager()
