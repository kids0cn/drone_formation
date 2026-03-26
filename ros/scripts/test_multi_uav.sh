#!/bin/bash
# 多机测试脚本
# 用于测试不同数量的无人机编队

echo "=========================================="
echo "PX4编队飞行系统 - 多机测试"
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

# 测试不同数量的无人机编队
echo "测试不同数量的无人机编队..."
echo ""

# 测试1：双机编队
echo "=========================================="
echo "测试1：双机编队"
echo "=========================================="
echo "无人机数量: 2"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test1_dual_uav \
    test_duration:=60 \
    gui:=false

echo ""

# 测试2：三机编队
echo "=========================================="
echo "测试2：三机编队"
echo "=========================================="
echo "无人机数量: 3"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test2_triple_uav \
    test_duration:=60 \
    gui:=false

echo ""

# 测试3：四机编队
echo "=========================================="
echo "测试3：四机编队"
echo "=========================================="
echo "无人机数量: 4"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test3_quad_uav \
    test_duration:=60 \
    gui:=false

echo ""

# 测试4：五机编队
echo "=========================================="
echo "测试4：五机编队"
echo "=========================================="
echo "无人机数量: 5"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test4_penta_uav \
    test_duration:=60 \
    gui:=false

echo ""

echo "=========================================="
echo "多机测试完成"
echo "=========================================="
