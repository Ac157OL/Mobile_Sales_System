import psycopg2
from psycopg2 import pool
import os
from dotenv import load_dotenv
import logging

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 数据库连接池
connection_pool = None

def init_db_pool():
    """初始化数据库连接池"""
    global connection_pool
    try:
        if connection_pool is None:
            connection_pool = psycopg2.pool.SimpleConnectionPool(
                1,  # 最小连接数
                20,  # 最大连接数
                host=os.environ.get('DB_HOST', 'localhost'),
                port=os.environ.get('DB_PORT', '8888'),
                database=os.environ.get('DB_NAME', 'postgres'),
                user=os.environ.get('DB_USER', 'app_user'),
                password=os.environ.get('DB_PASSWORD', 'App@1234')
            )
            logger.info("数据库连接池初始化成功")
    except Exception as e:
        logger.error(f"数据库连接池初始化失败: {str(e)}")
        raise

def get_db_connection():
    """从连接池获取数据库连接"""
    global connection_pool
    if connection_pool is None:
        init_db_pool()
    return connection_pool.getconn()

def release_db_connection(conn):
    """将连接归还到连接池"""
    global connection_pool
    if connection_pool is not None:
        connection_pool.putconn(conn)

def close_db_pool():
    """关闭数据库连接池"""
    global connection_pool
    if connection_pool is not None:
        connection_pool.closeall()
        logger.info("数据库连接池已关闭")
