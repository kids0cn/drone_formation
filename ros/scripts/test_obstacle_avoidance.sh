#!/bin/bash
# 避障测试脚本
# 用于测试不同的避障场景

echo "=========================================="
echo "PX4编队飞行系统 - 避障测试"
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

# 测试不同的避障场景
echo "测试不同的避障场景..."
echo ""

# 测试1：无障碍物
echo "=========================================="
echo "测试1：无障碍物"
echo "=========================================="
echo "障碍物数量: 0"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test1_no_obstacles \
    test_duration:=60 \
    gui:=false

echo ""

# 测试2：单个障碍物
echo "=========================================="
echo "测试2：单个障碍物"
echo "=========================================="
echo "障碍物数量: 1"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test2_single_obstacle \
    test_duration:=60 \
    gui:=false

echo ""

# 测试3：多个障碍物
echo "=========================================="
echo "测试3：多个障碍物"
echo "=========================================="
echo "障碍物数量: 3"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test3_multiple_obstacles \
    test_duration:=60 \
    gui:=false

echo ""

# 测试4：密集障碍物
echo "=========================================="
echo "测试4：密集障碍物"
echo "=========================================="
echo "障碍物数量: 5"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    test_name:=test4_dense_obstacles \
    test_duration:=60 \
    gui:=false

echo ""

echo "=========================================="
echo "避障测试完成"
echo "=========================================="
