#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多机编队测试脚本

功能：
1. 自动解锁所有无人机
2. 切换到OFFBOARD模式
3. 启动编队控制
4. 监控编队状态

使用方法：
    rosrun multi_uav_formation_simulation test_multi_formation.py
"""

import rospy
import math
from geometry_msgs.msg import PoseStamped, Vector3
from mavros_msgs.srv import CommandBool, SetMode, CommandBoolRequest, SetModeRequest
from mavros_msgs.msg import State
from std_msgs.msg import String

# 全局变量
drone_states = {}
formation_errors = {}


def drone_state_cb(msg, drone_id):
    """无人机状态回调"""
    drone_states[drone_id] = msg


def error_cb(msg):
    """误差回调"""
    formation_errors['avg'] = msg


def wait_for_service(service_name, timeout=30):
    """等待服务可用"""
    rospy.loginfo("等待服务: %s", service_name)
    try:
        rospy.wait_for_service(service_name, timeout=timeout)
        return True
    except rospy.ROSException:
        rospy.logerr("服务超时: %s", service_name)
        return False


def arm_drone(arming_client, drone_id):
    """解锁无人机"""
    rospy.loginfo("解锁 uav%d...", drone_id)
    arm_cmd = CommandBoolRequest()
    arm_cmd.value = True
    result = arming_client(arm_cmd)
    if result.success:
        rospy.loginfo("uav%d 解锁成功", drone_id)
    else:
        rospy.logwarn("uav%d 解锁失败", drone_id)
    return result.success


def set_offboard_mode(set_mode_client, drone_id):
    """切换到OFFBOARD模式"""
    rospy.loginfo("切换 uav%d 到OFFBOARD模式...", drone_id)
    offb_set_mode = SetModeRequest()
    offb_set_mode.custom_mode = 'OFFBOARD'
    result = set_mode_client(offb_set_mode)
    if result.mode_sent:
        rospy.loginfo("uav%d 模式切换成功", drone_id)
    else:
        rospy.logwarn("uav%d 模式切换失败", drone_id)
    return result.mode_sent


def send_setpoints(pubs, count=100):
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
        for pub in pubs:
            pub.publish(pose)
        rate.sleep()


def test_multi_formation(num_drones=3):
    """测试多机编队"""
    rospy.init_node('multi_formation_test', anonymous=True)
    
    # 订阅所有无人机状态
    for i in range(1, num_drones + 1):
        rospy.Subscriber('/uav{}/mavros/state'.format(i), State, drone_state_cb, i)
    
    rospy.Subscriber('/formation/errors', Vector3, error_cb)
    
    # 发布设定点
    setpoint_pubs = []
    for i in range(1, num_drones + 1):
        pub = rospy.Publisher('/uav{}/mavros/setpoint_position/local'.format(i), PoseStamped, queue_size=10)
        setpoint_pubs.append(pub)
    
    # 等待连接
    rospy.loginfo("等待所有无人机连接...")
    rate = rospy.Rate(10)
    timeout = rospy.get_time() + 60
    
    while len(drone_states) < num_drones and rospy.get_time() < timeout:
        rospy.loginfo_throttle(5, "已连接: %d/%d", len(drone_states), num_drones)
        rate.sleep()
    
    if len(drone_states) < num_drones:
        rospy.logerr("连接超时")
        return
    
    rospy.loginfo("所有无人机已连接")
    
    # 等待服务
    for i in range(1, num_drones + 1):
        if not wait_for_service('/uav{}/mavros/cmd/arming'.format(i)):
            return
        if not wait_for_service('/uav{}/mavros/set_mode'.format(i)):
            return
    
    # 创建服务客户端
    arming_clients = []
    set_mode_clients = []
    for i in range(1, num_drones + 1):
        arming = rospy.ServiceProxy('/uav{}/mavros/cmd/arming'.format(i), CommandBool)
        set_mode = rospy.ServiceProxy('/uav{}/mavros/set_mode'.format(i), SetMode)
        arming_clients.append(arming)
        set_mode_clients.append(set_mode)
    
    # 发送设定点激活OFFBOARD
    rospy.loginfo("发送设定点...")
    send_setpoints(setpoint_pubs, 50)
    
    # 切换OFFBOARD模式
    for i in range(num_drones):
        set_offboard_mode(set_mode_clients[i], i + 1)
    
    # 等待模式切换
    rospy.sleep(2)
    
    # 解锁所有无人机
    for i in range(num_drones):
        arm_drone(arming_clients[i], i + 1)
    
    # 等待起飞
    rospy.loginfo("等待起飞到目标高度...")
    send_setpoints(setpoint_pubs, 200)
    
    # 监控编队状态
    rospy.loginfo("开始监控编队状态...")
    start_time = rospy.get_time()
    
    while rospy.get_time() - start_time < 60:  # 监控60秒
        if rospy.is_shutdown():
            break
        
        if 'avg' in formation_errors:
            err = formation_errors['avg']
            error_mag = math.sqrt(err.x**2 + err.y**2 + err.z**2)
            rospy.loginfo_throttle(2, "平均编队误差: x=%.2f, y=%.2f, z=%.2f, 总=%.2f",
                                  err.x, err.y, err.z, error_mag)
        
        # 发送设定点保持OFFBOARD模式
        send_setpoints(setpoint_pubs, 10)
        rate.sleep()
    
    # 降落
    rospy.loginfo("开始降落...")
    land_pose = PoseStamped()
    land_pose.pose.position.z = 0.5
    land_pose.pose.orientation.w = 1.0
    
    for i in range(100):
        if rospy.is_shutdown():
            return
        for pub in setpoint_pubs:
            pub.publish(land_pose)
        rate.sleep()
    
    # 切换到AUTO.LAND
    for i in range(num_drones):
        land = SetModeRequest()
        land.custom_mode = 'AUTO.LAND'
        set_mode_clients[i](land)
    
    rospy.loginfo("多机编队测试完成！")


if __name__ == '__main__':
    try:
        num_drones = rospy.get_param('~num_drones', 3)
        test_multi_formation(num_drones)
    except rospy.ROSInterruptException:
        pass
