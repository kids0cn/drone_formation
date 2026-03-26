#!/usr/bin/env python3
"""
编队性能测试脚本
功能：测试编队控制的性能指标
"""

import rospy
import math
import time
import numpy as np
from geometry_msgs.msg import Vector3, PoseStamped
from mavros_msgs.msg import State

class FormationPerformanceTester:
    """编队性能测试器"""

    def __init__(self):
        rospy.init_node('formation_performance_tester', anonymous=True)

        # 测试参数
        self.test_duration = rospy.get_param('~test_duration', 60.0)  # 测试时长（秒）
        self.sample_rate = rospy.get_param('~sample_rate', 50)  # 采样频率（Hz）

        # 状态变量
        self.formation_error = Vector3()
        self.formation_status = Vector3()
        self.master_pose = PoseStamped()
        self.slave_pose = PoseStamped()

        # 测试数据
        self.error_history = []
        self.distance_history = []
        self.start_time = None

        # 订阅者
        rospy.Subscriber('/formation/error', Vector3, self.error_callback)
        rospy.Subscriber('/formation/status', Vector3, self.status_callback)
        rospy.Subscriber('/uav1/mavros/local_position/pose', PoseStamped, self.master_pose_callback)
        rospy.Subscriber('/uav2/mavros/local_position/pose', PoseStamped, self.slave_pose_callback)

        rospy.loginfo("编队性能测试器初始化完成")

    def error_callback(self, msg):
        """编队误差回调"""
        self.formation_error = msg

    def status_callback(self, msg):
        """编队状态回调"""
        self.formation_status = msg

    def master_pose_callback(self, msg):
        """主机位置回调"""
        self.master_pose = msg

    def slave_pose_callback(self, msg):
        """从机位置回调"""
        self.slave_pose = msg

    def calculate_distance(self):
        """计算主机和从机之间的距离"""
        dx = self.master_pose.pose.position.x - self.slave_pose.pose.position.x
        dy = self.master_pose.pose.position.y - self.slave_pose.pose.position.y
        dz = self.master_pose.pose.position.z - self.slave_pose.pose.position.z
        return math.sqrt(dx**2 + dy**2 + dz**2)

    def collect_data(self):
        """收集测试数据"""
        if self.start_time is None:
            self.start_time = time.time()

        current_time = time.time() - self.start_time

        # 计算距离误差
        distance_error = math.sqrt(
            self.formation_error.x**2 +
            self.formation_error.y**2 +
            self.formation_error.z**2
        )

        # 计算实际距离
        actual_distance = self.calculate_distance()

        # 记录数据
        self.error_history.append({
            'time': current_time,
            'error_x': self.formation_error.x,
            'error_y': self.formation_error.y,
            'error_z': self.formation_error.z,
            'distance_error': distance_error
        })

        self.distance_history.append({
            'time': current_time,
            'actual_distance': actual_distance
        })

        return current_time

    def analyze_performance(self):
        """分析性能指标"""
        if len(self.error_history) < 10:
            rospy.logwarn("数据不足，无法分析性能")
            return

        # 提取误差数据
        errors = [data['distance_error'] for data in self.error_history]
        errors_x = [data['error_x'] for data in self.error_history]
        errors_y = [data['error_y'] for data in self.error_history]
        errors_z = [data['error_z'] for data in self.error_history]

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
        for data in self.error_history:
            if data['distance_error'] < 2.0:
                response_time = data['time']
                break

        # 打印性能报告
        rospy.loginfo("=" * 60)
        rospy.loginfo("编队性能测试报告")
        rospy.loginfo("=" * 60)
        rospy.loginfo(f"测试时长: {self.test_duration:.1f}秒")
        rospy.loginfo(f"采样点数: {len(self.error_history)}")
        rospy.loginfo("")
        rospy.loginfo("误差统计:")
        rospy.loginfo(f"  平均误差: {avg_error:.3f}m")
        rospy.loginfo(f"  最大误差: {max_error:.3f}m")
        rospy.loginfo(f"  最小误差: {min_error:.3f}m")
        rospy.loginfo(f"  误差标准差: {std_error:.3f}m")
        rospy.loginfo(f"  稳态误差: {steady_state_error:.3f}m")
        rospy.loginfo("")
        rospy.loginfo("各轴平均误差:")
        rospy.loginfo(f"  X轴: {avg_error_x:.3f}m")
        rospy.loginfo(f"  Y轴: {avg_error_y:.3f}m")
        rospy.loginfo(f"  Z轴: {avg_error_z:.3f}m")
        rospy.loginfo("")
        rospy.loginfo("响应性能:")
        if response_time is not None:
            rospy.loginfo(f"  响应时间: {response_time:.2f}秒")
        else:
            rospy.loginfo(f"  响应时间: 未达到2m误差阈值")
        rospy.loginfo("=" * 60)

        # 评估性能
        rospy.loginfo("")
        rospy.loginfo("性能评估:")
        if avg_error < 1.0:
            rospy.loginfo("  ✓ 平均误差 < 1m: 优秀")
        elif avg_error < 2.0:
            rospy.loginfo("  ○ 平均误差 < 2m: 良好")
        else:
            rospy.loginfo("  ✗ 平均误差 >= 2m: 需要优化")

        if max_error < 3.0:
            rospy.loginfo("  ✓ 最大误差 < 3m: 优秀")
        elif max_error < 5.0:
            rospy.loginfo("  ○ 最大误差 < 5m: 良好")
        else:
            rospy.loginfo("  ✗ 最大误差 >= 5m: 需要优化")

        if response_time is not None and response_time < 5.0:
            rospy.loginfo("  ✓ 响应时间 < 5秒: 优秀")
        elif response_time is not None and response_time < 10.0:
            rospy.loginfo("  ○ 响应时间 < 10秒: 良好")
        else:
            rospy.loginfo("  ✗ 响应时间 >= 10秒: 需要优化")

    def run(self):
        """运行测试"""
        rospy.loginfo("开始编队性能测试...")
        rospy.loginfo(f"测试时长: {self.test_duration}秒")
        rospy.loginfo(f"采样频率: {self.sample_rate}Hz")

        # 等待数据
        rospy.loginfo("等待数据...")
        rospy.sleep(2.0)

        # 开始测试
        rate = rospy.Rate(self.sample_rate)
        start_time = time.time()

        while not rospy.is_shutdown():
            current_time = self.collect_data()

            # 检查测试是否完成
            if current_time >= self.test_duration:
                break

            # 打印进度
            if int(current_time) % 10 == 0:
                rospy.loginfo(f"测试进度: {current_time:.1f}/{self.test_duration:.1f}秒")

            rate.sleep()

        # 分析性能
        rospy.loginfo("测试完成，正在分析性能...")
        self.analyze_performance()

        rospy.loginfo("性能测试完成")

def main():
    """主函数"""
    try:
        tester = FormationPerformanceTester()
        tester.run()
    except rospy.ROSInterruptException:
        pass

if __name__ == '__main__':
    main()
