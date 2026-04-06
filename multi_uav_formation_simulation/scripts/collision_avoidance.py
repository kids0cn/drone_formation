#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多机碰撞避免模块

功能：
1. 监控所有无人机之间的距离
2. 检测潜在碰撞风险
3. 执行碰撞避免机动

使用方法：
    roslaunch multi_uav_formation_simulation formation_control.launch
"""

import rospy
import math
from geometry_msgs.msg import PoseStamped, Vector3
from std_msgs.msg import String, Bool

class CollisionAvoidance:
    """碰撞避免模块"""
    
    def __init__(self):
        # 初始化节点
        rospy.init_node('collision_avoidance', anonymous=True)
        
        # 获取参数
        self.num_drones = rospy.get_param('~num_drones', 3)
        self.min_safe_distance = rospy.get_param('safety/min_distance', 3.0)
        self.warning_distance = rospy.get_param('safety/warning_distance', 5.0)
        self.avoidance_distance = rospy.get_param('safety/avoidance_distance', 2.0)
        
        # 状态变量
        self.drone_positions = {}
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
        
        # 发布警告信息
        self.warning_pub = rospy.Publisher('/formation/collision_warning', String, queue_size=10)
        self.safe_pub = rospy.Publisher('/formation/collision_safe', Bool, queue_size=10)
        
        # 发布避碰指令（供编队控制器订阅）
        self.avoidance_pub = rospy.Publisher('/formation/avoidance_command', String, queue_size=10)
        
        rospy.loginfo("碰撞避免模块已启动")
        rospy.loginfo("最小安全距离: %.1f 米", self.min_safe_distance)
        rospy.loginfo("警告距离: %.1f 米", self.warning_distance)
        rospy.loginfo("避碰距离: %.1f 米", self.avoidance_distance)
    
    def drone_pose_cb(self, msg, drone_id):
        """无人机位置回调"""
        self.drone_positions[drone_id] = msg.pose.position
        self.drone_connected[drone_id] = True
    
    def calculate_distance(self, pos1, pos2):
        """计算两点之间的距离"""
        dx = pos1.x - pos2.x
        dy = pos1.y - pos2.y
        dz = pos1.z - pos2.z
        return math.sqrt(dx**2 + dy**2 + dz**2)
    
    def check_collisions(self):
        """检查所有无人机对之间的碰撞风险"""
        warnings = []
        
        drone_ids = list(self.drone_positions.keys())
        
        for i in range(len(drone_ids)):
            for j in range(i + 1, len(drone_ids)):
                id1 = drone_ids[i]
                id2 = drone_ids[j]
                
                pos1 = self.drone_positions[id1]
                pos2 = self.drone_positions[id2]
                
                distance = self.calculate_distance(pos1, pos2)
                
                if distance < self.min_safe_distance:
                    warnings.append({
                        'drone1': id1,
                        'drone2': id2,
                        'distance': distance,
                        'level': 'danger'
                    })
                elif distance < self.warning_distance:
                    warnings.append({
                        'drone1': id1,
                        'drone2': id2,
                        'distance': distance,
                        'level': 'warning'
                    })
        
        return warnings
    
    def run(self):
        """运行碰撞避免检查"""
        rate = rospy.Rate(10)  # 10Hz
        
        while not rospy.is_shutdown():
            # 检查连接状态
            all_connected = all(self.drone_connected.values())
            if not all_connected:
                rospy.loginfo_throttle(5, "等待无人机连接...")
                rate.sleep()
                continue
            
            # 检查碰撞
            warnings = self.check_collisions()
            
            if warnings:
                for w in warnings:
                    if w['level'] == 'danger':
                        msg = "危险！无人机 {} 和 {} 距离过近: {:.2f} 米".format(
                            w['drone1'], w['drone2'], w['distance']
                        )
                        rospy.logwarn(msg)
                        self.warning_pub.publish(msg)
                        self.safe_pub.publish(False)
                        
                        # 发布避碰指令：触发悬停
                        avoidance_cmd = "hover:uav{},uav{}".format(w['drone1'], w['drone2'])
                        self.avoidance_pub.publish(avoidance_cmd)
                        rospy.logwarn("发布避碰指令: %s", avoidance_cmd)
                    else:
                        msg = "警告：无人机 {} 和 {} 距离: {:.2f} 米".format(
                            w['drone1'], w['drone2'], w['distance']
                        )
                        rospy.loginfo(msg)
                        self.warning_pub.publish(msg)
                        self.safe_pub.publish(True)
            else:
                self.safe_pub.publish(True)
            
            rate.sleep()


if __name__ == '__main__':
    try:
        avoidance = CollisionAvoidance()
        avoidance.run()
    except rospy.ROSInterruptException:
        pass
