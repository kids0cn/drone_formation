#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
双机编队测试脚本

功能：
1. 自动解锁两架无人机
2. 切换到OFFBOARD模式
3. 启动编队控制
4. 监控编队状态

使用方法：
    rosrun dual_uav_formation_simulation test_formation.py
"""

import rospy
import math
from geometry_msgs.msg import PoseStamped, Vector3
from mavros_msgs.srv import CommandBool, SetMode, CommandBoolRequest, SetModeRequest
from mavros_msgs.msg import State
from std_msgs.msg import String

# 全局变量
master_state = State()
slave_state = State()
formation_error = Vector3()


def master_state_cb(msg):
    global master_state
    master_state = msg


def slave_state_cb(msg):
    global slave_state
    slave_state = msg


def error_cb(msg):
    global formation_error
    formation_error = msg


def wait_for_service(service_name, timeout=30):
    """等待服务可用"""
    rospy.loginfo("等待服务: %s", service_name)
    try:
        rospy.wait_for_service(service_name, timeout=timeout)
        return True
    except rospy.ROSException:
        rospy.logerr("服务超时: %s", service_name)
        return False


def arm_drone(arming_client, drone_name):
    """解锁无人机"""
    rospy.loginfo("解锁 %s...", drone_name)
    arm_cmd = CommandBoolRequest()
    arm_cmd.value = True
    result = arming_client(arm_cmd)
    if result.success:
        rospy.loginfo("%s 解锁成功", drone_name)
    else:
        rospy.logwarn("%s 解锁失败", drone_name)
    return result.success


def set_offboard_mode(set_mode_client, drone_name):
    """切换到OFFBOARD模式"""
    rospy.loginfo("切换 %s 到OFFBOARD模式...", drone_name)
    offb_set_mode = SetModeRequest()
    offb_set_mode.custom_mode = 'OFFBOARD'
    result = set_mode_client(offb_set_mode)
    if result.mode_sent:
        rospy.loginfo("%s 模式切换成功", drone_name)
    else:
        rospy.logwarn("%s 模式切换失败", drone_name)
    return result.mode_sent


def send_setpoints(pub, count=100):
    """发送位置设定点"""
    pose = PoseStamped()
    pose.pose.position.x = 0
    pose.pose.position.y = 0
    pose.pose.position.z = 3.0
    pose.pose.orientation.w = 1.0
    
    rate = rospy.Rate(20)
    for i in range(count):
        if rospy.is_shutdown():
            return
        pub.publish(pose)
        rate.sleep()


def test_formation():
    """测试编队飞行"""
    rospy.init_node('formation_test', anonymous=True)
    
    # 订阅状态
    rospy.Subscriber('/uav1/mavros/state', State, master_state_cb)
    rospy.Subscriber('/uav2/mavros/state', State, slave_state_cb)
    rospy.Subscriber('/formation/error', Vector3, error_cb)
    
    # 发布设定点
    master_setpoint_pub = rospy.Publisher('/uav1/mavros/setpoint_position/local', PoseStamped, queue_size=10)
    slave_setpoint_pub = rospy.Publisher('/uav2/mavros/setpoint_position/local', PoseStamped, queue_size=10)
    
    # 等待连接
    rospy.loginfo("等待无人机连接...")
    rate = rospy.Rate(10)
    timeout = rospy.get_time() + 60
    
    while (not master_state.connected or not slave_state.connected) and rospy.get_time() < timeout:
        rospy.loginfo_throttle(5, "等待连接: master=%s, slave=%s", 
                              master_state.connected, slave_state.connected)
        rate.sleep()
    
    if not master_state.connected or not slave_state.connected:
        rospy.logerr("连接超时")
        return
    
    rospy.loginfo("无人机已连接")
    
    # 等待服务
    if not wait_for_service('/uav1/mavros/cmd/arming'):
        return
    if not wait_for_service('/uav1/mavros/set_mode'):
        return
    if not wait_for_service('/uav2/mavros/cmd/arming'):
        return
    if not wait_for_service('/uav2/mavros/set_mode'):
        return
    
    # 创建服务客户端
    master_arming = rospy.ServiceProxy('/uav1/mavros/cmd/arming', CommandBool)
    master_set_mode = rospy.ServiceProxy('/uav1/mavros/set_mode', SetMode)
    slave_arming = rospy.ServiceProxy('/uav2/mavros/cmd/arming', CommandBool)
    slave_set_mode = rospy.ServiceProxy('/uav2/mavros/set_mode', SetMode)
    
    # 发送设定点激活OFFBOARD
    rospy.loginfo("发送设定点...")
    send_setpoints(master_setpoint_pub, 50)
    send_setpoints(slave_setpoint_pub, 50)
    
    # 切换OFFBOARD模式
    set_offboard_mode(master_set_mode, "uav1")
    set_offboard_mode(slave_set_mode, "uav2")
    
    # 等待模式切换
    rospy.sleep(2)
    
    # 解锁
    arm_drone(master_arming, "uav1")
    arm_drone(slave_arming, "uav2")
    
    # 等待起飞
    rospy.loginfo("等待起飞到目标高度...")
    send_setpoints(master_setpoint_pub, 200)
    send_setpoints(slave_setpoint_pub, 200)
    
    # 监控编队状态
    rospy.loginfo("开始监控编队状态...")
    start_time = rospy.get_time()
    
    while rospy.get_time() - start_time < 60:  # 监控60秒
        if rospy.is_shutdown():
            break
        
        error_mag = math.sqrt(formation_error.x**2 + formation_error.y**2 + formation_error.z**2)
        
        rospy.loginfo_throttle(2, "编队误差: x=%.2f, y=%.2f, z=%.2f, 总=%.2f",
                              formation_error.x, formation_error.y, formation_error.z, error_mag)
        
        # 发送设定点保持OFFBOARD模式
        send_setpoints(master_setpoint_pub, 10)
        send_setpoints(slave_setpoint_pub, 10)
        
        rate.sleep()
    
    # 降落
    rospy.loginfo("开始降落...")
    land_pose = PoseStamped()
    land_pose.pose.position.z = 0.5
    land_pose.pose.orientation.w = 1.0
    
    for i in range(100):
        if rospy.is_shutdown():
            return
        master_setpoint_pub.publish(land_pose)
        slave_setpoint_pub.publish(land_pose)
        rate.sleep()
    
    # 切换到AUTO.LAND
    master_land = SetModeRequest()
    master_land.custom_mode = 'AUTO.LAND'
    master_set_mode(master_land)
    
    slave_land = SetModeRequest()
    slave_land.custom_mode = 'AUTO.LAND'
    slave_set_mode(slave_land)
    
    rospy.loginfo("测试完成！")


if __name__ == '__main__':
    try:
        test_formation()
    except rospy.ROSInterruptException:
        pass
