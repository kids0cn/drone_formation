#!/usr/bin/env python3
"""
ROS编队监控节点
功能：监控编队状态，显示编队误差和无人机状态
"""

import rospy
import math
from geometry_msgs.msg import Vector3, PoseStamped
from mavros_msgs.msg import State
from std_msgs.msg import String

class FormationMonitor:
    """编队监控器类"""

    def __init__(self):
        rospy.init_node('formation_monitor', anonymous=True)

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

        # 发布者
        self.status_text_pub = rospy.Publisher('/formation/status_text', String, queue_size=10)

        # 监控频率
        self.monitor_rate = rospy.Rate(1)  # 1Hz

        rospy.loginfo("编队监控节点初始化完成")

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

    def calculate_distance(self):
        """计算主机和从机之间的距离"""
        dx = self.master_pose.pose.position.x - self.slave_pose.pose.position.x
        dy = self.master_pose.pose.position.y - self.slave_pose.pose.position.y
        dz = self.master_pose.pose.position.z - self.slave_pose.pose.position.z
        return math.sqrt(dx**2 + dy**2 + dz**2)

    def print_status(self):
        """打印状态信息"""
        # 计算距离误差
        distance_error = math.sqrt(
            self.formation_error.x**2 +
            self.formation_error.y**2 +
            self.formation_error.z**2
        )

        # 计算实际距离
        actual_distance = self.calculate_distance()

        # 获取连接状态
        master_connected = self.formation_status.y > 0.5
        slave_connected = self.formation_status.z > 0.5

        # 打印状态
        rospy.loginfo("=" * 50)
        rospy.loginfo("编队状态监控")
        rospy.loginfo("=" * 50)
        rospy.loginfo(f"主机状态: {'已连接' if master_connected else '未连接'}")
        rospy.loginfo(f"从机状态: {'已连接' if slave_connected else '未连接'}")
        rospy.loginfo(f"编队误差: {distance_error:.2f}m")
        rospy.loginfo(f"实际距离: {actual_distance:.2f}m")
        rospy.loginfo(f"误差分量: X={self.formation_error.x:.2f}m, Y={self.formation_error.y:.2f}m, Z={self.formation_error.z:.2f}m")
        rospy.loginfo(f"主机位置: ({self.master_pose.pose.position.x:.2f}, {self.master_pose.pose.position.y:.2f}, {self.master_pose.pose.position.z:.2f})")
        rospy.loginfo(f"从机位置: ({self.slave_pose.pose.position.x:.2f}, {self.slave_pose.pose.position.y:.2f}, {self.slave_pose.pose.position.z:.2f})")
        rospy.loginfo("=" * 50)

        # 发布状态文本
        status_text = f"编队误差: {distance_error:.2f}m | 主机: {'连接' if master_connected else '断开'} | 从机: {'连接' if slave_connected else '断开'}"
        self.status_text_pub.publish(String(data=status_text))

    def run(self):
        """运行监控循环"""
        rospy.loginfo("编队监控节点启动")

        while not rospy.is_shutdown():
            try:
                self.print_status()
            except Exception as e:
                rospy.logerr(f"监控错误: {e}")

            self.monitor_rate.sleep()

def main():
    """主函数"""
    try:
        monitor = FormationMonitor()
        monitor.run()
    except rospy.ROSInterruptException:
        pass

if __name__ == '__main__':
    main()
