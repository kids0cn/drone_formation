# 单机PX4仿真 - ROS + Gazebo

## 项目简介

本项目是无人机编队系列的第一步，学习如何使用PX4 SITL和Gazebo进行单机无人机仿真。通过本项目，你将掌握：

- PX4 SITL仿真环境的搭建
- MAVROS的基本使用
- 无人机起飞、悬停、降落控制
- 轨迹飞行（画圆、直线等）
- ROS话题和服务的使用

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
# cp -r single_uav_simulation ~/catkin_ws/src/

cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

## 目录结构

```
single_uav_simulation/
├── README.md                     # 本文档
├── CMakeLists.txt                # ROS编译配置
├── package.xml                   # ROS包配置
├── launch/
│   └── single_uav_simulation.launch  # 单机仿真启动文件
├── scripts/
│   ├── takeoff.py                # 起飞-悬停-降落脚本
│   └── circle_flight.py          # 画圆飞行脚本
├── config/
│   └── params.yaml               # 参数配置
└── rviz/
    └── single_uav.rviz           # RViz配置
```

## 快速开始

### 测试1: 起飞、悬停、降落

```bash
# 终端1: 启动PX4 SITL仿真
cd ~/PX4-Autopilot
make px4_sitl_default gazebo

# 终端2: 启动MAVROS (等待PX4启动完成后)
roslaunch mavros px4.launch fcu_url:="udp://:14540@127.0.0.1:14557"

# 终端3: 启动起飞测试
source ~/catkin_ws/devel/setup.bash
rosrun single_uav_simulation takeoff.py _target_altitude:=3.0
```

### 测试2: 画圆飞行

```bash
# 终端1: 启动PX4 SITL仿真
cd ~/PX4-Autopilot
make px4_sitl_default gazebo

# 终端2: 启动MAVROS
roslaunch mavros px4.launch fcu_url:="udp://:14540@127.0.0.1:14557"

# 终端3: 启动画圆脚本
source ~/catkin_ws/devel/setup.bash
rosrun single_uav_simulation circle_flight.py _circle_radius:=5.0 _flight_altitude:=5.0
```

### 使用项目启动文件（推荐）

```bash
# 一键启动仿真（包含PX4 SITL、MAVROS）
roslaunch single_uav_simulation single_uav_simulation.launch

# 在另一个终端启动控制脚本
rosrun single_uav_simulation takeoff.py
```

## 使用QGroundControl控制

也可以手动控制无人机：

```bash
# 启动仿真后，打开QGroundControl
# 它会自动连接udp://127.0.0.1:14557

# 在QGroundControl中:
# 1. 切换到"Position"模式
# 2. 点击解锁按钮
# 3. 点击起飞按钮或使用摇杆控制
```

## 控制脚本详解

### takeoff.py - 起飞/悬停/降落

功能：
1. 等待MAVROS连接
2. 解锁无人机并切换到OFFBOARD模式
3. 起飞到目标高度(默认3m)
4. 悬停5秒
5. 降落并锁定

参数：
- `target_altitude`: 目标高度 (默认: 3.0m)

### circle_flight.py - 画圆飞行

功能：
1. 起飞到指定高度
2. 按圆周轨迹飞行
3. 悬停后降落

参数：
- `circle_radius`: 圆半径 (默认: 5m)
- `circle_center_x`: 圆心X (默认: 0)
- `circle_center_y`: 圆心Y (默认: 0)
- `flight_altitude`: 飞行高度 (默认: 5m)
- `angular_speed`: 角速度 (默认: 0.3 rad/s)

## 常用调试命令

```bash
# 查看连接状态
rostopic echo /mavros/state

# 查看位置
rostopic echo /mavros/local_position/pose

# 查看无人机是否armed
rostopic echo /mavros/state | grep armed

# 解锁
rosservice call /mavros/cmd/arming "value: true"

# 切换到OFFBOARD模式
rosservice call /mavros/set_mode "base_mode: 0, custom_mode: 'OFFBOARD'"

# 列出所有话题
rostopic list

# 查看话题频率
rostopic hz /mavros/local_position/pose
```

## 常见问题

### Q: 看不到Gazebo界面
A: 确保使用 `make px4_sitl_default gazebo` 而不是 `headless` 版本

### Q: MAVROS连接失败
A: 检查PX4是否启动完成，等待出现 "INFO [mavlink] mode: Normal, data rate" 后再启动MAVROS

### Q: 解锁失败
A: 确保在室外场景，且GPS已定位(HDOP<2.0)

### Q: 编译失败
A: 运行 `source /opt/ros/noetic/setup.bash` 和 `source ~/PX4-Autopilot/Tools/simulation/gazebo-classic/setup_gazebo.bash ~/PX4-Autopilot ~/PX4-Autopilot/build/px4_sitl_default`

## 下一步

完成单机测试后，进入双机编队仿真阶段。
