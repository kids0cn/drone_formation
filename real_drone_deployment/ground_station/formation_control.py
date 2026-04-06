#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
双机编队地面站控制程序

功能：
1. 与主机和从机ESP32通信
2. 发送编队配置
3. 监控系统状态
4. 提供命令行界面

使用方法：
    python formation_control.py
"""

import socket
import json
import time
import threading
from datetime import datetime

# UDP配置
MASTER_UDP_IP = "192.168.4.1"
MASTER_UDP_PORT = 14551
SLAVE_UDP_IP = "192.168.4.2"
SLAVE_UDP_PORT = 14551
LOCAL_PORT = 14552  # 地面站接收端口，与ESP32端口不同

# 编队配置
FORMATION_CONFIG = {
    'type': 'config',
    'formation': {
        'offset': {
            'x': -5.0,  # 前后偏移（米）
            'y': 5.0,   # 左右偏移（米）
            'z': 0.0    # 上下偏移（米）
        },
        'max_speed': 10.0,
        'max_accel': 2.0,
        'hold_distance': 3.0,
        'update_rate': 50
    },
    'safety': {
        'max_altitude': 100.0,
        'geofence': {
            'enabled': True,
            'center_lat': 31.230416,
            'center_lon': 121.473701,
            'radius': 500.0
        },
        'lost_link_timeout': 2.0
    }
}

class GroundStation:
    """地面站控制类"""
    
    def __init__(self):
        # 创建发送socket
        self.master_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.slave_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        # 创建接收socket，绑定本地端口用于接收ESP32数据
        self.local_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.local_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.local_socket.bind(("", LOCAL_PORT))
        
        self.master_connected = False
        self.slave_connected = False
        self.master_data = {}
        self.slave_data = {}
        self.last_master_time = 0
        self.last_slave_time = 0
        
        # 启动接收线程
        self.receive_thread = threading.Thread(target=self.receive_data, daemon=True)
        self.receive_thread.start()
        
        print("=== 双机编队地面站 ===")
        print(f"接收端口: {LOCAL_PORT}")
        print("输入 'help' 查看可用命令")
    
    def send_to_master(self, data):
        """发送数据到主机"""
        try:
            json_data = json.dumps(data)
            self.master_socket.sendto(json_data.encode(), (MASTER_UDP_IP, MASTER_UDP_PORT))
            return True
        except Exception as e:
            print(f"发送到主机失败: {e}")
            return False
    
    def send_to_slave(self, data):
        """发送数据到从机"""
        try:
            json_data = json.dumps(data)
            self.slave_socket.sendto(json_data.encode(), (SLAVE_UDP_IP, SLAVE_UDP_PORT))
            return True
        except Exception as e:
            print(f"发送到从机失败: {e}")
            return False
    
    def receive_data(self):
        """接收数据"""
        while True:
            try:
                data, addr = self.local_socket.recvfrom(1024)
                json_data = json.loads(data.decode())
                
                # 根据源IP判断是主机还是从机
                source_ip = addr[0]
                
                if source_ip == MASTER_UDP_IP:
                    self.master_data = json_data
                    self.last_master_time = time.time()
                    self.master_connected = True
                elif source_ip == SLAVE_UDP_IP:
                    self.slave_data = json_data
                    self.last_slave_time = time.time()
                    self.slave_connected = True
                else:
                    # 未知源，打印日志（限制频率）
                    import time
                    current = time.time()
                    if not hasattr(self, '_last_unknown_log') or current - self._last_unknown_log > 10:
                        print(f"未知数据源: {source_ip}")
                        self._last_unknown_log = current
            except Exception as e:
                pass
    
    def check_connections(self):
        """检查连接状态"""
        current_time = time.time()
        
        if current_time - self.last_master_time > 2.0:
            self.master_connected = False
        
        if current_time - self.last_slave_time > 2.0:
            self.slave_connected = False
    
    def print_status(self):
        """打印系统状态"""
        self.check_connections()
        
        print("\n=== 系统状态 ===")
        print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"主机连接: {'已连接' if self.master_connected else '未连接'}")
        print(f"从机连接: {'已连接' if self.slave_connected else '未连接'}")
        
        if self.master_data:
            print("\n--- 主机状态 ---")
            if 'position' in self.master_data:
                pos = self.master_data['position']
                print(f"位置: lat={pos.get('lat', 0):.6f}, lon={pos.get('lon', 0):.6f}, alt={pos.get('alt', 0):.1f}")
            if 'battery' in self.master_data:
                batt = self.master_data['battery']
                print(f"电池: {batt.get('remaining', 0)}%")
        
        if self.slave_data:
            print("\n--- 从机状态 ---")
            if 'position' in self.slave_data:
                pos = self.slave_data['position']
                print(f"位置: lat={pos.get('lat', 0):.6f}, lon={pos.get('lon', 0):.6f}, alt={pos.get('alt', 0):.1f}")
            if 'formation_error' in self.slave_data:
                err = self.slave_data['formation_error']
                print(f"编队误差: dx={err.get('dx', 0):.2f}, dy={err.get('dy', 0):.2f}, dz={err.get('dz', 0):.2f}")
            if 'status' in self.slave_data:
                status = self.slave_data['status']
                print(f"通信质量: {status.get('comm_quality', 0)}%")
        
        print()
    
    def send_config(self):
        """发送编队配置"""
        print("发送编队配置...")
        self.send_to_master(FORMATION_CONFIG)
        self.send_to_slave(FORMATION_CONFIG)
    
    def set_offset(self, x, y, z):
        """设置编队偏移"""
        FORMATION_CONFIG['formation']['offset']['x'] = x
        FORMATION_CONFIG['formation']['offset']['y'] = y
        FORMATION_CONFIG['formation']['offset']['z'] = z
        print(f"设置编队偏移: x={x}, y={y}, z={z}")
        self.send_config()
    
    def set_max_speed(self, speed):
        """设置最大速度"""
        FORMATION_CONFIG['formation']['max_speed'] = speed
        print(f"设置最大速度: {speed} m/s")
        self.send_config()
    
    def set_max_altitude(self, altitude):
        """设置最大高度"""
        FORMATION_CONFIG['safety']['max_altitude'] = altitude
        print(f"设置最大高度: {altitude} 米")
        self.send_config()
    
    def run(self):
        """运行地面站"""
        while True:
            try:
                cmd = input("地面站> ").strip().lower()
                
                if cmd == 'quit' or cmd == 'exit':
                    break
                elif cmd == 'status':
                    self.print_status()
                elif cmd == 'config':
                    self.send_config()
                elif cmd.startswith('offset'):
                    parts = cmd.split()
                    if len(parts) == 4:
                        x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
                        self.set_offset(x, y, z)
                    else:
                        print("用法: offset x y z")
                elif cmd.startswith('speed'):
                    parts = cmd.split()
                    if len(parts) == 2:
                        speed = float(parts[1])
                        self.set_max_speed(speed)
                    else:
                        print("用法: speed <速度>")
                elif cmd.startswith('altitude'):
                    parts = cmd.split()
                    if len(parts) == 2:
                        altitude = float(parts[1])
                        self.set_max_altitude(altitude)
                    else:
                        print("用法: altitude <高度>")
                elif cmd == 'help':
                    print("\n可用命令:")
                    print("  status          - 显示系统状态")
                    print("  config          - 发送编队配置")
                    print("  offset x y z    - 设置编队偏移")
                    print("  speed <速度>    - 设置最大速度")
                    print("  altitude <高度> - 设置最大高度")
                    print("  help            - 显示帮助")
                    print("  quit/exit       - 退出程序")
                else:
                    print("未知命令，输入 'help' 查看可用命令")
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"错误: {e}")
        
        print("地面站已退出")


if __name__ == '__main__':
    station = GroundStation()
    station.run()
