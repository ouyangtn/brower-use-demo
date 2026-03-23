# 实施方案：将 Streamlit 界面替换为 FastAPI 后端

## 1. 项目概述

本方案旨在将现有的 Streamlit 界面替换为 FastAPI 后端，提供更灵活、可扩展的 API 架构，同时保持核心的浏览器自动化功能。

## 2. 技术栈选择

### 后端
- **FastAPI** - 高性能 Web 框架，支持异步处理  
- **SQLAlchemy** - ORM 框架，用于数据库操作
- **PostgreSQL** - 关系型数据库，用于持久化聊天记录
- **Redis** - 用于会话管理和缓存
- **WebSocket** - 用于实时进度流式传输
- **Playwright** - 浏览器自动化（已有）

### 前端
- **HTML5** - 基础页面结构
- **JavaScript** - 前端逻辑
- **Tailwind CSS** - 样式（可选）
- **Socket.IO** - WebSocket 客户端（可选）

### 容器化
- **Docker** - 容器化部署
- **Docker Compose** - 多服务编排

## 3. 系统架构

```mermaid
flowchart TD
    Client[前端客户端] <--> API[FastAPI 后端]
    API <--> Redis[Redis 会话存储]
    API <--> DB[PostgreSQL 数据库]
    API <--> Browser[Playwright 浏览器]
    API <--> VNC[VNC 服务器]
    Client <--> WebSocket[WebSocket 连接]
    WebSocket <--> API
```

## 4. API 设计

### 4.1 会话管理 API

#### 创建会话
- **POST** `/api/sessions`
- 请求体：
  ```json
  {
    "api_key": "string",
    "model": "string",
    "system_prompt": "string"
  }
  ```
- 响应：
  ```json
  {
    "session_id": "string",
    "status": "active"
  }
  ```

#### 获取会话信息
- **GET** `/api/sessions/{session_id}`
- 响应：
  ```json
  {
    "session_id": "string",
    "api_key": "string",
    "model": "string",
    "system_prompt": "string",
    "created_at": "datetime",
    "status": "string"
  }
  ```

#### 结束会话
- **DELETE** `/api/sessions/{session_id}`
- 响应：
  ```json
  {
    "status": "success",
    "message": "Session ended"
  }
  ```

### 4.2 聊天 API

#### 发送消息
- **POST** `/api/sessions/{session_id}/messages`
- 请求体：
  ```json
  {
    "content": "string"
  }
  ```
- 响应：
  ```json
  {
    "message_id": "string",
    "status": "processing"
  }
  ```

#### 获取聊天记录
- **GET** `/api/sessions/{session_id}/messages`
- 响应：
  ```json
  [
    {
      "message_id": "string",
      "role": "user",
      "content": "string",
      "created_at": "datetime"
    },
    {
      "message_id": "string",
      "role": "assistant",
      "content": "string",
      "created_at": "datetime"
    }
  ]
  ```

### 4.3 实时进度传输

#### WebSocket 端点
- **WS** `/ws/sessions/{session_id}`
- 消息格式：
  ```json
  {
    "type": "text" | "tool_use" | "tool_result" | "error",
    "data": "string" | object
  }
  ```

### 4.4 VNC 连接 API

#### 获取 VNC 连接信息
- **GET** `/api/sessions/{session_id}/vnc`
- 响应：
  ```json
  {
    "url": "string",
    "password": "string",
    "port": "number"
  }
  ```

## 5. 数据库设计

