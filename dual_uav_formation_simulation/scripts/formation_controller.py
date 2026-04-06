#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
双机编队控制器

功能：
1. 订阅主机和从机的位置、姿态
2. 计算编队误差
3. 使用PID控制器计算从机速度指令
4. 发布从机位置设定点

使用方法：
    roslaunch dual_uav_formation_simulation formation_control.launch
"""

import rospy
import math
from geometry_msgs.msg import PoseStamped, TwistStamped, Vector3
from nav_msgs.msg import Odometry
from mavros_msgs.msg import State
from std_msgs.msg import Float64, String
from tf.transformations import euler_from_quaternion

class PIDController:
    """PID控制器"""
    
    def __init__(self, kp, ki, kd, max_output=5.0):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.max_output = max_output
        self.integral = 0.0
        self.last_error = 0.0
        self.last_time = rospy.get_time()
    
    def compute(self, error):
        """计算PID输出"""
        current_time = rospy.get_time()
        dt = current_time - self.last_time
        
        if dt <= 0:
            return 0.0
        
        # 比例项
        p_term = self.kp * error
        
        # 积分项（带抗饱和）
        self.integral += error * dt
        i_term = self.ki * self.integral
        
        # 微分项
        derivative = (error - self.last_error) / dt if dt > 0 else 0
        d_term = self.kd * derivative
        
        # 计算输出
        output = p_term + i_term + d_term
        
        # 限制输出范围
        output = max(-self.max_output, min(self.max_output, output))
        
        # 更新状态
        self.last_error = error
        self.last_time = current_time
        
        return output
    
    def reset(self):
        """重置PID状态"""
        self.integral = 0.0
        self.last_error = 0.0
        self.last_time = rospy.get_time()


class FormationController:
    """编队控制器"""
    
    def __init__(self):
        # 初始化节点
        rospy.init_node('formation_controller', anonymous=True)
        
        # 获取参数
        self.master_ns = rospy.get_param('~master_ns', '/uav1')
        self.slave_ns = rospy.get_param('~slave_ns', '/uav2')
        
        # 编队偏移
        self.offset_x = rospy.get_param('formation/offset_x', -5.0)
        self.offset_y = rospy.get_param('formation/offset_y', 5.0)
        self.offset_z = rospy.get_param('formation/offset_z', 0.0)
        
        # PID参数
        kp_xy = rospy.get_param('pid/kp_xy', 1.0)
        ki_xy = rospy.get_param('pid/ki_xy', 0.1)
        kd_xy = rospy.get_param('pid/kd_xy', 0.5)
        kp_z = rospy.get_param('pid/kp_z', 1.0)
        ki_z = rospy.get_param('pid/ki_z', 0.1)
        kd_z = rospy.get_param('pid/kd_z', 0.5)
        
        # 创建PID控制器
        self.pid_x = PIDController(kp_xy, ki_xy, kd_xy)
        self.pid_y = PIDController(kp_xy, ki_xy, kd_xy)
        self.pid_z = PIDController(kp_z, ki_z, kd_z)
        
        # 状态变量
        self.master_pos = None
        self.master_yaw = 0.0
        self.slave_pos = None
        self.master_connected = False
        self.slave_connected = False
        
        # 订阅主机位置
        rospy.Subscriber(
            self.master_ns + '/mavros/local_position/pose',
            PoseStamped,
            self.master_pose_cb
        )
        
        # 订阅从机位置
        rospy.Subscriber(
            self.slave_ns + '/mavros/local_position/pose',
            PoseStamped,
            self.slave_pose_cb
        )
        
        # 发布从机位置设定点
        self.slave_setpoint_pub = rospy.Publisher(
            self.slave_ns + '/mavros/setpoint_position/local',
            PoseStamped,
            queue_size=10
        )
        
        # 发布编队误差
        self.error_pub = rospy.Publisher('/formation/error', Vector3, queue_size=10)
        self.status_pub = rospy.Publisher('/formation/status', String, queue_size=10)
        
        rospy.loginfo("编队控制器已启动")
        rospy.loginfo("编队偏移: x=%.1f, y=%.1f, z=%.1f", self.offset_x, self.offset_y, self.offset_z)
    
    def master_pose_cb(self, msg):
        """主机位置回调"""
        self.master_pos = msg.pose.position
        orientation = msg.pose.orientation
        _, _, self.master_yaw = euler_from_quaternion([
            orientation.x, orientation.y, orientation.z, orientation.w
        ])
        self.master_connected = True
    
    def slave_pose_cb(self, msg):
        """从机位置回调"""
        self.slave_pos = msg.pose.position
        self.slave_connected = True
    
    def calculate_target_position(self):
        """计算从机目标位置"""
        if self.master_pos is None:
            return None
        
        # 根据主机航向旋转偏移量
        rotated_x = self.offset_x * math.cos(self.master_yaw) - self.offset_y * math.sin(self.master_yaw)
        rotated_y = self.offset_x * math.sin(self.master_yaw) + self.offset_y * math.cos(self.master_yaw)
        
        # 计算目标位置
        target_x = self.master_pos.x + rotated_x
        target_y = self.master_pos.y + rotated_y
        target_z = self.master_pos.z + self.offset_z
        
        return (target_x, target_y, target_z)
    
    def run(self):
        """运行控制器"""
        rate = rospy.Rate(20)  # 20Hz
        
        while not rospy.is_shutdown():
            if not self.master_connected or not self.slave_connected:
                rospy.loginfo_throttle(5, "等待无人机连接...")
                rate.sleep()
                continue
            
            # 计算目标位置
            target = self.calculate_target_position()
            if target is None:
                rate.sleep()
                continue
            
            target_x, target_y, target_z = target
            
            # 计算误差
            error_x = target_x - self.slave_pos.x
            error_y = target_y - self.slave_pos.y
            error_z = target_z - self.slave_pos.z
            
            # PID控制计算速度指令
            vx = self.pid_x.compute(error_x)
            vy = self.pid_y.compute(error_y)
            vz = self.pid_z.compute(error_z)
            
            # 使用PID输出调整设定点位置
            # 将速度指令转换为位置偏移（dt = 1/20 = 0.05s）
            dt = 0.05
            setpoint_x = self.slave_pos.x + vx * dt
            setpoint_y = self.slave_pos.y + vy * dt
            setpoint_z = self.slave_pos.z + vz * dt
            
            # 发布位置设定点（使用PID调整后的位置）
            setpoint = PoseStamped()
            setpoint.header.stamp = rospy.Time.now()
            setpoint.header.frame_id = 'map'
            setpoint.pose.position.x = setpoint_x
            setpoint.pose.position.y = setpoint_y
            setpoint.pose.position.z = setpoint_z
            setpoint.pose.orientation.w = 1.0
            
            self.slave_setpoint_pub.publish(setpoint)
            
            # 发布误差信息
            error_msg = Vector3()
            error_msg.x = error_x
            error_msg.y = error_y
            error_msg.z = error_z
            self.error_pub.publish(error_msg)
            
            # 发布状态信息
            status = "master_connected: %s, slave_connected: %s, error: %.2f, %.2f, %.2f" % (
                self.master_connected, self.slave_connected, error_x, error_y, error_z
            )
            self.status_pub.publish(status)
            
            rate.sleep()


if __name__ == '__main__':
    try:
        controller = FormationController()
        controller.run()
    except rospy.ROSInterruptException:
        pass
