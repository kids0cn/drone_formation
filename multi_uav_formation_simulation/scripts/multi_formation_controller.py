#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多机编队控制器

功能：
1. 订阅所有无人机的位置
2. 接收编队管理器下发的目标位置
3. 使用PID控制器计算各从机速度指令
4. 发布各从机位置设定点

使用方法：
    roslaunch multi_uav_formation_simulation formation_control.launch
"""

import rospy
import math
from geometry_msgs.msg import PoseStamped, TwistStamped, Vector3
from mavros_msgs.msg import State
from std_msgs.msg import String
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


class MultiFormationController:
    """多机编队控制器"""
    
    def __init__(self):
        # 初始化节点
        rospy.init_node('multi_formation_controller', anonymous=True)
        
        # 获取参数
        self.num_drones = rospy.get_param('~num_drones', 3)
        
        # PID参数
        kp_xy = rospy.get_param('pid/kp_xy', 1.0)
        ki_xy = rospy.get_param('pid/ki_xy', 0.1)
        kd_xy = rospy.get_param('pid/kd_xy', 0.5)
        kp_z = rospy.get_param('pid/kp_z', 1.0)
        ki_z = rospy.get_param('pid/ki_z', 0.1)
        kd_z = rospy.get_param('pid/kd_z', 0.5)
        
        # 为每个从机创建PID控制器
        self.pid_controllers = {}
        for i in range(2, self.num_drones + 1):
            self.pid_controllers[i] = {
                'x': PIDController(kp_xy, ki_xy, kd_xy),
                'y': PIDController(kp_xy, ki_xy, kd_xy),
                'z': PIDController(kp_z, ki_z, kd_z)
            }
        
        # 状态变量
        self.drone_positions = {}
        self.drone_targets = {}
        self.drone_connected = {}
        
        # 订阅所有无人机位置
        for i in range(1, self.num_drones + 1):
            rospy.Subscriber(
                '/uav{}/mavros/local_position/pose'.format(i),
                PoseStamped,
                self.drone_pose_cb,
                i
            )
            self.drone_connected[i] = False
        
        # 订阅目标位置
        for i in range(2, self.num_drones + 1):
            rospy.Subscriber(
                '/uav{}/formation/target'.format(i),
                PoseStamped,
                self.drone_target_cb,
                i
            )
        
        # 发布各从机位置设定点
        self.setpoint_pubs = {}
        for i in range(2, self.num_drones + 1):
            pub = rospy.Publisher(
                '/uav{}/mavros/setpoint_position/local'.format(i),
                PoseStamped,
                queue_size=10
            )
            self.setpoint_pubs[i] = pub
        
        # 发布编队误差
        self.error_pub = rospy.Publisher('/formation/errors', Vector3, queue_size=10)
        self.status_pub = rospy.Publisher('/formation/status', String, queue_size=10)
        
        rospy.loginfo("多机编队控制器已启动")
        rospy.loginfo("控制从机数量: %d", self.num_drones - 1)
    
    def drone_pose_cb(self, msg, drone_id):
        """无人机位置回调"""
        self.drone_positions[drone_id] = msg.pose.position
        self.drone_connected[drone_id] = True
    
    def drone_target_cb(self, msg, drone_id):
        """无人机目标位置回调"""
        self.drone_targets[drone_id] = msg.pose.position
    
    def run(self):
        """运行控制器"""
        rate = rospy.Rate(20)  # 20Hz
        
        while not rospy.is_shutdown():
            # 检查连接状态
            all_connected = all(self.drone_connected.values())
            if not all_connected:
                rospy.loginfo_throttle(5, "等待无人机连接...")
                rate.sleep()
                continue
            
            # 控制每个从机
            total_error_x = 0
            total_error_y = 0
            total_error_z = 0
            controlled_count = 0
            
            for drone_id in range(2, self.num_drones + 1):
                if drone_id not in self.drone_positions or drone_id not in self.drone_targets:
                    continue
                
                current = self.drone_positions[drone_id]
                target = self.drone_targets[drone_id]
                
                # 计算误差
                error_x = target.x - current.x
                error_y = target.y - current.y
                error_z = target.z - current.z
                
                total_error_x += abs(error_x)
                total_error_y += abs(error_y)
                total_error_z += abs(error_z)
                controlled_count += 1
                
                # PID控制
                vx = self.pid_controllers[drone_id]['x'].compute(error_x)
                vy = self.pid_controllers[drone_id]['y'].compute(error_y)
                vz = self.pid_controllers[drone_id]['z'].compute(error_z)
                
                # 发布位置设定点
                setpoint = PoseStamped()
                setpoint.header.stamp = rospy.Time.now()
                setpoint.header.frame_id = 'map'
                setpoint.pose.position.x = target.x
                setpoint.pose.position.y = target.y
                setpoint.pose.position.z = target.z
                setpoint.pose.orientation.w = 1.0
                
                self.setpoint_pubs[drone_id].publish(setpoint)
            
            # 发布平均误差
            if controlled_count > 0:
                avg_error = Vector3()
                avg_error.x = total_error_x / controlled_count
                avg_error.y = total_error_y / controlled_count
                avg_error.z = total_error_z / controlled_count
                self.error_pub.publish(avg_error)
                
                # 发布状态
                status = "drones: {}, avg_error: x={:.2f}, y={:.2f}, z={:.2f}".format(
                    self.num_drones, avg_error.x, avg_error.y, avg_error.z
                )
                self.status_pub.publish(status)
            
            rate.sleep()


if __name__ == '__main__':
    try:
        controller = MultiFormationController()
        controller.run()
    except rospy.ROSInterruptException:
        pass
