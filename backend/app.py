from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
import os
from dotenv import load_dotenv
import datetime
import logging

# 从db.py导入数据库函数
from db import get_db_connection, release_db_connection, init_db_pool, close_db_pool

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# JWT配置
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'super-secret-key')  # 生产环境中使用环境变量
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = datetime.timedelta(hours=1)
jwt = JWTManager(app)

# 初始化数据库连接池
init_db_pool()

# 导入API蓝图
from brand_api import brand_api
from phone_api import phone_api
from customer_api import customer_api
from order_api import order_api
from stats_api import stats_api

# 注册API蓝图
app.register_blueprint(brand_api)
app.register_blueprint(phone_api)
app.register_blueprint(customer_api)
app.register_blueprint(order_api)
app.register_blueprint(stats_api)

# 添加根路由
@app.route('/')
def index():
    return jsonify({"message": "手机销售管理系统API服务正在运行", "status": "online"}), 200

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, password))
        user = cursor.fetchone()
        
        if user:
            access_token = create_access_token(identity=username)
            return jsonify({"access_token": access_token, "username": username}), 200
        else:
            return jsonify({"message": "用户名或密码错误!"}), 401
    except Exception as e:
        return jsonify({"message": f"登录失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@app.route('/api/check-auth', methods=['GET'])
@jwt_required()
def check_auth():
    current_user = get_jwt_identity()
    return jsonify({"authenticated": True, "username": current_user}), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
