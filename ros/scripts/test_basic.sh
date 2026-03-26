#!/bin/bash
# 基础测试脚本
# 用于测试基本功能

echo "=========================================="
echo "PX4编队飞行系统 - 基础测试"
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

# 基础测试
echo "基础测试..."
echo ""

# 测试1：检查ROS节点
echo "=========================================="
echo "测试1：检查ROS节点"
echo "=========================================="
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 检查ROS节点
echo "检查ROS节点..."
python3 -c "
import rospy
import time

# 初始化ROS节点
rospy.init_node('basic_tester')

# 获取所有节点
nodes = rospy.get_published_topics()

print(f'已发布话题数量: {len(nodes)}')

# 检查关键话题
key_topics = [
    '/uav1/mavros/state',
    '/uav2/mavros/state',
    '/uav1/mavros/local_position/pose',
    '/uav2/mavros/local_position/pose',
    '/formation/error',
    '/formation/status'
]

print('检查关键话题:')
for topic in key_topics:
    found = any(topic in t[0] for t in nodes)
    status = '✓' if found else '✗'
    print(f'  {status} {topic}')
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

# 测试2：检查通信
echo "=========================================="
echo "测试2：检查通信"
echo "=========================================="
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 检查通信
echo "检查通信..."
python3 -c "
import rospy
from geometry_msgs.msg import Vector3
import time

# 初始化ROS节点
rospy.init_node('comm_tester')

# 订阅编队误差
error_count = 0
start_time = time.time()

def error_callback(msg):
    global error_count
    error_count += 1

# 创建订阅者
rospy.Subscriber('/formation/error', Vector3, error_callback)

# 测试5秒
print('开始测试...')
rospy.sleep(5)

# 计算数据接收率
duration = time.time() - start_time
receive_rate = error_count / duration if duration > 0 else 0

print(f'测试时长: 5秒')
print(f'接收数据包: {error_count}')
print(f'接收率: {receive_rate:.1f}Hz')

if receive_rate > 40:
    print('✓ 通信正常')
else:
    print('✗ 通信异常')
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

echo "=========================================="
echo "基础测试完成"
echo "=========================================="
