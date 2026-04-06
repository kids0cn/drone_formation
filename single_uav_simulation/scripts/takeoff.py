#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
单机起飞-悬停-降落脚本

功能：
1. 等待MAVROS连接
2. 解锁无人机并切换到OFFBOARD模式
3. 起飞到目标高度
4. 悬停指定时间
5. 降落并锁定

使用方法：
    rosrun single_uav_simulation takeoff.py _target_altitude:=3.0 _hover_time:=5.0
"""

import rospy
from geometry_msgs.msg import PoseStamped
from mavros_msgs.srv import CommandBool, SetMode, CommandBoolRequest, SetModeRequest
from mavros_msgs.msg import State

# 全局变量
current_state = State()


def state_cb(msg):
    """状态回调函数"""
    global current_state
    current_state = msg


def takeoff_and_land(target_altitude=3.0, hover_time=5.0):
    """执行起飞-悬停-降落流程"""
    rospy.init_node('single_uav_takeoff', anonymous=True)

    # 订阅状态话题
    state_sub = rospy.Subscriber('mavros/state', State, callback=state_cb)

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

    # 创建PoseStamped消息
    pose = PoseStamped()
    pose.pose.position.x = 0
    pose.pose.position.y = 0
    pose.pose.position.z = target_altitude
    pose.pose.orientation.w = 1.0

    # 在切换OFFBOARD模式前，需要先发送一些设定点
    rospy.loginfo("发送设定点以激活OFFBOARD模式...")
    for i in range(100):
        if rospy.is_shutdown():
            return
        local_pos_pub.publish(pose)
        rate.sleep()

    # 等待服务
    rospy.loginfo("等待服务...")
    rospy.wait_for_service('mavros/cmd/arming')
    rospy.wait_for_service('mavros/set_mode')

    # 创建服务客户端
    arming_client = rospy.ServiceProxy('mavros/cmd/arming', CommandBool)
    set_mode_client = rospy.ServiceProxy('mavros/set_mode', SetMode)

    # 设置OFFBOARD模式
    rospy.loginfo("切换到OFFBOARD模式...")
    offb_set_mode = SetModeRequest()
    offb_set_mode.custom_mode = 'OFFBOARD'
    set_mode_resp = set_mode_client(offb_set_mode)
    if not set_mode_resp.mode_sent:
        rospy.logerr("切换到OFFBOARD模式失败")
        return

    # 解锁无人机
    rospy.loginfo("解锁无人机...")
    arm_cmd = CommandBoolRequest()
    arm_cmd.value = True
    arm_resp = arming_client(arm_cmd)
    if not arm_resp.success:
        rospy.logerr("解锁无人机失败")
        return

    # 等待起飞
    rospy.loginfo("等待起飞到目标高度 %.1f 米..." % target_altitude)
    last_time = rospy.get_time()
    while rospy.get_time() - last_time < 10:  # 最多等待10秒
        local_pos_pub.publish(pose)
        rate.sleep()
        if rospy.is_shutdown():
            return

    # 悬停
    rospy.loginfo("悬停 %.1f 秒..." % hover_time)
    hover_start = rospy.get_time()
    while rospy.get_time() - hover_start < hover_time:
        local_pos_pub.publish(pose)
        rate.sleep()
        if rospy.is_shutdown():
            return

    # 降落
    rospy.loginfo("开始降落...")
    pose.pose.position.z = 0.5  # 先降到0.5米
    for i in range(100):
        if rospy.is_shutdown():
            return
        local_pos_pub.publish(pose)
        rate.sleep()

    # 等待降落
    rospy.loginfo("等待降落...")
    last_time = rospy.get_time()
    while rospy.get_time() - last_time < 10:
        local_pos_pub.publish(pose)
        rate.sleep()
        if rospy.is_shutdown():
            return

    # 切换到AUTO.LAND模式
    rospy.loginfo("切换到AUTO.LAND模式...")
    land_set_mode = SetModeRequest()
    land_set_mode.custom_mode = 'AUTO.LAND'
    land_resp = set_mode_client(land_set_mode)
    if not land_resp.mode_sent:
        rospy.logwarn("切换到AUTO.LAND模式失败，继续执行")

    # 等待降落完成
    rospy.loginfo("等待降落完成...")
    rospy.sleep(5)

    # 锁定无人机
    rospy.loginfo("锁定无人机...")
    disarm_cmd = CommandBoolRequest()
    disarm_cmd.value = False
    disarm_resp = arming_client(disarm_cmd)
    if not disarm_resp.success:
        rospy.logwarn("锁定无人机失败")

    rospy.loginfo("任务完成！")


if __name__ == '__main__':
    try:
        # 获取参数
        target_altitude = rospy.get_param('~target_altitude', 3.0)
        hover_time = rospy.get_param('~hover_time', 5.0)
        
        takeoff_and_land(target_altitude, hover_time)
    except rospy.ROSInterruptException:
        pass
