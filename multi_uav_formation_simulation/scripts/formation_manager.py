#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多机编队管理器

功能：
1. 管理编队队形
2. 计算各无人机目标位置
3. 处理队形切换

使用方法：
    roslaunch multi_uav_formation_simulation formation_control.launch
"""

import rospy
import math
from geometry_msgs.msg import PoseStamped, Vector3
from std_msgs.msg import String
from tf.transformations import euler_from_quaternion
from std_srvs.srv import Empty, EmptyResponse


class FormationManager:
    """编队管理器"""
    
    def __init__(self):
        # 初始化节点
        rospy.init_node('formation_manager', anonymous=True)
        
        # 获取参数
        self.num_drones = rospy.get_param('~num_drones', 3)
        self.formation_type = rospy.get_param('~formation_type', 'v_shape')
        
        # 编队偏移定义
        self.formations = {
            'line': [
                (0, 0, 0),      # 主机
                (-5, 0, 0),     # 从机1
                (-10, 0, 0),    # 从机2
                (-15, 0, 0),    # 从机3
                (-20, 0, 0),    # 从机4
            ],
            'v_shape': [
                (0, 0, 0),      # 主机
                (-5, 5, 0),     # 从机1
                (-5, -5, 0),    # 从机2
                (-10, 10, 0),   # 从机3
                (-10, -10, 0),  # 从机4
            ],
            'diamond': [
                (0, 0, 0),      # 主机
                (-5, 0, 0),     # 从机1
                (0, 5, 0),      # 从机2
                (0, -5, 0),     # 从机3
                (-10, 0, 0),    # 从机4
            ],
            'circle': [
                (0, 0, 0),      # 主机
                (5, 0, 0),      # 从机1
                (0, 5, 0),      # 从机2
                (-5, 0, 0),     # 从机3
                (0, -5, 0),     # 从机4
            ]
        }
        
        # 状态变量
        self.master_pos = None
        self.master_yaw = 0.0
        self.current_offsets = self.get_formation_offsets()
        self.target_offsets = self.get_formation_offsets()
        self.transition_alpha = 1.0  # 队形切换插值参数
        
        # 订阅主机位置
        rospy.Subscriber('/uav1/mavros/local_position/pose', PoseStamped, self.master_pose_cb)
        
        # 发布各无人机目标位置
        self.target_pubs = []
        for i in range(2, self.num_drones + 1):
            pub = rospy.Publisher('/uav{}/formation/target'.format(i), PoseStamped, queue_size=10)
            self.target_pubs.append(pub)
        
        # 发布编队状态
        self.status_pub = rospy.Publisher('/formation/status', String, queue_size=10)
        self.targets_pub = rospy.Publisher('/formation/targets', Vector3, queue_size=10)
        
        # 注册队形切换服务
        rospy.Service('/formation/set_formation', Empty, self.set_formation_cb)
        
        rospy.loginfo("编队管理器已启动")
        rospy.loginfo("队形类型: %s", self.formation_type)
        rospy.loginfo("无人机数量: %d", self.num_drones)
    
    def master_pose_cb(self, msg):
        """主机位置回调"""
        self.master_pos = msg.pose.position
        orientation = msg.pose.orientation
        _, _, self.master_yaw = euler_from_quaternion([
            orientation.x, orientation.y, orientation.z, orientation.w
        ])
    
    def get_formation_offsets(self):
        """获取当前队形偏移"""
        return self.formations.get(self.formation_type, self.formations['v_shape'])[:self.num_drones]
    
    def set_formation_cb(self, req):
        """队形切换服务回调"""
        # 这里简化处理，实际应该接收队形类型参数
        formation_types = ['line', 'v_shape', 'diamond', 'circle']
        current_idx = formation_types.index(self.formation_type)
        next_idx = (current_idx + 1) % len(formation_types)
        self.formation_type = formation_types[next_idx]
        self.target_offsets = self.get_formation_offsets()
        self.transition_alpha = 0.0
        
        rospy.loginfo("切换到队形: %s", self.formation_type)
        return EmptyResponse()
    
    def interpolate_offsets(self, alpha):
        """插值计算当前队形偏移"""
        current_offsets = []
        for i in range(len(self.current_offsets)):
            curr = self.current_offsets[i]
            target = self.target_offsets[i]
            x = curr[0] + (target[0] - curr[0]) * alpha
            y = curr[1] + (target[1] - curr[1]) * alpha
            z = curr[2] + (target[2] - curr[2]) * alpha
            current_offsets.append((x, y, z))
        return current_offsets
    
    def calculate_target_positions(self):
        """计算各无人机目标位置"""
        if self.master_pos is None:
            return None
        
        # 更新队形切换
        if self.transition_alpha < 1.0:
            self.transition_alpha = min(1.0, self.transition_alpha + 0.01)
            self.current_offsets = self.interpolate_offsets(self.transition_alpha)
        
        targets = []
        for i in range(1, self.num_drones):  # 跳过主机
            offset = self.current_offsets[i]
            
            # 根据主机航向旋转偏移量
            rotated_x = offset[0] * math.cos(self.master_yaw) - offset[1] * math.sin(self.master_yaw)
            rotated_y = offset[0] * math.sin(self.master_yaw) + offset[1] * math.cos(self.master_yaw)
            
            # 计算目标位置
            target_x = self.master_pos.x + rotated_x
            target_y = self.master_pos.y + rotated_y
            target_z = self.master_pos.z + offset[2]
            
            targets.append((target_x, target_y, target_z))
        
        return targets
    
    def run(self):
        """运行管理器"""
        rate = rospy.Rate(20)
        
        while not rospy.is_shutdown():
            targets = self.calculate_target_positions()
            
            if targets is not None:
                # 发布各无人机目标位置
                for i, (tx, ty, tz) in enumerate(targets):
                    target = PoseStamped()
                    target.header.stamp = rospy.Time.now()
                    target.header.frame_id = 'map'
                    target.pose.position.x = tx
                    target.pose.position.y = ty
                    target.pose.position.z = tz
                    target.pose.orientation.w = 1.0
                    
                    self.target_pubs[i].publish(target)
                
                # 发布状态
                status = "formation: {}, drones: {}, alpha: {:.2f}".format(
                    self.formation_type, self.num_drones, self.transition_alpha
                )
                self.status_pub.publish(status)
            
            rate.sleep()


if __name__ == '__main__':
    try:
        manager = FormationManager()
        manager.run()
    except rospy.ROSInterruptException:
        pass
