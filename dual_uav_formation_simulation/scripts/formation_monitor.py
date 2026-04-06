#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
双机编队状态监控器

功能：
1. 监控编队误差
2. 发布编队状态话题
3. 显示实时信息

使用方法：
    roslaunch dual_uav_formation_simulation formation_control.launch
"""

import rospy
from std_msgs.msg import Float64, String, Bool
from geometry_msgs.msg import Vector3, PoseStamped
from mavros_msgs.msg import State

class FormationMonitor:
    """编队状态监控器"""
    
    def __init__(self):
        # 初始化节点
        rospy.init_node('formation_monitor', anonymous=True)
        
        # 状态变量
        self.error_x = 0.0
        self.error_y = 0.0
        self.error_z = 0.0
        self.master_armed = False
        self.slave_armed = False
        self.master_mode = ""
        self.slave_mode = ""
        
        # 订阅编队误差
        rospy.Subscriber('/formation/error', Vector3, self.error_cb)
        
        # 订阅主机状态
        rospy.Subscriber('/uav1/mavros/state', State, self.master_state_cb)
        
        # 订阅从机状态
        rospy.Subscriber('/uav2/mavros/state', State, self.slave_state_cb)
        
        # 发布监控信息
        self.info_pub = rospy.Publisher('/formation/monitor_info', String, queue_size=10)
        self.warning_pub = rospy.Publisher('/formation/warning', String, queue_size=10)
        
        rospy.loginfo("编队监控器已启动")
    
    def error_cb(self, msg):
        """误差回调"""
        self.error_x = msg.x
        self.error_y = msg.y
        self.error_z = msg.z
    
    def master_state_cb(self, msg):
        """主机状态回调"""
        self.master_armed = msg.armed
        self.master_mode = msg.mode
    
    def slave_state_cb(self, msg):
        """从机状态回调"""
        self.slave_armed = msg.armed
        self.slave_mode = msg.mode
    
    def run(self):
        """运行监控器"""
        rate = rospy.Rate(1)  # 1Hz
        
        while not rospy.is_shutdown():
            # 计算总误差
            total_error = (self.error_x**2 + self.error_y**2 + self.error_z**2) ** 0.5
            
            # 生成监控信息
            info = "=== 编队状态 ===\n"
            info += "误差: x=%.2f, y=%.2f, z=%.2f, 总=%.2f\n" % (
                self.error_x, self.error_y, self.error_z, total_error
            )
            info += "主机: armed=%s, mode=%s\n" % (self.master_armed, self.master_mode)
            info += "从机: armed=%s, mode=%s" % (self.slave_armed, self.slave_mode)
            
            self.info_pub.publish(info)
            rospy.loginfo_throttle(5, info)
            
            # 检查警告条件
            if total_error > 10.0:
                warning = "警告：编队误差过大！总误差=%.2f米" % total_error
                self.warning_pub.publish(warning)
                rospy.logwarn(warning)
            
            rate.sleep()


if __name__ == '__main__':
    try:
        monitor = FormationMonitor()
        monitor.run()
    except rospy.ROSInterruptException:
        pass
