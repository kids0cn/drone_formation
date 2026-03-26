#!/usr/bin/env python3
"""
编队数据分析脚本
功能：分析记录的编队飞行数据
"""

import rospy
import csv
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import os
import sys

class FormationDataAnalyzer:
    """编队数据分析器"""

    def __init__(self, data_file):
        self.data_file = data_file
        self.data = []

        # 加载数据
        self.load_data()

    def load_data(self):
        """加载CSV数据文件"""
        if not os.path.exists(self.data_file):
            print(f"错误：文件 {self.data_file} 不存在")
            return

        with open(self.data_file, 'r') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                # 转换数据类型
                data_point = {
                    'timestamp': float(row['timestamp']),
                    'error_x': float(row['error_x']),
                    'error_y': float(row['error_y']),
                    'error_z': float(row['error_z']),
                    'distance_error': float(row['distance_error']),
                    'actual_distance': float(row['actual_distance']),
                    'master_x': float(row['master_x']),
                    'master_y': float(row['master_y']),
                    'master_z': float(row['master_z']),
                    'slave_x': float(row['slave_x']),
                    'slave_y': float(row['slave_y']),
                    'slave_z': float(row['slave_z']),
                    'master_connected': row['master_connected'] == 'True',
                    'slave_connected': row['slave_connected'] == 'True',
                    'master_armed': row['master_armed'] == 'True',
                    'slave_armed': row['slave_armed'] == 'True',
                    'master_mode': row['master_mode'],
                    'slave_mode': row['slave_mode']
                }
                self.data.append(data_point)

        print(f"加载了 {len(self.data)} 个数据点")

    def analyze_performance(self):
        """分析性能指标"""
        if not self.data:
            print("没有数据可分析")
            return

        # 提取误差数据
        errors = [d['distance_error'] for d in self.data]
        errors_x = [d['error_x'] for d in self.data]
        errors_y = [d['error_y'] for d in self.data]
        errors_z = [d['error_z'] for d in self.data]

        # 计算统计指标
        avg_error = np.mean(errors)
        max_error = np.max(errors)
        min_error = np.min(errors)
        std_error = np.std(errors)

        avg_error_x = np.mean(np.abs(errors_x))
        avg_error_y = np.mean(np.abs(errors_y))
        avg_error_z = np.mean(np.abs(errors_z))

        # 计算稳态误差（最后10%的数据）
        steady_state_samples = int(len(errors) * 0.1)
        steady_state_error = np.mean(errors[-steady_state_samples:]) if steady_state_samples > 0 else avg_error

        # 计算响应时间（误差首次降到2米以下的时间）
        response_time = None
        for data_point in self.data:
            if data_point['distance_error'] < 2.0:
                response_time = data_point['timestamp']
                break

        # 计算超调量
        max_error_before_steady = max(errors[:int(len(errors) * 0.8)]) if len(errors) > 10 else max_error
        overshoot = max(0, max_error_before_steady - steady_state_error)

        # 打印性能报告
        print("=" * 60)
        print("编队性能分析报告")
        print("=" * 60)
        print(f"数据文件: {self.data_file}")
        print(f"数据点数: {len(self.data)}")
        print(f"记录时长: {self.data[-1]['timestamp']:.1f}秒")
        print("")
        print("误差统计:")
        print(f"  平均误差: {avg_error:.3f}m")
        print(f"  最大误差: {max_error:.3f}m")
        print(f"  最小误差: {min_error:.3f}m")
        print(f"  误差标准差: {std_error:.3f}m")
        print(f"  稳态误差: {steady_state_error:.3f}m")
        print("")
        print("各轴平均误差:")
        print(f"  X轴: {avg_error_x:.3f}m")
        print(f"  Y轴: {avg_error_y:.3f}m")
        print(f"  Z轴: {avg_error_z:.3f}m")
        print("")
        print("响应性能:")
        if response_time is not None:
            print(f"  响应时间: {response_time:.2f}秒")
        else:
            print(f"  响应时间: 未达到2m误差阈值")
        print(f"  超调量: {overshoot:.3f}m")
        print("=" * 60)

        # 评估性能
        print("")
        print("性能评估:")
        if avg_error < 1.0:
            print("  ✓ 平均误差 < 1m: 优秀")
        elif avg_error < 2.0:
            print("  ○ 平均误差 < 2m: 良好")
        else:
            print("  ✗ 平均误差 >= 2m: 需要优化")

        if max_error < 3.0:
            print("  ✓ 最大误差 < 3m: 优秀")
        elif max_error < 5.0:
            print("  ○ 最大误差 < 5m: 良好")
        else:
            print("  ✗ 最大误差 >= 5m: 需要优化")

        if response_time is not None and response_time < 5.0:
            print("  ✓ 响应时间 < 5秒: 优秀")
        elif response_time is not None and response_time < 10.0:
            print("  ○ 响应时间 < 10秒: 良好")
        else:
            print("  ✗ 响应时间 >= 10秒: 需要优化")

        if overshoot < 1.0:
            print("  ✓ 超调量 < 1m: 优秀")
        elif overshoot < 2.0:
            print("  ○ 超调量 < 2m: 良好")
        else:
            print("  ✗ 超调量 >= 2m: 需要优化")

    def plot_data(self):
        """绘制数据"""
        if not self.data:
            print("没有数据可绘制")
            return

        # 提取数据
        timestamps = [d['timestamp'] for d in self.data]
        errors_x = [d['error_x'] for d in self.data]
        errors_y = [d['error_y'] for d in self.data]
        errors_z = [d['error_z'] for d in self.data]
        distance_errors = [d['distance_error'] for d in self.data]
        master_x = [d['master_x'] for d in self.data]
        master_y = [d['master_y'] for d in self.data]
        slave_x = [d['slave_x'] for d in self.data]
        slave_y = [d['slave_y'] for d in self.data]

        # 创建图形
        fig, axes = plt.subplots(2, 2, figsize=(12, 8))
        fig.suptitle('编队飞行数据分析', fontsize=16)

        # 绘制编队误差
        ax1 = axes[0, 0]
        ax1.plot(timestamps, errors_x, label='X轴误差', color='red')
        ax1.plot(timestamps, errors_y, label='Y轴误差', color='green')
        ax1.plot(timestamps, errors_z, label='Z轴误差', color='blue')
        ax1.set_xlabel('时间 (秒)')
        ax1.set_ylabel('误差 (米)')
        ax1.set_title('编队误差')
        ax1.legend()
        ax1.grid(True)

        # 绘制距离误差
        ax2 = axes[0, 1]
        ax2.plot(timestamps, distance_errors, label='距离误差', color='purple')
        ax2.set_xlabel('时间 (秒)')
        ax2.set_ylabel('误差 (米)')
        ax2.set_title('距离误差')
        ax2.legend()
        ax2.grid(True)

        # 绘制无人机轨迹
        ax3 = axes[1, 0]
        ax3.plot(master_x, master_y, label='主机轨迹', color='red', linewidth=2)
        ax3.plot(slave_x, slave_y, label='从机轨迹', color='blue', linewidth=2)
        ax3.set_xlabel('X位置 (米)')
        ax3.set_ylabel('Y位置 (米)')
        ax3.set_title('无人机轨迹')
        ax3.legend()
        ax3.grid(True)
        ax3.axis('equal')

        # 绘制统计信息
        ax4 = axes[1, 1]
        ax4.axis('off')

        # 计算统计信息
        avg_error = np.mean(distance_errors)
        max_error = np.max(distance_errors)
        min_error = np.min(distance_errors)
        std_error = np.std(distance_errors)

        # 显示统计信息
        stats_text = f"""
        编队误差统计:
        
        平均误差: {avg_error:.3f} m
        最大误差: {max_error:.3f} m
        最小误差: {min_error:.3f} m
        标准差: {std_error:.3f} m
        
        数据点数: {len(distance_errors)}
        测试时长: {timestamps[-1]:.1f} 秒
        """

        ax4.text(0.1, 0.5, stats_text, fontsize=12, verticalalignment='center')
        ax4.set_title('统计信息')

        # 调整布局
        plt.tight_layout()

        # 保存图形
        output_file = self.data_file.replace('.csv', '_analysis.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"图形已保存到 {output_file}")

        # 显示图形
        plt.show()

    def run(self):
        """运行分析"""
        print("开始分析数据...")
        self.analyze_performance()
        print("")
        print("正在绘制数据...")
        self.plot_data()

def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("用法: python analyze_formation_data.py <data_file.csv>")
        print("示例: python analyze_formation_data.py formation_data/formation_data_20260325_123456.csv")
        return

    data_file = sys.argv[1]

    try:
        analyzer = FormationDataAnalyzer(data_file)
        analyzer.run()
    except Exception as e:
        print(f"分析错误: {e}")

if __name__ == '__main__':
    main()
