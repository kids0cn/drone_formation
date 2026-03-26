#!/usr/bin/env python3
"""
PX4无人机编队飞行系统 - 地面站控制程序
功能：监控和控制编队飞行，发送配置参数
"""

import socket
import json
import time
import threading
import math
from datetime import datetime
from pymavlink import mavutil

# ==================== 配置参数 ====================

# 网络配置
MASTER_UDP_IP = "192.168.4.1"
SLAVE_UDP_IP = "192.168.4.2"
GROUND_STATION_UDP_PORT = 14550
ESP32_UDP_PORT = 14551

# 编队配置
FORMATION_OFFSET = {
    'x': -5.0,      # X轴偏移 (米，前为正)
    'y': 5.0,       # Y轴偏移 (米，右为正)
    'z': 0.0        # Z轴偏移 (米，上为正)
}

# 安全配置
SAFETY_CONFIG = {
    'max_altitude': 100.0,      # 最大高度 (米)
    'geofence_radius': 500.0,   # 地理围栏半径 (米)
    'lost_link_timeout': 2.0,   # 通信丢失超时 (秒)
    'max_speed': 10.0,          # 最大速度 (m/s)
    'max_accel': 2.0            # 最大加速度 (m/s²)
}

# ==================== 全局变量 ====================

class DroneState:
    """无人机状态类"""
    def __init__(self):
        self.latitude = 0.0
        self.longitude = 0.0
        self.altitude = 0.0
        self.velocity_x = 0.0
        self.velocity_y = 0.0
        self.velocity_z = 0.0
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0
        self.heading = 0.0
        self.ground_speed = 0.0
        self.air_speed = 0.0
        self.battery_voltage = 0.0
        self.battery_remaining = 0.0
        self.timestamp = 0.0
        self.sequence = 0
        self.connected = False
        self.last_heartbeat = 0

