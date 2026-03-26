# 单机PX4仿真 (Phase 1)

## 目标
学会使用PX4 SITL进行无人机仿真，为编队飞行打下基础。

## 环境准备

### 1. 安装ROS和依赖
```bash
# ROS Noetic
sudo apt install ros-noetic-desktop-full

# Gazebo
sudo apt install gazebo11 libgazebo11-dev

# MAVROS
sudo apt install ros-noetic-mavros ros-noetic-mavros-extras
wget https://raw.githubusercontent.com/mavlink/mavros/master/mavros/scripts/install_geographiclib_datasets.sh
sudo chmod +x install_geographiclib_datasets.sh
sudo ./install_geographiclib_datasets.sh

# PX4固件
cd ~
git clone https://github.com/PX4/PX4-Autopilot.git --branch Release/v1.14 --depth 1
cd PX4-Autopilot
make px4_sitl_default gazebo
```

### 2. 克隆工作空间到catkin_ws
```bash
# 将drone_formation复制到catkin_ws/src
cp -r ros ~/catkin_ws/src/drone_formation

# 编译
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

## 目录结构

```
simulation/single_uav/
├── README.md                   # 本文档
├── launch/
│   └── single_uav_simulation.launch  # 启动文件
└── scripts/
    ├── takeoff.py              # 起飞-悬停-降落
    └── circle_flight.py        # 画圆飞行
```

## 测试步骤

### 测试1: 起飞、悬停、降落

```bash
# 终端1: 启动PX4 SITL仿真
cd ~/PX4-Autopilot
make px4_sitl_default gazebo

# 终端2: 启动MAVROS (等待PX4启动完成)
roslaunch mavros px4.launch fcu_url:="udp://:14540@127.0.0.1:14557"

# 终端3: 启动起飞测试脚本
source ~/catkin_ws/devel/setup.bash
rosrun drone_formation takeoff.py _target_altitude:=3.0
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
rosrun drone_formation circle_flight.py _circle_radius:=5.0 _flight_altitude:=5.0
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
- `uav_id`: 无人机ID (默认: uav1)
- `target_altitude`: 目标高度 (默认: 3.0m)

### circle_flight.py - 画圆飞行

功能：
1. 起飞到指定高度
2. 按圆周轨迹飞行
3. 悬停后降落

参数：
- `uav_id`: 无人机ID
- `circle_radius`: 圆半径 (默认: 5m)
- `circle_center_x`: 圆心X
- `circle_center_y`: 圆心Y
- `flight_altitude`: 飞行高度 (默认: 5m)
- `angular_speed`: 角速度 (默认: 0.3 rad/s)

## 检查连接状态

```bash
# 查看连接状态
rostopic echo /uav1/mavros/state

# 查看位置
rostopic echo /uav1/mavros/local_position/pose

# 查看无人机是否 armed
rostopic echo /uav1/mavros/state | grep armed
```

## 常见问题

### Q: 看不到Gazebo界面
A: 确保使用 `make px4_sitl_default gazebo` 而不是 `headless` 版本

### Q: MAVROS连接失败
A: 检查PX4是否启动完成，等待出現 "INFO [mavlink] mode: Normal data" 后再启动MAVROS

### Q: 解锁失败
A: 确保在室外场悬空操作，且GPS已定位(HDOP<2.0)

## 下一步
完成单机测试后，进入 [2机编队](../2_uav_formation/) 阶段。