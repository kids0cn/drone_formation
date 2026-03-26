#!/bin/bash
# 单机测试脚本
# 用于测试单架无人机的基本功能

echo "=========================================="
echo "PX4编队飞行系统 - 单机测试"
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

# 启动单机仿真
echo "启动单机仿真..."
echo "这将启动:"
echo "  - Gazebo仿真环境"
echo "  - 一架PX4无人机"
echo "  - MAVROS连接"
echo ""
echo "测试步骤:"
echo "  1. 等待无人机启动完成"
echo "  2. 在另一个终端运行: rosservice call /uav1/mavros/cmd/arming \"value: true\""
echo "  3. 运行: rosservice call /uav1/mavros/set_mode \"base_mode: 0, custom_mode: 'OFFBOARD'\""
echo "  4. 运行: rostopic pub /uav1/mavros/setpoint_position/local geometry_msgs/PoseStamped \"header: {stamp: now, frame_id: 'map'}, pose: {position: {x: 0, y: 0, z: 5}, orientation: {x: 0, y: 0, z: 0, w: 1}}\""
echo ""
echo "按Ctrl+C停止仿真"
echo ""

# 启动PX4 SITL
cd ~/PX4-Autopilot
make px4_sitl_default gazebo_iris
