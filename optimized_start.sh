#!/bin/bash

# 获取脚本所在目录的绝对路径
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

echo "===================================================="
echo "        手机销售管理系统 - 优化启动脚本              "
echo "===================================================="
echo ""

# 检测操作系统
OS_TYPE="unknown"
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS_TYPE="linux"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS_TYPE="macos"
elif [[ "$OSTYPE" == "cygwin" ]] || [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
    OS_TYPE="windows"
fi

echo "检测到操作系统: $OS_TYPE"

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # 恢复颜色

# 1. 检查系统依赖
echo -e "\n${BLUE}[步骤 1/4] 检查系统依赖...${NC}"

# 仅在Linux下检查系统包
if [ "$OS_TYPE" == "linux" ]; then
    MISSING_DEPS=false
    
    # 检查是否可以使用apt
    if command -v apt &> /dev/null; then
        # 检查是否为root用户或sudo权限
        if [ $(id -u) -eq 0 ] || command -v sudo &> /dev/null; then
            SUDO_CMD=""
            if [ $(id -u) -ne 0 ] && command -v sudo &> /dev/null; then
                SUDO_CMD="sudo"
            fi
            
            # 检查libpq-dev是否已安装
            if ! dpkg -l | grep -q "libpq-dev"; then
                echo -e "${YELLOW}⚠️  需要安装libpq-dev来支持PostgreSQL连接...${NC}"
                read -p "是否自动安装libpq-dev和其他必要开发包? (y/n) " -n 1 -r
                echo
                if [[ $REPLY =~ ^[Yy]$ ]]; then
                    echo "正在安装必要的系统依赖..."
                    $SUDO_CMD apt update && $SUDO_CMD apt install -y libpq-dev python3-dev build-essential
                    echo -e "${GREEN}✓ 已安装系统依赖${NC}"
                else
                    echo -e "${YELLOW}⚠️  没有安装系统依赖，数据库连接可能会失败${NC}"
                    echo "  可以手动安装: sudo apt update && sudo apt install -y libpq-dev python3-dev build-essential"
                    MISSING_DEPS=true
                fi
            else
                echo -e "${GREEN}✓ 系统依赖检查通过${NC}"
            fi
        else
            echo -e "${YELLOW}⚠️  警告: 需要root权限或sudo检查系统依赖${NC}"
            echo "  请确保已安装: libpq-dev python3-dev build-essential"
            MISSING_DEPS=true
        fi
    else
        echo -e "${YELLOW}⚠️  警告: 无法使用apt检查系统依赖${NC}"
        echo "  请确保已安装数据库连接所需的开发包"
        MISSING_DEPS=true
    fi
else
    echo -e "${YELLOW}⚠️  非Linux系统，跳过系统依赖检查${NC}"
    echo "  在Windows/macOS上，请确保已正确安装PostgreSQL客户端库"
fi

# 2. 检查 Python 环境
echo -e "\n${BLUE}[步骤 2/4] 检查Python环境...${NC}"

# 检查Python命令
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
    echo -e "${GREEN}✓ 找到Python 3: $(python3 --version)${NC}"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
    echo -e "${GREEN}✓ 找到Python: $(python --version)${NC}"
else
    echo -e "${RED}✗ 错误: 未找到Python命令。请安装Python 3:${NC}"
    if [ "$OS_TYPE" == "linux" ]; then
        echo "  sudo apt install python3 python3-venv python3-full"
    elif [ "$OS_TYPE" == "macos" ]; then
        echo "  brew install python3"
    else
        echo "  请访问 https://www.python.org/downloads/ 下载安装"
    fi
    exit 1
fi

# 3. 检查Node.js环境
echo -e "\n${BLUE}[步骤 3/4] 检查Node.js环境...${NC}"

if command -v node &> /dev/null; then
    echo -e "${GREEN}✓ 找到Node.js: $(node --version)${NC}"
else
    echo -e "${YELLOW}⚠️  警告: 未找到Node.js。前端可能无法启动。${NC}"
    if [ "$OS_TYPE" == "linux" ]; then
        echo "  安装命令: sudo apt install nodejs npm"
    elif [ "$OS_TYPE" == "macos" ]; then
        echo "  安装命令: brew install node"
    else
        echo "  请访问 https://nodejs.org/ 下载安装"
    fi
fi

if command -v npm &> /dev/null; then
    echo -e "${GREEN}✓ 找到npm: $(npm --version)${NC}"
else
    echo -e "${YELLOW}⚠️  警告: 未找到npm。前端可能无法启动。${NC}"
    echo "  通常npm会随Node.js一起安装"
fi

# 4. 启动服务
echo -e "\n${BLUE}[步骤 4/4] 启动应用服务...${NC}"

# 启动后端
echo -e "\n${BLUE}启动后端服务...${NC}"
cd "$SCRIPT_DIR"

# 创建uv虚拟环境（如果不存在）
if [ ! -d ".venv" ]; then
    echo "创建uv虚拟环境..."
    export PATH="$HOME/.local/bin:$PATH"
    uv venv
    if [ $? -ne 0 ]; then
        echo -e "${RED}✗ 错误: 创建uv虚拟环境失败。请确保已安装uv:${NC}"
        echo "  curl -LsSf https://astral.sh/uv/install.sh | sh"
        exit 1
    fi
    
    # 安装Python依赖
    echo "安装Python依赖..."
    uv pip install flask==2.3.3 flask-cors==4.0.0 psycopg2==2.9.7 flask-jwt-extended==4.5.3 python-dotenv==1.0.0
    if [ $? -ne 0 ]; then
        echo -e "${RED}✗ 错误: Python依赖安装失败${NC}"
        exit 1
    fi
fi

# 激活虚拟环境并安装依赖
echo "激活虚拟环境并安装依赖..."
(
    # 使用uv环境激活
    source .venv/bin/activate
    export PATH="$HOME/.local/bin:$PATH"
    
    echo -e "${GREEN}✓ 后端依赖安装完成${NC}"
    
    echo "正在启动Flask后端服务..."
    # 在非调试模式下启动Flask，确保日志输出到文件
    FLASK_APP=app.py python backend/app.py > backend/backend.log 2>&1 &
) &
BACKEND_PID=$!

# 等待后端启动
echo "等待后端启动..."
WAIT_TIME=0
MAX_WAIT=30
while [ $WAIT_TIME -lt $MAX_WAIT ]; do
    if grep -q "Running on http" backend/backend.log 2>/dev/null; then
        echo -e "${GREEN}✓ 后端服务已启动 (PID: $BACKEND_PID)${NC}"
        echo -e "${BLUE}日志输出:${NC}"
        tail -5 backend/backend.log
        break
    fi
    sleep 1
    ((WAIT_TIME++))
    if [ $(($WAIT_TIME % 5)) -eq 0 ]; then
        echo "等待后端启动中...已等待 $WAIT_TIME 秒"
    fi
done

if [ $WAIT_TIME -ge $MAX_WAIT ]; then
    echo -e "${RED}✗ 警告: 等待后端服务超时${NC}"
    echo -e "${YELLOW}查看日志:${NC}"
    cat backend/backend.log
    echo ""
    echo -e "${YELLOW}尝试通过curl测试后端服务是否运行:${NC}"
    curl -s http://localhost:5000/ > /dev/null
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ 后端服务实际上已经运行!${NC}"
    else
        echo -e "${RED}✗ 后端服务确实未能启动${NC}"
        exit 1
    fi
fi

# 启动前端
echo -e "\n${BLUE}启动前端服务...${NC}"

cd "$SCRIPT_DIR/frontend"
if command -v npm &> /dev/null; then
    echo "安装前端依赖..."
    npm install --no-audit --no-fund --loglevel=error || {
        echo -e "${YELLOW}⚠️  警告: 前端依赖安装可能不完整，尝试继续启动...${NC}"
    }
    
    echo "启动前端开发服务器..."
    npm run serve || {
        echo -e "${RED}✗ 错误: 前端服务启动失败${NC}"
        kill $BACKEND_PID
        exit 1
    }
else
    echo -e "${RED}✗ 错误: 未找到npm，无法启动前端服务。${NC}"
    echo "请安装Node.js和npm后手动启动前端:"
    echo "  cd $SCRIPT_DIR/frontend && npm install && npm run serve"
    
    # 让后端继续运行
    echo ""
    echo -e "${YELLOW}后端服务仍在运行。按Ctrl+C停止后端服务。${NC}"
    wait $BACKEND_PID
fi

# 如果前端意外退出，终止后端
kill $BACKEND_PID 2>/dev/null