### 5.1 会话表 (`sessions`)
| 字段名 | 数据类型 | 约束 | 描述 |
|--------|---------|------|------|
| `id` | `UUID` | `PRIMARY KEY` | 会话 ID |
| `api_key` | `VARCHAR(255)` | `NOT NULL` | Anthropic API 密钥 |
| `model` | `VARCHAR(255)` | `NOT NULL` | 模型名称 |
| `system_prompt` | `TEXT` | | 系统提示 |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | 创建时间 |
| `updated_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | 更新时间 |
| `status` | `VARCHAR(50)` | `DEFAULT 'active'` | 会话状态 |

### 5.2 消息表 (`messages`)
| 字段名 | 数据类型 | 约束 | 描述 |
|--------|---------|------|------|
| `id` | `UUID` | `PRIMARY KEY` | 消息 ID |
| `session_id` | `UUID` | `REFERENCES sessions(id)` | 会话 ID |
| `role` | `VARCHAR(50)` | `NOT NULL` | 角色（user/assistant） |
| `content` | `JSONB` | `NOT NULL` | 消息内容 |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | 创建时间 |

### 5.3 工具使用表 (`tool_uses`)
| 字段名 | 数据类型 | 约束 | 描述 |
|--------|---------|------|------|
| `id` | `UUID` | `PRIMARY KEY` | 工具使用 ID |
| `session_id` | `UUID` | `REFERENCES sessions(id)` | 会话 ID |
| `message_id` | `UUID` | `REFERENCES messages(id)` | 消息 ID |
| `tool_name` | `VARCHAR(255)` | `NOT NULL` | 工具名称 |
| `input` | `JSONB` | `NOT NULL` | 工具输入 |
| `output` | `JSONB` | | 工具输出 |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | 创建时间 |

## 6. 并发处理策略

### 6.1 会话隔离
- 每个会话使用独立的浏览器实例
- 使用 Redis 存储会话状态
- 会话 ID 作为唯一标识符

### 6.2 异步处理
- 使用 FastAPI 的异步特性
- 使用 `asyncio` 处理并发任务
- 浏览器操作使用 Playwright 的异步 API

### 6.3 竞态条件避免
- 使用数据库事务确保数据一致性
- 使用 Redis 锁保护共享资源
- 实现幂等性操作

## 7. Docker 配置

### 7.1 Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 7.2 Docker Compose
```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis
      - vnc
    environment:
      - DATABASE_URL=postgresql://user:password@db:5432/browser_use
      - REDIS_URL=redis://redis:6379/0
      - VNC_SERVER=vnc:5900

  db:
    image: postgres:15
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=browser_use
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7

  vnc:
    image: consol/ubuntu-xfce-vnc
    ports:
      - "5900:5900"
      - "6901:6901"
    environment:
      - VNC_PW=password

volumes:
  postgres_data:
