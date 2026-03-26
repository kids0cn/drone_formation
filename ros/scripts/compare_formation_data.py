#!/usr/bin/env python3
"""
编队数据对比脚本
功能：对比不同测试的编队飞行数据
"""

import rospy
import csv
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import os
import sys

class FormationDataComparator:
    """编队数据对比器"""

    def __init__(self, data_files):
        self.data_files = data_files
        self.datasets = []

        # 加载所有数据
        for data_file in data_files:
            self.load_data(data_file)

    def load_data(self, data_file):
        """加载CSV数据文件"""
        if not os.path.exists(data_file):
            print(f"警告：文件 {data_file} 不存在，跳过")
            return

        data = []
        with open(data_file, 'r') as csvfile:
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
                data.append(data_point)

        if data:
            self.datasets.append({
                'file': data_file,
                'data': data
            })
            print(f"加载了 {len(data)} 个数据点从 {data_file}")

    def analyze_performance(self, data):
        """分析性能指标"""
        if not data:
            return None

        # 提取误差数据
        errors = [d['distance_error'] for d in data]
        errors_x = [d['error_x'] for d in data]
        errors_y = [d['error_y'] for d in data]
        errors_z = [d['error_z'] for d in data]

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
        for data_point in data:
            if data_point['distance_error'] < 2.0:
                response_time = data_point['timestamp']
                break

        # 计算超调量
        max_error_before_steady = max(errors[:int(len(errors) * 0.8)]) if len(errors) > 10 else max_error
        overshoot = max(0, max_error_before_steady - steady_state_error)

        return {
            'avg_error': avg_error,
            'max_error': max_error,
            'min_error': min_error,
            'std_error': std_error,
            'avg_error_x': avg_error_x,
            'avg_error_y': avg_error_y,
            'avg_error_z': avg_error_z,
            'steady_state_error': steady_state_error,
            'response_time': response_time,
            'overshoot': overshoot,
            'data_points': len(data),
            'duration': data[-1]['timestamp']
        }

    def compare_performance(self):
        """对比性能指标"""
        if not self.datasets:
            print("没有数据可对比")
            return

        print("=" * 80)
        print("编队性能对比报告")
        print("=" * 80)

        # 分析每个数据集
        performances = []
        for dataset in self.datasets:
            performance = self.analyze_performance(dataset['data'])
            if performance:
                performances.append({
                    'file': dataset['file'],
                    'performance': performance
                })

        # 打印对比表格
        print("")
        print("性能对比表格:")
        print("-" * 80)
        print(f"{'指标':<20} | {'文件1':<15} | {'文件2':<15} | {'文件3':<15}")
        print("-" * 80)

        # 平均误差
        print(f"{'平均误差 (m)':<20} | {performances[0]['performance']['avg_error']:<15.3f} | {performances[1]['performance']['avg_error']:<15.3f} | {performances[2]['performance']['avg_error']:<15.3f}")

        # 最大误差
        print(f"{'最大误差 (m)':<20} | {performances[0]['performance']['max_error']:<15.3f} | {performances[1]['performance']['max_error']:<15.3f} | {performances[2]['performance']['max_error']:<15.3f}")

        # 稳态误差
        print(f"{'稳态误差 (m)':<20} | {performances[0]['performance']['steady_state_error']:<15.3f} | {performances[1]['performance']['steady_state_error']:<15.3f} | {performances[2]['performance']['steady_state_error']:<15.3f}")

        # 响应时间
        rt1 = performances[0]['performance']['response_time']
        rt2 = performances[1]['performance']['response_time']
        rt3 = performances[2]['performance']['response_time']
        print(f"{'响应时间 (s)':<20} | {rt1 if rt1 else 'N/A':<15} | {rt2 if rt2 else 'N/A':<15} | {rt3 if rt3 else 'N/A':<15}")

        # 超调量
        print(f"{'超调量 (m)':<20} | {performances[0]['performance']['overshoot']:<15.3f} | {performances[1]['performance']['overshoot']:<15.3f} | {performances[2]['performance']['overshoot']:<15.3f}")

        # 数据点数
        print(f"{'数据点数':<20} | {performances[0]['performance']['data_points']:<15} | {performances[1]['performance']['data_points']:<15} | {performances[2]['performance']['data_points']:<15}")

        # 测试时长
        print(f"{'测试时长 (s)':<20} | {performances[0]['performance']['duration']:<15.1f} | {performances[1]['performance']['duration']:<15.1f} | {performances[2]['performance']['duration']:<15.1f}")

        print("-" * 80)

        # 评估性能
        print("")
        print("性能评估:")
        for i, perf in enumerate(performances):
            print(f"\n文件 {i+1}: {perf['file']}")
            p = perf['performance']

            if p['avg_error'] < 1.0:
                print("  ✓ 平均误差 < 1m: 优秀")
            elif p['avg_error'] < 2.0:
                print("  ○ 平均误差 < 2m: 良好")
            else:
                print("  ✗ 平均误差 >= 2m: 需要优化")

            if p['max_error'] < 3.0:
                print("  ✓ 最大误差 < 3m: 优秀")
            elif p['max_error'] < 5.0:
                print("  ○ 最大误差 < 5m: 良好")
            else:
                print("  ✗ 最大误差 >= 5m: 需要优化")

            if p['response_time'] is not None and p['response_time'] < 5.0:
                print("  ✓ 响应时间 < 5秒: 优秀")
            elif p['response_time'] is not None and p['response_time'] < 10.0:
                print("  ○ 响应时间 < 10秒: 良好")
            else:
                print("  ✗ 响应时间 >= 10秒: 需要优化")

            if p['overshoot'] < 1.0:
                print("  ✓ 超调量 < 1m: 优秀")
            elif p['overshoot'] < 2.0:
                print("  ○ 超调量 < 2m: 良好")
            else:
                print("  ✗ 超调量 >= 2m: 需要优化")

    def plot_comparison(self):
        """绘制对比图"""
        if not self.datasets:
            print("没有数据可绘制")
            return

        # 创建图形
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('编队飞行数据对比', fontsize=16)

        # 绘制编队误差对比
        ax1 = axes[0, 0]
        for i, dataset in enumerate(self.datasets):
            timestamps = [d['timestamp'] for d in dataset['data']]
            distance_errors = [d['distance_error'] for d in dataset['data']]
            ax1.plot(timestamps, distance_errors, label=f'数据集 {i+1}', linewidth=2)
        ax1.set_xlabel('时间 (秒)')
        ax1.set_ylabel('误差 (米)')
        ax1.set_title('距离误差对比')
        ax1.legend()
        ax1.grid(True)

        # 绘制X轴误差对比
        ax2 = axes[0, 1]
        for i, dataset in enumerate(self.datasets):
            timestamps = [d['timestamp'] for d in dataset['data']]
            errors_x = [d['error_x'] for d in dataset['data']]
            ax2.plot(timestamps, errors_x, label=f'数据集 {i+1}', linewidth=2)
        ax2.set_xlabel('时间 (秒)')
        ax2.set_ylabel('误差 (米)')
        ax2.set_title('X轴误差对比')
        ax2.legend()
        ax2.grid(True)

        # 绘制Y轴误差对比
        ax3 = axes[1, 0]
        for i, dataset in enumerate(self.datasets):
            timestamps = [d['timestamp'] for d in dataset['data']]
            errors_y = [d['error_y'] for d in dataset['data']]
            ax3.plot(timestamps, errors_y, label=f'数据集 {i+1}', linewidth=2)
        ax3.set_xlabel('时间 (秒)')
        ax3.set_ylabel('误差 (米)')
        ax3.set_title('Y轴误差对比')
        ax3.legend()
        ax3.grid(True)

        # 绘制Z轴误差对比
        ax4 = axes[1, 1]
        for i, dataset in enumerate(self.datasets):
            timestamps = [d['timestamp'] for d in dataset['data']]
            errors_z = [d['error_z'] for d in dataset['data']]
            ax4.plot(timestamps, errors_z, label=f'数据集 {i+1}', linewidth=2)
        ax4.set_xlabel('时间 (秒)')
        ax4.set_ylabel('误差 (米)')
        ax4.set_title('Z轴误差对比')
        ax4.legend()
        ax4.grid(True)

        # 调整布局
        plt.tight_layout()

        # 保存图形
        output_file = 'formation_comparison.png'
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"图形已保存到 {output_file}")

        # 显示图形
        plt.show()

    def run(self):
        """运行对比"""
        print("开始对比数据...")
        self.compare_performance()
        print("")
        print("正在绘制对比图...")
        self.plot_comparison()

def main():
    """主函数"""
    if len(sys.argv) < 3:
        print("用法: python compare_formation_data.py <data_file1.csv> <data_file2.csv> [data_file3.csv]")
        print("示例: python compare_formation_data.py data1.csv data2.csv data3.csv")
        return

    data_files = sys.argv[1:]

    try:
        comparator = FormationDataComparator(data_files)
        comparator.run()
    except Exception as e:
        print(f"对比错误: {e}")

if __name__ == '__main__':
    main()
