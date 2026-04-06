# 4. ROS仿真测试指南

## 4.1 概述

本文档介绍如何在ROS仿真环境中测试编队飞行算法，无需使用实机。

## 4.2 系统要求

### 软件环境
- Ubuntu 20.04
- ROS Noetic
- PX4固件 v1.12+
- Gazebo 11 (Classic)
- MAVROS

### 硬件要求
- CPU: Intel i5或更高
- RAM: 8GB或更高
- 显卡: 支持OpenGL 3.0+

## 4.3 安装步骤

### 1. 安装ROS
```bash
# Ubuntu 20.04 (Noetic)
sudo sh -c 'echo "deb http://packages.ros.org/ros/ubuntu $(lsb_release -sc) main" > /etc/apt/sources.list.d/ros-latest.list'
sudo apt-key adv --keyserver 'hkp://keyserver.ubuntu.com:80' --recv-key C1CF6E31E6BADE8868B172B4F42ED6FBAB17C654
sudo apt update
sudo apt install ros-noetic-desktop-full
echo "source /opt/ros/noetic/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

### 2. 安装PX4固件
```bash
# 克隆PX4固件
git clone https://github.com/PX4/PX4-Autopilot.git
cd PX4-Autopilot

# 安装依赖
bash ./Tools/setup/ubuntu.sh

# 编译SITL
make px4_sitl_default gazebo

# 添加到环境变量
echo "source ~/PX4-Autopilot/Tools/simulation/gazebo-classic/setup_gazebo.bash ~/PX4-Autopilot ~/PX4-Autopilot/build/px4_sitl_default" >> ~/.bashrc
echo "export ROS_PACKAGE_PATH=\$ROS_PACKAGE_PATH:~/PX4-Autopilot" >> ~/.bashrc
echo "export ROS_PACKAGE_PATH=\$ROS_PACKAGE_PATH:~/PX4-Autopilot/Tools/sitl_gazebo" >> ~/.bashrc
source ~/.bashrc
```

### 3. 安装MAVROS
```bash
sudo apt install ros-noetic-mavros ros-noetic-mavros-extras
wget https://raw.githubusercontent.com/mavlink/mavros/master/mavros/scripts/install_geographiclib_datasets.sh
chmod +x install_geographiclib_datasets.sh
sudo ./install_geographiclib_datasets.sh
```

### 4. 安装依赖包
```bash
sudo apt install ros-noetic-tf2-sensor-msgs ros-noetic-tf2-geometry-msgs
sudo apt install ros-noetic-rqt ros-noetic-rqt-common-plugins
```

## 4.4 快速开始

### 1. 创建工作空间
```bash
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/src
```

### 2. 复制项目文件
```bash
# 将ros目录复制到工作空间
cp -r /path/to/drone_formation/ros ~/catkin_ws/src/drone_formation
```

### 3. 编译工作空间
```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

### 4. 启动仿真
```bash
# 终端1：启动双机仿真
roslaunch drone_formation dual_uav_simulation.launch

# 终端2：启动编队控制
roslaunch drone_formation formation_control.launch
```

## 4.5 仿真测试流程

### 阶段1：单机测试

#### 1.1 启动单机仿真
```bash
# 终端1：启动PX4 SITL
cd ~/PX4-Autopilot
make px4_sitl_default gazebo_iris

# 终端2：启动MAVROS
roslaunch mavros px4.launch fcu_url:="udp://:14540@127.0.0.1:14557"
```

#### 1.2 测试位置控制
```bash
# 终端3：解锁并切换模式
rosservice call /uav1/mavros/cmd/arming "value: true"
rosservice call /uav1/mavros/set_mode "base_mode: 0, custom_mode: 'OFFBOARD'"

# 发送位置指令
rostopic pub /uav1/mavros/setpoint_position/local geometry_msgs/PoseStamped "
header:
  stamp: now
  frame_id: 'map'
pose:
  position:
    x: 0.0
    y: 0.0
    z: 5.0
  orientation:
    x: 0.0
    y: 0.0
    z: 0.0
    w: 1.0"
```

### 阶段2：双机编队测试

#### 2.1 启动双机仿真
```bash
# 终端1：启动双机仿真
roslaunch drone_formation dual_uav_simulation.launch

# 终端2：启动编队控制
roslaunch drone_formation formation_control.launch
```

#### 2.2 观察编队效果
```bash
# 终端3：查看编队误差
rostopic echo /formation/error

# 终端4：查看编队状态
rostopic echo /formation/status
```

#### 2.3 使用RQT绘图
```bash
# 启动RQT
rqt_plot /formation/error/x
rqt_plot /formation/error/y
rqt_plot /formation/error/z
```

### 阶段3：性能测试

#### 3.1 测试不同编队偏移
```bash
# 测试不同偏移配置
roslaunch drone_formation formation_control.launch offset_x:=-10.0 offset_y:=10.0
roslaunch drone_formation formation_control.launch offset_x:=-3.0 offset_y:=3.0
```

