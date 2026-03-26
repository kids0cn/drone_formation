#!/usr/bin/env python3
"""
编队数据绘图脚本
功能：绘制编队误差和无人机轨迹
"""

import rospy
import math
import numpy as np
import matplotlib.pyplot as plt
from geometry_msgs.msg import Vector3, PoseStamped
from collections import deque
import time

class FormationDataPlotter:
    """编队数据绘图器"""

    def __init__(self):
        rospy.init_node('formation_data_plotter', anonymous=True)

        # 数据存储
        self.max_data_points = rospy.get_param('~max_data_points', 1000)
        self.time_data = deque(maxlen=self.max_data_points)
        self.error_x_data = deque(maxlen=self.max_data_points)
        self.error_y_data = deque(maxlen=self.max_data_points)
        self.error_z_data = deque(maxlen=self.max_data_points)
        self.distance_error_data = deque(maxlen=self.max_data_points)
        self.master_x_data = deque(maxlen=self.max_data_points)
        self.master_y_data = deque(maxlen=self.max_data_points)
        self.slave_x_data = deque(maxlen=self.max_data_points)
        self.slave_y_data = deque(maxlen=self.max_data_points)

        # 状态变量
        self.formation_error = Vector3()
        self.master_pose = PoseStamped()
        self.slave_pose = PoseStamped()

        # 订阅者
        rospy.Subscriber('/formation/error', Vector3, self.error_callback)
        rospy.Subscriber('/uav1/mavros/local_position/pose', PoseStamped, self.master_pose_callback)
        rospy.Subscriber('/uav2/mavros/local_position/pose', PoseStamped, self.slave_pose_callback)

        # 绘图参数
        self.update_interval = rospy.get_param('~update_interval', 0.1)  # 更新间隔（秒）
        self.start_time = time.time()

        rospy.loginfo("编队数据绘图器初始化完成")

    def error_callback(self, msg):
        """编队误差回调"""
        self.formation_error = msg

    def master_pose_callback(self, msg):
        """主机位置回调"""
        self.master_pose = msg

    def slave_pose_callback(self, msg):
        """从机位置回调"""
        self.slave_pose = msg

    def collect_data(self):
        """收集数据"""
        current_time = time.time() - self.start_time

        # 计算距离误差
        distance_error = math.sqrt(
            self.formation_error.x**2 +
            self.formation_error.y**2 +
            self.formation_error.z**2
        )

        # 存储数据
        self.time_data.append(current_time)
        self.error_x_data.append(self.formation_error.x)
        self.error_y_data.append(self.formation_error.y)
        self.error_z_data.append(self.formation_error.z)
        self.distance_error_data.append(distance_error)
        self.master_x_data.append(self.master_pose.pose.position.x)
        self.master_y_data.append(self.master_pose.pose.position.y)
        self.slave_x_data.append(self.slave_pose.pose.position.x)
        self.slave_y_data.append(self.slave_pose.pose.position.y)

    def plot_data(self):
        """绘制数据"""
        if len(self.time_data) < 10:
            return

        # 创建图形
        fig, axes = plt.subplots(2, 2, figsize=(12, 8))
        fig.suptitle('编队飞行数据', fontsize=16)

        # 绘制编队误差
        ax1 = axes[0, 0]
        ax1.plot(list(self.time_data), list(self.error_x_data), label='X轴误差', color='red')
        ax1.plot(list(self.time_data), list(self.error_y_data), label='Y轴误差', color='green')
        ax1.plot(list(self.time_data), list(self.error_z_data), label='Z轴误差', color='blue')
        ax1.set_xlabel('时间 (秒)')
        ax1.set_ylabel('误差 (米)')
        ax1.set_title('编队误差')
        ax1.legend()
        ax1.grid(True)

        # 绘制距离误差
        ax2 = axes[0, 1]
        ax2.plot(list(self.time_data), list(self.distance_error_data), label='距离误差', color='purple')
        ax2.set_xlabel('时间 (秒)')
        ax2.set_ylabel('误差 (米)')
        ax2.set_title('距离误差')
        ax2.legend()
        ax2.grid(True)

        # 绘制无人机轨迹
        ax3 = axes[1, 0]
        ax3.plot(list(self.master_x_data), list(self.master_y_data), label='主机轨迹', color='red', linewidth=2)
        ax3.plot(list(self.slave_x_data), list(self.slave_y_data), label='从机轨迹', color='blue', linewidth=2)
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
        errors = list(self.distance_error_data)
        avg_error = np.mean(errors)
        max_error = np.max(errors)
        min_error = np.min(errors)
        std_error = np.std(errors)

        # 显示统计信息
        stats_text = f"""
        编队误差统计:
        
        平均误差: {avg_error:.3f} m
        最大误差: {max_error:.3f} m
        最小误差: {min_error:.3f} m
        标准差: {std_error:.3f} m
        
        数据点数: {len(errors)}
        测试时长: {list(self.time_data)[-1]:.1f} 秒
        """

        ax4.text(0.1, 0.5, stats_text, fontsize=12, verticalalignment='center')
        ax4.set_title('统计信息')

        # 调整布局
        plt.tight_layout()

        # 保存图形
        plt.savefig('formation_data.png', dpi=300, bbox_inches='tight')
        rospy.loginfo("图形已保存到 formation_data.png")

        # 显示图形
        plt.show()

    def run(self):
        """运行绘图器"""
        rospy.loginfo("开始收集数据...")
        rospy.loginfo("按Ctrl+C停止并显示图形")

        rate = rospy.Rate(10)  # 10Hz

        try:
            while not rospy.is_shutdown():
                self.collect_data()
                rate.sleep()
        except KeyboardInterrupt:
            rospy.loginfo("停止收集数据")

        # 绘制数据
        rospy.loginfo("正在绘制数据...")
        self.plot_data()

def main():
    """主函数"""
    try:
        plotter = FormationDataPlotter()
        plotter.run()
    except rospy.ROSInterruptException:
        pass

if __name__ == '__main__':
    main()
