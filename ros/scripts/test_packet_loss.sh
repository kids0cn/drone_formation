#!/bin/bash
# 丢包测试脚本
# 用于测试不同的丢包率

echo "=========================================="
echo "PX4编队飞行系统 - 丢包测试"
echo "=========================================="

# 检查ROS环境
if [ -z "$ROS_DISTRO" ]; then
    echo "错误: ROS环境未设置"
    echo "请运行: source /opt/ros/noetic/setup.bash"
    exit 1
fi

echo "ROS版本: $ROS_DISTRO"
echo ""

# 检查工作空间
if [ -z "$CATKIN_WS" ]; then
    CATKIN_WS="$HOME/catkin_ws"
fi

echo "工作空间: $CATKIN_WS"
echo ""

# 编译工作空间
echo "编译工作空间..."
cd "$CATKIN_WS"
catkin_make
source devel/setup.bash
echo "编译完成"
echo ""

# 测试不同的丢包率
echo "测试不同的丢包率..."
echo ""

# 测试1：无丢包
echo "=========================================="
echo "测试1：无丢包"
echo "=========================================="
echo "丢包率: 0%"
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 测试丢包率
echo "测试丢包率..."
python3 -c "
import socket
import time
import json

# 创建UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(1.0)

# 测试丢包率
sent_packets = 0
received_packets = 0

for i in range(100):
    # 发送测试数据
    test_data = json.dumps({'type': 'test', 'seq': i, 'timestamp': time.time()})
    sock.sendto(test_data.encode(), ('192.168.4.1', 14551))
    sent_packets += 1
    
    # 接收响应
    try:
        data, addr = sock.recvfrom(1024)
        received_packets += 1
    except socket.timeout:
        pass
    
    time.sleep(0.02)  # 50Hz

# 计算丢包率
packet_loss = (sent_packets - received_packets) / sent_packets * 100

print(f'发送包数: {sent_packets}')
print(f'接收包数: {received_packets}')
print(f'丢包率: {packet_loss:.1f}%')
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

# 测试2：低丢包率
echo "=========================================="
echo "测试2：低丢包率"
echo "=========================================="
echo "丢包率: 5%"
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 测试丢包率
echo "测试丢包率..."
python3 -c "
import socket
import time
import json
import random

# 创建UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(1.0)

# 测试丢包率
sent_packets = 0
received_packets = 0
dropped_packets = 0

for i in range(100):
    # 模拟丢包
    if random.random() < 0.05:  # 5%丢包率
        dropped_packets += 1
        time.sleep(0.02)
        continue
    
    # 发送测试数据
    test_data = json.dumps({'type': 'test', 'seq': i, 'timestamp': time.time()})
    sock.sendto(test_data.encode(), ('192.168.4.1', 14551))
    sent_packets += 1
    
    # 接收响应
    try:
        data, addr = sock.recvfrom(1024)
        received_packets += 1
    except socket.timeout:
        pass
    
    time.sleep(0.02)  # 50Hz

# 计算丢包率
packet_loss = (sent_packets - received_packets) / sent_packets * 100

print(f'发送包数: {sent_packets}')
print(f'接收包数: {received_packets}')
print(f'丢包率: {packet_loss:.1f}%')
print(f'模拟丢包: {dropped_packets}')
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

# 测试3：高丢包率
echo "=========================================="
echo "测试3：高丢包率"
echo "=========================================="
echo "丢包率: 20%"
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 测试丢包率
echo "测试丢包率..."
python3 -c "
import socket
import time
import json
import random

# 创建UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(1.0)

# 测试丢包率
sent_packets = 0
received_packets = 0
dropped_packets = 0

for i in range(100):
    # 模拟丢包
    if random.random() < 0.20:  # 20%丢包率
        dropped_packets += 1
        time.sleep(0.02)
        continue
    
    # 发送测试数据
    test_data = json.dumps({'type': 'test', 'seq': i, 'timestamp': time.time()})
    sock.sendto(test_data.encode(), ('192.168.4.1', 14551))
    sent_packets += 1
    
    # 接收响应
    try:
        data, addr = sock.recvfrom(1024)
        received_packets += 1
    except socket.timeout:
        pass
    
    time.sleep(0.02)  # 50Hz

# 计算丢包率
packet_loss = (sent_packets - received_packets) / sent_packets * 100

print(f'发送包数: {sent_packets}')
print(f'接收包数: {received_packets}')
print(f'丢包率: {packet_loss:.1f}%')
print(f'模拟丢包: {dropped_packets}')
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

echo "=========================================="
echo "丢包测试完成"
echo "=========================================="
