from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List
from uuid import UUID, uuid4
import json
import asyncio
from datetime import datetime
import os

from app.database import SessionLocal, engine, Base
from app.models import Session as DB_Session, Message, ToolUse
from app.schemas import (
    SessionCreate, SessionResponse, SessionUpdate,
    MessageCreate, MessageResponse, ToolUseCreate, ToolUseResponse
)
from app.browser_manager import BrowserManager
from app.websocket_manager import ConnectionManager
from app.vnc_manager import VNCManager

# 创建数据库表
Base.metadata.create_all(bind=engine)

# 创建 FastAPI 应用
app = FastAPI(
    title="Browser Use Demo API",
    description="API for browser automation with Claude",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该设置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件
static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# 依赖项
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 全局管理器
browser_manager = BrowserManager()
websocket_manager = ConnectionManager()
vnc_manager = VNCManager()

# 会话管理 API
@app.post("/api/sessions", response_model=SessionResponse)
async def create_session(session: SessionCreate, db: Session = Depends(get_db)):
    """创建新会话"""
    # 生成会话 ID
    session_id = uuid4()
    
    # 创建数据库记录
    db_session = DB_Session(
        id=session_id,
        api_key=session.api_key,
        model=session.model,
        system_prompt=session.system_prompt,
        status="active"
    )
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    
    # 初始化浏览器实例
    await browser_manager.create_browser(str(session_id))
    
    return SessionResponse(
        session_id=str(db_session.id),
        status=db_session.status
    )

@app.get("/api/sessions/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str, db: Session = Depends(get_db)):
    """获取会话信息"""
    try:
        # 将字符串转换为 UUID 对象
        session_id_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    
    db_session = db.query(DB_Session).filter(DB_Session.id == session_id_uuid).first()
    if not db_session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return SessionResponse(
        session_id=str(db_session.id),
        api_key=db_session.api_key,
        model=db_session.model,
        system_prompt=db_session.system_prompt,
        created_at=db_session.created_at,
        status=db_session.status
    )

@app.delete("/api/sessions/{session_id}")
async def end_session(session_id: str, db: Session = Depends(get_db)):
    """结束会话"""
    try:
        # 将字符串转换为 UUID 对象
        session_id_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    
    # 查找会话
    db_session = db.query(DB_Session).filter(DB_Session.id == session_id_uuid).first()
    if not db_session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # 更新会话状态
    db_session.status = "ended"
    db.commit()
    
    # 关闭浏览器实例
    await browser_manager.close_browser(session_id)
    
    # 关闭 WebSocket 连接
    await websocket_manager.disconnect_all(session_id)
    
    return {"status": "success", "message": "Session ended"}

# 聊天 API
@app.post("/api/sessions/{session_id}/messages", response_model=MessageResponse)
async def send_message(
    session_id: str,
    message: MessageCreate,
    db: Session = Depends(get_db)
):
    """发送消息"""
    try:
        # 将字符串转换为 UUID 对象
        session_id_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    
    # 检查会话是否存在
    db_session = db.query(DB_Session).filter(DB_Session.id == session_id_uuid).first()
    if not db_session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if db_session.status != "active":
        raise HTTPException(status_code=400, detail="Session is not active")
    
    # 生成消息 ID
    message_id = uuid4()
    
    # 创建用户消息记录
    db_message = Message(
        id=message_id,
        session_id=session_id_uuid,
        role="user",
        content=message.content
    )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    
    # 异步处理消息
    asyncio.create_task(
        process_message(session_id, str(message_id), message.content, db, db_session)
    )
    
    return MessageResponse(
        message_id=str(db_message.id),
        status="processing"
    )

@app.get("/api/sessions/{session_id}/messages", response_model=List[MessageResponse])
async def get_messages(session_id: str, db: Session = Depends(get_db)):
    """获取聊天记录"""
    try:
        # 将字符串转换为 UUID 对象
        session_id_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    
    # 检查会话是否存在
    db_session = db.query(DB_Session).filter(DB_Session.id == session_id_uuid).first()
    if not db_session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # 获取消息记录
    messages = db.query(Message).filter(Message.session_id == session_id_uuid).order_by(Message.created_at).all()
    
    return [
        MessageResponse(
            message_id=str(msg.id),
            role=msg.role,
            content=msg.content,
            created_at=msg.created_at,
            status="completed"
        )
        for msg in messages
    ]

# WebSocket 端点
@app.websocket("/ws/sessions/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str, db: Session = Depends(get_db)):
    """WebSocket 端点，用于实时进度传输"""
    try:
        # 将字符串转换为 UUID 对象
        session_id_uuid = UUID(session_id)
    except ValueError:
        await websocket.close(code=1008, reason="Invalid session ID format")
        return
    
    # 检查会话是否存在
    db_session = db.query(DB_Session).filter(DB_Session.id == session_id_uuid).first()
    if not db_session:
        await websocket.close(code=1008, reason="Session not found")
        return
    
    if db_session.status != "active":
        await websocket.close(code=1008, reason="Session is not active")
        return
    
    # 接受连接
    await websocket.accept()
    await websocket_manager.connect(session_id, websocket)
    
    try:
        while True:
            # 接收消息（如果需要）
            data = await websocket.receive_text()
            # 可以处理客户端发送的消息
    except WebSocketDisconnect:
        await websocket_manager.disconnect(session_id, websocket)

# VNC 连接 API
@app.get("/api/sessions/{session_id}/vnc")
async def get_vnc_info(session_id: str, db: Session = Depends(get_db)):
    """获取 VNC 连接信息"""
    try:
        # 将字符串转换为 UUID 对象
        session_id_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    
    # 检查会话是否存在
    db_session = db.query(DB_Session).filter(DB_Session.id == session_id_uuid).first()
    if not db_session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if db_session.status != "active":
        raise HTTPException(status_code=400, detail="Session is not active")
    
    # 获取 VNC 连接信息
    vnc_info = await vnc_manager.get_vnc_info(session_id)
    
    return vnc_info

# 处理消息的异步函数
async def process_message(session_id: str, message_id: str, content: str, db: Session, db_session: DB_Session):
    """处理用户消息并生成响应"""
    try:
        # 获取浏览器实例
        browser = await browser_manager.get_browser(session_id)
        
        # 导入必要的模块
        from browser_use_demo.loop import sampling_loop, APIProvider
        from browser_use_demo.tools import BrowserTool
        from anthropic.types.beta import BetaContentBlockParam
        from browser_use_demo.tools import ToolResult
        
        # 准备消息历史
        messages = []
        try:
            # 将字符串转换为 UUID 对象
            session_id_uuid = UUID(session_id)
        except ValueError:
            # 发送错误消息
            await websocket_manager.send_message(
                session_id,
                {
                    "type": "error",
                    "data": "Invalid session ID format"
                }
            )
            return
        
        db_messages = db.query(Message).filter(Message.session_id == session_id_uuid).order_by(Message.created_at).all()
        for msg in db_messages:
            messages.append({
                "role": msg.role,
                "content": msg.content
            })
        
        # 定义回调函数
        async def output_callback(content_block: BetaContentBlockParam):
            """处理模型输出"""
            # 发送 WebSocket 消息
            await websocket_manager.send_message(
                session_id,
                {
                    "type": "text" if content_block.get("type") == "text" else "tool_use",
                    "data": content_block
                }
            )
        
        async def tool_output_callback(result: ToolResult, tool_id: str):
            """处理工具输出"""
            # 发送 WebSocket 消息
            await websocket_manager.send_message(
                session_id,
                {
                    "type": "tool_result",
                    "data": {
                        "tool_id": tool_id,
                        "output": result.output,
                        "error": result.error,
                        "base64_image": result.base64_image
                    }
                }
            )
        
        def api_response_callback(request, response, error):
            """处理 API 响应"""
            if error:
                # 发送错误消息
                asyncio.create_task(
                    websocket_manager.send_message(
                        session_id,
                        {
                            "type": "error",
                            "data": str(error)
                        }
                    )
                )
        
        # 运行采样循环
        updated_messages = await sampling_loop(
            model=db_session.model,
            provider=APIProvider.ANTHROPIC,
            system_prompt_suffix=db_session.system_prompt,
            messages=messages,
            output_callback=output_callback,
            tool_output_callback=tool_output_callback,
            api_response_callback=api_response_callback,
            api_key=db_session.api_key,
            max_tokens=8192,
            browser_tool=browser
        )
        
        # 保存更新后的消息
        for i, msg in enumerate(updated_messages):
            if i >= len(db_messages):
                # 新增的消息
                new_message = Message(
                    id=uuid4(),
                    session_id=session_id_uuid,
                    role=msg["role"],
                    content=msg["content"]
                )
                db.add(new_message)
        
        db.commit()
        
    except Exception as e:
        # 发送错误消息
        await websocket_manager.send_message(
            session_id,
            {
                "type": "error",
                "data": str(e)
            }
        )
        # 记录错误
        print(f"Error processing message: {e}")

# 根路径
@app.get("/")
async def root():
    return FileResponse(os.path.join(static_dir, "index.html"))

# 健康检查
@app.get("/health")
async def health_check():
    return {"status": "healthy"}
