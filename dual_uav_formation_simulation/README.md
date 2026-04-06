# 双机编队仿真 - ROS + PX4 + Gazebo

## 项目简介

本项目实现双机编队飞行仿真，包括主机(Leader)和从机(Follower)。从机自动跟随主机，保持设定的相对位置。

通过本项目，你将掌握：
- 多机PX4 SITL仿真环境搭建
- MAVROS多实例配置
- 编队控制算法（PID控制器）
- 坐标转换（NED坐标系）
- ROS话题与服务使用

## 系统要求

- Ubuntu 20.04
- ROS Noetic
- Gazebo 11
- PX4固件 v1.14+

## 环境准备

### 1. 安装ROS Noetic

```bash
sudo sh -c 'echo "deb http://packages.ros.org/ros/ubuntu $(lsb_release -sc) main" > /etc/apt/sources.list.d/ros-latest.list'
sudo apt-key adv --keyserver 'hkp://keyserver.ubuntu.com:80' --recv-key C1CF6E31E6BADE8868B172B4F42ED6FBAB17C654
sudo apt update
sudo apt install ros-noetic-desktop-full
echo "source /opt/ros/noetic/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

### 2. 安装Gazebo和MAVROS

```bash
sudo apt install gazebo11 libgazebo11-dev
sudo apt install ros-noetic-mavros ros-noetic-mavros-extras

# 安装地理数据
wget https://raw.githubusercontent.com/mavlink/mavros/master/mavros/scripts/install_geographiclib_datasets.sh
chmod +x install_geographiclib_datasets.sh
sudo ./install_geographiclib_datasets.sh
```

### 3. 安装PX4 SITL

```bash
cd ~
git clone https://github.com/PX4/PX4-Autopilot.git --branch Release/v1.14 --depth 1
cd PX4-Autopilot

# 安装依赖
bash ./Tools/setup/ubuntu.sh --no-sim-tools

# 编译SITL + Gazebo
make px4_sitl_default gazebo

# 配置环境变量
echo "source ~/PX4-Autopilot/Tools/simulation/gazebo-classic/setup_gazebo.bash ~/PX4-Autopilot ~/PX4-Autopilot/build/px4_sitl_default" >> ~/.bashrc
echo "export ROS_PACKAGE_PATH=\$ROS_PACKAGE_PATH:~/PX4-Autopilot" >> ~/.bashrc
echo "export ROS_PACKAGE_PATH=\$ROS_PACKAGE_PATH:~/PX4-Autopilot/Tools/sitl_gazebo" >> ~/.bashrc
source ~/.bashrc
```

### 4. 编译本项目

```bash
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/src
# 将本文件夹复制到catkin_ws/src
# cp -r dual_uav_formation_simulation ~/catkin_ws/src/

cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

## 目录结构

```
dual_uav_formation_simulation/
├── README.md                         # 本文档
├── CMakeLists.txt                    # ROS编译配置
├── package.xml                       # ROS包配置
├── launch/
│   ├── dual_uav_simulation.launch    # 双机仿真启动文件
│   └── formation_control.launch      # 编队控制启动文件
├── scripts/
│   ├── formation_controller.py       # 编队控制器
│   ├── formation_monitor.py          # 状态监控
│   └── test_formation.py             # 编队测试脚本
├── config/
│   └── formation_params.yaml         # 编队参数配置
└── rviz/
    └── dual_uav.rviz                 # RViz配置
```

## 系统架构

```
[主机 uav1] ←───WiFi/ESP32──────── [从机 uav2]
   (手动控制)   状态同步          (自动跟随)
```

## 快速开始

### 1. 启动双机仿真

```bash
# 终端1: 启动PX4双机SITL仿真
cd ~/PX4-Autopilot
# 设置多机环境变量
export PX4_SIM_MODEL=iris
export PX4_SIM_SPEED_FACTOR=1

# 启动第一架无人机
./build/px4_sitl_default/bin/px4 ./build/px4_sitl_default/etc -s etc/init.d-posix/rcS -i 1

# 终端2: 启动第二架无人机
./build/px4_sitl_default/bin/px4 ./build/px4_sitl_default/etc -s etc/init.d-posix/rcS -i 2

# 终端3: 启动MAVROS实例（主机）
roslaunch dual_uav_formation_simulation dual_uav_simulation.launch

# 终端4: 启动编队控制器
roslaunch dual_uav_formation_simulation formation_control.launch
```

### 2. 手动控制主机飞行

```bash
# 使用QGroundControl手动控制uav1飞行
# 观察从机uav2是否自动跟随

# 查看编队误差
rostopic echo /formation/error
```

## 控制原理

### 1. 相对位置计算
从机目标位置 = 主机位置 + 编队偏移(旋转后)

```python
# 根据主机航向旋转偏移量
rotated_x = offset_x * cos(yaw) - offset_y * sin(yaw)
rotated_y = offset_x * sin(yaw) + offset_y * cos(yaw)
target_x = master_x + rotated_x
target_y = master_y + rotated_y
```

### 2. PID控制
位置误差 → PID控制器 → 速度指令

```python
vx = kp * error_x + ki * integral_x + kd * derivative_x
```

## 参数配置

在config/formation_params.yaml中修改：

```yaml
formation:
  offset_x: -5.0    # 前后距离（米）
  offset_y: 5.0     # 左右距离（米）
  offset_z: 0.0     # 高度差（米）

pid:
  kp_xy: 1.0        # XY轴比例增益
  ki_xy: 0.1        # XY轴积分增益
  kd_xy: 0.5        # XY轴微分增益
  kp_z: 1.0         # Z轴比例增益
  ki_z: 0.1         # Z轴积分增益
  kd_z: 0.5         # Z轴微分增益
```

## 常用调试命令

```bash
# 查看所有话题
rostopic list

# 查看主机位置
rostopic echo /uav1/mavros/local_position/pose

# 查看从机位置
rostopic echo /uav2/mavros/local_position/pose

# 查看编队误差
rostopic echo /formation/error

# 查看编队状态
rostopic echo /formation/status

# 使用RQT绘制误差曲线
rqt_plot /formation/error/x
rqt_plot /formation/error/y
rqt_plot /formation/error/z
```

## 常见问题

### Q: 第二架无人机无法启动
A: 确保使用不同的实例ID（-i 1和-i 2），并且端口不冲突

### Q: MAVROS连接失败
A: 检查UDP端口配置，确保每个MAVROS实例使用不同的端口

### Q: 从机不跟随
A: 检查：
1. 从机是否切换到OFFBOARD模式
2. 主机位置数据是否正常发布
3. PID参数是否合理

### Q: 编队不稳定
A: 尝试调整PID参数：
- 减小Kp减少振荡
- 增加Kd提高稳定性
- 增加Ki消除稳态误差

## 下一步

完成双机编队测试后，进入多机编队仿真阶段。
