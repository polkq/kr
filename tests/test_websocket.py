def test_websocket_connect_with_valid_username(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        event = ws.receive_json()
        assert event["type"] == "connect"
        assert event["username"] == "alice"


def test_websocket_send_and_receive_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": "Всем привет"})
        message = ws.receive_json()
        assert message == {
            "type": "message",
            "room_id": "python",
            "username": "alice",
            "text": "Всем привет",
        }


def test_two_clients_receive_same_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws1:
        ws1.receive_json()
        with client.websocket_connect("/ws/rooms/python?username=bob") as ws2:
            ws1.receive_json()
            ws2.receive_json()

            ws1.send_json({"type": "message", "text": "Общее сообщение"})

            msg1 = ws1.receive_json()
            msg2 = ws2.receive_json()

            assert msg1 == msg2
            assert msg1["text"] == "Общее сообщение"


def test_different_rooms_do_not_share_messages(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws_py:
        ws_py.receive_json()
        with client.websocket_connect("/ws/rooms/java?username=bob") as ws_java:
            ws_java.receive_json()

            ws_py.send_json({"type": "message", "text": "Только python"})

            py_msg = ws_py.receive_json()
            assert py_msg["room_id"] == "python"

            users_java = client.get("/rooms/java/users").json()["users"]
            assert users_java == ["bob"]


def test_message_too_long_returns_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": "x" * 301})
        error = ws.receive_json()
        assert error == {"type": "error", "detail": "Message is too long"}


def test_user_removed_after_disconnect(client):
    with client.websocket_connect("/ws/rooms/python?username=alice"):
        pass

    response = client.get("/rooms/python/users")
    assert response.status_code == 200
    assert response.json()["users"] == []
