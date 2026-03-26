#!/bin/bash
# 传感器噪声测试脚本
# 用于测试不同的传感器噪声条件

echo "=========================================="
echo "PX4编队飞行系统 - 传感器噪声测试"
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

# 测试不同的传感器噪声条件
echo "测试不同的传感器噪声条件..."
echo ""

# 测试1：低噪声
echo "=========================================="
echo "测试1：低噪声"
echo "=========================================="
echo "传感器噪声: 0.1m"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test1_low_noise \
    test_duration:=60 \
    gui:=false

echo ""

# 测试2：中等噪声
echo "=========================================="
echo "测试2：中等噪声"
echo "=========================================="
echo "传感器噪声: 0.5m"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test2_medium_noise \
    test_duration:=60 \
    gui:=false

echo ""

# 测试3：高噪声
echo "=========================================="
echo "测试3：高噪声"
echo "=========================================="
echo "传感器噪声: 1.0m"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test3_high_noise \
    test_duration:=60 \
    gui:=false

echo ""

# 测试4：极高噪声
echo "=========================================="
echo "测试4：极高噪声"
echo "=========================================="
echo "传感器噪声: 2.0m"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test4_very_high_noise \
    test_duration:=60 \
    gui:=false

echo ""

echo "=========================================="
echo "传感器噪声测试完成"
echo "=========================================="
