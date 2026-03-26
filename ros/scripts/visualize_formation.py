#!/usr/bin/env python3
"""
编队可视化脚本
功能：在RViz中可视化编队状态
"""

import rospy
import math
from visualization_msgs.msg import Marker, MarkerArray
from geometry_msgs.msg import PoseStamped, Vector3
from std_msgs.msg import ColorRGBA

class FormationVisualizer:
    """编队可视化器"""

    def __init__(self):
        rospy.init_node('formation_visualizer', anonymous=True)

        # 发布者
        self.marker_pub = rospy.Publisher('/visualization_marker_array', MarkerArray, queue_size=10)

        # 订阅者
        rospy.Subscriber('/uav1/mavros/local_position/pose', PoseStamped, self.master_pose_callback)
        rospy.Subscriber('/uav2/mavros/local_position/pose', PoseStamped, self.slave_pose_callback)
        rospy.Subscriber('/formation/error', Vector3, self.error_callback)

        # 状态变量
        self.master_pose = PoseStamped()
        self.slave_pose = PoseStamped()
        self.formation_error = Vector3()

        # 可视化参数
        self.marker_scale = rospy.get_param('~marker_scale', 0.5)
        self.line_width = rospy.get_param('~line_width', 0.05)

        rospy.loginfo("编队可视化器初始化完成")

    def master_pose_callback(self, msg):
        """主机位置回调"""
        self.master_pose = msg

    def slave_pose_callback(self, msg):
        """从机位置回调"""
        self.slave_pose = msg

    def error_callback(self, msg):
        """编队误差回调"""
        self.formation_error = msg

    def create_marker(self, marker_id, marker_type, pose, scale, color, text=""):
        """创建标记"""
        marker = Marker()
        marker.header.frame_id = "map"
        marker.header.stamp = rospy.Time.now()
        marker.ns = "formation"
        marker.id = marker_id
        marker.type = marker_type
        marker.action = Marker.ADD

        marker.pose = pose.pose
        marker.scale.x = scale
        marker.scale.y = scale
        marker.scale.z = scale

        marker.color = color
        marker.lifetime = rospy.Duration(0)

        if text:
            marker.text = text

        return marker

    def create_line_marker(self, marker_id, start, end, color):
        """创建线标记"""
        marker = Marker()
        marker.header.frame_id = "map"
        marker.header.stamp = rospy.Time.now()
        marker.ns = "formation"
        marker.id = marker_id
        marker.type = Marker.LINE_STRIP
        marker.action = Marker.ADD

        marker.points = [start.pose.position, end.pose.position]

        marker.scale.x = self.line_width
        marker.color = color
        marker.lifetime = rospy.Duration(0)

        return marker

    def create_text_marker(self, marker_id, position, text, color):
        """创建文本标记"""
        marker = Marker()
        marker.header.frame_id = "map"
        marker.header.stamp = rospy.Time.now()
        marker.ns = "formation"
        marker.id = marker_id
        marker.type = Marker.TEXT_VIEW_FACING
        marker.action = Marker.ADD

        marker.pose.position = position
        marker.pose.position.z += 1.0  # 文本在无人机上方

        marker.scale.z = 0.5  # 文本大小

        marker.color = color
        marker.text = text
        marker.lifetime = rospy.Duration(0)

        return marker

    def create_arrow_marker(self, marker_id, start, end, color):
        """创建箭头标记"""
        marker = Marker()
        marker.header.frame_id = "map"
        marker.header.stamp = rospy.Time.now()
        marker.ns = "formation"
        marker.id = marker_id
        marker.type = Marker.ARROW
        marker.action = Marker.ADD

        marker.points = [start.pose.position, end.pose.position]

        marker.scale.x = 0.1  # 箭头杆宽度
        marker.scale.y = 0.2  # 箭头头部宽度
        marker.scale.z = 0.3  # 箭头头部长度

        marker.color = color
        marker.lifetime = rospy.Duration(0)

        return marker

    def publish_markers(self):
        """发布标记"""
        marker_array = MarkerArray()

        # 主机标记（红色）
        master_color = ColorRGBA(r=1.0, g=0.0, b=0.0, a=1.0)
        master_marker = self.create_marker(
            0, Marker.SPHERE, self.master_pose,
            self.marker_scale, master_color
        )
        marker_array.markers.append(master_marker)

        # 主机文本
        master_text = self.create_text_marker(
            10, self.master_pose.pose.position,
            "主机", master_color
        )
        marker_array.markers.append(master_text)

        # 从机标记（蓝色）
        slave_color = ColorRGBA(r=0.0, g=0.0, b=1.0, a=1.0)
        slave_marker = self.create_marker(
            1, Marker.SPHERE, self.slave_pose,
            self.marker_scale, slave_color
        )
        marker_array.markers.append(slave_marker)

        # 从机文本
        slave_text = self.create_text_marker(
            11, self.slave_pose.pose.position,
            "从机", slave_color
        )
        marker_array.markers.append(slave_text)

        # 连接线（黄色）
        line_color = ColorRGBA(r=1.0, g=1.0, b=0.0, a=0.5)
        line_marker = self.create_line_marker(
            2, self.master_pose, self.slave_pose, line_color
        )
        marker_array.markers.append(line_marker)

        # 编队误差文本
        error_text = self.create_text_marker(
            12, self.slave_pose.pose.position,
            f"误差: {math.sqrt(self.formation_error.x**2 + self.formation_error.y**2 + self.formation_error.z**2):.2f}m",
            ColorRGBA(r=1.0, g=1.0, b=1.0, a=1.0)
        )
        marker_array.markers.append(error_text)

        # 发布标记数组
        self.marker_pub.publish(marker_array)

    def run(self):
        """运行可视化循环"""
        rate = rospy.Rate(10)  # 10Hz

        while not rospy.is_shutdown():
            try:
                self.publish_markers()
            except Exception as e:
                rospy.logerr(f"可视化错误: {e}")

            rate.sleep()

def main():
    """主函数"""
    try:
        visualizer = FormationVisualizer()
        visualizer.run()
    except rospy.ROSInterruptException:
        pass

if __name__ == '__main__':
    main()
