#!/bin/bash
# 速度限制测试脚本
# 用于测试不同的速度限制

echo "=========================================="
echo "PX4编队飞行系统 - 速度限制测试"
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

# 测试不同的速度限制
echo "测试不同的速度限制..."
echo ""

# 测试1：低速限制
echo "=========================================="
echo "测试1：低速限制"
echo "=========================================="
echo "最大速度: 5.0 m/s"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    max_speed:=5.0 \
    test_name:=test1_low_speed \
    test_duration:=60 \
    gui:=false

echo ""

# 测试2：中速限制
echo "=========================================="
echo "测试2：中速限制"
echo "=========================================="
echo "最大速度: 10.0 m/s"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    max_speed:=10.0 \
    test_name:=test2_medium_speed \
    test_duration:=60 \
    gui:=false

echo ""

# 测试3：高速限制
echo "=========================================="
echo "测试3：高速限制"
echo "=========================================="
echo "最大速度: 15.0 m/s"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    max_speed:=15.0 \
    test_name:=test3_high_speed \
    test_duration:=60 \
    gui:=false

echo ""

# 测试4：极高速限制
echo "=========================================="
echo "测试4：极高速限制"
echo "=========================================="
echo "最大速度: 20.0 m/s"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    max_speed:=20.0 \
    test_name:=test4_very_high_speed \
    test_duration:=60 \
    gui:=false

echo ""

# 分析结果
echo "=========================================="
echo "分析测试结果"
echo "=========================================="
echo ""

# 查找最新的测试结果
LATEST_RESULT=$(ls -td formation_data/test* 2>/dev/null | head -1)

if [ -n "$LATEST_RESULT" ]; then
    echo "测试结果保存在: $LATEST_RESULT"
    echo ""
    echo "分析结果:"
    python3 ros/scripts/analyze_formation_data.py "$LATEST_RESULT"/formation_data_*.csv
else
    echo "未找到测试结果"
fi

echo ""
echo "=========================================="
echo "速度限制测试完成"
echo "=========================================="
