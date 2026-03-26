#!/bin/bash
# 快速测试脚本
# 用于快速验证系统功能

echo "=========================================="
echo "PX4编队飞行系统 - 快速测试"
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

# 快速测试
echo "快速测试..."
echo ""

# 测试1：启动仿真
echo "=========================================="
echo "测试1：启动仿真"
echo "=========================================="
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 测试基本功能
echo "测试基本功能..."
python3 -c "
import rospy
from geometry_msgs.msg import Vector3
import time

# 初始化ROS节点
rospy.init_node('quick_tester')

# 订阅编队误差
error_count = 0
start_time = time.time()

def error_callback(msg):
    global error_count
    error_count += 1

# 创建订阅者
rospy.Subscriber('/formation/error', Vector3, error_callback)

# 测试10秒
print('开始测试...')
rospy.sleep(10)

# 计算数据接收率
duration = time.time() - start_time
receive_rate = error_count / duration if duration > 0 else 0

print(f'测试时长: 10秒')
print(f'接收数据包: {error_count}')
print(f'接收率: {receive_rate:.1f}Hz')

if receive_rate > 40:
    print('✓ 系统正常')
else:
    print('✗ 系统异常')
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

echo "=========================================="
echo "快速测试完成"
echo "=========================================="
