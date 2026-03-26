#!/bin/bash
# 编队偏移测试脚本
# 用于测试不同的编队偏移

echo "=========================================="
echo "PX4编队飞行系统 - 编队偏移测试"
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

# 测试不同的编队偏移
echo "测试不同的编队偏移..."
echo ""

# 测试1：默认偏移
echo "=========================================="
echo "测试1：默认偏移"
echo "=========================================="
echo "偏移: (-5, 5, 0) 米"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    offset_x:=-5.0 \
    offset_y:=5.0 \
    offset_z:=0.0 \
    test_name:=test1_default_offset \
    test_duration:=60 \
    gui:=false

echo ""

# 测试2：大偏移
echo "=========================================="
echo "测试2：大偏移"
echo "=========================================="
echo "偏移: (-10, 10, 0) 米"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    offset_x:=-10.0 \
    offset_y:=10.0 \
    offset_z:=0.0 \
    test_name:=test2_large_offset \
    test_duration:=60 \
    gui:=false

echo ""

# 测试3：小偏移
echo "=========================================="
echo "测试3：小偏移"
echo "=========================================="
echo "偏移: (-3, 3, 0) 米"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    offset_x:=-3.0 \
    offset_y:=3.0 \
    offset_z:=0.0 \
    test_name:=test3_small_offset \
    test_duration:=60 \
    gui:=false

echo ""

# 测试4：不对称偏移
echo "=========================================="
echo "测试4：不对称偏移"
echo "=========================================="
echo "偏移: (-5, 10, 0) 米"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    offset_x:=-5.0 \
    offset_y:=10.0 \
    offset_z:=0.0 \
    test_name:=test4_asymmetric_offset \
    test_duration:=60 \
    gui:=false

echo ""

# 测试5：高度偏移
echo "=========================================="
echo "测试5：高度偏移"
echo "=========================================="
echo "偏移: (-5, 5, 2) 米"
echo ""

roslaunch drone_formation test_with_different_params.launch \
    offset_x:=-5.0 \
    offset_y:=5.0 \
    offset_z:=2.0 \
    test_name:=test5_altitude_offset \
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
echo "编队偏移测试完成"
echo "=========================================="
