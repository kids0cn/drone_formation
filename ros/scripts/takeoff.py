#!/usr/bin/env python3
"""
单一无人机起飞测试脚本
功能：控制无人机起飞到指定高度
"""

import rospy
import math
from geometry_msgs.msg import PoseStamped, TwistStamped
from mavros_msgs.msg import State, PositionTarget
from mavros_msgs.srv import CommandBool, SetMode
from std_msgs.msg import Header


class SingleUAVController:
    """单机控制测试类"""

    def __init__(self, uav_id="uav1"):
        self.uav_id = uav_id
        rospy.init_node(f'{uav_id}_takeoff_test', anonymous=True)

        self.target_altitude = rospy.get_param('~target_altitude', 3.0)
        self.takeoff_speed = rospy.get_param('~takeoff_speed', 1.0)

        self.current_state = None
        self.current_pose = None

        state_topic = f'/{uav_id}/mavros/state' if uav_id != 'mavros' else '/mavros/state'
        pose_topic = f'/{uav_id}/mavros/local_position/pose' if uav_id != 'mavros' else '/mavros/local_position/pose'
        
        rospy.loginfo(f"订阅话题: {state_topic}")
        rospy.loginfo(f"订阅话题: {pose_topic}")

        self.state_sub = rospy.Subscriber(
            state_topic,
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
        rospy.loginfo(f"[{uav_id}] 起飞测试节点初始化完成")

    def state_callback(self, msg):
        self.current_state = msg

    def pose_callback(self, msg):
        self.current_pose = msg

    def wait_for_connection(self, timeout=30):
        rospy.loginfo(f"[{self.uav_id}] 等待连接...")
        start_time = rospy.Time.now()
        
        rospy.sleep(1)  # 等待订阅者初始化
        
        while not rospy.is_shutdown():
            if self.current_state is not None and self.current_state.connected:
                rospy.loginfo(f"[{self.uav_id}] MAVROS连接成功")
                return True
            
            elapsed = (rospy.Time.now() - start_time).to_sec()
            if elapsed > timeout:
                rospy.logerr(f"[{self.uav_id}] 连接超时 (已等待 {elapsed:.1f}秒)")
                if self.current_state is None:
                    rospy.logerr("未收到任何mavros/state消息")
                return False
            
            rospy.loginfo_throttle(2, f"等待中... current_state={self.current_state}")
            self.rate.sleep()
        return False

    def arm_and_offboard(self):
        """解锁无人机并切换到OFFBOARD模式
        
        流程：
        1. 先发送50个位置设定点（PX4要求在切换到OFFBOARD前必须有流式设定点）
        2. 解锁无人机
        3. 切换到OFFBOARD模式
        
        Returns:
            bool: 成功返回True，失败返回False
        """
        rospy.loginfo(f"[{self.uav_id}] 解锁并切换到OFFBOARD模式...")

        # 发送50个位置设定点，确保PX4有足够的流式数据
        # PX4要求在切换到OFFBOARD模式前，必须至少接收到一个设定点
        for i in range(50):
            self.publish_position(0, 0, 0)
            self.rate.sleep()

        # 解锁无人机
        try:
            self.arming_client(True)
            rospy.loginfo(f"[{self.uav_id}] 解锁成功")
        except rospy.ServiceException as e:
            rospy.logerr(f"[{self.uav_id}] 解锁失败: {e}")
            return False

        # 切换到OFFBOARD模式
        try:
            self.set_mode_client(0, 'OFFBOARD')
            rospy.loginfo(f"[{self.uav_id}] OFFBOARD模式切换成功")
        except rospy.ServiceException as e:
            rospy.logerr(f"[{self.uav_id}] 模式切换失败: {e}")
            return False

        return True

    def publish_position(self, x, y, z):
        """发布位置设定点
        
        Args:
            x: 目标X坐标（米）
            y: 目标Y坐标（米）
            z: 目标Z坐标（米，高度）
        """
        pose = PoseStamped()
        pose.header = Header()
        pose.header.stamp = rospy.Time.now()
        pose.header.frame_id = 'map'
        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.position.z = z
        # 设置四元数表示的姿态（水平朝向）
        pose.pose.orientation.x = 0
        pose.pose.orientation.y = 0
        pose.pose.orientation.z = 0
        pose.pose.orientation.w = 1
        self.setpoint_pub.publish(pose)

    def takeoff(self):
        """执行起飞操作
        
        流程：
        1. 等待MAVROS连接
        2. 解锁并切换到OFFBOARD模式
        3. 逐步增加高度直到目标高度
        
        Returns:
            bool: 成功返回True，失败返回False
        """
        rospy.loginfo(f"[{self.uav_id}] 开始起飞，目标高度: {self.target_altitude}m")

        # 等待MAVROS连接
        if not self.wait_for_connection():
            return False

        # 解锁并切换到OFFBOARD模式
        if not self.arm_and_offboard():
            return False

        # 获取起始高度
        start_altitude = 0
        if self.current_pose:
            start_altitude = self.current_pose.pose.position.z

        rospy.loginfo(f"[{self.uav_id}] 起始高度: {start_altitude}m，开始爬升...")
        
        # 逐步增加高度直到目标高度
        while not rospy.is_shutdown():
            if self.current_pose:
                current_alt = self.current_pose.pose.position.z

                if current_alt < self.target_altitude:
                    # 计算新的目标高度，使用较大的步长加快起飞速度
                    # 原来的0.05米太慢，改为0.1米
                    new_alt = min(current_alt + 0.1, self.target_altitude)
                    self.publish_position(0, 0, new_alt)
                    
                    # 每10次循环输出一次进度
                    if int(current_alt * 10) % 5 == 0:
                        rospy.loginfo_throttle(1, f"[{self.uav_id}] 当前高度: {current_alt:.2f}m -> {new_alt:.2f}m")
                else:
                    rospy.loginfo(f"[{self.uav_id}] 到达目标高度 {self.target_altitude}m")
                    break

            self.rate.sleep()

        return True

    def hover(self, duration=10):
        """悬停指定时间
        
        Args:
            duration: 悬停时长（秒）
        """
        rospy.loginfo(f"[{self.uav_id}] 悬停 {duration} 秒")

        if not self.current_pose:
            rospy.logerr(f"[{self.uav_id}] 无法获取当前位置")
            return

        # 获取当前位置作为悬停目标
        target_x = self.current_pose.pose.position.x
        target_y = self.current_pose.pose.position.y
        target_z = self.current_pose.pose.position.z
        
        rospy.loginfo(f"[{self.uav_id}] 悬停位置: ({target_x:.2f}, {target_y:.2f}, {target_z:.2f})")
        
        start_time = rospy.Time.now()
        while not rospy.is_shutdown():
            # 持续发布当前位置以保持悬停
            self.publish_position(target_x, target_y, target_z)

            # 检查是否达到悬停时间
            if (rospy.Time.now() - start_time).to_sec() >= duration:
                rospy.loginfo(f"[{self.uav_id}] 悬停结束")
                break

            self.rate.sleep()

    def land(self):
        """执行降落操作
        
        流程：
        1. 逐步降低高度到0.3米
        2. 锁定无人机
        """
        rospy.loginfo(f"[{self.uav_id}] 降落...")

        while not rospy.is_shutdown():
            if self.current_pose:
                current_alt = self.current_pose.pose.position.z

                if current_alt > 0.3:
                    # 逐步降低高度，使用较快的降落速度
                    new_alt = max(current_alt - 0.1, 0.0)
                    self.publish_position(0, 0, new_alt)
                    rospy.loginfo_throttle(1, f"[{self.uav_id}] 降落中... 当前高度: {current_alt:.2f}m")
                else:
                    rospy.loginfo(f"[{self.uav_id}] 降落完成")
                    break

            self.rate.sleep()

        # 锁定无人机
        try:
            self.arming_client(False)
            rospy.loginfo(f"[{self.uav_id}] 锁定成功")
        except rospy.ServiceException as e:
            rospy.logerr(f"[{self.uav_id}] 锁定失败: {e}")


def main():
    import sys
    
    # 解析命令行参数
    uav_id = 'mavros'  # 默认值
    target_altitude = 3.0
    
    for arg in sys.argv:
        if arg.startswith('_uav_id:='):
            uav_id = arg.split(':=')[1]
        elif arg.startswith('uav_id:='):
            uav_id = arg.split(':=')[1]
        elif arg.startswith('_target_altitude:='):
            target_altitude = float(arg.split(':=')[1])
    
    print(f"使用 uav_id={uav_id}, target_altitude={target_altitude}")
    
    controller = SingleUAVController(uav_id)

    if controller.takeoff():
        rospy.loginfo(f"[{uav_id}] 起飞成功，开始悬停...")
        controller.hover(duration=5)
        rospy.loginfo(f"[{uav_id}] 开始降落...")
        controller.land()

    rospy.loginfo("起飞测试完成")


if __name__ == '__main__':
    main()