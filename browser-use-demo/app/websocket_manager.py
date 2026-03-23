from typing import Dict, List
from fastapi import WebSocket
import asyncio

class ConnectionManager:
    """WebSocket 连接管理器"""
    
    def __init__(self):
        # 存储会话 ID 到 WebSocket 连接列表的映射
        self.active_connections: Dict[str, List[WebSocket]] = {}
    
    async def connect(self, session_id: str, websocket: WebSocket):
        """接受 WebSocket 连接"""
        await websocket.accept()
        if session_id not in self.active_connections:
            self.active_connections[session_id] = []
        self.active_connections[session_id].append(websocket)
    
    async def disconnect(self, session_id: str, websocket: WebSocket):
        """断开 WebSocket 连接"""
        if session_id in self.active_connections:
            if websocket in self.active_connections[session_id]:
                self.active_connections[session_id].remove(websocket)
                # 如果没有连接了，移除会话
                if not self.active_connections[session_id]:
                    del self.active_connections[session_id]
    
    async def disconnect_all(self, session_id: str):
        """断开所有与会话相关的连接"""
        if session_id in self.active_connections:
            for websocket in self.active_connections[session_id]:
                await websocket.close()
            del self.active_connections[session_id]
    
    async def send_message(self, session_id: str, message: dict):
        """向会话的所有连接发送消息"""
        if session_id in self.active_connections:
            # 复制连接列表，避免在发送过程中修改
            connections = self.active_connections[session_id].copy()
            for connection in connections:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    # 如果发送失败，移除连接
                    print(f"Error sending message: {e}")
                    await self.disconnect(session_id, connection)
