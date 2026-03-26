#!/usr/bin/env python3
"""
ROS编队控制节点
功能：实现双机编队控制算法
"""

import rospy
import math
from typing import Optional
from geometry_msgs.msg import PoseStamped, TwistStamped, Vector3
from mavros_msgs.msg import State
from mavros_msgs.srv import CommandBool, SetMode
from std_msgs.msg import Header
from tf.transformations import euler_from_quaternion


class FormationController:
    """编队控制器类"""

    def __init__(self):
        rospy.init_node('formation_controller', anonymous=True)

        self.formation_offset = {
            'x': rospy.get_param('~offset_x', -5.0),
            'y': rospy.get_param('~offset_y', 5.0),
            'z': rospy.get_param('~offset_z', 0.0)
        }

        self.kp_xy = rospy.get_param('~kp_xy', 1.0)
        self.ki_xy = rospy.get_param('~ki_xy', 0.1)
        self.kd_xy = rospy.get_param('~kd_xy', 0.5)
        self.kp_z = rospy.get_param('~kp_z', 1.0)
        self.ki_z = rospy.get_param('~ki_z', 0.1)
        self.kd_z = rospy.get_param('~kd_z', 0.5)

        self.max_speed = float(rospy.get_param('~max_speed', 10.0))
        self.max_accel = float(rospy.get_param('~max_accel', 2.0))
        self.max_altitude = float(rospy.get_param('~max_altitude', 100.0))

        self.master_state: Optional[State] = None
        self.master_pose: Optional[PoseStamped] = None
        self.master_velocity: Optional[TwistStamped] = None

        self.slave_state: Optional[State] = None
        self.slave_pose: Optional[PoseStamped] = None
        self.slave_velocity: Optional[TwistStamped] = None

        # 控制变量
        self.integral_x = 0.0
        self.integral_y = 0.0
        self.integral_z = 0.0
        self.last_error_x = 0.0
        self.last_error_y = 0.0
        self.last_error_z = 0.0

        # 发布者
        self.setpoint_pub = rospy.Publisher(
            '/uav2/mavros/setpoint_position/local',
            PoseStamped,
            queue_size=10
        )

        self.velocity_pub = rospy.Publisher(
            '/uav2/mavros/setpoint_velocity/cmd_vel',
            TwistStamped,
            queue_size=10
        )

        self.error_pub = rospy.Publisher(
            '/formation/error',
            Vector3,
            queue_size=10
        )

        self.status_pub = rospy.Publisher(
            '/formation/status',
            Vector3,
            queue_size=10
        )

        # 订阅者
        rospy.Subscriber(
            '/uav1/mavros/state',
            State,
            self.master_state_callback
        )

        rospy.Subscriber(
            '/uav1/mavros/local_position/pose',
            PoseStamped,
            self.master_pose_callback
        )

        rospy.Subscriber(
            '/uav1/mavros/local_position/velocity_local',
            TwistStamped,
            self.master_velocity_callback
        )

        rospy.Subscriber(
            '/uav2/mavros/state',
            State,
            self.slave_state_callback
        )

        rospy.Subscriber(
            '/uav2/mavros/local_position/pose',
            PoseStamped,
            self.slave_pose_callback
        )

        rospy.Subscriber(
            '/uav2/mavros/local_position/velocity_local',
            TwistStamped,
            self.slave_velocity_callback
        )

        # 服务客户端
        self.arming_client = rospy.ServiceProxy(
            '/uav2/mavros/cmd/arming',
            CommandBool
        )

        self.set_mode_client = rospy.ServiceProxy(
            '/uav2/mavros/set_mode',
            SetMode
        )

        # 控制频率
        self.control_rate = rospy.Rate(50)  # 50Hz

        rospy.loginfo("编队控制节点初始化完成")

    def master_state_callback(self, msg):
        """主机状态回调"""
        self.master_state = msg

    def master_pose_callback(self, msg):
        """主机位置回调"""
        self.master_pose = msg

    def master_velocity_callback(self, msg):
        """主机速度回调"""
        self.master_velocity = msg

    def slave_state_callback(self, msg):
        """从机状态回调"""
        self.slave_state = msg

    def slave_pose_callback(self, msg):
        """从机位置回调"""
        self.slave_pose = msg

    def slave_velocity_callback(self, msg):
        """从机速度回调"""
        self.slave_velocity = msg

    def calculate_target_position(self):
        """计算目标位置"""
        if self.master_pose is None:
            return 0.0, 0.0, 0.0

        master_pose = self.master_pose
        master_x = float(master_pose.pose.position.x)
        master_y = float(master_pose.pose.position.y)
        master_z = float(master_pose.pose.position.z)

        orientation = master_pose.pose.orientation
        quaternion = [float(orientation.x), float(orientation.y), float(orientation.z), float(orientation.w)]
        roll, pitch, yaw = euler_from_quaternion(quaternion)

        offset_x = float(self.formation_offset['x'])
        offset_y = float(self.formation_offset['y'])
        offset_z = float(self.formation_offset['z'])

        rotated_x = offset_x * math.cos(yaw) - offset_y * math.sin(yaw)
        rotated_y = offset_x * math.sin(yaw) + offset_y * math.cos(yaw)
        rotated_z = offset_z

        target_x = master_x + rotated_x
        target_y = master_y + rotated_y
        target_z = master_z + rotated_z

        return target_x, target_y, target_z

    def pid_control(self, error, last_error, integral, kp, ki, kd, dt):
        """PID控制器"""
        # 积分项
        integral += error * dt

        # 积分限幅
        integral = max(-10.0, min(10.0, integral))

        # 微分项
        derivative = (error - last_error) / dt if dt > 0 else 0.0

        # PID输出
        output = kp * error + ki * integral + kd * derivative

        return output, integral

    def execute_control(self):
        """执行控制循环"""
        if self.slave_pose is None or self.master_pose is None:
            return

        target_x, target_y, target_z = self.calculate_target_position()

        slave_pose = self.slave_pose
        current_x = float(slave_pose.pose.position.x)
        current_y = float(slave_pose.pose.position.y)
        current_z = float(slave_pose.pose.position.z)

        # 计算位置误差
        error_x = target_x - current_x
        error_y = target_y - current_y
        error_z = target_z - current_z

        # 计算距离误差
        distance_error = math.sqrt(error_x**2 + error_y**2 + error_z**2)

        # PID控制
        dt = 0.02  # 50Hz

        vx_cmd, self.integral_x = self.pid_control(
            error_x, self.last_error_x, self.integral_x,
            self.kp_xy, self.ki_xy, self.kd_xy, dt
        )

        vy_cmd, self.integral_y = self.pid_control(
            error_y, self.last_error_y, self.integral_y,
            self.kp_xy, self.ki_xy, self.kd_xy, dt
        )

        vz_cmd, self.integral_z = self.pid_control(
            error_z, self.last_error_z, self.integral_z,
            self.kp_z, self.ki_z, self.kd_z, dt
        )

        # 速度限制
        vx_cmd = max(-self.max_speed, min(self.max_speed, vx_cmd))
        vy_cmd = max(-self.max_speed, min(self.max_speed, vy_cmd))
        vz_cmd = max(-self.max_speed, min(self.max_speed, vz_cmd))

        # 更新上一次误差
        self.last_error_x = error_x
        self.last_error_y = error_y
        self.last_error_z = error_z

        # 发布速度指令
        velocity_cmd = TwistStamped()
        velocity_cmd.header = Header()
        velocity_cmd.header.stamp = rospy.Time.now()
        velocity_cmd.twist.linear.x = vx_cmd
        velocity_cmd.twist.linear.y = vy_cmd
        velocity_cmd.twist.linear.z = vz_cmd

        self.velocity_pub.publish(velocity_cmd)

        # 发布位置指令（备用）
        position_cmd = PoseStamped()
        position_cmd.header = Header()
        position_cmd.header.stamp = rospy.Time.now()
        position_cmd.pose.position.x = target_x
        position_cmd.pose.position.y = target_y
        position_cmd.pose.position.z = target_z

        self.setpoint_pub.publish(position_cmd)

        # 发布编队误差
        error_msg = Vector3()
        error_msg.x = error_x
        error_msg.y = error_y
        error_msg.z = error_z
        self.error_pub.publish(error_msg)

        # 发布编队状态
        status_msg = Vector3()
        status_msg.x = distance_error
        master_connected = self.master_state is not None and self.master_state.connected
        slave_connected = self.slave_state is not None and self.slave_state.connected
        status_msg.y = 1.0 if master_connected else 0.0
        status_msg.z = 1.0 if slave_connected else 0.0
        self.status_pub.publish(status_msg)

        # 打印状态（每秒一次）
        if rospy.get_time() % 1.0 < 0.02:
            rospy.loginfo(f"编队误差: {distance_error:.2f}m")
            rospy.loginfo(f"目标位置: ({target_x:.2f}, {target_y:.2f}, {target_z:.2f})")
            rospy.loginfo(f"当前位置: ({current_x:.2f}, {current_y:.2f}, {current_z:.2f})")

    def arm_and_offboard(self):
        """解锁并切换到OFFBOARD模式"""
        # 等待连接
        rospy.loginfo("等待MAVROS连接...")
        while not rospy.is_shutdown():
            if self.slave_state is not None and self.slave_state.connected:
                break
            self.control_rate.sleep()

        rospy.loginfo("MAVROS连接成功")

        # 发送一些初始指令
        for i in range(100):
            if rospy.is_shutdown():
                return

            position_cmd = PoseStamped()
            position_cmd.header = Header()
            position_cmd.header.stamp = rospy.Time.now()
            position_cmd.pose.position.x = 0
            position_cmd.pose.position.y = 0
            position_cmd.pose.position.z = 2

            self.setpoint_pub.publish(position_cmd)
            self.control_rate.sleep()

        # 解锁
        rospy.loginfo("正在解锁...")
        try:
            self.arming_client(True)
        except rospy.ServiceException as e:
            rospy.logerr(f"解锁失败: {e}")
            return

        # 切换到OFFBOARD模式
        rospy.loginfo("切换到OFFBOARD模式...")
        try:
            self.set_mode_client(0, 'OFFBOARD')
        except rospy.ServiceException as e:
            rospy.logerr(f"切换模式失败: {e}")
            return

        rospy.loginfo("系统就绪，开始编队控制")

    def run(self):
        """运行控制循环"""
        # 解锁并切换模式
        self.arm_and_offboard()

        # 主控制循环
        while not rospy.is_shutdown():
            try:
                self.execute_control()
            except Exception as e:
                rospy.logerr(f"控制错误: {e}")

            self.control_rate.sleep()

def main():
    """主函数"""
    try:
        controller = FormationController()
        controller.run()
    except rospy.ROSInterruptException:
        pass

if __name__ == '__main__':
    main()
