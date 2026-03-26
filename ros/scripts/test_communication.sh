#!/bin/bash
# 通信测试脚本
# 用于测试ESP32与PX4之间的通信

echo "=========================================="
echo "PX4编队飞行系统 - 通信测试"
echo "=========================================="

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "错误: Python3未安装"
    exit 1
fi

echo "Python版本: $(python3 --version)"
echo ""

# 检查依赖
echo "检查Python依赖..."
python3 -c "import pymavlink" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "安装pymavlink..."
    pip3 install pymavlink
fi

python3 -c "import serial" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "安装pyserial..."
    pip3 install pyserial
fi

echo "依赖检查完成"
echo ""

# 运行通信测试
echo "运行通信测试..."
echo ""
echo "测试选项:"
echo "  1. 基本连接测试"
echo "  2. 吞吐量测试"
echo "  3. 延迟测试"
echo "  4. 丢包测试"
echo ""

python3 tests/test_communication.py
