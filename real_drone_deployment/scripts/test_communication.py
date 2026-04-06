#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通信测试脚本

功能：
1. 测试主机和从机ESP32的通信
2. 测量通信延迟
3. 测量丢包率

使用方法：
    python test_communication.py
"""

import socket
import json
import time

# 配置
MASTER_IP = "192.168.4.1"
SLAVE_IP = "192.168.4.2"
PORT = 14550
TEST_PACKETS = 100

def test_basic_connection():
    """测试基本连接"""
    print("测试基本连接...")
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(2.0)
    
    # 测试主机
    try:
        data = json.dumps({"type": "test", "message": "ping"})
        sock.sendto(data.encode(), (MASTER_IP, PORT))
        response, addr = sock.recvfrom(1024)
        print(f"主机连接成功: {addr}")
    except socket.timeout:
        print("主机连接超时")
        return False
    
    # 测试从机
    try:
        sock.sendto(data.encode(), (SLAVE_IP, PORT))
        response, addr = sock.recvfrom(1024)
        print(f"从机连接成功: {addr}")
    except socket.timeout:
        print("从机连接超时")
        return False
    
    sock.close()
    return True

def test_latency():
    """测试通信延迟"""
    print("\n测试通信延迟...")
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(5.0)
    
    latencies = []
    
    for i in range(TEST_PACKETS):
        data = json.dumps({"type": "latency_test", "seq": i, "timestamp": time.time()})
        
        start_time = time.time()
        sock.sendto(data.encode(), (MASTER_IP, PORT))
        
        try:
            response, _ = sock.recvfrom(1024)
            end_time = time.time()
            latency = (end_time - start_time) * 1000  # 转换为毫秒
            latencies.append(latency)
        except socket.timeout:
            print(f"包 {i} 超时")
    
    sock.close()
    
    if latencies:
        avg_latency = sum(latencies) / len(latencies)
        max_latency = max(latencies)
        min_latency = min(latencies)
        
        print(f"\n延迟统计:")
        print(f"  平均延迟: {avg_latency:.2f} ms")
        print(f"  最大延迟: {max_latency:.2f} ms")
        print(f"  最小延迟: {min_latency:.2f} ms")
        
        if avg_latency < 50:
            print("  状态: 良好")
        elif avg_latency < 100:
            print("  状态: 可接受")
        else:
            print("  状态: 延迟过高")
    
    return latencies

def test_packet_loss():
    """测试丢包率"""
    print("\n测试丢包率...")
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(0.5)
    
    sent = 0
    received = 0
    
    for i in range(TEST_PACKETS):
        data = json.dumps({"type": "packet_loss_test", "seq": i})
        sock.sendto(data.encode(), (MASTER_IP, PORT))
        sent += 1
        
        try:
            response, _ = sock.recvfrom(1024)
            received += 1
        except socket.timeout:
            pass
    
    sock.close()
    
    loss_rate = (sent - received) / sent * 100
    
    print(f"\n丢包率统计:")
    print(f"  发送包数: {sent}")
    print(f"  接收包数: {received}")
    print(f"  丢包率: {loss_rate:.2f}%")
    
    if loss_rate < 1:
        print("  状态: 良好")
    elif loss_rate < 5:
        print("  状态: 可接受")
    else:
        print("  状态: 丢包率过高")
    
    return loss_rate

def main():
    print("=== 通信测试工具 ===\n")
    
    # 测试基本连接
    if not test_basic_connection():
        print("基本连接测试失败，请检查设备连接")
        return
    
    # 测试延迟
    test_latency()
    
    # 测试丢包率
    test_packet_loss()
    
    print("\n测试完成！")

if __name__ == '__main__':
    main()
