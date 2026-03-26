#!/usr/bin/env python3
"""
PX4无人机编队飞行系统 - 通信测试脚本
功能：测试ESP32之间的通信和数据传输
"""

import socket
import json
import time
import threading
import sys

# ==================== 配置参数 ====================

# 网络配置
MASTER_IP = "192.168.4.1"
SLAVE_IP = "192.168.4.2"
ESP32_PORT = 14551
GROUND_PORT = 14550

# 测试配置
TEST_DURATION = 30  # 测试持续时间（秒）
PACKET_INTERVAL = 0.02  # 数据包发送间隔（秒）- 50Hz

# ==================== 测试类 ====================

class CommunicationTester:
    """通信测试器"""
    def __init__(self):
        self.sock = None
        self.running = False
        self.stats = {
            'sent': 0,
            'received': 0,
            'lost': 0,
            'latency_sum': 0,
            'latency_count': 0,
            'min_latency': float('inf'),
            'max_latency': 0
        }
        self.received_sequences = set()

    def start(self):
        """启动测试器"""
        print("=== 通信测试工具 ===")
        print(f"目标: {MASTER_IP}:{ESP32_PORT}, {SLAVE_IP}:{ESP32_PORT}")
        print(f"测试时长: {TEST_DURATION}秒")
        print(f"发送频率: {1/PACKET_INTERVAL:.0f}Hz")
        print()

        # 初始化UDP socket
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        self.sock.bind(('', GROUND_PORT))
        self.sock.settimeout(0.1)

        self.running = True

    def stop(self):
        """停止测试器"""
        self.running = False
        if self.sock:
            self.sock.close()

    def send_test_packet(self, target_ip, sequence):
        """发送测试数据包"""
        packet = {
            'type': 'test',
            'timestamp': time.time(),
            'sequence': sequence,
            'data': 'test_packet'
        }

        data = json.dumps(packet).encode('utf-8')
        self.sock.sendto(data, (target_ip, ESP32_PORT))
        self.stats['sent'] += 1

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
            packet = json.loads(data.decode('utf-8'))

            if packet.get('type') == 'test_response':
                # 计算延迟
                send_time = packet.get('send_time')
                if send_time:
                    latency = (time.time() - send_time) * 1000  # 转换为毫秒
                    self.stats['latency_sum'] += latency
                    self.stats['latency_count'] += 1
                    self.stats['min_latency'] = min(self.stats['min_latency'], latency)
                    self.stats['max_latency'] = max(self.stats['max_latency'], latency)

                self.stats['received'] += 1
                self.received_sequences.add(packet.get('sequence'))

            elif packet.get('type') == 'heartbeat':
                # 心跳包
                system_id = packet.get('system_id')
                print(f"收到来自系统{system_id}的心跳包")

            elif packet.get('type') == 'state':
                # 状态数据
                print(f"收到来自{addr}的状态数据")

            elif packet.get('type') == 'feedback':
                # 反馈数据
                print(f"收到来自{addr}的反馈数据")

        except json.JSONDecodeError:
            print(f"无法解析数据包: {data[:50]}")
        except Exception as e:
            print(f"处理数据包错误: {e}")

    def test_basic_communication(self):
        """基本通信测试"""
        print("\n=== 基本通信测试 ===")

        # 测试主机连接
        print(f"测试主机连接 ({MASTER_IP})...")
        self.send_test_packet(MASTER_IP, 0)
        time.sleep(1)

        # 测试从机连接
        print(f"测试从机连接 ({SLAVE_IP})...")
        self.send_test_packet(SLAVE_IP, 0)
        time.sleep(1)

        print("基本通信测试完成")

    def test_throughput(self):
        """吞吐量测试"""
        print("\n=== 吞吐量测试 ===")
        print(f"发送{TEST_DURATION}秒的数据包...")

        start_time = time.time()
        sequence = 0

        # 启动接收线程
        receive_thread = threading.Thread(target=self.receive_loop)
        receive_thread.daemon = True
        receive_thread.start()

        # 发送数据包
        while time.time() - start_time < TEST_DURATION:
            # 发送给主机
            self.send_test_packet(MASTER_IP, sequence)
            sequence += 1

            # 发送给从机
            self.send_test_packet(SLAVE_IP, sequence)
            sequence += 1

            time.sleep(PACKET_INTERVAL)

        # 等待接收完成
        time.sleep(2)
        self.running = False

        # 打印统计结果
        self.print_statistics()

    def test_latency(self):
        """延迟测试"""
        print("\n=== 延迟测试 ===")

        latencies = []

        for i in range(100):
            packet = {
                'type': 'latency_test',
                'timestamp': time.time(),
                'sequence': i
            }

            data = json.dumps(packet).encode('utf-8')
            self.sock.sendto(data, (MASTER_IP, ESP32_PORT))

            # 等待响应
            try:
                self.sock.settimeout(1.0)
                response, addr = self.sock.recvfrom(4096)
                response_packet = json.loads(response.decode('utf-8'))

                if response_packet.get('type') == 'latency_response':
                    latency = (time.time() - packet['timestamp']) * 1000
                    latencies.append(latency)

            except socket.timeout:
                print(f"超时: 序列号 {i}")

            time.sleep(0.1)

        if latencies:
            avg_latency = sum(latencies) / len(latencies)
            min_latency = min(latencies)
            max_latency = max(latencies)

            print(f"\n延迟统计:")
            print(f"  平均延迟: {avg_latency:.2f}ms")
            print(f"  最小延迟: {min_latency:.2f}ms")
            print(f"  最大延迟: {max_latency:.2f}ms")
            print(f"  成功率: {len(latencies)}%")

    def test_packet_loss(self):
        """丢包测试"""
        print("\n=== 丢包测试 ===")

        total_packets = 1000
        received_packets = 0

        # 启动接收线程
        self.running = True
        receive_thread = threading.Thread(target=self.receive_loop)
        receive_thread.daemon = True
        receive_thread.start()

        # 发送数据包
        for i in range(total_packets):
            packet = {
                'type': 'packet_loss_test',
                'timestamp': time.time(),
                'sequence': i
            }

            data = json.dumps(packet).encode('utf-8')
            self.sock.sendto(data, (MASTER_IP, ESP32_PORT))
            time.sleep(0.01)

        # 等待接收完成
        time.sleep(2)
        self.running = False

        # 计算丢包率
        loss_rate = (total_packets - self.stats['received']) / total_packets * 100

        print(f"\n丢包统计:")
        print(f"  发送包数: {total_packets}")
        print(f"  接收包数: {self.stats['received']}")
        print(f"  丢包率: {loss_rate:.2f}%")

    def print_statistics(self):
        """打印统计结果"""
        print("\n" + "="*50)
        print("测试统计结果")
        print("="*50)

        print(f"\n数据包统计:")
        print(f"  发送: {self.stats['sent']}")
        print(f"  接收: {self.stats['received']}")
        print(f"  丢失: {self.stats['sent'] - self.stats['received']}")

        if self.stats['sent'] > 0:
            loss_rate = (self.stats['sent'] - self.stats['received']) / self.stats['sent'] * 100
            print(f"  丢包率: {loss_rate:.2f}%")

        if self.stats['latency_count'] > 0:
            avg_latency = self.stats['latency_sum'] / self.stats['latency_count']
            print(f"\n延迟统计:")
            print(f"  平均延迟: {avg_latency:.2f}ms")
            print(f"  最小延迟: {self.stats['min_latency']:.2f}ms")
            print(f"  最大延迟: {self.stats['max_latency']:.2f}ms")

        print("="*50)

    def interactive_test(self):
        """交互式测试"""
        print("\n可用命令:")
        print("  basic - 基本通信测试")
        print("  throughput - 吞吐量测试")
        print("  latency - 延迟测试")
        print("  loss - 丢包测试")
        print("  send <ip> - 发送测试包")
        print("  status - 显示统计")
        print("  quit - 退出")

        while True:
            try:
                cmd = input("\n> ").strip().split()

                if not cmd:
                    continue

                if cmd[0] == 'basic':
                    self.test_basic_communication()
                elif cmd[0] == 'throughput':
                    self.test_throughput()
                elif cmd[0] == 'latency':
                    self.test_latency()
                elif cmd[0] == 'loss':
                    self.test_packet_loss()
                elif cmd[0] == 'send' and len(cmd) == 2:
                    ip = cmd[1]
                    self.send_test_packet(ip, 0)
                    print(f"已发送测试包到 {ip}")
                elif cmd[0] == 'status':
                    self.print_statistics()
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
    tester = CommunicationTester()

    try:
        tester.start()

        # 进入交互模式
        tester.interactive_test()

    except KeyboardInterrupt:
        print("\n收到中断信号")
    except Exception as e:
        print(f"程序错误: {e}")
    finally:
        tester.stop()

if __name__ == "__main__":
    main()
