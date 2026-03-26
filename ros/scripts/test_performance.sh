#!/bin/bash
# 性能测试脚本
# 用于测试系统性能

echo "=========================================="
echo "PX4编队飞行系统 - 性能测试"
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

# 测试系统性能
echo "测试系统性能..."
echo ""

# 测试1：CPU使用率
echo "=========================================="
echo "测试1：CPU使用率"
echo "=========================================="
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 测试CPU使用率
echo "测试CPU使用率..."
python3 -c "
import psutil
import time

# 获取CPU使用率
cpu_percent = psutil.cpu_percent(interval=1)
print(f'CPU使用率: {cpu_percent}%')

# 获取内存使用率
memory = psutil.virtual_memory()
print(f'内存使用率: {memory.percent}%')
print(f'内存总量: {memory.total / 1024 / 1024:.1f} MB')
print(f'内存已用: {memory.used / 1024 / 1024:.1f} MB')
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

# 测试2：网络延迟
echo "=========================================="
echo "测试2：网络延迟"
echo "=========================================="
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 测试网络延迟
echo "测试网络延迟..."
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
        pass
    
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

# 测试3：控制频率
echo "=========================================="
echo "测试3：控制频率"
echo "=========================================="
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 测试控制频率
echo "测试控制频率..."
python3 -c "
import rospy
from geometry_msgs.msg import TwistStamped

# 初始化ROS节点
rospy.init_node('control_frequency_tester')

# 订阅控制指令
control_count = 0
start_time = None

def control_callback(msg):
    global control_count, start_time
    if start_time is None:
        start_time = rospy.Time.now()
    control_count += 1

# 创建订阅者
rospy.Subscriber('/uav2/mavros/setpoint_velocity/cmd_vel', TwistStamped, control_callback)

# 测试10秒
rospy.sleep(10)

# 计算控制频率
if start_time:
    duration = (rospy.Time.now() - start_time).to_sec()
    frequency = control_count / duration
    print(f'控制指令数量: {control_count}')
    print(f'测试时长: {duration:.1f}秒')
    print(f'控制频率: {frequency:.1f}Hz')
else:
    print('未收到控制指令')
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

echo "=========================================="
echo "性能测试完成"
echo "=========================================="
