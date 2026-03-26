#!/bin/bash
# 超越测试脚本
# 用于测试超越级功能

echo "=========================================="
echo "PX4编队飞行系统 - 超越测试"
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

# 超越测试
echo "超越测试..."
echo ""

# 测试1：超越编队
echo "=========================================="
echo "测试1：超越编队"
echo "=========================================="
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 测试超越编队
echo "测试超越编队..."
python3 -c "
import rospy
from geometry_msgs.msg import Vector3
import time

# 初始化ROS节点
rospy.init_node('transcendent_formation_tester')

# 订阅编队误差
error_history = []
start_time = time.time()

def error_callback(msg):
    global error_history
    error_history.append({
        'time': time.time() - start_time,
        'x': msg.x,
        'y': msg.y,
        'z': msg.z
    })

# 创建订阅者
rospy.Subscriber('/formation/error', Vector3, error_callback)

# 测试900秒
print('开始测试...')
rospy.sleep(900)

# 分析结果
if error_history:
    errors = [e['x']**2 + e['y']**2 + e['z']**2 for e in error_history]
    avg_error = sum(errors) / len(errors)
    max_error = max(errors)
    
    print(f'测试时长: 900秒')
    print(f'数据点数: {len(error_history)}')
    print(f'平均误差: {avg_error:.3f}m')
    print(f'最大误差: {max_error:.3f}m')
    
    if avg_error < 1.0:
        print('✓ 超越编队正常')
    else:
        print('✗ 超越编队异常')
else:
    print('未收到数据')
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

# 测试2：超越任务
echo "=========================================="
echo "测试2：超越任务"
echo "=========================================="
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 测试超越任务
echo "测试超越任务..."
python3 -c "
import rospy
from geometry_msgs.msg import Vector3
import time

# 初始化ROS节点
rospy.init_node('transcendent_task_tester')

# 订阅编队误差
error_history = []
start_time = time.time()

def error_callback(msg):
    global error_history
    error_history.append({
        'time': time.time() - start_time,
        'x': msg.x,
        'y': msg.y,
        'z': msg.z
    })

# 创建订阅者
rospy.Subscriber('/formation/error', Vector3, error_callback)

# 测试900秒
print('开始测试...')
rospy.sleep(900)

# 分析结果
if error_history:
    errors = [e['x']**2 + e['y']**2 + e['z']**2 for e in error_history]
    avg_error = sum(errors) / len(errors)
    max_error = max(errors)
    
    print(f'测试时长: 900秒')
    print(f'数据点数: {len(error_history)}')
    print(f'平均误差: {avg_error:.3f}m')
    print(f'最大误差: {max_error:.3f}m')
    
    if avg_error < 1.0:
        print('✓ 超越任务正常')
    else:
        print('✗ 超越任务异常')
else:
    print('未收到数据')
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

echo "=========================================="
echo "超越测试完成"
echo "=========================================="
