#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
画圆飞行脚本

功能：
1. 起飞到指定高度
2. 按圆周轨迹飞行
3. 悬停后降落

使用方法：
    rosrun single_uav_simulation circle_flight.py _circle_radius:=5.0 _flight_altitude:=5.0
"""

import rospy
import math
from geometry_msgs.msg import PoseStamped, TwistStamped
from mavros_msgs.srv import CommandBool, SetMode, CommandBoolRequest, SetModeRequest
from mavros_msgs.msg import State

# 全局变量
current_state = State()
current_pos = PoseStamped()


def state_cb(msg):
    """状态回调函数"""
    global current_state
    current_state = msg


def local_pos_cb(msg):
    """位置回调函数"""
    global current_pos
    current_pos = msg


def circle_flight(circle_radius=5.0, flight_altitude=5.0, angular_speed=0.3, circle_center_x=0.0, circle_center_y=0.0):
    """执行画圆飞行"""
    rospy.init_node('single_uav_circle_flight', anonymous=True)

    # 订阅状态和位置话题
    state_sub = rospy.Subscriber('mavros/state', State, callback=state_cb)
    local_pos_sub = rospy.Subscriber('mavros/local_position/pose', PoseStamped, callback=local_pos_cb)

    # 发布位置设定点
    local_pos_pub = rospy.Publisher('mavros/setpoint_position/local', PoseStamped, queue_size=10)

    # 等待MAVROS连接
    rospy.loginfo("等待MAVROS连接...")
    rate = rospy.Rate(20)
    connect_count = 0
    while not current_state.connected:
        connect_count += 1
        if connect_count % 100 == 0:
            rospy.loginfo("等待连接...")
        rate.sleep()
        if rospy.is_shutdown():
            return
    rospy.loginfo("MAVROS已连接")

    # 等待服务
    rospy.loginfo("等待服务...")
    rospy.wait_for_service('mavros/cmd/arming')
    rospy.wait_for_service('mavros/set_mode')

    # 创建服务客户端
    arming_client = rospy.ServiceProxy('mavros/cmd/arming', CommandBool)
    set_mode_client = rospy.ServiceProxy('mavros/set_mode', SetMode)

    # 起飞到目标高度
    rospy.loginfo("起飞到 %.1f 米..." % flight_altitude)
    pose = PoseStamped()
    pose.pose.position.x = 0
    pose.pose.position.y = 0
    pose.pose.position.z = flight_altitude
    pose.pose.orientation.w = 1.0

    # 发送设定点激活OFFBOARD
    for i in range(100):
        if rospy.is_shutdown():
            return
        local_pos_pub.publish(pose)
        rate.sleep()

    # 设置OFFBOARD模式
    rospy.loginfo("切换到OFFBOARD模式...")
    offb_set_mode = SetModeRequest()
    offb_set_mode.custom_mode = 'OFFBOARD'
    set_mode_resp = set_mode_client(offb_set_mode)
    if not set_mode_resp.mode_sent:
        rospy.logerr("切换到OFFBOARD模式失败")
        return

    # 解锁
    rospy.loginfo("解锁无人机...")
    arm_cmd = CommandBoolRequest()
    arm_cmd.value = True
    arm_resp = arming_client(arm_cmd)
    if not arm_resp.success:
        rospy.logerr("解锁无人机失败")
        return

    # 等待起飞到目标高度
    rospy.loginfo("等待起飞...")
    last_time = rospy.get_time()
    while rospy.get_time() - last_time < 15:
        local_pos_pub.publish(pose)
        rate.sleep()
        if rospy.is_shutdown():
            return

    # 画圆飞行
    rospy.loginfo("开始画圆飞行，半径: %.1f 米" % circle_radius)
    duration = 2 * math.pi / angular_speed  # 一圈的时间
    start_time = rospy.get_time()
    
    while rospy.get_time() - start_time < duration:
        if rospy.is_shutdown():
            return
            
        elapsed = rospy.get_time() - start_time
        angle = angular_speed * elapsed
        
        # 计算圆上的点
        target_x = circle_center_x + circle_radius * math.cos(angle)
        target_y = circle_center_y + circle_radius * math.sin(angle)
        target_z = flight_altitude
        
        pose.pose.position.x = target_x
        pose.pose.position.y = target_y
        pose.pose.position.z = target_z
        
        local_pos_pub.publish(pose)
        rate.sleep()

    rospy.loginfo("画圆飞行完成，悬停中...")
    
    # 回到圆心悬停
    pose.pose.position.x = circle_center_x
    pose.pose.position.y = circle_center_y
    pose.pose.position.z = flight_altitude
    
    for i in range(100):
        if rospy.is_shutdown():
            return
        local_pos_pub.publish(pose)
        rate.sleep()

    # 降落
    rospy.loginfo("开始降落...")
    pose.pose.position.z = 0.5
    for i in range(100):
        if rospy.is_shutdown():
            return
        local_pos_pub.publish(pose)
        rate.sleep()

    # 切换到AUTO.LAND
    rospy.loginfo("切换到AUTO.LAND模式...")
    land_set_mode = SetModeRequest()
    land_set_mode.custom_mode = 'AUTO.LAND'
    set_mode_client(land_set_mode)

    rospy.sleep(5)

    # 锁定
    rospy.loginfo("锁定无人机...")
    disarm_cmd = CommandBoolRequest()
    disarm_cmd.value = False
    arming_client(disarm_cmd)

    rospy.loginfo("画圆飞行任务完成！")


if __name__ == '__main__':
    try:
        # 获取参数
        circle_radius = rospy.get_param('~circle_radius', 5.0)
        flight_altitude = rospy.get_param('~flight_altitude', 5.0)
        angular_speed = rospy.get_param('~angular_speed', 0.3)
        circle_center_x = rospy.get_param('~circle_center_x', 0.0)
        circle_center_y = rospy.get_param('~circle_center_y', 0.0)
        
        circle_flight(circle_radius, flight_altitude, angular_speed, circle_center_x, circle_center_y)
    except rospy.ROSInterruptException:
        pass
