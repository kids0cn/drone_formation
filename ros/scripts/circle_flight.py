#!/usr/bin/env python3
"""
单一无人机画圆飞行测试脚本
功能：控制无人机在空中画圆飞行
"""

import rospy
import math
from geometry_msgs.msg import PoseStamped, TwistStamped
from mavros_msgs.msg import State
from mavros_msgs.srv import CommandBool, SetMode
from std_msgs.msg import Header


class CircleFlightController:
    """画圆飞行控制器"""

    def __init__(self, uav_id="uav1"):
        self.uav_id = uav_id
        rospy.init_node(f'{uav_id}_circle_flight', anonymous=True)

        self.circle_radius = rospy.get_param('~circle_radius', 5.0)
        self.circle_center_x = rospy.get_param('~circle_center_x', 0.0)
        self.circle_center_y = rospy.get_param('~circle_center_y', 0.0)
        self.flight_altitude = rospy.get_param('~flight_altitude', 5.0)
        self.angular_speed = rospy.get_param('~angular_speed', 0.3)

        self.current_state = State()
        self.current_pose = None

        self.state_sub = rospy.Subscriber(
            f'/{uav_id}/mavros/state' if uav_id != 'mavros' else '/mavros/state',
            State,
            self.state_callback
        )

        self.pose_sub = rospy.Subscriber(
            f'/{uav_id}/mavros/local_position/pose' if uav_id != 'mavros' else '/mavros/local_position/pose',
            PoseStamped,
            self.pose_callback
        )

        self.setpoint_pub = rospy.Publisher(
            f'/{uav_id}/mavros/setpoint_position/local' if uav_id != 'mavros' else '/mavros/setpoint_position/local',
            PoseStamped,
            queue_size=10
        )

        self.arming_client = rospy.ServiceProxy(
            f'/{uav_id}/mavros/cmd/arming' if uav_id != 'mavros' else '/mavros/cmd/arming',
            CommandBool
        )

        self.set_mode_client = rospy.ServiceProxy(
            f'/{uav_id}/mavros/set_mode' if uav_id != 'mavros' else '/mavros/set_mode',
            SetMode
        )

        self.rate = rospy.Rate(20)
        self.start_angle = 0.0
        self.start_time = None

    def state_callback(self, msg):
        self.current_state = msg

    def pose_callback(self, msg):
        self.current_pose = msg

    def wait_for_connection(self, timeout=30):
        rospy.loginfo(f"[{self.uav_id}] 等待连接...")
        while not rospy.is_shutdown():
            if self.current_state.connected:
                rospy.loginfo(f"[{self.uav_id}] MAVROS连接成功")
                return True
            if self.start_time and (rospy.Time.now() - self.start_time).to_sec() > timeout:
                rospy.logerr(f"[{self.uav_id}] 连接超时")
                return False
            self.rate.sleep()
        return False

    def arm_and_offboard(self):
        rospy.loginfo(f"[{self.uav_id}] 解锁并切换到OFFBOARD模式...")

        for i in range(50):
            self.publish_position(0, 0, 2)
            self.rate.sleep()

        try:
            self.arming_client(True)
        except rospy.ServiceException as e:
            rospy.logerr(f"[{self.uav_id}] 解锁失败: {e}")
            return False

        try:
            self.set_mode_client(0, 'OFFBOARD')
        except rospy.ServiceException as e:
            rospy.logerr(f"[{self.uav_id}] 模式切换失败: {e}")
            return False

        return True

    def publish_position(self, x, y, z):
        pose = PoseStamped()
        pose.header = Header()
        pose.header.stamp = rospy.Time.now()
        pose.header.frame_id = 'map'
        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.position.z = z
        pose.pose.orientation.x = 0
        pose.pose.orientation.y = 0
        pose.pose.orientation.z = 0
        pose.pose.orientation.w = 1
        self.setpoint_pub.publish(pose)

    def takeoff_to_position(self):
        rospy.loginfo(f"[{self.uav_id}] 起飞到 {self.flight_altitude}m")

        if not self.current_pose:
            return False

        current_z = self.current_pose.pose.position.z

        while current_z < self.flight_altitude - 0.1:
            current_z = min(current_z + 0.05, self.flight_altitude)
            self.publish_position(self.circle_center_x, self.circle_center_y, current_z)
            self.rate.sleep()

            if not self.current_pose:
                break
            current_z = self.current_pose.pose.position.z

        rospy.loginfo(f"[{self.uav_id}] 到达飞行高度")
        return True

    def fly_circle(self, duration=30):
        rospy.loginfo(f"[{self.uav_id}] 开始画圆飞行，半径: {self.circle_radius}m")

        self.start_time = rospy.Time.now()
        self.start_angle = 0.0

        angle = self.start_angle

        while not rospy.is_shutdown():
            elapsed = (rospy.Time.now() - self.start_time).to_sec()

            if duration > 0 and elapsed > duration:
                rospy.loginfo(f"[{self.uav_id}] 画圆飞行结束")
                break

            angle = elapsed * self.angular_speed

            target_x = self.circle_center_x + self.circle_radius * math.cos(angle)
            target_y = self.circle_center_y + self.circle_radius * math.sin(angle)
            target_z = self.flight_altitude

            self.publish_position(target_x, target_y, target_z)

            rospy.loginfo_throttle(1, f"[{self.uav_id}] 位置: ({target_x:.2f}, {target_y:.2f}, {target_z:.2f}), 角度: {math.degrees(angle):.1f}°")

            self.rate.sleep()

    def hover_and_land(self):
        rospy.loginfo(f"[{self.uav_id}] 悬停后降落...")

        if self.current_pose:
            hover_x = self.current_pose.pose.position.x
            hover_y = self.current_pose.pose.position.y
            hover_z = self.current_pose.pose.position.z

            for _ in range(50):
                self.publish_position(hover_x, hover_y, hover_z)
                self.rate.sleep()

        while not rospy.is_shutdown():
            if self.current_pose:
                current_alt = self.current_pose.pose.position.z
                if current_alt > 0.3:
                    new_alt = max(current_alt - 0.02, 0.0)
                    if self.current_pose:
                        self.publish_position(
                            self.current_pose.pose.position.x,
                            self.current_pose.pose.position.y,
                            new_alt
                        )
                else:
                    rospy.loginfo(f"[{self.uav_id}] 降落完成")
                    break

            self.rate.sleep()

        try:
            self.arming_client(False)
        except rospy.ServiceException as e:
            rospy.logerr(f"[{self.uav_id}] 锁定失败: {e}")


def main():
    uav_id = rospy.get_param('~uav_id', 'uav1')

    controller = CircleFlightController(uav_id)

    if not controller.wait_for_connection():
        return

    if not controller.arm_and_offboard():
        return

    if not controller.takeoff_to_position():
        return

    controller.fly_circle(duration=30)

    controller.hover_and_land()

    rospy.loginfo("画圆飞行测试完成")


if __name__ == '__main__':
    main()