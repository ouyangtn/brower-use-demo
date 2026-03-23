# 本地启动项目指南

由于系统中没有安装 Docker，本指南提供了一种在本地直接启动项目的方法，无需使用容器化技术。

## 前提条件

1. **Python 3.11+**：确保安装了 Python 3.11 或更高版本
2. **PostgreSQL**：安装并运行 PostgreSQL 数据库
3. **Redis**：安装并运行 Redis 服务
4. **VNC 服务器**：安装并运行 VNC 服务器（可选，用于查看浏览器操作）
5. **Anthropic API 密钥**：获取 Anthropic API 密钥

## 步骤

### 1. 安装依赖

```bash
# 安装 Python 依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器
playwright install chromium
```

### 2. 配置数据库

1. **创建数据库**：
   ```bash
   # 使用 psql 命令创建数据库
   psql -U postgres -c "CREATE DATABASE browser_use;"
   psql -U postgres -c "CREATE USER user WITH PASSWORD 'password';"
   psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE browser_use TO user;"
   ```

2. **配置环境变量**：
   创建 `.env` 文件，添加以下内容：
   ```
   DATABASE_URL=postgresql://user:password@localhost:5432/browser_use
   REDIS_URL=redis://localhost:6379/0
   VNC_SERVER=localhost:5900
   VNC_PASSWORD=password
   ```

### 3. 启动服务

1. **启动 PostgreSQL**：
   ```bash
   # Windows
   net start postgresql-x64-15
   
   # Linux
   sudo systemctl start postgresql
   
   # macOS
   brew services start postgresql
   ```

2. **启动 Redis**：
   ```bash
   # Windows
   redis-server.exe
   
   # Linux
   sudo systemctl start redis
   
   # macOS
   brew services start redis
   ```

3. **启动 VNC 服务器**（可选）：
   - 安装并配置 VNC 服务器，设置密码为 `password`

4. **启动 FastAPI 服务**：
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

### 4. 访问应用

打开浏览器，访问 http://localhost:8000，输入 Anthropic API 密钥，创建会话并开始使用。

## 替代方案：使用 SQLite

如果没有 PostgreSQL，可以使用 SQLite 作为替代方案：

1. **修改数据库配置**：
   - 打开 `app/database.py` 文件
   - 将 DATABASE_URL 修改为：
     ```python
     DATABASE_URL = "sqlite:///./browser_use.db"
     ```

2. **移除 PostgreSQL 依赖**：
   - 从 `requirements.txt` 中移除 `psycopg2-binary`

3. **启动服务**：
   - 跳过 PostgreSQL 相关步骤
   - 直接启动 FastAPI 服务

## 故障排除

### 1. 数据库连接失败
- 检查 PostgreSQL 是否运行
- 检查数据库连接字符串是否正确
- 确保数据库用户和密码正确

### 2. Redis 连接失败
- 检查 Redis 是否运行
- 检查 Redis 连接字符串是否正确

### 3. 浏览器启动失败
- 确保 Playwright 已正确安装
- 检查系统是否有足够的资源

### 4. VNC 连接失败
- 检查 VNC 服务器是否运行
- 检查 VNC 密码是否正确
- 确保 VNC 端口未被占用

## 注意事项

- **API 密钥安全**：不要在代码中硬编码 API 密钥
- **资源管理**：浏览器实例会占用系统资源，建议在使用后关闭会话
- **性能**：本地运行可能不如容器化部署稳定，特别是在处理多个会话时
- **兼容性**：某些功能可能在不同操作系统上表现不同

## 总结

通过本指南，您可以在本地直接启动项目，无需使用 Docker。虽然这种方式可能不如容器化部署那么隔离和可移植，但对于开发和测试来说已经足够。

如果您在启动过程中遇到任何问题，请参考故障排除部分，或查看项目的日志输出以获取更多信息。