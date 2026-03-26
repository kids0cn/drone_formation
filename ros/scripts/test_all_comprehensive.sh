#!/bin/bash
# 综合测试脚本
# 用于测试所有功能

echo "=========================================="
echo "PX4编队飞行系统 - 综合测试"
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

# 测试所有功能
echo "测试所有功能..."
echo ""

# 测试1：性能测试
echo "=========================================="
echo "测试1：性能测试"
echo "=========================================="
echo ""

./ros/scripts/test_performance.sh

echo ""

# 测试2：稳定性测试
echo "=========================================="
echo "测试2：稳定性测试"
echo "=========================================="
echo ""

./ros/scripts/test_stability.sh

echo ""

# 测试3：可靠性测试
echo "=========================================="
echo "测试3：可靠性测试"
echo "=========================================="
echo ""

./ros/scripts/test_reliability.sh

echo ""

# 测试4：安全性测试
echo "=========================================="
echo "测试4：安全性测试"
echo "=========================================="
echo ""

./ros/scripts/test_safety.sh

echo ""

# 测试5：全场景测试
echo "=========================================="
echo "测试5：全场景测试"
echo "=========================================="
echo ""

./ros/scripts/test_all_scenarios.sh

echo ""

echo "=========================================="
echo "综合测试完成"
echo "=========================================="
