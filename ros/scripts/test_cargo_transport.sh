#!/bin/bash
# 货物运输测试脚本
# 用于测试不同的货物运输场景

echo "=========================================="
echo "PX4编队飞行系统 - 货物运输测试"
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

# 测试不同的货物运输场景
echo "测试不同的货物运输场景..."
echo ""

# 测试1：轻载运输
echo "=========================================="
echo "测试1：轻载运输"
echo "=========================================="
echo "货物重量: 0.5kg"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test1_light_cargo \
    test_duration:=60 \
    gui:=false

echo ""

# 测试2：中载运输
echo "=========================================="
echo "测试2：中载运输"
echo "=========================================="
echo "货物重量: 1.0kg"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test2_medium_cargo \
    test_duration:=60 \
    gui:=false

echo ""

# 测试3：重载运输
echo "=========================================="
echo "测试3：重载运输"
echo "=========================================="
echo "货物重量: 1.5kg"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test3_heavy_cargo \
    test_duration:=60 \
    gui:=false

echo ""

# 测试4：超重运输
echo "=========================================="
echo "测试4：超重运输"
echo "=========================================="
echo "货物重量: 2.0kg"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test4_overweight_cargo \
    test_duration:=60 \
    gui:=false

echo ""

echo "=========================================="
echo "货物运输测试完成"
echo "=========================================="
