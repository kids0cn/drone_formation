#!/bin/bash
# 全场景测试脚本
# 用于测试所有场景

echo "=========================================="
echo "PX4编队飞行系统 - 全场景测试"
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

# 测试所有场景
echo "测试所有场景..."
echo ""

# 测试1：PID参数测试
echo "=========================================="
echo "测试1：PID参数测试"
echo "=========================================="
echo ""

./ros/scripts/test_pid_params.sh

echo ""

# 测试2：编队偏移测试
echo "=========================================="
echo "测试2：编队偏移测试"
echo "=========================================="
echo ""

./ros/scripts/test_formation_offset.sh

echo ""

# 测试3：速度限制测试
echo "=========================================="
echo "测试3：速度限制测试"
echo "=========================================="
echo ""

./ros/scripts/test_speed_limit.sh

echo ""

# 测试4：通信延迟测试
echo "=========================================="
echo "测试4：通信延迟测试"
echo "=========================================="
echo ""

./ros/scripts/test_communication_delay.sh

echo ""

# 测试5：丢包测试
echo "=========================================="
echo "测试5：丢包测试"
echo "=========================================="
echo ""

./ros/scripts/test_packet_loss.sh

echo ""

# 测试6：风扰测试
echo "=========================================="
echo "测试6：风扰测试"
echo "=========================================="
echo ""

./ros/scripts/test_wind_disturbance.sh

echo ""

# 测试7：GPS误差测试
echo "=========================================="
echo "测试7：GPS误差测试"
echo "=========================================="
echo ""

./ros/scripts/test_gps_error.sh

echo ""

# 测试8：传感器噪声测试
echo "=========================================="
echo "测试8：传感器噪声测试"
echo "=========================================="
echo ""

./ros/scripts/test_sensor_noise.sh

echo ""

# 测试9：电池消耗测试
echo "=========================================="
echo "测试9：电池消耗测试"
echo "=========================================="
echo ""

./ros/scripts/test_battery_drain.sh

echo ""

# 测试10：避障测试
echo "=========================================="
echo "测试10：避障测试"
echo "=========================================="
echo ""

./ros/scripts/test_obstacle_avoidance.sh

echo ""

# 测试11：队形切换测试
echo "=========================================="
echo "测试11：队形切换测试"
echo "=========================================="
echo ""

./ros/scripts/test_formation_switch.sh

echo ""

# 测试12：紧急降落测试
echo "=========================================="
echo "测试12：紧急降落测试"
echo "=========================================="
echo ""

./ros/scripts/test_emergency_landing.sh

echo ""

# 测试13：多机测试
echo "=========================================="
echo "测试13：多机测试"
echo "=========================================="
echo ""

./ros/scripts/test_multi_uav.sh

echo ""

# 测试14：货物运输测试
echo "=========================================="
echo "测试14：货物运输测试"
echo "=========================================="
echo ""

./ros/scripts/test_cargo_transport.sh

echo ""

# 测试15：负载均衡测试
echo "=========================================="
echo "测试15：负载均衡测试"
echo "=========================================="
echo ""

./ros/scripts/test_load_balance.sh

echo ""

echo "=========================================="
echo "全场景测试完成"
echo "=========================================="
