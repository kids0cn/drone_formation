#!/bin/bash
# 快速测试脚本
# 用于快速验证系统是否正常工作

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

# 启动仿真
echo "启动仿真..."
echo "这将启动:"
echo "  - Gazebo仿真环境"
echo "  - 两架PX4无人机"
echo "  - MAVROS连接"
echo "  - 编队控制"
echo "  - 可视化"
echo ""
echo "按Ctrl+C停止仿真"
echo ""

roslaunch drone_formation complete_system.launch gui:=true
