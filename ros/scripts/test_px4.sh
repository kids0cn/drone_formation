#!/bin/bash
# PX4测试脚本
# 用于测试PX4飞控连接

echo "=========================================="
echo "PX4编队飞行系统 - PX4测试"
echo "=========================================="

# 检查串口
echo "检查PX4串口..."
if [ -e /dev/ttyACM0 ]; then
    echo "找到串口: /dev/ttyACM0"
    SERIAL_PORT="/dev/ttyACM0"
elif [ -e /dev/ttyUSB0 ]; then
    echo "找到串口: /dev/ttyUSB0"
    SERIAL_PORT="/dev/ttyUSB0"
else
    echo "错误: 未找到PX4串口"
    echo "请检查PX4是否正确连接"
    exit 1
fi

echo ""

# 检查权限
echo "检查串口权限..."
if [ ! -r "$SERIAL_PORT" ]; then
    echo "警告: 无权限访问串口"
    echo "尝试添加权限..."
    sudo chmod 666 "$SERIAL_PORT"
fi

echo "串口权限检查完成"
echo ""

# 测试MAVLink连接
echo "测试MAVLink连接..."
python3 -c "
from pymavlink import mavutil
import time

# 连接到PX4
print('连接到PX4...')
master = mavutil.mavlink_connection('$SERIAL_PORT', baud=57600)

# 等待心跳
print('等待心跳...')
try:
    master.wait_heartbeat(timeout=5)
    print(f'✓ 心跳接收成功: 系统ID {master.target_system}')
except Exception as e:
    print(f'✗ 心跳接收失败: {e}')
    exit(1)

# 获取系统状态
print('获取系统状态...')
master.mav.request_data_stream_send(master.target_system, 0, mavutil.mavlink.MAV_DATA_STREAM_ALL, 10, 1)

# 接收消息
print('接收消息（5秒）...')
start_time = time.time()
message_count = 0
while time.time() - start_time < 5:
    msg = master.recv_match(blocking=True, timeout=1)
    if msg:
        message_count += 1
        msg_type = msg.get_type()
        if msg_type == 'HEARTBEAT':
            print(f'  心跳: 系统ID {msg.get_srcSystem()}, 组件ID {msg.get_srcComponent()}')
        elif msg_type == 'SYS_STATUS':
            print(f'  系统状态: 电压 {msg.voltage_battery}mV, 电流 {msg.current_battery}mA')
        elif msg_type == 'GPS_RAW_INT':
            print(f'  GPS: 纬度 {msg.lat/1e7:.6f}, 经度 {msg.lon/1e7:.6f}, 海拔 {msg.alt/1000:.1f}m')
        elif msg_type == 'ATTITUDE':
            print(f'  姿态: 横滚 {msg.roll:.2f}rad, 俯仰 {msg.pitch:.2f}rad, 偏航 {msg.yaw:.2f}rad')

print(f'✓ 接收到 {message_count} 条消息')
print('✓ MAVLink通信测试完成')
"

echo ""

# 测试参数读取
echo "测试参数读取..."
python3 -c "
from pymavlink import mavutil
import time

# 连接到PX4
master = mavutil.mavlink_connection('$SERIAL_PORT', baud=57600)
master.wait_heartbeat(timeout=5)

# 请求参数列表
print('请求参数列表...')
master.mav.param_request_list_send(master.target_system, master.target_component)

# 接收参数
print('接收参数（5秒）...')
start_time = time.time()
param_count = 0
while time.time() - start_time < 5:
    msg = master.recv_match(blocking=True, timeout=1)
    if msg and msg.get_type() == 'PARAM_VALUE':
        param_count += 1
        if param_count <= 10:  # 只显示前10个参数
            print(f'  {msg.param_id}: {msg.param_value}')

print(f'✓ 接收到 {param_count} 个参数')
"

echo ""
echo "=========================================="
echo "PX4测试完成"
echo "=========================================="
