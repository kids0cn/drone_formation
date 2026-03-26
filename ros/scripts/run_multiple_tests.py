#!/usr/bin/env python3
"""
多参数测试脚本
功能：自动运行多组不同参数的测试
"""

import rospy
import subprocess
import time
import os
import json
from datetime import datetime

class MultiParameterTester:
    """多参数测试器"""

    def __init__(self):
        rospy.init_node('multi_parameter_tester', anonymous=True)

        # 测试参数
        self.test_configs = [
            {
                'name': 'test1_default',
                'kp_xy': 1.0,
                'ki_xy': 0.1,
                'kd_xy': 0.5,
                'offset_x': -5.0,
                'offset_y': 5.0,
                'test_duration': 60
            },
            {
                'name': 'test2_high_kp',
                'kp_xy': 2.0,
                'ki_xy': 0.1,
                'kd_xy': 0.5,
                'offset_x': -5.0,
                'offset_y': 5.0,
                'test_duration': 60
            },
            {
                'name': 'test3_high_kd',
                'kp_xy': 1.0,
                'ki_xy': 0.1,
                'kd_xy': 1.0,
                'offset_x': -5.0,
                'offset_y': 5.0,
                'test_duration': 60
            },
            {
                'name': 'test4_large_offset',
                'kp_xy': 1.0,
                'ki_xy': 0.1,
                'kd_xy': 0.5,
                'offset_x': -10.0,
                'offset_y': 10.0,
                'test_duration': 60
            },
            {
                'name': 'test5_small_offset',
                'kp_xy': 1.0,
                'ki_xy': 0.1,
                'kd_xy': 0.5,
                'offset_x': -3.0,
                'offset_y': 3.0,
                'test_duration': 60
            }
        ]

        # 结果存储
        self.results = []

        rospy.loginfo("多参数测试器初始化完成")

    def run_test(self, config):
        """运行单个测试"""
        rospy.loginfo(f"开始测试: {config['name']}")
        rospy.loginfo(f"  Kp_xy: {config['kp_xy']}")
        rospy.loginfo(f"  Ki_xy: {config['ki_xy']}")
        rospy.loginfo(f"  Kd_xy: {config['kd_xy']}")
        rospy.loginfo(f"  Offset: ({config['offset_x']}, {config['offset_y']})")
        rospy.loginfo(f"  Duration: {config['test_duration']}s")

        # 构建启动命令
        cmd = [
            'roslaunch', 'drone_formation', 'test_with_different_params.launch',
            f"kp_xy:={config['kp_xy']}",
            f"ki_xy:={config['ki_xy']}",
            f"kd_xy:={config['kd_xy']}",
            f"offset_x:={config['offset_x']}",
            f"offset_y:={config['offset_y']}",
            f"test_duration:={config['test_duration']}",
            f"test_name:={config['name']}",
            'gui:=false'
        ]

        # 运行测试
        try:
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            stdout, stderr = process.communicate(timeout=config['test_duration'] + 30)

            # 解析结果
            result = {
                'name': config['name'],
                'config': config,
                'stdout': stdout.decode('utf-8'),
                'stderr': stderr.decode('utf-8'),
                'returncode': process.returncode,
                'timestamp': datetime.now().isoformat()
            }

            self.results.append(result)
            rospy.loginfo(f"测试完成: {config['name']}")

        except subprocess.TimeoutExpired:
            rospy.logerr(f"测试超时: {config['name']}")
            process.kill()
            result = {
                'name': config['name'],
                'config': config,
                'error': 'Timeout',
                'timestamp': datetime.now().isoformat()
            }
            self.results.append(result)

        except Exception as e:
            rospy.logerr(f"测试错误: {config['name']}, {e}")
            result = {
                'name': config['name'],
                'config': config,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
            self.results.append(result)

    def save_results(self):
        """保存测试结果"""
        # 保存JSON结果
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = f"test_results_{timestamp}.json"

        with open(results_file, 'w') as f:
            json.dump(self.results, f, indent=2)

        rospy.loginfo(f"测试结果已保存到 {results_file}")

        # 生成报告
        self.generate_report(results_file)

    def generate_report(self, results_file):
        """生成测试报告"""
        report_file = results_file.replace('.json', '_report.txt')

        with open(report_file, 'w') as f:
            f.write("=" * 80 + "\n")
            f.write("多参数测试报告\n")
            f.write("=" * 80 + "\n\n")

            f.write(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"测试数量: {len(self.results)}\n\n")

            f.write("测试配置:\n")
            f.write("-" * 80 + "\n")
            for i, result in enumerate(self.results):
                config = result['config']
                f.write(f"\n测试 {i+1}: {config['name']}\n")
                f.write(f"  Kp_xy: {config['kp_xy']}\n")
                f.write(f"  Ki_xy: {config['ki_xy']}\n")
                f.write(f"  Kd_xy: {config['kd_xy']}\n")
                f.write(f"  Offset: ({config['offset_x']}, {config['offset_y']})\n")
                f.write(f"  Duration: {config['test_duration']}s\n")

                if 'error' in result:
                    f.write(f"  状态: 失败 - {result['error']}\n")
                else:
                    f.write(f"  状态: 成功\n")

            f.write("\n" + "=" * 80 + "\n")
            f.write("测试完成\n")
            f.write("=" * 80 + "\n")

        rospy.loginfo(f"测试报告已保存到 {report_file}")

    def run(self):
        """运行所有测试"""
        rospy.loginfo("开始多参数测试...")
        rospy.loginfo(f"共 {len(self.test_configs)} 组测试")

        for i, config in enumerate(self.test_configs):
            rospy.loginfo(f"\n进度: {i+1}/{len(self.test_configs)}")
            self.run_test(config)

            # 等待一段时间再进行下一组测试
            if i < len(self.test_configs) - 1:
                rospy.loginfo("等待10秒后进行下一组测试...")
                time.sleep(10)

        # 保存结果
        rospy.loginfo("\n所有测试完成，正在保存结果...")
        self.save_results()

        rospy.loginfo("多参数测试完成")

def main():
    """主函数"""
    try:
        tester = MultiParameterTester()
        tester.run()
    except rospy.ROSInterruptException:
        pass

if __name__ == '__main__':
    main()
