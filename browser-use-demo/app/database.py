from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# 从环境变量获取数据库 URL，默认为 SQLite
# DATABASE_URL = os.environ.get(
#     "DATABASE_URL",
#     "postgresql://user:password@localhost:5432/browser_use"
# )
DATABASE_URL = "sqlite:///./browser_use.db"

# 创建数据库引擎
engine = create_engine(DATABASE_URL)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基类
Base = declarative_base()
