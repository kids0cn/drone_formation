#!/bin/bash
# 电池消耗测试脚本
# 用于测试不同的电池消耗条件

echo "=========================================="
echo "PX4编队飞行系统 - 电池消耗测试"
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

# 测试不同的电池消耗条件
echo "测试不同的电池消耗条件..."
echo ""

# 测试1：满电量
echo "=========================================="
echo "测试1：满电量"
echo "=========================================="
echo "电池电量: 100%"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test1_full_battery \
    test_duration:=60 \
    gui:=false

echo ""

# 测试2：中等电量
echo "=========================================="
echo "测试2：中等电量"
echo "=========================================="
echo "电池电量: 50%"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test2_medium_battery \
    test_duration:=60 \
    gui:=false

echo ""

# 测试3：低电量
echo "=========================================="
echo "测试3：低电量"
echo "=========================================="
echo "电池电量: 20%"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test3_low_battery \
    test_duration:=60 \
    gui:=false

echo ""

# 测试4：极低电量
echo "=========================================="
echo "测试4：极低电量"
echo "=========================================="
echo "电池电量: 10%"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test4_very_low_battery \
    test_duration:=60 \
    gui:=false

echo ""

echo "=========================================="
echo "电池消耗测试完成"
echo "=========================================="
