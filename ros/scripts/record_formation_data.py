#!/usr/bin/env python3
"""
编队数据记录脚本
功能：记录编队飞行数据到CSV文件
"""

import rospy
import math
import csv
import os
from datetime import datetime
from geometry_msgs.msg import Vector3, PoseStamped
from mavros_msgs.msg import State

class FormationDataRecorder:
    """编队数据记录器"""

    def __init__(self):
        rospy.init_node('formation_data_recorder', anonymous=True)

        # 数据存储
        self.data = []
        self.start_time = None

        # 状态变量
        self.formation_error = Vector3()
        self.formation_status = Vector3()
        self.master_pose = PoseStamped()
        self.slave_pose = PoseStamped()
        self.master_state = State()
        self.slave_state = State()

        # 订阅者
        rospy.Subscriber('/formation/error', Vector3, self.error_callback)
        rospy.Subscriber('/formation/status', Vector3, self.status_callback)
        rospy.Subscriber('/uav1/mavros/local_position/pose', PoseStamped, self.master_pose_callback)
        rospy.Subscriber('/uav2/mavros/local_position/pose', PoseStamped, self.slave_pose_callback)
        rospy.Subscriber('/uav1/mavros/state', State, self.master_state_callback)
        rospy.Subscriber('/uav2/mavros/state', State, self.slave_state_callback)

        # 记录参数
        self.record_rate = rospy.get_param('~record_rate', 50)  # 记录频率（Hz）
        self.output_dir = rospy.get_param('~output_dir', 'formation_data')

        # 创建输出目录
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

        rospy.loginfo("编队数据记录器初始化完成")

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

    def master_state_callback(self, msg):
        """主机状态回调"""
        self.master_state = msg

    def slave_state_callback(self, msg):
        """从机状态回调"""
        self.slave_state = msg

    def collect_data(self):
        """收集数据"""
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
        dx = self.master_pose.pose.position.x - self.slave_pose.pose.position.x
        dy = self.master_pose.pose.position.y - self.slave_pose.pose.position.y
        dz = self.master_pose.pose.position.z - self.slave_pose.pose.position.z
        actual_distance = math.sqrt(dx**2 + dy**2 + dz**2)

        # 获取连接状态
        master_connected = self.formation_status.y > 0.5
        slave_connected = self.formation_status.z > 0.5

        # 记录数据
        data_point = {
            'timestamp': current_time,
            'error_x': self.formation_error.x,
            'error_y': self.formation_error.y,
            'error_z': self.formation_error.z,
            'distance_error': distance_error,
            'actual_distance': actual_distance,
            'master_x': self.master_pose.pose.position.x,
            'master_y': self.master_pose.pose.position.y,
            'master_z': self.master_pose.pose.position.z,
            'slave_x': self.slave_pose.pose.position.x,
            'slave_y': self.slave_pose.pose.position.y,
            'slave_z': self.slave_pose.pose.position.z,
            'master_connected': master_connected,
            'slave_connected': slave_connected,
            'master_armed': self.master_state.armed,
            'slave_armed': self.slave_state.armed,
            'master_mode': self.master_state.mode,
            'slave_mode': self.slave_state.mode
        }

        self.data.append(data_point)

    def save_data(self):
        """保存数据到CSV文件"""
        if not self.data:
            rospy.logwarn("没有数据可保存")
            return

        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(self.output_dir, f"formation_data_{timestamp}.csv")

        # 写入CSV文件
        with open(filename, 'w', newline='') as csvfile:
            fieldnames = self.data[0].keys()
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader()
            for data_point in self.data:
                writer.writerow(data_point)

        rospy.loginfo(f"数据已保存到 {filename}")
        rospy.loginfo(f"共记录 {len(self.data)} 个数据点")

    def print_summary(self):
        """打印数据摘要"""
        if not self.data:
            return

        # 提取误差数据
        errors = [d['distance_error'] for d in self.data]
        errors_x = [d['error_x'] for d in self.data]
        errors_y = [d['error_y'] for d in self.data]
        errors_z = [d['error_z'] for d in self.data]

        # 计算统计指标
        avg_error = sum(errors) / len(errors)
        max_error = max(errors)
        min_error = min(errors)

        avg_error_x = sum(abs(e) for e in errors_x) / len(errors_x)
        avg_error_y = sum(abs(e) for e in errors_y) / len(errors_y)
        avg_error_z = sum(abs(e) for e in errors_z) / len(errors_z)

        # 打印摘要
        rospy.loginfo("=" * 60)
        rospy.loginfo("数据记录摘要")
        rospy.loginfo("=" * 60)
        rospy.loginfo(f"数据点数: {len(self.data)}")
        rospy.loginfo(f"记录时长: {self.data[-1]['timestamp']:.1f}秒")
        rospy.loginfo("")
        rospy.loginfo("误差统计:")
        rospy.loginfo(f"  平均误差: {avg_error:.3f}m")
        rospy.loginfo(f"  最大误差: {max_error:.3f}m")
        rospy.loginfo(f"  最小误差: {min_error:.3f}m")
        rospy.loginfo("")
        rospy.loginfo("各轴平均误差:")
        rospy.loginfo(f"  X轴: {avg_error_x:.3f}m")
        rospy.loginfo(f"  Y轴: {avg_error_y:.3f}m")
        rospy.loginfo(f"  Z轴: {avg_error_z:.3f}m")
        rospy.loginfo("=" * 60)

    def run(self):
        """运行记录器"""
        rospy.loginfo("开始记录数据...")
        rospy.loginfo("按Ctrl+C停止并保存数据")

        rate = rospy.Rate(self.record_rate)

        try:
            while not rospy.is_shutdown():
                self.collect_data()
                rate.sleep()
        except KeyboardInterrupt:
            rospy.loginfo("停止记录数据")

        # 打印摘要
        self.print_summary()

        # 保存数据
        self.save_data()

def main():
    """主函数"""
    import time
    try:
        recorder = FormationDataRecorder()
        recorder.run()
    except rospy.ROSInterruptException:
        pass

if __name__ == '__main__':
    main()
