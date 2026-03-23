# Browser Use Demo - 演示说明步骤

## 系统概述

本演示系统是一个基于 Claude API 和 Playwright 的浏览器自动化工具，使用 FastAPI 作为后端，提供了以下功能：

- **会话管理**：创建、获取和结束会话
- **聊天功能**：与 Claude 进行交互，发送消息并接收响应
- **浏览器自动化**：Claude 可以控制浏览器进行网页访问、点击、输入等操作
- **实时进度**：通过 WebSocket 实时显示浏览器操作进度
- **VNC 连接**：直接在前端查看浏览器操作过程
- **数据持久化**：聊天记录存储在数据库中

## 环境准备

### 方法 1：本地开发（无需 Docker）

1. **安装 Python 3.11+**
   - 从 [Python 官网](https://www.python.org/downloads/) 下载并安装

2. **安装依赖**
   ```bash
   # 克隆仓库
   git clone https://github.com/ouyangtn/brower-use-demo.git
   cd brower-use-demo

   # 安装 Python 依赖
   pip install -r requirements.txt

   # 安装 Playwright 浏览器
   playwright install
   ```

3. **启动服务**
   ```bash
   uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload
   ```

4. **访问系统**
   - 打开浏览器，访问 http://127.0.0.1:8080/

### 方法 2：使用 Docker Compose

1. **安装 Docker 和 Docker Compose**
   - 从 [Docker 官网](https://www.docker.com/get-started) 下载并安装

2. **配置环境**
   ```bash
   # 克隆仓库
   git clone https://github.com/ouyangtn/brower-use-demo.git
   cd brower-use-demo

   # 复制环境变量文件
   cp .env.example .env

   # 编辑 .env 文件，添加你的 Anthropic API Key
   # ANTHROPIC_API_KEY=your_api_key_here
   ```

3. **启动服务**
   ```bash
   # 构建并启动容器
   docker-compose up --build
   ```

4. **访问系统**
   - 主界面：http://localhost:8080/
   - NoVNC 浏览器视图：http://localhost:6080/

## 演示步骤

### 步骤 1：创建会话

1. 在主界面的 "Anthropic API Key" 输入框中输入你的 API 密钥
2. 点击 "Create Session" 按钮
3. 等待会话创建成功（会显示会话 ID）

### 步骤 2：发送测试消息

在聊天输入框中输入以下测试消息之一，然后点击 "Send" 按钮：

#### 测试例子 1：访问网站并获取信息
```
请访问 Anthropic 官方网站，然后告诉我网站的主要内容。
```

#### 测试例子 2：搜索信息
```
请访问 Wikipedia，搜索 "Artificial Intelligence"，然后告诉我搜索结果的主要内容。
```

#### 测试例子 3：填写表单
```
请访问 https://example.com，然后在页面上找到搜索框并输入 "test"。
```

### 步骤 3：查看实时进度

1. 发送消息后，在聊天区域会显示实时的进度更新
2. 可以看到 Claude 的思考过程、工具使用情况和浏览器操作结果

### 步骤 4：查看浏览器操作

1. 点击 "Connect VNC" 按钮
2. 在弹出的 VNC 窗口中输入密码：`password`
3. 可以实时看到浏览器的操作过程

### 步骤 5：结束会话

测试完成后，点击 "End Session" 按钮结束会话，释放资源。

## 系统功能详解

### 1. 会话管理

- **创建会话**：生成唯一的会话 ID，初始化浏览器实例
- **获取会话**：通过会话 ID 获取会话信息
- **结束会话**：关闭浏览器实例，更新会话状态

### 2. 聊天功能

- **发送消息**：向 Claude 发送用户消息
- **接收响应**：接收 Claude 的响应和思考过程
- **消息历史**：查看完整的聊天记录

### 3. 浏览器自动化

Claude 可以使用以下浏览器操作：

- **导航**：访问指定 URL
- **点击**：点击页面元素
- **输入**：在输入框中输入文本
- **滚动**：滚动页面或元素
- **表单操作**：填写和提交表单
- **文本提取**：提取页面文本内容
- **截图**：捕获页面截图

### 4. 实时进度

通过 WebSocket 实时传输以下信息：

- **文本响应**：Claude 的文本输出
- **工具使用**：Claude 使用的工具和参数
- **工具结果**：工具执行的结果，包括输出和截图
- **错误信息**：如果发生错误，显示错误信息

### 5. VNC 连接

- **直接连接**：从前端直接连接 VNC 查看浏览器
- **实时查看**：实时观察浏览器的操作过程

## 常见问题与解决方案

### 1. 会话创建失败

**错误信息**："Failed to create session. Please try again."

**可能原因**：
- API 密钥无效
- Playwright 浏览器未安装
- 端口被占用

**解决方案**：
- 检查 API 密钥是否正确
- 运行 `playwright install` 安装浏览器
- 尝试使用不同的端口启动服务

### 2. 浏览器操作失败

**可能原因**：
- 网站有反自动化措施
- 网络连接问题
- 页面加载超时

**解决方案**：
- 尝试访问其他网站
- 检查网络连接
- 增加等待时间

### 3. VNC 连接失败

**错误信息**："Failed to connect to VNC server"

**可能原因**：
- VNC 服务器未启动
- 端口被占用

**解决方案**：
- 检查 VNC 服务器是否在运行
- 尝试重启服务

## 技术架构

### 后端

- **FastAPI**：高性能 Web 框架，提供 API 端点
- **SQLAlchemy**：ORM 框架，用于数据库操作
- **WebSocket**：实时通信
- **Playwright**：浏览器自动化

### 前端

- **HTML5**：页面结构
- **JavaScript**：交互逻辑
- **CSS**：样式设计
- **WebSocket**：实时通信

### 数据库

- **SQLite**：本地开发使用
- **PostgreSQL**：生产环境使用

## 注意事项

1. **API 密钥安全**：不要在公共场合分享你的 API 密钥
2. **资源使用**：每个会话会创建一个浏览器实例，使用完成后记得结束会话
3. **响应时间**：根据网络速度和任务复杂度，响应时间可能会有所不同
4. **网站限制**：某些网站可能会阻止自动化操作，这是正常现象

## 总结

本演示系统展示了如何使用 Claude API 和 Playwright 构建一个功能完整的浏览器自动化工具。通过 FastAPI 后端和 WebSocket 实时通信，用户可以与 Claude 进行交互，观察 Claude 控制浏览器完成各种任务。

系统支持本地开发和 Docker 部署两种方式，用户可以根据自己的环境选择合适的部署方式。

希望这个演示能够帮助你理解如何构建类似的浏览器自动化系统，以及如何与 Claude API 进行集成。