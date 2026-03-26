#!/bin/bash
# 紧急降落测试脚本
# 用于测试不同的紧急降落场景

echo "=========================================="
echo "PX4编队飞行系统 - 紧急降落测试"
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

# 测试不同的紧急降落场景
echo "测试不同的紧急降落场景..."
echo ""

# 测试1：正常降落
echo "=========================================="
echo "测试1：正常降落"
echo "=========================================="
echo "降落方式: 正常降落"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test1_normal_landing \
    test_duration:=60 \
    gui:=false

echo ""

# 测试2：紧急降落
echo "=========================================="
echo "测试2：紧急降落"
echo "=========================================="
echo "降落方式: 紧急降落"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test2_emergency_landing \
    test_duration:=60 \
    gui:=false

echo ""

# 测试3：低电量降落
echo "=========================================="
echo "测试3：低电量降落"
echo "=========================================="
echo "降落方式: 低电量降落"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test3_low_battery_landing \
    test_duration:=60 \
    gui:=false

echo ""

# 测试4：通信丢失降落
echo "=========================================="
echo "测试4：通信丢失降落"
echo "=========================================="
echo "降落方式: 通信丢失降落"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test4_comm_loss_landing \
    test_duration:=60 \
    gui:=false

echo ""

echo "=========================================="
echo "紧急降落测试完成"
echo "=========================================="
