#!/bin/bash
# 稳定性测试脚本
# 用于测试系统稳定性

echo "=========================================="
echo "PX4编队飞行系统 - 稳定性测试"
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

# 测试系统稳定性
echo "测试系统稳定性..."
echo ""

# 测试1：长时间运行
echo "=========================================="
echo "测试1：长时间运行"
echo "=========================================="
echo "测试时长: 5分钟"
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 测试长时间运行
echo "测试长时间运行..."
python3 -c "
import rospy
from geometry_msgs.msg import Vector3
import time

# 初始化ROS节点
rospy.init_node('stability_tester')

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

# 测试5分钟
print('开始测试...')
rospy.sleep(300)  # 5分钟

# 分析结果
if error_history:
    errors = [e['x']**2 + e['y']**2 + e['z']**2 for e in error_history]
    avg_error = sum(errors) / len(errors)
    max_error = max(errors)
    
    print(f'测试时长: 300秒')
    print(f'数据点数: {len(error_history)}')
    print(f'平均误差: {avg_error:.3f}m')
    print(f'最大误差: {max_error:.3f}m')
else:
    print('未收到数据')
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

# 测试2：多次重启
echo "=========================================="
echo "测试2：多次重启"
echo "=========================================="
echo "重启次数: 5次"
echo ""

# 测试多次重启
for i in {1..5}; do
    echo "重启测试 $i/5..."
    
    # 启动仿真
    roslaunch drone_formation complete_system.launch gui:=false &
    SIM_PID=$!
    
    # 等待仿真启动
    sleep 10
    
    # 测试30秒
    python3 -c "
import rospy
from geometry_msgs.msg import Vector3
import time

# 初始化ROS节点
rospy.init_node('restart_tester_$i')

# 订阅编队误差
error_count = 0
start_time = time.time()

def error_callback(msg):
    global error_count
    error_count += 1

# 创建订阅者
rospy.Subscriber('/formation/error', Vector3, error_callback)

# 测试30秒
rospy.sleep(30)

# 计算数据接收率
duration = time.time() - start_time
receive_rate = error_count / duration if duration > 0 else 0

print(f'重启 $i: 接收 {error_count} 个数据包, 接收率: {receive_rate:.1f}Hz')
"
    
    # 停止仿真
    kill $SIM_PID 2>/dev/null
    
    # 等待一段时间
    sleep 2
done

echo ""

echo "=========================================="
echo "稳定性测试完成"
echo "=========================================="
