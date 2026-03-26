#!/bin/bash
# 队形切换测试脚本
# 用于测试不同的队形切换场景

echo "=========================================="
echo "PX4编队飞行系统 - 队形切换测试"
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

# 测试不同的队形切换场景
echo "测试不同的队形切换场景..."
echo ""

# 测试1：一字形到V字形
echo "=========================================="
echo "测试1：一字形到V字形"
echo "=========================================="
echo "队形切换: 一字形 -> V字形"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test1_line_to_v \
    test_duration:=60 \
    gui:=false

echo ""

# 测试2：V字形到菱形
echo "=========================================="
echo "测试2：V字形到菱形"
echo "=========================================="
echo "队形切换: V字形 -> 菱形"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test2_v_to_diamond \
    test_duration:=60 \
    gui:=false

echo ""

# 测试3：菱形到圆形
echo "=========================================="
echo "测试3：菱形到圆形"
echo "=========================================="
echo "队形切换: 菱形 -> 圆形"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test3_diamond_to_circle \
    test_duration:=60 \
    gui:=false

echo ""

# 测试4：圆形到一字形
echo "=========================================="
echo "测试4：圆形到一字形"
echo "=========================================="
echo "队形切换: 圆形 -> 一字形"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test4_circle_to_line \
    test_duration:=60 \
    gui:=false

echo ""

echo "=========================================="
echo "队形切换测试完成"
echo "=========================================="
