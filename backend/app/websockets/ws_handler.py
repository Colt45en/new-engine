"""WebSocket connection handler"""

from fastapi import WebSocket, WebSocketDisconnect
from app.websockets.manager import manager
import json

async def handle_connection(websocket: WebSocket, client_id: str) -> None:
    """Handle incoming WebSocket connection"""
    await manager.connect(client_id, websocket)
    try:
        while True:
            # Receive data from client
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Process the message
            await manager.handle_message(client_id, message)
            
    except WebSocketDisconnect:
        manager.disconnect(client_id)
        print(f"Client {client_id} disconnected")
    except Exception as e:
        print(f"WebSocket error for {client_id}: {e}")
        manager.disconnect(client_id)
