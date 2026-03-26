#!/bin/bash
# ESP32测试脚本
# 用于测试ESP32通信模块

echo "=========================================="
echo "PX4编队飞行系统 - ESP32测试"
echo "=========================================="

# 检查串口
echo "检查串口设备..."
if [ -e /dev/ttyUSB0 ]; then
    echo "找到串口: /dev/ttyUSB0"
    SERIAL_PORT="/dev/ttyUSB0"
elif [ -e /dev/ttyACM0 ]; then
    echo "找到串口: /dev/ttyACM0"
    SERIAL_PORT="/dev/ttyACM0"
else
    echo "错误: 未找到串口设备"
    echo "请检查ESP32是否正确连接"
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

# 测试串口通信
echo "测试串口通信..."
echo "发送测试数据..."

# 发送测试数据
echo "test" > "$SERIAL_PORT" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✓ 串口发送成功"
else
    echo "✗ 串口发送失败"
fi

# 接收数据
echo "等待接收数据（5秒）..."
timeout 5 cat "$SERIAL_PORT" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✓ 串口接收成功"
else
    echo "✗ 串口接收失败或超时"
fi

echo ""

# 测试WiFi连接
echo "测试WiFi连接..."
echo "请确保ESP32已连接到WiFi网络"
echo ""

# 测试UDP通信
echo "测试UDP通信..."
python3 -c "
import socket
import time

# 创建UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(2.0)

# 发送测试数据
test_data = b'{\"type\": \"test\", \"timestamp\": 1234567890.123}'
sock.sendto(test_data, ('192.168.4.1', 14551))

# 接收响应
try:
    data, addr = sock.recvfrom(1024)
    print(f'✓ UDP接收成功: {data}')
except socket.timeout:
    print('✗ UDP接收超时')
except Exception as e:
    print(f'✗ UDP错误: {e}')

sock.close()
"

echo ""

# 测试MAVLink通信
echo "测试MAVLink通信..."
python3 -c "
from pymavlink import mavutil

# 连接到PX4
print('连接到PX4...')
master = mavutil.mavlink_connection('/dev/ttyUSB0', baud=115200)

# 等待心跳
print('等待心跳...')
master.wait_heartbeat()
print(f'✓ 心跳接收成功: 系统ID {master.target_system}')

# 获取状态
print('获取系统状态...')
master.mav.request_data_stream_send(master.target_system, 0, mavutil.mavlink.MAV_DATA_STREAM_ALL, 10, 1)

# 接收消息
print('接收消息（5秒）...')
start_time = time.time()
while time.time() - start_time < 5:
    msg = master.recv_match(blocking=True, timeout=1)
    if msg:
        print(f'  收到消息: {msg.get_type()}')

print('✓ MAVLink通信测试完成')
"

echo ""
echo "=========================================="
echo "ESP32测试完成"
echo "=========================================="
