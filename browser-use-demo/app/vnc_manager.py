from typing import Dict, Optional
import os
import uuid

class VNCManager:
    """VNC 管理器，用于管理虚拟机的 VNC 连接"""
    
    def __init__(self):
        # 存储会话 ID 到 VNC 信息的映射
        self.vnc_info: Dict[str, dict] = {}
        # VNC 服务器配置
        self.vnc_server = os.environ.get("VNC_SERVER", "localhost:5900")
        self.vnc_password = os.environ.get("VNC_PASSWORD", "password")
    
    async def get_vnc_info(self, session_id: str) -> dict:
        """获取 VNC 连接信息"""
        if session_id not in self.vnc_info:
            # 生成 VNC 连接信息
            self.vnc_info[session_id] = {
                "url": f"ws://{self.vnc_server.replace(':5900', ':6901')}/websockify",
                "password": self.vnc_password,
                "port": 5900
            }
        
        return self.vnc_info[session_id]
    
    async def cleanup_vnc_info(self, session_id: str):
        """清理 VNC 连接信息"""
        if session_id in self.vnc_info:
            del self.vnc_info[session_id]
