from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID

class SessionCreate(BaseModel):
    """创建会话的请求模型"""
    api_key: str
    model: str = "claude-sonnet-4-5-20250929"
    system_prompt: str = ""

class SessionResponse(BaseModel):
    """会话响应模型"""
    session_id: str
    api_key: Optional[str] = None
    model: Optional[str] = None
    system_prompt: Optional[str] = None
    created_at: Optional[datetime] = None
    status: str

class SessionUpdate(BaseModel):
    """更新会话的请求模型"""
    status: Optional[str] = None

class MessageCreate(BaseModel):
    """创建消息的请求模型"""
    content: str

class MessageResponse(BaseModel):
    """消息响应模型"""
    message_id: str
    role: Optional[str] = None
    content: Optional[Any] = None
    created_at: Optional[datetime] = None
    status: str

class ToolUseCreate(BaseModel):
    """创建工具使用的请求模型"""
    message_id: str
    tool_name: str
    input: Dict[str, Any]

class ToolUseResponse(BaseModel):
    """工具使用响应模型"""
    id: str
    session_id: str
    message_id: str
    tool_name: str
    input: Dict[str, Any]
    output: Optional[Dict[str, Any]] = None
    created_at: Optional[datetime] = None