class FormationController:
    """编队控制器"""
    def __init__(self):
        self.master = DroneState()
        self.slave = DroneState()
        self.formation_offset = FORMATION_OFFSET.copy()
        self.safety_config = SAFETY_CONFIG.copy()
        self.running = False
        self.sock = None
        self.geofence_center = None

    def start(self):
        """启动控制器"""
        print("=== PX4编队飞行系统 - 地面站 ===")
        print("正在初始化...")

        # 初始化UDP socket
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        self.sock.bind(('', GROUND_STATION_UDP_PORT))
        self.sock.settimeout(0.1)

        self.running = True

        # 启动接收线程
        self.receive_thread = threading.Thread(target=self.receive_loop)
        self.receive_thread.daemon = True
        self.receive_thread.start()

        # 启动监控线程
        self.monitor_thread = threading.Thread(target=self.monitor_loop)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()

        print("系统启动完成")
        print(f"监听端口: {GROUND_STATION_UDP_PORT}")
        print(f"主机IP: {MASTER_UDP_IP}")
        print(f"从机IP: {SLAVE_UDP_IP}")
        print()

    def stop(self):
        """停止控制器"""
        self.running = False
        if self.sock:
            self.sock.close()
        print("系统已停止")

    def receive_loop(self):
        """接收数据循环"""
        while self.running:
            try:
                data, addr = self.sock.recvfrom(4096)
                self.process_packet(data, addr)
            except socket.timeout:
                continue
            except Exception as e:
                print(f"接收错误: {e}")

    def process_packet(self, data, addr):
        """处理接收到的数据包"""
        try:
            # 尝试解析JSON
            packet = json.loads(data.decode('utf-8'))
            packet_type = packet.get('type')

            if packet_type == 'heartbeat':
                self.process_heartbeat(packet, addr)
            elif packet_type == 'state':
                self.process_state(packet, addr)
            elif packet_type == 'feedback':
                self.process_feedback(packet, addr)
            else:
                print(f"未知数据包类型: {packet_type}")

        except json.JSONDecodeError:
            # 可能是MAVLink数据
            self.process_mavlink(data, addr)
        except Exception as e:
            print(f"处理数据包错误: {e}")

    def process_heartbeat(self, packet, addr):
        """处理心跳包"""
        system_id = packet.get('system_id')
        timestamp = packet.get('timestamp')

        if system_id == 1:  # 主机
            self.master.last_heartbeat = time.time()
            self.master.connected = True
        elif system_id == 2:  # 从机
            self.slave.last_heartbeat = time.time()
            self.slave.connected = True

    def process_state(self, packet, addr):
        """处理主机状态数据"""
        self.master.latitude = packet['position']['lat']
        self.master.longitude = packet['position']['lon']
        self.master.altitude = packet['position']['alt']

        self.master.velocity_x = packet['velocity']['vx']
        self.master.velocity_y = packet['velocity']['vy']
        self.master.velocity_z = packet['velocity']['vz']

        self.master.roll = packet['attitude']['roll']
        self.master.pitch = packet['attitude']['pitch']
        self.master.yaw = packet['attitude']['yaw']

        self.master.heading = packet['heading']
        self.master.ground_speed = packet['ground_speed']
        self.master.air_speed = packet['air_speed']

        self.master.battery_voltage = packet['battery']['voltage']
        self.master.battery_remaining = packet['battery']['remaining']

        self.master.timestamp = packet['timestamp']
        self.master.sequence = packet['seq']

        # 初始化地理围栏中心
        if self.geofence_center is None:
            self.geofence_center = (self.master.latitude, self.master.longitude)

    def process_feedback(self, packet, addr):
        """处理从机状态反馈"""
        self.slave.latitude = packet['position']['lat']
        self.slave.longitude = packet['position']['lon']
        self.slave.altitude = packet['position']['alt']

        self.slave.velocity_x = packet['velocity']['vx']
        self.slave.velocity_y = packet['velocity']['vy']
        self.slave.velocity_z = packet['velocity']['vz']

        self.slave.battery_remaining = packet['status']['battery']
        self.slave.timestamp = packet['timestamp']

        # 打印编队误差
        error = packet.get('formation_error', {})
        if error:
            dx = error.get('dx', 0)
            dy = error.get('dy', 0)
            dz = error.get('dz', 0)
            distance = math.sqrt(dx*dx + dy*dy + dz*dz)
            if distance > 1.0:  # 误差超过1米时打印
                print(f"编队误差: dx={dx:.2f}m, dy={dy:.2f}m, dz={dz:.2f}m, 距离={distance:.2f}m")

    def process_mavlink(self, data, addr):
        """处理MAVLink数据"""
        # 这里可以解析MAVLink消息
        pass

    def monitor_loop(self):
        """监控循环"""
        while self.running:
            time.sleep(1)

            # 检查连接状态
            current_time = time.time()

            if self.master.connected and current_time - self.master.last_heartbeat > 2:
                self.master.connected = False
                print("警告: 主机连接丢失")

            if self.slave.connected and current_time - self.slave.last_heartbeat > 2:
                self.slave.connected = False
                print("警告: 从机连接丢失")

    def send_config(self):
        """发送编队配置"""
        config = {
            'type': 'config',
            'timestamp': time.time(),
            'formation': {
                'offset': self.formation_offset,
                'max_speed': self.safety_config['max_speed'],
                'max_accel': self.safety_config['max_accel'],
                'hold_distance': 3.0,
                'update_rate': 50
            },
            'safety': {
                'max_altitude': self.safety_config['max_altitude'],
                'geofence': {
                    'enabled': True,
                    'center_lat': self.geofence_center[0] if self.geofence_center else 0,
                    'center_lon': self.geofence_center[1] if self.geofence_center else 0,
                    'radius': self.safety_config['geofence_radius']
                },
                'lost_link_timeout': self.safety_config['lost_link_timeout']
            }
        }

        data = json.dumps(config).encode('utf-8')

        # 发送给主机
        self.sock.sendto(data, (MASTER_UDP_IP, ESP32_UDP_PORT))

        # 发送给从机
        self.sock.sendto(data, (SLAVE_UDP_IP, ESP32_UDP_PORT))

        print("配置已发送")

    def update_formation_offset(self, x, y, z):
        """更新编队偏移"""
        self.formation_offset['x'] = x
        self.formation_offset['y'] = y
        self.formation_offset['z'] = z
        print(f"编队偏移已更新: x={x}m, y={y}m, z={z}m")
        self.send_config()

    def print_status(self):
        """打印系统状态"""
        print("\n" + "="*50)
        print("系统状态")
        print("="*50)

        print(f"\n主机状态: {'已连接' if self.master.connected else '未连接'}")
        if self.master.connected:
            print(f"  位置: {self.master.latitude:.6f}, {self.master.longitude:.6f}, {self.master.altitude:.2f}m")
            print(f"  速度: {self.master.ground_speed:.2f}m/s")
            print(f"  航向: {self.master.heading:.1f}°")
            print(f"  电池: {self.master.battery_remaining:.0f}%")

        print(f"\n从机状态: {'已连接' if self.slave.connected else '未连接'}")
        if self.slave.connected:
            print(f"  位置: {self.slave.latitude:.6f}, {self.slave.longitude:.6f}, {self.slave.altitude:.2f}m")
            print(f"  速度: {math.sqrt(self.slave.velocity_x**2 + self.slave.velocity_y**2):.2f}m/s")
            print(f"  电池: {self.slave.battery_remaining:.0f}%")

            # 计算编队误差
            if self.master.connected:
                dx = self.slave.latitude - self.master.latitude
                dy = self.slave.longitude - self.master.longitude
                dz = self.slave.altitude - self.master.altitude

                # 转换为米
                dx_m = dx * 111320.0
                dy_m = dy * 111320.0 * math.cos(math.radians(self.master.latitude))
                dz_m = dz

                error = math.sqrt(dx_m**2 + dy_m**2 + dz_m**2)
                print(f"  编队误差: {error:.2f}m")

        print(f"\n编队配置:")
        print(f"  偏移: x={self.formation_offset['x']}m, y={self.formation_offset['y']}m, z={self.formation_offset['z']}m")
        print(f"  最大速度: {self.safety_config['max_speed']}m/s")
        print(f"  最大高度: {self.safety_config['max_altitude']}m")
        print(f"  地理围栏半径: {self.safety_config['geofence_radius']}m")

        print("="*50)

    def interactive_mode(self):
        """交互模式"""
        print("\n可用命令:")
        print("  status - 显示系统状态")
        print("  config - 发送配置")
        print("  offset x y z - 设置编队偏移")
        print("  speed v - 设置最大速度")
        print("  altitude h - 设置最大高度")
        print("  fence r - 设置地理围栏半径")
        print("  quit - 退出")

        while self.running:
            try:
                cmd = input("\n> ").strip().split()

                if not cmd:
                    continue

                if cmd[0] == 'status':
                    self.print_status()
                elif cmd[0] == 'config':
                    self.send_config()
                elif cmd[0] == 'offset' and len(cmd) == 4:
                    x, y, z = float(cmd[1]), float(cmd[2]), float(cmd[3])
                    self.update_formation_offset(x, y, z)
                elif cmd[0] == 'speed' and len(cmd) == 2:
                    self.safety_config['max_speed'] = float(cmd[1])
                    print(f"最大速度设置为: {cmd[1]}m/s")
                    self.send_config()
                elif cmd[0] == 'altitude' and len(cmd) == 2:
                    self.safety_config['max_altitude'] = float(cmd[1])
                    print(f"最大高度设置为: {cmd[1]}m")
                    self.send_config()
                elif cmd[0] == 'fence' and len(cmd) == 2:
                    self.safety_config['geofence_radius'] = float(cmd[1])
                    print(f"地理围栏半径设置为: {cmd[1]}m")
                    self.send_config()
                elif cmd[0] == 'quit':
                    break
                else:
                    print("未知命令")

            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"命令错误: {e}")

# ==================== 主程序 ====================

def main():
    """主函数"""
    controller = FormationController()

    try:
        controller.start()

        # 等待连接
        print("等待无人机连接...")
        time.sleep(2)

        # 发送初始配置
        controller.send_config()

        # 进入交互模式
        controller.interactive_mode()

    except KeyboardInterrupt:
        print("\n收到中断信号")
    except Exception as e:
        print(f"程序错误: {e}")
    finally:
        controller.stop()

if __name__ == "__main__":
    main()