#### 3.2 测试不同PID参数
```bash
# 测试不同控制参数
roslaunch drone_formation formation_control.launch kp_xy:=2.0 ki_xy:=0.2 kd_xy:=1.0
```

#### 3.3 测试不同速度限制
```bash
# 测试不同速度限制
roslaunch drone_formation formation_control.launch max_speed:=5.0
roslaunch drone_formation formation_control.launch max_speed:=15.0
```

## 4.6 调试工具

### 1. RViz可视化
```bash
# 启动RViz
rviz -d ~/catkin_ws/src/drone_formation/rviz/formation.rviz
```

### 2. RQT绘图
```bash
# 启动RQT绘图
rqt_plot /formation/error/x
rqt_plot /formation/error/y
rqt_plot /formation/error/z
```

### 3. 日志记录
```bash
# 记录所有话题
rosbag record -a -o formation_test.bag

# 回放日志
rosbag play formation_test.bag
```

### 4. 查看话题列表
```bash
# 列出所有话题
rostopic list

# 查看话题信息
rostopic info /formation/error

# 查看话题频率
rostopic hz /formation/error
```

## 4.7 参数调优

### 1. PID参数调优

#### 位置控制参数
```yaml
# 在formation_control.launch中修改
kp_xy: 1.0  # 比例增益（增加响应速度）
ki_xy: 0.1  # 积分增益（消除稳态误差）
kd_xy: 0.5  # 微分增益（减少超调）
```

#### 调优步骤
1. 先设置Ki=0, Kd=0
2. 逐渐增加Kp直到系统响应快速但不过冲
3. 增加Kd减少超调
4. 增加Ki消除稳态误差

### 2. 编队参数调优

#### 编队偏移
```yaml
offset_x: -5.0  # 前后偏移（米）
offset_y: 5.0   # 左右偏移（米）
offset_z: 0.0   # 上下偏移（米）
```

#### 速度限制
```yaml
max_speed: 10.0  # 最大速度（m/s）
max_accel: 2.0   # 最大加速度（m/s²）
```

## 4.8 性能评估

### 1. 评估指标

#### 位置跟踪误差
- 稳态误差：< 1米
- 最大误差：< 3米
- 误差收敛时间：< 5秒

#### 响应性能
- 上升时间：< 2秒
- 调节时间：< 5秒
- 超调量：< 20%

#### 稳定性
- 振荡次数：< 3次
- 稳定时间：< 10秒

### 2. 性能测试脚本
```bash
# 运行性能测试
python ~/catkin_ws/src/drone_formation/scripts/test_formation_performance.py
```

## 4.9 常见问题

### 1. PX4 SITL启动失败
**问题**：无法启动PX4仿真

**解决方案**：
```bash
# 检查Gazebo是否正确安装
gazebo --version

# 重新编译PX4
cd ~/PX4-Autopilot
make clean
make px4_sitl_default gazebo

# 检查环境变量
echo $ROS_PACKAGE_PATH
```

### 2. MAVROS连接失败
**问题**：MAVROS无法连接到PX4

**解决方案**：
```bash
# 检查UDP端口
netstat -ulnp | grep 14557

# 检查防火墙
sudo ufw status

# 重启MAVROS
rosnode kill /uav1/mavros
roslaunch mavros px4.launch fcu_url:="udp://:14540@127.0.0.1:14557"
```

### 3. 编队控制不准确
**问题**：从机无法准确跟随主机

**解决方案**：
```bash
# 检查坐标系
rostopic echo /uav1/mavros/local_position/pose
rostopic echo /uav2/mavros/local_position/pose

# 调整PID参数
roslaunch drone_formation formation_control.launch kp_xy:=2.0

# 检查通信延迟
rostopic delay /uav1/mavros/local_position/pose
```

### 4. 仿真卡顿
**问题**：仿真运行缓慢

**解决方案**：
```bash
# 降低仿真速度
export GAZEBO_SIM_SPEED_FACTOR=0.5

# 减少传感器频率
roslaunch drone_formation dual_uav_simulation.launch imu_rate:=100

# 关闭GUI
roslaunch drone_formation dual_uav_simulation.launch gui:=false
```

## 4.10 从仿真到实机

### 1. 参数调整
- 仿真参数可能需要调整
- 考虑实际通信延迟
- 考虑GPS误差
- 考虑风扰影响

### 2. 安全措施
- 设置地理围栏
- 设置高度限制
- 准备紧急接管
- 进行地面测试

### 3. 测试流程
1. 仿真测试通过
2. 地面测试（不起飞）
3. 低空悬停测试
4. 编队飞行测试

## 4.11 参考资料

- [PX4 SITL文档](https://docs.px4.io/master/en/simulation/)
- [MAVROS文档](http://wiki.ros.org/mavros)
- [Gazebo文档](http://gazebosim.org/tutorials)
- [ROS教程](http://wiki.ros.org/ROS/Tutorials)
