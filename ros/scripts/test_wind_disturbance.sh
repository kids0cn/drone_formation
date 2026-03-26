#!/bin/bash
# 风扰测试脚本
# 用于测试不同的风扰条件

echo "=========================================="
echo "PX4编队飞行系统 - 风扰测试"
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

# 测试不同的风扰条件
echo "测试不同的风扰条件..."
echo ""

# 测试1：无风扰
echo "=========================================="
echo "测试1：无风扰"
echo "=========================================="
echo "风速: 0 m/s"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test1_no_wind \
    test_duration:=60 \
    gui:=false

echo ""

# 测试2：微风
echo "=========================================="
echo "测试2：微风"
echo "=========================================="
echo "风速: 2 m/s"
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 添加风扰
echo "添加风扰..."
python3 -c "
import rospy
from geometry_msgs.msg import Vector3

# 创建发布者
pub = rospy.Publisher('/wind_disturbance', Vector3, queue_size=10)
rospy.init_node('wind_disturbance_tester')

# 发送风扰
rate = rospy.Rate(10)  # 10Hz
start_time = rospy.Time.now()

while (rospy.Time.now() - start_time).to_sec() < 60:
    # 创建风扰消息
    wind = Vector3()
    wind.x = 2.0  # 北向风速 (m/s)
    wind.y = 0.0  # 东向风速 (m/s)
    wind.z = 0.0  # 垂直风速 (m/s)
    
    pub.publish(wind)
    rate.sleep()
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

# 测试3：中风
echo "=========================================="
echo "测试3：中风"
echo "=========================================="
echo "风速: 5 m/s"
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 添加风扰
echo "添加风扰..."
python3 -c "
import rospy
from geometry_msgs.msg import Vector3

# 创建发布者
pub = rospy.Publisher('/wind_disturbance', Vector3, queue_size=10)
rospy.init_node('wind_disturbance_tester')

# 发送风扰
rate = rospy.Rate(10)  # 10Hz
start_time = rospy.Time.now()

while (rospy.Time.now() - start_time).to_sec() < 60:
    # 创建风扰消息
    wind = Vector3()
    wind.x = 5.0  # 北向风速 (m/s)
    wind.y = 0.0  # 东向风速 (m/s)
    wind.z = 0.0  # 垂直风速 (m/s)
    
    pub.publish(wind)
    rate.sleep()
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

# 测试4：强风
echo "=========================================="
echo "测试4：强风"
echo "=========================================="
echo "风速: 10 m/s"
echo ""

# 启动仿真
roslaunch drone_formation complete_system.launch gui:=false &
SIM_PID=$!

# 等待仿真启动
sleep 10

# 添加风扰
echo "添加风扰..."
python3 -c "
import rospy
from geometry_msgs.msg import Vector3

# 创建发布者
pub = rospy.Publisher('/wind_disturbance', Vector3, queue_size=10)
rospy.init_node('wind_disturbance_tester')

# 发送风扰
rate = rospy.Rate(10)  # 10Hz
start_time = rospy.Time.now()

while (rospy.Time.now() - start_time).to_sec() < 60:
    # 创建风扰消息
    wind = Vector3()
    wind.x = 10.0  # 北向风速 (m/s)
    wind.y = 0.0   # 东向风速 (m/s)
    wind.z = 0.0   # 垂直风速 (m/s)
    
    pub.publish(wind)
    rate.sleep()
"

# 停止仿真
kill $SIM_PID 2>/dev/null

echo ""

echo "=========================================="
echo "风扰测试完成"
echo "=========================================="