```

## 8. 前端实现

### 8.1 基础 HTML 结构
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Browser Use Demo</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-100">
    <div class="container mx-auto p-4">
        <h1 class="text-2xl font-bold mb-4">Browser Use Demo</h1>
        
        <div class="mb-4">
            <input type="text" id="api-key" placeholder="Enter Anthropic API Key" class="p-2 border rounded">
            <button id="create-session" class="p-2 bg-blue-500 text-white rounded">Create Session</button>
        </div>
        
        <div class="grid grid-cols-2 gap-4">
            <div class="bg-white rounded-lg shadow p-4">
                <h2 class="text-xl font-semibold mb-2">Chat</h2>
                <div id="chat-messages" class="h-80 overflow-y-auto border rounded p-2 mb-2"></div>
                <div class="flex">
                    <input type="text" id="message-input" placeholder="Type your message..." class="flex-1 p-2 border rounded-l">
                    <button id="send-message" class="p-2 bg-blue-500 text-white rounded-r">Send</button>
                </div>
            </div>
            
            <div class="bg-white rounded-lg shadow p-4">
                <h2 class="text-xl font-semibold mb-2">Browser</h2>
                <div id="vnc-container" class="h-80 border rounded"></div>
                <button id="connect-vnc" class="mt-2 p-2 bg-green-500 text-white rounded">Connect VNC</button>
            </div>
        </div>
    </div>
    
    <script>
        // 前端逻辑
        let sessionId = null;
        let ws = null;
        
        // 创建会话
        document.getElementById('create-session').addEventListener('click', async () => {
            const apiKey = document.getElementById('api-key').value;
            
            const response = await fetch('/api/sessions', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    api_key: apiKey,
                    model: 'claude-sonnet-4-5-20250929',
                    system_prompt: ''
                })
            });
            
            const data = await response.json();
            sessionId = data.session_id;
            console.log('Session created:', sessionId);
            
            // 建立 WebSocket 连接
            ws = new WebSocket(`ws://localhost:8000/ws/sessions/${sessionId}`);
            
            ws.onmessage = (event) => {
                const message = JSON.parse(event.data);
                console.log('WebSocket message:', message);
                
                // 处理不同类型的消息
                if (message.type === 'text') {
                    addMessage('assistant', message.data);
                } else if (message.type === 'tool_use') {
                    addMessage('assistant', `Tool used: ${message.data.name}`);
                } else if (message.type === 'tool_result') {
                    addMessage('tool', message.data.output);
                } else if (message.type === 'error') {
                    addMessage('error', message.data);
                }
            };
        });
        
        // 发送消息
        document.getElementById('send-message').addEventListener('click', async () => {
            if (!sessionId) return;
            
            const message = document.getElementById('message-input').value;
            if (!message) return;
            
            addMessage('user', message);
            document.getElementById('message-input').value = '';
            
            const response = await fetch(`/api/sessions/${sessionId}/messages`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ content: message })
            });
            
            const data = await response.json();
            console.log('Message sent:', data);
        });
        
        // 连接 VNC
        document.getElementById('connect-vnc').addEventListener('click', async () => {
            if (!sessionId) return;
            
            const response = await fetch(`/api/sessions/${sessionId}/vnc`);
            const data = await response.json();
            console.log('VNC info:', data);
            
            // 这里可以集成 VNC 客户端库
            // 例如：noVNC
        });
        
        // 添加消息到聊天界面
        function addMessage(role, content) {
            const chatMessages = document.getElementById('chat-messages');
            const messageDiv = document.createElement('div');
            messageDiv.className = `mb-2 ${role === 'user' ? 'text-right' : 'text-left'}`;
            messageDiv.innerHTML = `<strong>${role}:</strong> ${content}`;
            chatMessages.appendChild(messageDiv);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
    </script>
</body>
</html>
```

## 9. 实现步骤

### 9.1 后端实现
1. 创建 FastAPI 项目结构
2. 实现会话管理 API
3. 实现聊天 API
4. 实现 WebSocket 端点
5. 实现 VNC 连接 API
6. 集成数据库和 Redis
7. 实现并发会话处理

### 9.2 前端实现
1. 创建基础 HTML 页面
2. 实现会话创建功能
3. 实现聊天功能
4. 实现 WebSocket 连接
5. 实现 VNC 连接功能

### 9.3 容器化配置
1. 创建 Dockerfile
2. 创建 Docker Compose 配置
3. 测试容器化部署

## 10. 测试策略

### 10.1 单元测试
- 测试 API 端点
- 测试会话管理
- 测试消息处理

### 10.2 集成测试
- 测试完整的会话流程
- 测试 WebSocket 连接
- 测试 VNC 连接

### 10.3 性能测试
- 测试并发会话处理
- 测试响应时间
- 测试资源使用

## 11. 部署策略

### 11.1 本地开发
- 使用 Docker Compose 启动所有服务
- 访问 http://localhost:8000

### 11.2本地部署
- 在目录终端运行以下命令  
- 安装 Python 依赖  pip install -r requirements.txt
- 安装 Playwright 浏览器 playwright install chromium
- 打开 app/database.py 文件，将 DATABASE_URL 修改为：DATABASE_URL = "sqlite:///./browser_use.db"
- 移除 PostgreSQL 依赖 ：从 requirements.txt 中移除 psycopg2-binary
- 启动服务: uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload
- 浏览器打开：http://localhost:8080/

### 11.3 远程部署
- 使用 Docker Compose 部署到云服务器
- 配置域名和 SSL
- 设置环境变量

## 12. 监控和维护

### 12.1 日志记录
- 实现结构化日志
- 集成日志管理工具

### 12.2 监控
- 监控 API 响应时间
- 监控服务器资源使用
- 监控浏览器实例状态

### 12.3 错误处理
- 实现统一的错误处理
- 提供详细的错误信息
- 实现重试机制

## 13. 总结

本方案提供了一个完整的实现框架，将 Streamlit 界面替换为 FastAPI 后端，同时实现了所有要求的功能。通过使用现代的 Web 技术栈和容器化部署，该方案具有良好的可扩展性和可维护性。

### 关键优势
- **高性能**：使用 FastAPI 和异步处理
- **可扩展**：支持并发会话
- **实时性**：使用 WebSocket 进行实时传输
- **可部署**：完整的 Docker 配置
- **用户友好**：基础前端界面

### 注意事项
- 需要确保安全处理 API 密钥
- 需要合理管理浏览器实例资源
- 需要优化数据库查询性能
- 需要处理WebSocket连接的稳定性

通过本方案的实施，可以为用户提供一个功能完整、性能良好的浏览器自动化工具，同时保持代码的可维护性和可扩展性。