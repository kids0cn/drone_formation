#!/bin/bash
# 完整测试脚本
# 用于测试整个系统

echo "=========================================="
echo "PX4编队飞行系统 - 完整测试"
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

# 测试1：通信测试
echo "=========================================="
echo "测试1：通信测试"
echo "=========================================="
echo "测试ESP32与PX4之间的通信..."
echo ""

# 测试2：单机测试
echo "=========================================="
echo "测试2：单机测试"
echo "=========================================="
echo "测试单架无人机的基本功能..."
echo ""

# 测试3：双机编队测试
echo "=========================================="
echo "测试3：双机编队测试"
echo "=========================================="
echo "测试双机编队飞行..."
echo ""

# 启动完整系统
echo "=========================================="
echo "启动完整系统"
echo "=========================================="
echo "这将启动:"
echo "  - Gazebo仿真环境"
echo "  - 两架PX4无人机"
echo "  - MAVROS连接"
echo "  - 编队控制"
echo "  - 可视化"
echo "  - 数据记录"
echo ""
echo "按Ctrl+C停止仿真"
echo ""

roslaunch drone_formation complete_system_with_recording.launch gui:=true
