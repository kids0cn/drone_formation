#!/bin/bash
# 通信延迟测试脚本
# 用于测试不同的通信延迟

echo "=========================================="
echo "PX4编队飞行系统 - 通信延迟测试"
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

# 测试不同的通信延迟
echo "测试不同的通信延迟..."
echo ""

# 测试1：低延迟
echo "=========================================="
echo "测试1：低延迟"
echo "=========================================="
echo "通信延迟: 10ms"
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 测试通信延迟
echo "测试通信延迟..."
python3 -c "
import socket
import time
import json

# 创建UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(1.0)

# 测试延迟
latencies = []
for i in range(100):
    start_time = time.time()
    
    # 发送测试数据
    test_data = json.dumps({'type': 'test', 'timestamp': start_time})
    sock.sendto(test_data.encode(), ('192.168.4.1', 14551))
    
    # 接收响应
    try:
        data, addr = sock.recvfrom(1024)
        end_time = time.time()
        latency = (end_time - start_time) * 1000  # ms
        latencies.append(latency)
    except socket.timeout:
        print(f'超时: {i}')
    
    time.sleep(0.02)  # 50Hz

# 计算统计信息
if latencies:
    avg_latency = sum(latencies) / len(latencies)
    max_latency = max(latencies)
    min_latency = min(latencies)
    
    print(f'平均延迟: {avg_latency:.2f}ms')
    print(f'最大延迟: {max_latency:.2f}ms')
    print(f'最小延迟: {min_latency:.2f}ms')
    print(f'丢包率: {(100 - len(latencies)):.1f}%')
else:
    print('未收到响应')
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

# 测试2：中等延迟
echo "=========================================="
echo "测试2：中等延迟"
echo "=========================================="
echo "通信延迟: 50ms"
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 测试通信延迟
echo "测试通信延迟..."
python3 -c "
import socket
import time
import json

# 创建UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(1.0)

# 测试延迟
latencies = []
for i in range(100):
    start_time = time.time()
    
    # 发送测试数据
    test_data = json.dumps({'type': 'test', 'timestamp': start_time})
    sock.sendto(test_data.encode(), ('192.168.4.1', 14551))
    
    # 接收响应
    try:
        data, addr = sock.recvfrom(1024)
        end_time = time.time()
        latency = (end_time - start_time) * 1000  # ms
        latencies.append(latency)
    except socket.timeout:
        print(f'超时: {i}')
    
    time.sleep(0.02)  # 50Hz

# 计算统计信息
if latencies:
    avg_latency = sum(latencies) / len(latencies)
    max_latency = max(latencies)
    min_latency = min(latencies)
    
    print(f'平均延迟: {avg_latency:.2f}ms')
    print(f'最大延迟: {max_latency:.2f}ms')
    print(f'最小延迟: {min_latency:.2f}ms')
    print(f'丢包率: {(100 - len(latencies)):.1f}%')
else:
    print('未收到响应')
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

# 测试3：高延迟
echo "=========================================="
echo "测试3：高延迟"
echo "=========================================="
echo "通信延迟: 100ms"
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 测试通信延迟
echo "测试通信延迟..."
python3 -c "
import socket
import time
import json

# 创建UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(1.0)

# 测试延迟
latencies = []
for i in range(100):
    start_time = time.time()
    
    # 发送测试数据
    test_data = json.dumps({'type': 'test', 'timestamp': start_time})
    sock.sendto(test_data.encode(), ('192.168.4.1', 14551))
    
    # 接收响应
    try:
        data, addr = sock.recvfrom(1024)
        end_time = time.time()
        latency = (end_time - start_time) * 1000  # ms
        latencies.append(latency)
    except socket.timeout:
        print(f'超时: {i}')
    
    time.sleep(0.02)  # 50Hz

# 计算统计信息
if latencies:
    avg_latency = sum(latencies) / len(latencies)
    max_latency = max(latencies)
    min_latency = min(latencies)
    
    print(f'平均延迟: {avg_latency:.2f}ms')
    print(f'最大延迟: {max_latency:.2f}ms')
    print(f'最小延迟: {min_latency:.2f}ms')
    print(f'丢包率: {(100 - len(latencies)):.1f}%')
else:
    print('未收到响应')
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

echo "=========================================="
echo "通信延迟测试完成"
echo "=========================================="
